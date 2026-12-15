"""Fresh-seed intervention on the initial estimate of buying a signal."""
import argparse
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import yuan_probe_engine as model
import numpy as np


ARMS = (("never", 0), ("sham", -20), ("learn", -20), ("learn", 0), ("learn", 20))
NAMES = ("never", "sham_cost_prior", "cost_prior", "neutral_prior", "optimistic_prior")


def run_chunk(seeds):
    draws, switches = model.world_inputs(seeds)
    rows = []
    for order in (0, 1):
        for lag in model.LAGS:
            for index, (arm, initial_value) in enumerate(ARMS):
                result = model.simulate(seeds, draws, switches, order, lag, arm, initial_value)
                result["arm"] = np.full(len(seeds), index, dtype=np.int8)
                rows.append(result)
    return {name: np.concatenate([r[name] for r in rows]) for name in rows[0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", default=4, type=int)
    args = parser.parse_args()
    out = args.output
    assert out.is_absolute() and out.parent.is_dir() and not out.exists()
    out.mkdir()
    seeds = np.arange(3_000_000, 3_016_384, dtype=np.int64)
    config = dict(seeds=[int(seeds[0]), int(seeds[-1])], seed_count=len(seeds), arms=NAMES,
                  parameter_intervention=ARMS, other_parameters="Identical to frozen two-site paid-cue experiment",
                  engine_sha256=hashlib.sha256(Path(model.__file__).read_bytes()).hexdigest(),
                  driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  planned="Compare cost to neutral initial estimates on physiology, especially chance-first/lag8. Also compare to never on pooled survival. Intervals paired within seed; no parameter adaptation.",
                  workers=args.workers)
    (out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        chunks = list(pool.map(run_chunk, np.array_split(seeds, 16)))
    elapsed = time.perf_counter() - start
    records = {name: np.concatenate([chunk[name] for chunk in chunks]) for name in chunks[0]}
    np.savez_compressed(out / "episodes.npz", **records)
    cells = []
    lookup = {}
    for order in (0, 1):
        for lag in model.LAGS:
            for index, name in enumerate(NAMES):
                selected = np.flatnonzero((records["order"] == order) & (records["lag"] == lag) & (records["arm"] == index))
                ordered = selected[np.argsort(records["seed"][selected])]
                assert np.array_equal(records["seed"][ordered], seeds)
                alive = records["alive"][ordered].astype(float)
                burden = records["burden_sum"][ordered] / (model.HORIZON * model.LOW)
                shadow = records["tail_requested"][ordered] / model.TAIL
                useful = np.array([True, False, True]) ^ bool(order)
                gap = shadow[:, useful].mean(axis=1) - shadow[:, ~useful].mean(axis=1)
                lookup[order, lag, name] = dict(alive=alive, burden=burden, gap=gap)
                cells.append(dict(order=order, lag=lag, arm=name, survival=alive.mean(),
                                  burden=burden.mean(), phase1_survival=records["phase_end_alive"][ordered, 0].mean(),
                                  gap=gap.mean()))
    model.write_table(out / "cells.csv", cells)
    pairs = []
    for control in ("neutral_prior", "optimistic_prior", "never", "sham_cost_prior"):
        for metric in ("alive", "burden", "gap"):
            for label, conditions in (("pooled", [(o, l) for o in (0, 1) for l in model.LAGS]),
                                      ("chance_first_lag8", [(1, 8)])):
                difference = np.mean([lookup[o,l,"cost_prior"][metric] - lookup[o,l,control][metric]
                                      for o,l in conditions], axis=0)
                mean = difference.mean()
                se = difference.std(ddof=1) / len(seeds)**0.5
                pairs.append(dict(condition=label, candidate="cost_prior", control=control, metric=metric,
                                  estimate=mean, ci95_low=mean - 1.96*se, ci95_high=mean + 1.96*se))
    model.write_table(out / "paired.csv", pairs)
    timing = dict(lives=len(records["seed"]), physical_bouts=int(records["steps"].sum()), compute_seconds=elapsed)
    (out / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(timing)


if __name__ == "__main__":
    main()
