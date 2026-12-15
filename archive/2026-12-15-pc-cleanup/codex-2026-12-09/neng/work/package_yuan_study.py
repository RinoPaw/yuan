import csv
import hashlib
import itertools
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile


WORK = Path(r"C:\Users\rino\Documents\Codex\2026-12-09\neng\work")
SOURCE = WORK / "yuan_9d1_holdout.py"
PILOT = Path(r"D:\yuan-experiments\9D1-coordination-pilot-20261209")
DESTINATION = WORK.parent / "outputs" / "yuan-9D1-study.zip"


def verify_study(root, expected_episodes, mode):
    config = json.loads((root / "config.json").read_text())
    summary = json.loads((root / "summary.json").read_text())
    assert config["experiment"] == mode
    assert config["source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    with (root / "episodes.csv").open(newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == summary["episodes"] == expected_episodes

    cells = set()
    groups = defaultdict(list)
    for row in rows:
        group = float(row["stress"]), int(row["lag_e"]), int(row["lag_w"]), row["arm"]
        cell = (*group, int(row["seed"]), int(row["sign"]))
        assert cell not in cells
        cells.add(cell)
        groups[group].append(row)
    expected_cells = {(stress, *lags, arm, seed, sign)
                      for stress, lags, arm, seed, sign in itertools.product(
                          config["stress"], config["lags"], config["arms"], config["seeds"], (-1, 1))}
    assert cells == expected_cells
    for record in summary["groups"]:
        group = tuple(record[k] for k in ("stress", "lag_e", "lag_w", "arm"))
        cases = groups[group]
        assert len(cases) == record["n"]
        assert sum(r["alive"] == "True" for r in cases) == record["alive"]
        assert abs(mean(float(r["burden"]) for r in cases) - record["burden"]) < 1e-12
    if mode == "holdout":
        assert config["pilot_episodes_matched"] == 240
        assert all(r["decisions_after_donor_death"] == "0" for r in rows if r["arm"] == "replay")
        assert (root / "episodes.csv").read_bytes() == (WORK / "yuan_9d1_holdout_results" / "episodes.csv").read_bytes()
    return set(config["seeds"])


holdout = WORK / "yuan_9d1_holdout_final"
ablation = WORK / "yuan_9d1_ablation"
holdout_seeds = verify_study(holdout, 2688, "holdout")
ablation_seeds = verify_study(ablation, 1152, "ablation")
assert holdout_seeds.isdisjoint(ablation_seeds)
assert DESTINATION.parent.resolve(strict=True) == Path(r"C:\Users\rino\Documents\Codex\2026-12-09\neng\outputs")
with ZipFile(DESTINATION, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
    archive.write(WORK / "yuan_9d1_readme.txt", "README.txt")
    archive.write(SOURCE, SOURCE.name)
    for name, folder, files in (
        ("pilot", PILOT, ("run.py", "runs.jsonl", "config.json", "audit.json")),
        ("holdout", holdout, ("config.json", "episodes.csv", "summary.json")),
        ("ablation", ablation, ("config.json", "episodes.csv", "summary.json")),
    ):
        for filename in files:
            archive.write(folder / filename, f"{name}/{filename}")
with ZipFile(DESTINATION) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == 12
print(f"Verified {DESTINATION.name} ({DESTINATION.stat().st_size:,} bytes)")
