"""Static audit of the split-damage cohort, without reading analysis results.

Run python audit.py OUT. Validate the selected snapshots, screening funnel,
terminal state of every parent and all paired branch records. The records
alone cannot prove first-hit timing, material lineage or the RNG sequence.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "v32_successor_effect"))
from verify import INNER, SELECTED, WINDOWS, audit_state, check, measure, rows

BRANCHES = ("h,w,r,m,arm,phase,seed,origin,direct,birth,net,support,prob,"
            "slot7,gross,work,abswork,present,hash,f3,r3,f5,r5,f7,r7")
BATHS = ("EQ", "DRIVE")
SCREENED = (8192, 24576)
MINIMUM = (64, 240)
PARENTS = sum(SCREENED)
STEPS = 4096
REPS = 256
ARMS = ("K", "L", "R")
PER_STATE = REPS * 2 * len(ARMS)


def bath(h):
    return int(h >= SCREENED[0])


def screen(out):
    keys = {(h, 0) for h in range(PARENTS)}
    selected = {}
    for n, row in rows(out / "selected.csv", SELECTED):
        try:
            key, info = audit_state(row, keys=keys, full_window=True)
            check(key not in selected, "duplicate selection")
            check(info["origin"] == info["prev_origin"] == 7, "expected consecutive slot 7")
            info["max_id"] = max(map(int, row[9:13]))
            selected[key] = info
        except ValueError as error:
            raise ValueError(f"selected.csv:{n}: {error}") from error

    seen = set()
    counts = [Counter(), Counter()]
    for n, row in rows(out / "windows.csv", WINDOWS):
        h, w, births, replaced, available, chosen = map(int, row)
        key = h, w
        check(key in keys and key not in seen, f"windows.csv:{n}: invalid or duplicate key")
        seen.add(key)
        check(chosen == int(key in selected), f"{key}: selection mismatch")
        stop = selected[key]["t"] if chosen else 1_000_000
        check(stop - 199999 >= births >= replaced >= available >= chosen, f"{key}: funnel")
        counts[bath(h)].update(births=births, replaced=replaced, available=available, chosen=chosen)
    check(seen == keys, "incomplete window set")

    coverage = {}
    for b, name in enumerate(BATHS):
        sample = [s for (h, _), s in selected.items() if bath(h) == b]
        hist = {k: dict(sorted(Counter(s[k] for s in sample).items()))
                for k in ("inner", "near", "ready", "matches", "inverse")}
        coverage[name] = dict(screened=SCREENED[b], parents=len(sample),
                              fraction=len(sample)/SCREENED[b], minimum=MINIMUM[b],
                              funnel=dict(counts[b]), histograms=hist, passed=len(sample) >= MINIMUM[b])
    return selected, coverage


def audit_parents(path, selected):
    with path.open(encoding="ascii") as f:
        for h in range(PARENTS):
            snapshot, hashes = f.readline().split(), f.readline().split()
            label = f"parent {h}"
            check(len(snapshot) == 59 and int(snapshot[0]) == h, f"{label}: key or width")
            check(len(hashes) == 2 and all(0 <= int(x) < 2**64 for x in hashes), f"{label}: hash")
            serial = int(snapshot[1])
            row = list(map(int, snapshot[2:-2]))
            sites, bits = snapshot[-2:]
            check(len(sites) == 64 and set(sites) <= set("0123456789a"), f"{label}: sites")
            check(len(bits) == 112 and set(bits) <= set("01"), f"{label}: bits")
            g = [int(x, 11) for x in sites]
            e, allowed = measure(g)
            bound = {i for i, x in enumerate(bits) if x == "1"}
            check(row[0] == 1_000_000 and row[1] == e == row[3]+row[4] and
                  row[2] == len(allowed) == row[5], f"{label}: time or energy")
            check(bound <= allowed and len(bound) == row[6] == row[7]-row[8]+row[9]-row[10],
                  f"{label}: bond balance")
            for offset, state in ((11, g), (15, [v for i, v in enumerate(g) if INNER[i]])):
                species = [sum(1 <= v <= 8 for v in state), state.count(9),
                           state.count(10), sum(5 <= v <= 8 for v in state)]
                check(species == row[offset:offset+4], f"{label}: species")
            check(all(row[19+j]+row[23+j] == 2*row[15+j] for j in range(4)),
                  f"{label}: regional balance")
            ac, fw, rv = row[27:35], row[35:43], row[43:51]
            check(min(row[7:11]+row[27:]) >= 0 and sum(ac) <= row[0], f"{label}: event counts")
            check(all(fw[j]+rv[j] == (ac[j] if j in (3, 5, 7) else 0) for j in range(8))
                  and (row[7]+row[8], row[9], row[10]) == (ac[6], fw[7], rv[7]),
                  f"{label}: slot ledger")
            m, fuel, waste, active = row[11:15]
            net = sum(fw)-sum(rv)
            mu_f, mu_w = ((6, 6), (24, -12))[bath(h)]
            work = -20*m + mu_f*(fuel+net) + mu_w*(waste-net)
            check(row[3] == work, f"{label}: reservoir work")
            check(abs(active-net) <= ac[2] and (ac[2]-active+net) % 2 == 0, f"{label}: activation")
            # Each material arrival increments serial. The lattice started empty.
            remaining = ac[4] - (2*serial-m) - abs(fuel+net) - abs(waste-net)
            check(m <= serial and remaining >= 0 and remaining % 2 == 0,
                  f"{label}: material IDs or exchange budget")
            if (h, 0) in selected:
                check(selected[h, 0]["max_id"] <= serial, f"{label}: selected ID exceeds terminal ID")
        check(not f.read(), "unexpected trailing parent records")


def min_exchanges(units):
    """Minimum number of bath events that could give each unsigned work amount."""
    cost = [0]
    for x in range(1, STEPS*max(units)+1):
        cost.append(1 + min((cost[x-u] for u in units if u <= x), default=STEPS))
    return cost


def audit_branches(path, selected):
    # One byte for each possible (mode, arm, replicate) in every selected state.
    seen = {key: bytearray(PER_STATE) for key in selected}
    costs = [min_exchanges((6, 20)), min_exchanges((12, 20, 24))]
    count = 0
    for n, row in rows(path, BRANCHES):
        h, w, r, m = map(int, row[:4])
        arm = row[4]
        phase, seed, origin, direct, birth, net, support = map(int, row[5:12])
        prob = float(row[12])
        slot7, gross, work, abswork, present, digest, f3, r3, f5, r5, f7, r7 = map(int, row[13:])
        where = f"branches.csv:{n}"
        key = h, w
        check(key in seen and phase == 1 and origin == 7 and 0 <= r < REPS and
              m in (1, 2) and arm in ARMS, f"{where}: branch key")
        pos = ((m-1)*len(ARMS)+ARMS.index(arm))*REPS+r
        check(not seen[key][pos], f"{where}: duplicate key")
        seen[key][pos] = 1
        count += 1
        check(seed == 90_000_000 + REPS*h + r, f"{where}: seed")
        check(present in (0, 1) and 0 <= digest < 2**64, f"{where}: occupancy or hash")
        check(min(f3, r3, f5, r5, f7, r7, direct) >= 0 and birth == f7 and
              net == f3-r3+f5-r5+f7-r7, f"{where}: downstream slot decomposition")
        # Direct slot-7 births touch the focal edge and cannot be downstream.
        check(direct+f7+r7 <= slot7 <= gross <= STEPS and
              f3+r3+f5+r5 <= gross-slot7, f"{where}: event budget")
        check(birth <= support <= STEPS and math.isfinite(prob) and 0 <= prob <= support/8
              and (prob > 0) == (support > 0), f"{where}: opportunity or probability")
        # A slot-4 exchange and a chemistry proposal cannot use the same tick.
        # Recover positive and negative work totals separately and require both
        # to be representable with the available per-bath work quanta.
        cost = costs[bath(h)]
        check(abs(work) <= abswork < len(cost) and (abswork-work) % 2 == 0,
              f"{where}: work totals")
        positive, negative = (abswork+work)//2, (abswork-work)//2
        check(cost[positive]+cost[negative] <= STEPS-gross, f"{where}: infeasible work budget")
    check(count == len(selected)*PER_STATE and all(all(v) for v in seen.values()),
          "missing branch combinations")
    return count


def audit(out):
    selected, coverage = screen(out)
    audit_parents(out/"parents.txt", selected)
    branches = audit_branches(out/"branches.csv", selected)
    files = ("selected.csv", "windows.csv", "parents.txt", "branches.csv")
    return {"pass": True, "coverage": coverage,
            "coverage_pass": all(s["passed"] for s in coverage.values()),
            "funnel": {k: v["funnel"] for k, v in coverage.items()},
            "screened": PARENTS, "selected": len(selected), "branches": branches,
            "sha256": {name: hashlib.sha256((out/name).read_bytes()).hexdigest() for name in files},
            "scope": "Static selection, terminal ledger and branch consistency. No replay of first hits or trajectories."}


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve(strict=True)
    report = audit(folder)
    with (folder/"verify.json").open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print({k: report[k] for k in ("pass", "coverage_pass", "selected", "branches", "funnel")})
