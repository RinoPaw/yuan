"""Run from the project folder with python -B -m unittest discover -s tests -v."""
import csv
import hashlib
import json
import random
import unittest
from pathlib import Path

from app import app, gate, page
from model import (DEFAULT, GEN, MAPS, MODES, N, SEEDS, histories, life,
                   mutate, score, testing as make_trials, update)
from run_study import one, summary

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXAMPLE = (0.4, -0.5, 1., 0., 0.2, -0.1, 1.6, 0.12)


class Mechanics(unittest.TestCase):
    def test_diets_and_coins(self):
        samples = make_trials(334, 2)
        self.assertEqual(len(samples), 12)
        for (p, a), (q, b) in zip(samples[::2], samples[1::2]):
            self.assertEqual(p, q)
            self.assertEqual(tuple(-v for v in a), b)
            for j in range(0, 24, 4):
                self.assertEqual(sorted(i for i, u in p[j:j+4]), list(range(4)))

    def test_score_energy_and_bounds(self):
        for p, food in make_trials(9):
            for rev in (False, True):
                rows = life(EXAMPLE, p, food, reverse=rev, record=True)
                correct = sum(r["correct"] for r in rows)
                self.assertEqual(correct, sum(r["reward"] for r in rows) + 12)
                self.assertEqual(life(EXAMPLE, p, food, reverse=rev)[0], correct)
                for r in rows:
                    self.assertLessEqual(abs(r["after"]), 5)
                    self.assertEqual(r["after"], update(r["before"], r["reward"], EXAMPLE))
                    if not r["eat"]:
                        self.assertEqual(r["reward"], 0)

    def test_switch_at_step_13(self):
        plan = [(0, 0.)] * 24
        x = life(EXAMPLE, plan, MAPS[0], record=True)
        y = life(EXAMPLE, plan, MAPS[0], reverse=True, record=True)
        self.assertEqual(x[:12], y[:12])
        self.assertEqual((x[12]["reward"], y[12]["reward"]), (1, -1))
        self.assertEqual(x[12]["before"], y[12]["before"])

    def test_half_is_exact_only_after_pairing(self):
        pop = [EXAMPLE, mutate(EXAMPLE, random.Random(1))]
        samples = make_trials(9, 3)
        self.assertEqual(score(pop, samples)["first"], .5)
        for mode in ("silent", "frozen"):
            self.assertEqual(score(pop, samples, mode)["accuracy"], .5)
        plan, food = samples[0]
        for r in life(EXAMPLE, plan, food, "frozen", record=True):
            self.assertEqual(r["before"], r["after"])
        for r in life(EXAMPLE, plan, food, "silent", record=True):
            self.assertEqual(r["after"], update(r["before"], 0, EXAMPLE))

    def test_inheritance_and_selection(self):
        for k in MODES:
            states = histories(4027, k)
            first = next(states)
            self.assertTrue(all(g[4:] == (0.,)*4 for g in first["genes"]))
            prev = first
            for cur in states:
                self.assertEqual(len(cur["genes"]), N)
                top = cur["parents"][:8]
                self.assertEqual(set(top), set(cur["parents"]))
                if k != "drift":
                    self.assertEqual([prev["fitness"][i] for i in top],
                                     sorted(prev["fitness"], reverse=True)[:8])
                for i, j in enumerate(cur["parents"]):
                    self.assertEqual(cur["roots"][i], prev["roots"][j])
                    if i < 8:
                        self.assertEqual(cur["genes"][i], prev["genes"][j])
                prev = cur

    def test_new_life_does_not_keep_learning(self):
        p, food = make_trials(16)[0]
        g = list(EXAMPLE)
        rows = life(g, p, food, record=True)
        self.assertEqual(g, list(EXAMPLE))
        self.assertEqual(rows, life(g, p, food, record=True))


class Evidence(unittest.TestCase):
    def test_results_match_source_and_csv(self):
        result = json.loads((DATA / "study.json").read_text(encoding="utf-8"))
        with (DATA / "seeds.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = [{k: int(x) if k == "seed" else float(x) for k, x in r.items()}
                    for r in csv.DictReader(f)]
        self.assertEqual([r["seed"] for r in rows], list(SEEDS))
        self.assertEqual(result["model_sha256"], hashlib.sha256((ROOT / "model.py").read_bytes()).hexdigest())
        self.assertEqual(summary(rows), result)
        self.assertEqual(one(SEEDS[0]), rows[0])

    def setUp(self):
        self.client = app.test_client()

    def test_api_rebuilds_preview(self):
        res = self.client.post("/api/run", json={"seed": DEFAULT})
        self.assertEqual(res.status_code, 200)
        obj = res.get_json()
        self.assertEqual(obj, json.loads((DATA / "preview.json").read_text(encoding="utf-8")))
        for track in obj["runs"].values():
            self.assertEqual([s["generation"] for s in track], list(range(1, 61)))
            self.assertEqual(track[0]["families"], 40)
            for i, s in enumerate(track):
                self.assertEqual(len(s["genes"]), 40)
                self.assertEqual(len(set(s["roots"])), s["families"])
                if i > 0:
                    self.assertEqual([track[i-1]["roots"][p] for p in s["parents"]], s["roots"])

    def test_bad_request_and_lock(self):
        for seed in (None, False, "10", 0, -1, 1.5, 100000000):
            self.assertEqual(self.client.post("/api/run", json={"seed":seed}).status_code, 400)
        with gate:
            self.assertEqual(self.client.post("/api/run", json={"seed":7}).status_code, 429)

    def test_pages_and_download(self):
        with app.test_request_context():
            html = page(offline=True)
        self.assertIn("OFFLINE=true", html)
        self.assertNotIn("<script src=", html)
        self.assertIn("OFFLINE=false", self.client.get("/").get_data(as_text=True))
        self.assertEqual(self.client.get("/api/study").get_json()["n"], len(SEEDS))
        with self.client.get("/data/seeds.csv") as csv_response:
            self.assertEqual(csv_response.data, (DATA / "seeds.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
