"""Paired foraging experiment: learning whether buying a sensor reading is useful.

Requires Python 3.10+ and NumPy. The two-site choice is a reduction of the Yuan
embodied task. Locomotion and cue interpretation are supplied primitives.
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np


HORIZON = 480
TAIL = 40
INITIAL = 1400
CAP = 2000
LOW = 500
BASE_COST = 117
PROBE_COST = 20
RATE = 0.09
EPSILON = 0.16
LAGS = (2, 8)
ARMS = ("never", "fixed25", "frozen50", "fixed75", "always", "learn", "sham")
PHASE_METRICS = ("tail_requested", "tail_exposure", "tail_live_requested",
                 "tail_live_exposure", "phase_end_alive")


def world_inputs(seeds):
    # A separate generator per seed makes worker, batch and arm order immaterial.
    draws = np.empty((HORIZON, len(seeds), 5), dtype=np.uint16)
    switches = np.empty((len(seeds), 2), dtype=np.int16)
    for i, seed in enumerate(seeds):
        rng = np.random.Generator(np.random.PCG64(int(seed)))
        durations = rng.integers(128, 193, size=2)
        switches[i] = durations.cumsum()
        draws[:, i] = rng.integers(0, 65536, size=(HORIZON, 5), dtype=np.uint16)
    return draws, switches


def simulate(seeds, draws, switches, order, lag, arm, initial_probe_estimate=0.0):
    n = len(seeds)
    arm_id = ARMS.index(arm)
    zeros = lambda: np.zeros(n, dtype=np.int32)
    reserve = np.full(n, INITIAL, dtype=np.int32)
    alive = np.ones(n, dtype=bool)
    steps, burden, total_cost, total_delivery, total_harvest, spill, deficit = (zeros() for _ in range(7))
    q_probe = np.full(n, initial_probe_estimate, dtype=float)
    q_skip = np.zeros(n)
    intake_queue = deque([zeros() for _ in range(lag)])
    choice_queue = deque([np.zeros(n, dtype=bool) for _ in range(lag)])
    phases = {key: np.zeros((n, 3), dtype=np.int16) for key in PHASE_METRICS}
    tails = [switches[:, 0], switches[:, 1], np.full(n, HORIZON, dtype=np.int16)]
    learned = arm in ("learn", "sham")
    fixed_probability = dict(never=0.0, fixed25=0.25, frozen50=0.5, fixed75=0.75, always=1.0).get(arm)

    for tick in range(HORIZON):
        sample = draws[tick]
        middle = (tick >= switches[:, 0]) & (tick < switches[:, 1])
        useful = middle if order else ~middle
        rich_side = sample[:, 0] < 32768
        cue_correct = sample[:, 1] < np.where(useful, round(0.90 * 65536), 32768)
        cue = rich_side == cue_correct
        if arm == "sham":
            cue = sample[:, 4] < 32768

        if learned:
            probability = np.where(q_probe > q_skip, 1 - EPSILON / 2,
                                   np.where(q_probe < q_skip, EPSILON / 2, 0.5))
            requested = sample[:, 2] < probability * 65536
        else:
            requested = sample[:, 2] < fixed_probability * 65536
        location = np.where(requested, cue, sample[:, 3] < 32768)
        harvest = np.where(location == rich_side, 170, 70).astype(np.int32)
        cost = BASE_COST + PROBE_COST * requested.astype(np.int32)
        delivered = intake_queue.popleft()
        intake_queue.append(harvest)
        old_choice = choice_queue.popleft()
        choice_queue.append(requested)

        # Shadow policies continue after physical death only for an uncensored
        # decision diagnostic. The choice rule reads no emergency-reserve subsidy.
        if learned and tick >= lag:
            net = delivered - BASE_COST - PROBE_COST * old_choice
            q_probe += RATE * old_choice * (net - q_probe)
            q_skip += RATE * (~old_choice) * (net - q_skip)

        for phase, end in enumerate(tails):
            in_tail = (tick >= end - TAIL) & (tick < end)
            phases["tail_exposure"][:, phase] += in_tail
            phases["tail_requested"][:, phase] += in_tail & requested
            phases["tail_live_exposure"][:, phase] += in_tail & alive
            phases["tail_live_requested"][:, phase] += in_tail & alive & requested

        raw = reserve + delivered - cost
        next_reserve = np.clip(raw, 0, CAP)
        total_cost += alive * cost
        total_harvest += alive * harvest
        total_delivery += alive * delivered
        spill += alive * np.maximum(raw - CAP, 0)
        deficit += alive * np.maximum(-raw, 0)
        steps += alive
        reserve = np.where(alive, next_reserve, reserve)
        burden += np.where(alive, np.maximum(LOW - reserve, 0), LOW)
        alive &= reserve > 0
        for phase, end in enumerate(tails):
            phases["phase_end_alive"][:, phase] += (tick + 1 == end) & alive

    assert np.all(reserve == INITIAL + total_delivery - total_cost - spill + deficit)
    pending = total_harvest - total_delivery
    assert np.all((pending >= 0) & (pending <= 170 * lag))
    return dict(seed=seeds, order=np.full(n, order, np.int8), lag=np.full(n, lag, np.int8),
                arm=np.full(n, arm_id, np.int8), switch1=switches[:, 0], switch2=switches[:, 1],
                steps=steps, alive=alive, final_reserve=reserve, cost_sum=total_cost,
                harvest_sum=total_harvest, delivery_sum=total_delivery, pending=pending,
                spill=spill, deficit=deficit, burden_sum=burden, **phases)


def run_chunk(seeds):
    draws, switches = world_inputs(seeds)
    rows = [simulate(seeds, draws, switches, order, lag, arm)
            for order in (0, 1) for lag in LAGS for arm in ARMS]
    return {name: np.concatenate([r[name] for r in rows]) for name in rows[0]}


def write_table(path, rows):
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def summarize(records, output):
    means, intervals = [], []
    seed_vectors = {}
    for order in (0, 1):
        for lag in LAGS:
            for arm_number, arm in enumerate(ARMS):
                mask = (records["order"] == order) & (records["lag"] == lag) & (records["arm"] == arm_number)
                indices = np.flatnonzero(mask)
                indices = indices[np.argsort(records["seed"][indices])]
                phase_useful = np.array([True, False, True]) ^ bool(order)
                tail_rates = records["tail_requested"][indices] / TAIL
                phase_gap = tail_rates[:, phase_useful].mean(axis=1) - tail_rates[:, ~phase_useful].mean(axis=1)
                alive = records["alive"][indices].astype(float)
                burden = records["burden_sum"][indices] / (LOW * HORIZON)
                seed_vectors[order, lag, arm] = dict(alive=alive, burden=burden, useful_minus_chance=phase_gap)
                for phase in range(3):
                    at_risk = records["tail_live_exposure"][indices, phase].sum()
                    active_probes = records["tail_live_requested"][indices, phase].sum()
                    means.append(dict(order=order, lag=lag, arm=arm, phase=phase, useful=bool(phase_useful[phase]),
                                      seeds=len(indices), horizon_survival=alive.mean(), burden=burden.mean(),
                                      end_phase_survival=records["phase_end_alive"][indices, phase].mean(),
                                      shadow_probe_rate=tail_rates[:, phase].mean(),
                                      physical_at_risk_decisions=int(at_risk), physical_probe_count=int(active_probes),
                                      physical_conditional_probe_rate=active_probes / at_risk if at_risk else None,
                                      physical_unconditional_probe_rate=active_probes / (TAIL * len(indices))))
    comparisons = [("learn", control) for control in ARMS if control != "learn"]
    for candidate, control in comparisons:
        for metric in ("burden", "alive", "useful_minus_chance"):
            paired = np.mean([seed_vectors[order, lag, candidate][metric] - seed_vectors[order, lag, control][metric]
                              for order in (0, 1) for lag in LAGS], axis=0)
            mean = paired.mean()
            se = paired.std(ddof=1) / np.sqrt(len(paired))
            intervals.append(dict(candidate=candidate, control=control, metric=metric, estimate=mean,
                                  ci95_low=mean - 1.96 * se, ci95_high=mean + 1.96 * se, clusters=len(paired)))
    write_table(output / "cells.csv", means)
    write_table(output / "paired.csv", intervals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--first-seed", type=int, required=True)
    parser.add_argument("--seeds", type=int, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--chunk", type=int, default=1024)
    options = parser.parse_args()
    out = options.output
    if not out.is_absolute() or not out.parent.is_dir() or out.exists():
        parser.error("supply a new absolute output directory below an existing parent")
    if options.seeds < 2 or options.first_seed < 0 or min(options.workers, options.chunk) < 1:
        parser.error("invalid seed or process limits")
    out.mkdir()
    config = dict(horizon=HORIZON, initial_reserve=INITIAL, cap=CAP, low_threshold=LOW, base_cost=BASE_COST,
                  probe_cost=PROBE_COST, harvest_low=70, harvest_high=170, lags=LAGS, tail=TAIL,
                  arms={i: a for i, a in enumerate(ARMS)}, first_seed=options.first_seed, seeds=options.seeds,
                  orders={"0": "useful/chance/useful", "1": "chance/useful/chance"},
                  cue_probability_useful=round(.90 * 65536) / 65536, cue_probability_chance=.5,
                  estimates_alpha=RATE, epsilon=EPSILON, workers=options.workers, chunk=options.chunk,
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  python=sys.version, numpy=np.__version__, os=platform.platform(),
                  geometry="Two supplied site choices per bout, one reserve. Independent hidden rich site per bout. A purchased binary cue maps to a location directly; no locomotor learning.",
                  information="Choice reads only learned probe/skip values and its own action RNG. Delivery includes known FIFO delay correspondence. Training uses measured delivered intake minus known initiating action cost. No phase labels, privileged rich-side state or information bonus enter policy.",
                  evaluation="All policies start at equal resume-free reserve. Costs and delivery are settled together at bout end. First zero reserve terminates body. Low-reserve burden is summed max(500-reserve,0), plus 500 per postdeath bout. Divide by 500*480.",
                  shadow="tail_requested and tail_exposure count the last 40 bouts per phase for every seed, including a separate postdeath continuation of the same controller. Only tail_live_* count physical decisions at risk at bout start. phase_end_alive=1 iff alive after final bout of that phase.",
                  pairing="Independent PCG64 per seed. Both mirrored orders, lags and policies share random environmental and policy streams. Switch durations uniform integers 128..192. compare learn vs frozen50, learn vs sham. additionally compare each fixed frequency and both orders.",
                  interval="Within each seed, subtract arms and average over both orders/lags. Pointwise 95% normal approximation CI across independent seeds. Positive useful_minus_chance means more tail choices purchased a signal in useful phases.")
    (out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    seeds = np.arange(options.first_seed, options.first_seed + options.seeds, dtype=np.int64)
    chunks = [seeds[i:i+options.chunk] for i in range(0, len(seeds), options.chunk)]
    start = time.perf_counter()
    if options.workers == 1:
        rows = list(map(run_chunk, chunks))
    else:
        with ProcessPoolExecutor(max_workers=options.workers) as pool:
            rows = list(pool.map(run_chunk, chunks))
    elapsed = time.perf_counter() - start
    records = {name: np.concatenate([r[name] for r in rows]) for name in rows[0]}
    np.savez_compressed(out / "episodes.npz", **records)
    summarize(records, out)
    tick_count = int(records["steps"].sum())
    timing = dict(lives=len(records["seed"]), physical_bouts=tick_count,
                  shadow_inclusive_bouts=len(records["seed"]) * HORIZON, compute_seconds=elapsed,
                  shadow_inclusive_bouts_per_second=len(records["seed"]) * HORIZON / elapsed)
    (out / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(timing), flush=True)


if __name__ == "__main__":
    main()
