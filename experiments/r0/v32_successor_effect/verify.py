"""Independent snapshot and candidate-funnel checks for the V3.2 successor test.

Run python verify.py OUTDIR after the native shards are merged. No access to
branch outcomes is needed. Birth provenance and order in unobserved history
cannot be recovered from the selected states.
"""
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys


SELECTED = ("h,w,t,b,d,origin,prev_origin,prev_t,prev_break,prev_x,prev_y,x,y,"
            "inner,near,ready,E,K,B,sites,bits")
WINDOWS = "h,w,births,replaced,available,chosen"
KEYS = {(h, w) for h in range(768) for w in range(4)}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path, header):
    columns = header.split(",")
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        check(next(reader, None) == columns, f"{path.name}: wrong columns")
        for n, row in enumerate(reader, 2):
            check(len(row) == len(columns), f"{path.name}:{n}: wrong width")
            yield n, row


def distance(i, j):
    return abs(i // 8 - j // 8) + abs(i % 8 - j % 8)


# At each site the positive x edge precedes the positive y edge.
EDGES = [(i, j) for i in range(64) for j in (i+1, i+8)
         if j < 64 and distance(i, j) == 1]
NBR = [[j for j in range(64) if distance(i, j) == 1] for i in range(64)]
INNER = [len(v) == 4 for v in NBR]
INCIDENT = [{c for c, edge in enumerate(EDGES) if c != b and set(edge) & set(pair)}
            for b, pair in enumerate(EDGES)]
DISTANT = [[c for c, edge in enumerate(EDGES)
            if min(distance(x, y) for x in pair for y in edge) >= 3]
           for pair in EDGES]


def measure(grid):
    """Recount the site and pair energy in integer units, including contact bonus."""
    energy = 12 * sum(5 <= x <= 8 for x in grid) - 4 * grid.count(10)
    eligible = set()
    for b, (i, j) in enumerate(EDGES):
        x, y = grid[i], grid[j]
        if 1 <= x <= 8 and 1 <= y <= 8:
            energy -= 3
            face = 0 if j == i+1 else 3
            if (x-1) % 4 != face and (y-1) % 4 != (face+2) % 4:
                eligible.add(b)
                energy -= 13 + 12 * (x > 4 and y > 4)
        elif 1 <= min(x, y) <= 8 < max(x, y):
            energy -= 2
    return energy, eligible


def audit_state(row, keys=KEYS, full_window=False):
    (h, w, t, b, d, origin, prev_origin, prev_t, broken, px, py, x, y,
     inner, near, ready, energy, contacts, occupied) = map(int, row[:-2])
    sites, bits = row[-2:]
    check((h, w) in keys, "invalid parent/window")
    if full_window:
        check(w == 0 and 200000 <= t <= 1000000, "selection time")
    else:
        check(200000*(1+w) <= t < 200000*(2+w) + (w == 3), "selection time")
    check(origin in (6, 7) and prev_origin in (6, 7), "birth channel")
    # One proposal cannot both replace material and form/break a bond.
    check(0 < prev_t < broken < t-1, "predecessor event order")
    check(0 < min(px, py) and max(px, py) < prev_t and px != py, "predecessor IDs")
    check(0 < min(x, y) and max(x, y) < t and x != y, "current IDs")
    check({px, py} != {x, y}, "same carrier pair")
    check(len(sites) == 64 and set(sites) <= set("0123456789a"), "site encoding")
    check(len(bits) == 112 and set(bits) <= set("01"), "bit encoding")
    grid = [int(ch, 11) for ch in sites]
    bound = {i for i, flag in enumerate(bits) if flag == "1"}
    actual, allowed = measure(grid)
    check((actual, len(allowed), len(bound)) == (energy, contacts, occupied), "E/K/B")
    check(bound <= allowed and {b, d} <= bound and b != d, "occupied edge support")

    # Slot 7 can be initiated from either end of any eligible *vacant*
    # contact. Count individual fuel directions, not just eligible anchors.
    # The other endpoint is material, so it can never be the resource site.
    fuel = [sum(grid[j] == 9 for j in ns) if 1 <= grid[i] <= 4 else 0
            for i, ns in enumerate(NBR)]
    counts = {e: fuel[EDGES[e][0]] + fuel[EDGES[e][1]] for e in allowed - bound}

    def signature(edge):
        incident = INCIDENT[edge]
        return (sum(INNER[i] for i in EDGES[edge]), len(incident & bound),
                sum(counts.get(other, 0) for other in incident))

    target = signature(b)
    check(target == (inner, near, ready) and ready > 0, "focal match features")
    candidates = [e for e in DISTANT[b] if e in bound and signature(e) == target]
    check(candidates and d == min(candidates), "control support or ordering")
    for edge in (b, d):
        after = bound - {edge}
        check(after <= allowed and len(after) == occupied-1, "passive deletion dose")

    # Slot 6 always admits either orientation of the inverse on a bound edge.
    # For a chemical birth the post-state must have an A/W inverse template.
    inverse = 2
    if origin == 7:
        templates = [(i, j) for i in EDGES[b] if 5 <= grid[i] <= 8
                     for j in NBR[i] if grid[j] == 10]
        inverse = len(templates)
        check(inverse > 0, "no chemical inverse")
        for i, j in templates:
            before = grid.copy()
            before[i] -= 4
            before[j] = 9
            _, valid = measure(before)
            check(valid == allowed and (bound - {b}) <= valid, "inverse contact support")
    return (h, w), dict(t=t, origin=origin, prev_origin=prev_origin, inner=inner, near=near,
                        ready=ready, matches=len(candidates), inverse=inverse)


def audit(out):
    selected = {}
    for line, row in rows(out/"selected.csv", SELECTED):
        try:
            key, info = audit_state(row)
            check(key not in selected, "duplicate selection")
        except ValueError as exc:
            raise ValueError(f"selected.csv:{line}: {exc}") from exc
        selected[key] = info

    seen = set()
    counts = [Counter(), Counter()]
    for line, row in rows(out/"windows.csv", WINDOWS):
        h, w, births, replaced, available, chosen = map(int, row)
        key = h, w
        check(key in KEYS and key not in seen, f"windows.csv:{line}: invalid/duplicate key")
        seen.add(key)
        check(chosen == int(key in selected), f"{key}: selection mismatch")
        horizon = selected[key]["t"] - 200000*(w+1) + 1 if chosen else 200000 + (w == 3)
        check(horizon >= births >= replaced >= available >= chosen, f"{key}: invalid funnel")
        counts[h//384].update(births=births, replaced=replaced, available=available,
                              chosen=chosen, no_replacement=births-replaced,
                              no_forward=replaced-available, no_match=available-chosen)
    check(seen == KEYS, "missing windows")

    coverage = {}
    for k, bath in enumerate(("EQ", "DRIVE")):
        group = [v for (h, w), v in selected.items() if h//384 == k]
        parents = len({h for h, w in selected if h//384 == k})
        fraction = len(group)/1536
        hist = {f: dict(sorted(Counter(v[f] for v in group).items()))
                for f in ("origin", "prev_origin", "inner", "near", "ready", "matches", "inverse")}
        coverage[bath] = dict(parents=parents, windows=len(group), fraction=fraction,
                              funnel=dict(counts[k]), histograms=hist,
                              **{"pass": parents == 384 and fraction >= .95})
    return {"pass": True, "selected": len(selected), "coverage": coverage,
            "missing_windows": sorted(KEYS - selected.keys()),
            "coverage_pass": all(v["pass"] for v in coverage.values()),
            "sha256": {f: hashlib.sha256((out/f).read_bytes()).hexdigest()
                       for f in ("selected.csv", "windows.csv")},
            "scope": "Snapshot consistency, inverse support and recorded funnel counts. "
                     "No reconstruction of prior events, first selection or branch outcomes."}


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve(strict=True)
    report = audit(folder)
    with (folder/"verify.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print({k: report[k] for k in ("pass", "selected", "coverage_pass")})
