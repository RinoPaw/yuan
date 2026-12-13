"""Frozen V3.2 P2 EQ checks. Run with an existing absolute output directory."""
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binom

SNAP = 5_000
STEPS = 30_000_000
BURN = 5_000_000
STRIDE = 50_000
SEEDS = range(138101, 138109)
TESTS = 162
ALPHA = .01
SCALARS = ("M", "F+W", "A", "W", "B", "E")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_chain(path, index, s):
    length = STEPS // SNAP
    ledger = np.empty((length, 55), dtype=np.int64)
    state = np.empty(length, dtype=np.int32)
    count = 0
    with path.open("rb") as f:
        for row, line in enumerate(f):
            fields = line.split()
            require(row < length and len(fields) == 57, (path.name, row+1, "width or extra row"))
            sites, bits = fields[-2:]
            require(len(sites) == len(bits) == 4 and not sites.strip(b"0123456789a")
                    and not bits.strip(b"01"), (path.name, row+1, "site or bit alphabet"))
            # Site 0 is most significant. The first printed edge is bit 0.
            state[row] = index[int(sites, 11), int(bits[::-1], 2)]
            ledger[row] = fields[:55]
            count += 1
    require(count == length, (path.name, "snapshot count", count))
    t = ledger[:, 0]

    def check(ok, label):
        bad = np.flatnonzero(~ok)
        if len(bad):
            raise ValueError((path.name, int(bad[0])+1, label))

    check(t == np.arange(SNAP, STEPS+1, SNAP), "time grid")
    check(state >= 0, "invalid lifted state")
    for j, k in ((1, "E"), (2, "K"), (6, "B"), (11, "M"), (12, "F"), (13, "W"), (14, "A")):
        check(ledger[:, j] == s[k][state], k)
    check(ledger[:, 1] == ledger[:, 3] + ledger[:, 4], "energy/work/heat")
    check(ledger[:, 2] == ledger[:, 5], "eligible edge ledger")
    check(ledger[:, 6] == ledger[:, 7]-ledger[:, 8]+ledger[:, 9]-ledger[:, 10], "bound edge ledger")
    # Every L2 site touches the bath, so all regional counters vanish.
    check(np.all(ledger[:, 15:27] == 0, axis=1) & np.all(ledger[:, 51:55] == 0, axis=1), "region")
    accepted, forward, reverse = (ledger[:, j:j+8] for j in (27, 35, 43))
    check(accepted.sum(axis=1) <= t, "accepted count")
    check(accepted[:, 6] == ledger[:, 7]+ledger[:, 8], "passive events")
    check((forward[:, 7] == ledger[:, 9]) & (reverse[:, 7] == ledger[:, 10]), "chemical events")
    for a in (3, 5, 7):
        check(accepted[:, a] == forward[:, a]+reverse[:, a], f"slot {a}")
    keep = state[(t > BURN) & (t % STRIDE == 0)]
    require(len(keep) == 500, (path.name, "sample count"))
    return keep


def projections(s, pi):
    joint = np.column_stack([s[k] for k in ("M", "F", "W", "A", "B")])
    fields = {"full": np.arange(len(pi)), "site": s["n"], "M": s["M"],
              "F+W": s["F"]+s["W"], "A": s["A"], "W": s["W"],
              "B": s["B"], "E": s["E"], "joint": joint}
    parts = {}
    for label, values in fields.items():
        group = np.unique(values, axis=0, return_inverse=True)[1].reshape(-1)
        p = np.bincount(group, weights=pi)
        require(np.all(p > 0) and abs(p.sum()-1) <= 1e-12, (label, "probabilities"))
        expected = {}
        for n in (500, 4000):
            expected[n] = float(np.sum(p*(1-p)*binom.pmf(np.floor(n*p), n-1, p)))
            require(math.isfinite(expected[n]), (label, "null TV"))
        parts[label] = group, p, expected
    return parts


def test(parts, samples, mode, seed, results):
    n = len(samples)
    radius = math.sqrt(math.log(TESTS/ALPHA)/(2*n))
    for label, (group, p, expected) in parts.items():
        empirical = np.bincount(group[samples], minlength=len(p))/n
        observed = float(.5*np.abs(empirical-p).sum())
        calibrated = min(1., expected[n]+radius)
        absolute = None
        if seed is None:
            if label in SCALARS:
                absolute = .10
            elif label == "joint":
                absolute = .15
        results.append({"mode": mode, "seed": seed, "pooled": seed is None, "partition": label,
                        "samples": n, "categories": len(p), "observed_tv": observed,
                        "expected_iid_tv": expected[n], "calibrated_limit": calibrated,
                        "absolute_limit": absolute, "pass": observed <= calibrated and
                        (absolute is None or observed <= absolute)})


def run(out, report):
    with np.load(out / "states.npz", allow_pickle=False) as f:
        s = dict(f)
    pi = np.load(out / "pi_eq.npy", allow_pickle=False)
    require(pi.shape == (43553,) and np.all(pi > 0) and abs(pi.sum()-1) <= 1e-12, "EQ mass")
    index = np.full((14641, 16), -1, dtype=np.int32)
    index[s["n"], s["mask"]] = np.arange(len(pi))
    require(np.count_nonzero(index >= 0) == len(pi), "state indices")
    parts = projections(s, pi)
    results = report["tests"]
    for mode, name in ((1, "uniform"), (2, "context")):
        chains = []
        for seed in SEEDS:
            keep = read_chain(out / f"l2_{mode}_{seed}.snap", index, s)
            test(parts, keep, name, seed, results)
            chains.append(keep)
        test(parts, np.concatenate(chains), name, None, results)
    require(len(results) == TESTS, "test count")
    failures = [i for i, row in enumerate(results) if not row["pass"]]
    report.update(test_count=len(results), failed_indices=failures, snapshots_checked=96_000,
                  retained=8_000, status="FAIL" if failures else "PASS")
    report["pass"] = not failures


if __name__ == "__main__":
    output = Path(sys.argv[1]).resolve(strict=True)
    report = {"status": "FAIL", "pass": False, "tests": [], "alpha": ALPHA,
              "burn": BURN, "stride": STRIDE, "steps_per_chain": STEPS}
    try:
        run(output, report)
    except Exception as error:
        report["failure"] = repr(error)
        raise
    finally:
        (output / "tv.json").write_text(json.dumps(report, indent=2, allow_nan=False)
                                        + "\n", encoding="utf-8")
    print(report["status"], len(report["tests"]), "tests, failed indices", report["failed_indices"])
    sys.exit(0 if report["pass"] else 1)
