"""Audit V3.2 P3 selected states and the complete paired branch table.

Run with the directory holding selected.csv and branches.csv. This only reads
recorded rows. Support for a reverse event cannot certify which event occurred
or that its parent selected the first eligible event in the window.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

SELECTED = "h,w,t,target,l0,l1,r0,r1,ready,E,K,B,sites,bits"
BRANCHES = "h,w,r,m,arm,phase,seed,ready,chem,passive,spatial,alive,other,local,net2,slot7,work,abswork,gross,hash"
DURATIONS = (4096, 32768 - 4096, 65536 - 32768)
WINDOWS = {(h, w) for h in range(512) for w in range(4)}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path, header):
    with path.open(encoding="utf-8-sig", newline="") as src:
        data = csv.reader(src)
        names = header.split(",")
        check(next(data, None) == names, f"{path.name}: wrong header")
        for line, values in enumerate(data, 2):
            check(len(values) == len(names), f"{path.name}:{line}: wrong width")
            yield line, values


def distance(i, j):
    return abs(i // 8 - j // 8) + abs(i % 8 - j % 8)


# In row-major order emit east, then south wherever those neighbors exist.
EDGES = [(i, j) for i in range(64) for j in (i+1, i+8)
         if j < 64 and distance(i, j) == 1]
NEAR = [[j for j in range(64) if distance(i, j) == 1] for i in range(64)]


def measure(g):
    eligible = set()
    energy = 12*sum(5 <= x <= 8 for x in g) - 4*g.count(10)
    for b, (i, j) in enumerate(EDGES):
        x, y = g[i], g[j]
        if 1 <= x <= 8 and 1 <= y <= 8:
            energy -= 3
            # E,N,W,S map to blocked faces 0,1,2,3.
            d = 0 if j == i+1 else 3
            if (x-1) % 4 != d and (y-1) % 4 != (d+2) % 4:
                eligible.add(b)
                energy -= 13 + 12*(x > 4 and y > 4)
        elif 1 <= min(x, y) <= 8 < max(x, y):
            energy -= 2
    return energy, eligible


def state_audit(values):
    h, w, t, target, l0, l1, r0, r1, ready, e, k, b = map(int, values[:-2])
    sites, bits = values[-2:]
    check((h, w) in WINDOWS, "parent/window index")
    check(200000*(1+w) <= t < 200000*(2+w) + (w == 3), "window time")
    check(len(sites) == 64 and set(sites) <= set("0123456789a"), "site code")
    check(len(bits) == 112 and set(bits) <= set("01"), "bit code")
    g = [int(x, 11) for x in sites]
    bound = {i for i, x in enumerate(bits) if x == "1"}
    energy, eligible = measure(g)
    check((energy, len(eligible), len(bound)) == (e, k, b), "E/K/B")
    check(bound <= eligible and target in bound, "occupied edge support")
    ends = EDGES[target]
    local, remote = [], []
    for other in sorted(bound - {target}):
        gap = min(distance(i, j) for i in ends for j in EDGES[other])
        if gap == 0:
            local.append(other)
        if gap >= 2:
            remote.append(other)
    check(2 <= len(local) <= 4 and local[:2] == [l0, l1], "local dose or ordering")
    check(remote[:2] == [r0, r1], "remote dose or ordering")
    # Slot 6 toggles only a bit. Check support and dose in all three arms.
    for removed, dose, retained in (({target}, 1, 2), ({target, l0, l1}, 3, 0),
                                    ({target, r0, r1}, 3, 2)):
        after = bound - removed
        check(after <= eligible and len(after) == b-dose, "damage support")
        check(len({l0, l1} & after) == retained, "retained local bits")

    # Slot 7 requires a distinct resource neighbor. The occupied target is
    # eligible and the only bit that flips. Both endpoints can initiate.
    forward = [(i, j) for i in ends if 1 <= g[i] <= 4
               for j in NEAR[i] if j not in ends and g[j] == 9]
    reverse = [(i, j) for i in ends if 5 <= g[i] <= 8
               for j in NEAR[i] if j not in ends and g[j] == 10]
    check(ready == int(bool(forward)), "forward support after target removal")
    check(reverse, "no inverse for selected slot-7 birth")
    for i, j in reverse:
        previous = g.copy()
        previous[i] -= 4
        previous[j] = 9
        _, possible = measure(previous)
        check(eligible == possible and bound - {target} <= possible, "inverse eligibility")
    return (h, w), ready, len(reverse), len(local)


def audit_branches(path, selected):
    seen = {}
    rows_seen = 0
    for line, values in rows(path, BRANCHES):
        h, w, r, m = map(int, values[:4])
        arm = values[4]
        (phase, seed, ready, chem, passive, spatial, alive, other, local, net2, slot7,
         work, abswork, gross, digest) = map(int, values[5:])
        here = f"{path.name}:{line}"
        check((h, w) in selected and ready == selected[h, w], f"{here}: parent or readiness")
        check(0 <= r < 4 and 0 <= m < 3 and arm in ("T", "L", "R") and 0 <= phase < 3,
              f"{here}: arm, replicate, mode or phase")
        check(seed == 1531001 + 16*h + 4*w + r, f"{here}: paired seed")
        check(all(v in (0, 1) for v in (chem, passive, spatial, alive)), f"{here}: flags")
        check(0 <= local <= 2 and 0 <= digest < 2**64, f"{here}: local occupancy or hash")
        check(0 <= other and other + chem <= slot7 <= gross, f"{here}: chemical counts")
        # Each other reaction contributes at most two signed interior W units.
        check(abs(net2) <= 2*(gross - chem), f"{here}: net interior W")
        bath = h // 256
        max_unit = 24 if bath else 20
        divisor = 4 if bath else 2
        # Addition/subtraction splits gross absolute work into positive and
        # negative magnitudes. Both must be multiples of the bath quantum.
        check(abswork >= abs(work) and (abswork+work) % (2*divisor) == 0
              and (abswork-work) % (2*divisor) == 0, f"{here}: signed/absolute work")
        check(abswork <= (DURATIONS[phase] - gross - passive)*max_unit,
              f"{here}: more events than proposals")
        key = h, w, r, m, arm
        phases = seen.setdefault(key, [None]*3)
        check(phases[phase] is None, f"{here}: duplicate phase")
        phases[phase] = alive, chem, passive
        rows_seen += 1

    # Valid key ranges, no duplicates and cardinality imply the full product.
    check(len(seen) == len(selected)*36 and rows_seen == len(selected)*108,
          "missing paired branches or phases")
    for key, phases in seen.items():
        for prev, current in zip(phases, phases[1:]):
            check(prev[0] or not any(current), f"{key}: lost original carrier reappeared")
    return len(seen), rows_seen


def main(out):
    selected = {}
    reverse_counts, neighbor_counts = Counter(), Counter()
    for line, values in rows(out / "selected.csv", SELECTED):
        try:
            key, ready, reverse, local = state_audit(values)
            check(key not in selected, "duplicate selected window")
        except ValueError as exc:
            raise ValueError(f"selected.csv:{line}: {exc}") from exc
        selected[key] = ready
        reverse_counts[reverse] += 1
        neighbor_counts[local] += 1

    check(selected, "no selected states")
    branches, n_rows = audit_branches(out / "branches.csv", selected)
    coverage = {}
    for bath, label in enumerate(("EQ", "DRIVE")):
        group = {key: v for key, v in selected.items() if key[0] // 256 == bath}
        parents = {h for h, w in group}
        coverage[label] = {
            "windows": len(group), "fraction": len(group)/1024, "parents": len(parents),
            "ready": sum(group.values()), "pass": len(parents) == 256 and len(group)/1024 >= .95,
        }
    result = {
        "pass": True, "selected": len(selected), "branches": branches, "branch_rows": n_rows,
        "coverage": coverage, "coverage_pass": all(v["pass"] for v in coverage.values()),
        "missing_windows": sorted(WINDOWS - selected.keys()),
        "reverse_channels": dict(sorted(reverse_counts.items())),
        "local_occupied": dict(sorted(neighbor_counts.items())),
        "scope": "Recorded state support and row consistency only. No parent or branch replay.",
    }
    (out / "verify.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k != "missing_windows"})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
