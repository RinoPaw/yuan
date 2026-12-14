"""Paired P3 development screen. One independent observation per R1 parent."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import t


ARMS = ("T", "L", "R")
MODES = ("m0", "m1", "m2")
PHASES = ("early", "middle", "late")
BATHS = ("EQ", "DRIVE")
RAW = ("ready", "chem", "passive", "spatial", "alive", "other", "local",
       "net2", "slot7", "work", "abswork", "gross")
METRICS = tuple("net" if k == "net2" else k for k in RAW)
PRIMARY = ("chem", "net")
KEY = ["h", "w", "m", "arm", "r", "phase"]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load(path):
    frame = pd.read_csv(path, dtype={"hash": str})
    names = set(KEY + ["seed", "hash", *RAW])
    check(names <= set(frame.columns), "missing columns")
    check(not frame[list(names)].isna().any().any(), "missing branch data")
    if not len(frame):
        return np.empty(0, int), np.empty(0, int), np.empty((0, 3, 3, 3, len(RAW)))
    for k in names - {"arm", "hash"}:
        check(pd.api.types.is_integer_dtype(frame[k]), f"expected integer {k}")
    check(frame["hash"].str.fullmatch("[0-9]{1,20}").all() and
          frame["hash"].map(int).max() < 2**64, "malformed terminal hash")
    frame["arm"] = frame["arm"].map(dict(zip(ARMS, range(3))))
    for k, bound in zip(KEY, (512, 4, 3, 3, 4, 3)):
        check(frame[k].between(0, bound - 1).all(), f"invalid {k}")
    check(not frame.duplicated(KEY).any(), "duplicate branch phase")
    check((frame.groupby(["h", "w"]).size() == 3*3*4*3).all(),
          "partial mode, damage, replicate or phase block")
    check((frame.seed == 1531001 + 16*frame.h + 4*frame.w + frame.r).all(),
          "unpaired seed")
    for k in ("ready", "chem", "passive", "spatial", "alive"):
        check(frame[k].isin((0, 1)).all(), f"invalid indicator {k}")
    check(frame.local.between(0, 2).all() and (frame.other >= 0).all()
          and (frame.other + frame.chem <= frame.slot7).all()
          and (frame.slot7 <= frame.gross).all(), "event count inconsistency")
    check((frame.abswork >= frame.work.abs()).all(), "net exceeds absolute work")
    frame.sort_values(KEY, inplace=True)
    step = 3*3*4*3
    h, w = (frame[k].to_numpy()[::step] for k in ("h", "w"))
    values = frame[list(RAW)].to_numpy(dtype=float).reshape(-1, 3, 3, 4, 3, len(RAW))
    check((np.ptp(values[..., RAW.index("ready")], axis=(1, 2, 3, 4)) == 0).all(),
          "initial readiness changed within a selected window")
    alive = values[..., RAW.index("alive")]
    check((np.diff(alive, axis=-1) <= 0).all(), "lost carrier returned")
    for k in ("chem", "passive"):
        check((values[..., 1:, RAW.index(k)] <= alive[..., :-1]).all(),
              f"{k} recreation after permanent loss")
    values[..., RAW.index("net2")] /= 2
    return h, w, values.mean(axis=3)  # window x mode x damage x phase x metric


@lru_cache(None)
def critical(n, family):
    return float(t.ppf(1 - .05 / (2*family), n - 1))


def interval(y, family=1):
    n = len(y)
    d = dict(n=n, mean=float(y.mean()) if n else None, sd=None, se=None,
             half=None, lo=None, hi=None, level=1 - .05/family)
    if n >= 2:
        sd = float(y.std(ddof=1))
        se = sd / np.sqrt(float(n))
        half = float(critical(n, family)*se)
        d.update(sd=sd, se=float(se), half=half, lo=d["mean"]-half, hi=d["mean"]+half)
    return d


def metric_summary(y, primary):
    # y axes: parent, mode, damage. Each paired difference precedes inference.
    z = y[:, :, 2] - y[:, :, 1]
    ci = {mode: {arm: interval(y[:, i, j]) for j, arm in enumerate(ARMS)}
          for i, mode in enumerate(MODES)}
    row = {"group_intervals": ci,
           "means": {m: {a: ci[m][a]["mean"] for a in ARMS} for m in MODES}}
    for label, values in (("D0", z[:, 0]), ("D1", z[:, 1]), ("D2", z[:, 2]),
                          ("I", z[:, 2] - z[:, 1])):
        row[label] = interval(values, 4 if primary and label in ("D2", "I") else 1)
    return row


def summarize(h, values, confirmatory=False, endpoints=METRICS):
    ids, inverse, counts = np.unique(h, return_inverse=True, return_counts=True)
    means = np.zeros((len(ids), *values.shape[1:]))
    np.add.at(means, inverse, values)
    means /= counts[:, None, None, None, None]
    return {phase: {
        k: metric_summary(means[:, :, :, p, j],
                          confirmatory and phase == "middle" and k in PRIMARY)
        for j, k in enumerate(METRICS) if k in endpoints
    } for p, phase in enumerate(PHASES)}


def match(middle, drive):
    # Compare the parent-weighted means, never condition on realized branch dose.
    pairs = (("context_vs_uniform_L", "m2", "L", "m1", "L"),
             ("context_vs_uniform_R", "m2", "R", "m1", "R"),
             ("R_vs_L_uniform", "m1", "R", "m1", "L"),
             ("R_vs_L_context", "m2", "R", "m2", "L"))
    tests = {}
    for pair, m, a, m0, a0 in pairs:
        tests[pair] = {}
        for k in ("slot7", "abswork", "work"):
            group = middle[k]["means"]
            x, ref = group[m][a], group[m0][a0]
            gated = drive or k != "work"
            diff = (x - ref) / ref if ref else None
            ok = (diff is not None and x > 0 and ref > 0 and abs(diff) <= .1)
            tests[pair][k] = dict(value=x, reference=ref, relative_difference=diff,
                                  gated=gated, passed=ok if gated else None)
    return tests


def analyze(path):
    h, w, values = load(path)
    ready = values[:, 0, 0, 0, RAW.index("ready")]
    coverage, results, diagnostics, matching = {}, {}, {}, {}
    for b, bath in enumerate(BATHS):
        use = h // 256 == b
        observed = np.zeros((256, 4), bool)
        observed[h[use] % 256, w[use]] = True
        missing = [[int(256*b+i), int(j)] for i, j in np.argwhere(~observed)]
        parents = int(observed.any(axis=1).sum())
        fraction = float(observed.mean())
        coverage[bath] = dict(parents=parents, windows=int(use.sum()),
                              windows_expected=1024, fraction=fraction,
                              missing_h_w=missing, ready_windows=int(ready[use].sum()),
                              passed=parents == 256 and fraction >= .95)
        results[bath] = summarize(h[use], values[use], confirmatory=(b == 1))
        matching[bath] = match(results[bath]["middle"], drive=(b == 1))
        # Diagnostic strata only. All windows remain in the primary estimates.
        diagnostics[bath] = {}
        for state in (0, 1):
            sub = use & (ready == state)
            diagnostics[bath][str(state)] = dict(
                windows=int(sub.sum()), parents=len(np.unique(h[sub])),
                results=summarize(h[sub], values[sub], endpoints=PRIMARY))
    primary = {k: {c: results["DRIVE"]["middle"][k][c] for c in ("D2", "I")}
               for k in PRIMARY}
    lower_ok = all(x["lo"] is not None and x["lo"] > 0
                   for pair in primary.values() for x in pair.values())
    coverage_ok = all(x["passed"] for x in coverage.values())
    matching_ok = all(x["passed"] for bath in matching.values()
                      for pair in bath.values() for x in pair.values() if x["gated"])
    status = ("descriptive_only" if not coverage_ok else
              "inconclusive_matching" if not matching_ok else
              "screen_positive" if lower_ok else "screen_not_positive")
    return dict(status=status, positive=status == "screen_positive",
                coverage_ok=coverage_ok, matching_ok=matching_ok,
                all_lower_positive=lower_ok, primary=primary,
                coverage=coverage, matching=matching, results=results,
                readiness_diagnostics=diagnostics,
                branches=int(len(h)*36), rows=int(len(h)*108),
                branches_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                definitions=dict(
                    phases=["(0,4096]", "(4096,32768]", "(32768,65536]"],
                    modes=["R1", "uniform", "context"], arms=["T", "L", "R"],
                    contrasts="D_m = R - L, I = D2 - D1",
                    units="work and abswork in 1/20 kBT, net = net2/2",
                    interval="Paired parent t. Primary family of four at 98.75% each. Other intervals descriptive 95%.",
                    readiness="Subgroups average supported windows within each represented parent only.",
                    interpretation="Development screen only. No independent validation or P3/A1 promotion."))


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve(strict=True)
    result = analyze(folder / "branches.csv")
    (folder / "summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("status", "coverage_ok", "matching_ok",
                                            "all_lower_positive", "primary")}, indent=2))
