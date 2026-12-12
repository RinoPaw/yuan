"""Costly demand sensing in the continuous 9D1 plant. No device or network access."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import itertools
import json
import multiprocessing
from pathlib import Path
import time

import yuan_9d1_probe_plant as plant
import numpy as np


ARMS = ("never", "quarter", "half", "three_quarters", "always", "learn", "always_sham", "learn_sham")
RATES = {"never": 0.0, "quarter": 0.25, "half": 0.5, "three_quarters": 0.75, "always": 1.0, "always_sham": 1.0}
STRESS = (0.00065, 0.001)
PRICE = 0.022
DEV = tuple(range(35000, 35012))
CONFIRM = tuple(range(35200, 35360))
ORDERS = ("valid_first", "sham_first")
DECLARATION = {
    "question": "Can reserve-driven online purchasing beat the best preselected constant purchase probability?",
    "development": list(DEV), "confirmation": list(CONFIRM), "stress": STRESS,
    "transport_lags": plant.LAGS, "reliability_orders": ORDERS, "arms": ARMS,
    "primary": "paired difference in 12000-step burden, learn minus development-best fixed strategy",
    "secondary": "survival, fixed-price and fixed-timing cue manipulations, paid actions per eligible decision",
    "fixed_selection": "lowest development mean burden pooled across all prespecified conditions; ties favor lower price frequency",
    "cue": "After tick 900, 90%-correct sign or an independent sign schedule with matching temporal structure. Reliability switches once at a hidden random tick in [5100,6900].",
    "learner": "Two reserve-change estimates. Alpha .30, temperature .055, uniform exploration mass .10, zero initial values. Objective signal is the change in the smaller noisy reserve across consecutive decision boundaries. No death penalty in learning, no evaluator burden, no regime label. One life per learner.",
    "decoder": "If bought, clip(.55+.17*binary_cue+.40*(no_cue_fraction-.55), .35,.75). Local navigation and nominal prediction supplied to every arm.",
    "probe_cost_energy": PRICE, "bootstrap": "10000 resamples of independent seed blocks, paired across arms, both orders, both stress levels, and all three lag settings; percentile interval",
    "threshold": "claim superiority only if upper 95% interval for primary burden difference is below zero; test benefit of valid cue at matched always-buy timing and price",
}


class PaidCue:
    def __init__(self, arm, seed, order, demand_sign):
        self.arm = arm
        rng = np.random.default_rng(np.random.SeedSequence([seed, 2233]))
        n = plant.HORIZON // plant.CYCLE + 2
        self.switch = int(rng.integers(5100, 6901))
        self.draws = rng.random(n)
        self.errors = np.where(rng.random(n) < 0.9, 1, -1)
        self.sham = plant.demand_schedule(seed + 700_000)
        self.demand = demand_sign
        self.order = order
        self.value = [0.0, 0.0]
        self.previous = None
        self.last_bought = 0
        self.decisions = 0
        self.counts = np.zeros((2, 2), dtype=int)  # eligible decisions and purchases
        self.correct = self.observed = 0

    def act(self, tick, reserves, base_fraction):
        if tick < 900:
            return base_fraction, 0.0
        margin = min(reserves)
        if self.arm in RATES:
            probability = RATES[self.arm]
        else:
            if self.previous is not None:
                self.value[self.last_bought] += 0.30 * (margin - self.previous - self.value[self.last_bought])
            logit = np.clip((self.value[1] - self.value[0]) / 0.055, -20, 20)
            probability = 0.05 + 0.90 / (1 + np.exp(-logit))
        index = self.decisions
        bought = int(self.draws[index] < probability)
        self.previous = margin
        self.last_bought = bought
        self.decisions += 1
        phase = int(tick >= self.switch)
        self.counts[phase] += [1, bought]
        if not bought:
            return base_fraction, 0.0
        # The generator reads hidden state only after purchase. The policy receives one bit.
        valid = (phase == 0) == (self.order == "valid_first")
        use_true_sign = valid and self.arm not in ("always_sham", "learn_sham")
        sign = int(self.demand[tick] if use_true_sign else self.sham[tick]) * self.errors[index]
        self.correct += int(sign == self.demand[tick])
        self.observed += 1
        fraction = float(np.clip(0.55 + 0.17 * sign + 0.40 * (base_fraction - 0.55), 0.35, 0.75))
        return fraction, PRICE


def run_cell(job):
    seed, stress, lags, order = job
    demand = plant.demand_schedule(seed)
    bias = stress * demand
    output = []
    for arm in ARMS:
        sensor = PaidCue(arm, seed, order, demand)
        result, _ = plant.simulate(seed, lags, "predict", bias, sensor=sensor)
        output.append(dict(seed=seed, stress=stress, lag_e=lags[0], lag_w=lags[1], order=order,
                           arm=arm, switch=sensor.switch, **result, eligible_1=sensor.counts[0, 0],
                           buys_1=sensor.counts[0, 1], eligible_2=sensor.counts[1, 0], buys_2=sensor.counts[1, 1],
                           correct=sensor.correct, cues=sensor.observed, paid=PRICE*sensor.observed))
    return output


def aggregate(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["arm"]].append(r)
    return {arm:dict(n=len(g),alive=sum(r["alive"] for r in g),mean_burden=float(np.mean([r["burden"] for r in g])),
                     steps=sum(r["steps"] for r in g), purchases=sum(r["cues"] for r in g)) for arm,g in groups.items()}


def paired(rows, treatment, control, metric):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["seed"]][row["arm"]].append(float(row[metric]))
    ds = np.array([np.mean(v[treatment]) - np.mean(v[control]) for v in groups.values()])
    rng = np.random.default_rng(9109)
    estimates = ds[rng.integers(len(ds), size=(10_000, len(ds)))].mean(axis=1)
    return dict(test=treatment, control=control, metric=metric, estimate=float(ds.mean()),
                ci=np.quantile(estimates,[0.025,0.975]).tolist(), seeds=len(ds))


def run():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--workers", type=int, default=20)
    args = p.parse_args()
    dest = args.output
    assert dest.is_absolute() and dest.is_dir()
    with (dest/"protocol.json").open("x", encoding="utf-8") as f:
        json.dump({**DECLARATION, "hashes":{x.name:hashlib.sha256(x.read_bytes()).hexdigest()
                  for x in (Path(__file__), Path(plant.__file__))}}, f, indent=2)
    jobs_done = 0
    summary = {}
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for stage, seeds in (("development",DEV), ("confirmation",CONFIRM)):
            jobs = list(itertools.product(seeds, STRESS, plant.LAGS, ORDERS))
            rows = []
            with (dest/f"{stage}.csv").open("x", newline="", encoding="utf-8") as f:
                for i, batch in enumerate(pool.map(run_cell,jobs,chunksize=1),1):
                    if i==1:
                        writer = csv.DictWriter(f, fieldnames=batch[0].keys())
                        writer.writeheader()
                    writer.writerows(batch)
                    rows.extend(batch)
                    if i % 120 == 0 or i==len(jobs):
                        f.flush()
                        print(stage, i, "/", len(jobs), "cells", round(time.perf_counter()-started,1),"s",flush=True)
            jobs_done += len(rows)
            summary[stage] = aggregate(rows)
            if stage=="development":
                best = min(("never","quarter","half","three_quarters","always"), key=lambda arm:summary[stage][arm]["mean_burden"])
                summary["selected"] = best
                (dest/"selection.json").write_text(json.dumps({"selected":best,"development":summary[stage]},indent=2))
                print("Locked comparator:",best,flush=True)
            else:
                summary["contrasts"] = [paired(rows,a,b,m) for a,b in (("learn",best),("learn","half"),("always","always_sham"),("learn","learn_sham"))
                                        for m in ("burden","alive")]
                summary["by_stress"] = {str(s):aggregate([r for r in rows if r["stress"]==s]) for s in STRESS}
    summary["seconds"] = time.perf_counter()-started
    summary["workers"] = args.workers
    summary["episodes"] = jobs_done
    (dest/"summary.json").write_text(json.dumps(summary,indent=2))


if __name__=="__main__":
    multiprocessing.freeze_support()
    run()
