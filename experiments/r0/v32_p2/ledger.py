"""Standalone P2 audit for V3.2. Run with the directory containing the native outputs.

Replays accepted events from the empty lattice, independently of the native code.
The trace does not record rejected proposals or random uniforms. This audit checks
event legality, accounting, state and observer invariance, not the sampler's law.
"""
import json
import math
import sys
from itertools import chain
from pathlib import Path

MASK = (1 << 64) - 1
OFFSET = 1469598103934665603
STEP = 5000
CHEM = (3, 5, 7)
MU = ((-20, 6, 6), (-20, 24, -12))


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


def fnv(h, fields):
    for x in fields:
        h = ((h ^ (x & MASK)) * 1099511628211) & MASK
    return h


def counts(x):
    return (int(1 <= x <= 8), int(x == 9), int(x == 10), int(5 <= x <= 8))


SPECIES = tuple(map(counts, range(11)))


class Grid:
    def __init__(self, size):
        self.L = math.isqrt(size)
        check(self.L in (2, 8) and size == self.L ** 2, "unexpected lattice size")
        self.neighbors = []
        self.edges = []
        self.edge_id = {}
        self.inside = []
        for i in range(size):
            row, col = divmod(i, self.L)
            nb = []
            for d, (dy, dx) in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))):
                y, x = row + dy, col + dx
                j = y * self.L + x if 0 <= y < self.L and 0 <= x < self.L else -1
                nb.append(j)
                if i < j:
                    self.edge_id[i, j] = self.edge_id[j, i] = len(self.edges)
                    self.edges.append((i, j, d))
            self.neighbors.append(nb)
            self.inside.append(int(-1 not in nb))

    def state(self, encoding, bonds):
        check(len(encoding) == len(self.inside) and set(encoding) <= set("0123456789a"),
              "bad site encoding")
        check(len(bonds) == len(self.edges) and set(bonds) <= set("01"), "bad bond encoding")
        g = [int(s, 11) for s in encoding]
        whole = [sum(xs) for xs in zip(*(SPECIES[x] for x in g))]
        interior = [sum(xs) for xs in zip(*(SPECIES[x] for i, x in enumerate(g) if self.inside[i]))]
        e, k = 12 * whole[3] - 4 * whole[2], 0
        for b, (i, j, d) in enumerate(self.edges):
            x, y = g[i], g[j]
            mm = 1 <= x <= 8 and 1 <= y <= 8
            contact = mm and (x - 1) % 4 != d and (y - 1) % 4 != (d + 2) % 4
            if contact:
                k += 1
                e -= 16 + 12 * (x >= 5 and y >= 5)
            elif mm:
                e -= 3
            elif x and y and min(x, y) <= 8 < max(x, y):
                e -= 2
            if bonds[b] == "1" and not contact:
                raise ValueError(f"occupied ineligible edge {b}")
        return e, k, whole, interior or [0] * 4


def check_frame(grid, row, prev, baths):
    """Recount each frame and check feasible increments from the preceding frame."""
    values = list(map(int, row[:-2]))
    t, e, k, w, q, qk, bound, born, lost, coupled, decoupled = values[:11]
    er, kr, whole, inside = grid.state(*row[-2:])
    check(e == er == w + q and k == kr == qk, "energy or eligible count")
    check(whole + inside == values[11:19], "species recount")
    check(bound == row[-1].count("1") == born - lost + coupled - decoupled, "bond balance")
    cross, chem = values[19:23], values[23:27]
    check([a + b for a, b in zip(cross, chem)] == [2 * x for x in inside], "regional balance")
    check(chem[0] == chem[1] + chem[2] == 0, "regional stoichiometry")
    ri, ro, mi, mo = values[51:55]
    check(cross[0] == 2 * (mi - mo) and cross[1] + cross[2] == 2 * (ri - ro), "gross flows")
    ac, fw, rv = values[27:35], values[35:43], values[43:51]
    for a in range(8):
        check(fw[a] + rv[a] == (ac[a] if a in CHEM else 0), f"slot {a} counts")
    check((ac[6], fw[7], rv[7]) == (born + lost, coupled, decoupled), "bond source counts")
    # Reconstruct exchanges with the reservoir using the net chemical extent.
    net = sum(fw) - sum(rv)
    m, f, waste, active = whole
    exchange = (m, f + net, waste - net)
    baths.intersection_update(b for b, mu in enumerate(MU) if w == sum(x*y for x, y in zip(exchange, mu)))
    check(baths, "reservoir work inconsistent with bath")
    d = [x - y for x, y in zip(values, prev)]
    check(d[0] == STEP, "snapshot grid")
    check(min(d[7:11] + d[27:]) >= 0 and sum(d[27:35]) <= STEP, "event increments")
    dn = sum(d[35:43]) - sum(d[43:51])
    for required, available in [(abs(d[14] - dn), d[29]),
                                (abs(d[11]) + abs(d[12] + dn) + abs(d[13] - dn), d[31])]:
        check(required <= available and not (available - required) % 2, "toggle or bath parity")
    check(sum(d[51:55]) <= d[27] + 2*d[32], "crossing count exceeds moves")
    return values


class Replay:
    def __init__(self, grid, bath):
        self.grid, self.bath = grid, bath
        self.g = [0] * len(grid.inside)
        self.bits = [0] * len(grid.edges)
        self.t = self.e = self.k = self.work = 0
        self.rh = self.sh = OFFSET
        self.ac, self.fw, self.rv = [0]*8, [0]*8, [0]*8
        self.pulse, self.flow = [0]*4, [0]*4
        self.cross, self.chem = [0]*4, [0]*4

    def carrier(self, i, j, x, y):
        """Integrate signed transport and in-region chemistry on each carrier path."""
        a, b = self.grid.inside[i], self.grid.inside[j]
        for h, (u, v) in enumerate(zip(SPECIES[x], SPECIES[y])):
            self.cross[h] += (b-a)*(u+v)
            self.chem[h] += (a+b)*(v-u)
        if a != b:
            self.flow[(2 if x <= 8 else 0) + (a > b)] += 1

    def accept(self, row):
        check(len(row) == 9, "trace width")
        t, a, i, o, de, dk, w = map(int, row[:7])
        check(self.t < t and 0 <= a < 8 and 0 <= i < len(self.g), "event key")
        check(0 <= o < (4, 4, 1, 4, 7, 16, 4, 16)[a], "orientation")
        x = self.g[i]
        edge = -1
        work = 0
        updates = {}
        nb = self.grid.neighbors[i]
        if a in (0, 3, 5, 6, 7):
            j = nb[o // 4 if a in (5, 7) else o]
            check(j >= 0, "missing neighbor")
            y = self.g[j]
        if a in (5, 7):
            h = nb[o % 4]
            check(h >= 0 and h != j, "invalid second neighbor")
        if a == 0:
            check(x and not y, "hop")
            updates = {i: 0, j: x}
            self.carrier(i, j, x, x)
        elif a == 1:
            check(1 <= x <= 8 and (x-1) % 4 != o, "rotation")
            updates = {i: 1 + 4 * (x >= 5) + o}
        elif a == 2:
            check(1 <= x <= 8, "activation")
            updates = {i: x + (4 if x <= 4 else -4)}
            self.carrier(i, i, x, updates[i])
        elif a == 4:
            check(not self.grid.inside[i], "internal bath exchange")
            check((not x and o < 6) or (o == 6 and x in (1, 2, 3, 4, 9, 10)), "bath event")
            updates = {i: (1, 2, 3, 4, 9, 10, 0)[o]}
            work = sum((v-u)*mu for u, v, mu in zip(SPECIES[x], SPECIES[updates[i]], MU[self.bath]))
        elif a == 6:
            edge = self.grid.edge_id[i, j]
        elif a in (3, 7):
            forward = 1 <= x <= 4 and y == 9
            check(forward or (5 <= x <= 8 and y == 10), "in-place chemistry")
            updates = {i: x + (4 if forward else -4), j: 10 if forward else 9}
            self.carrier(i, i, x, updates[i])
            self.carrier(j, j, y, updates[j])
            if a == 7:
                edge = self.grid.edge_id[i, h]
                check(self.bits[edge] == int(not forward), "coupled bond direction")
        else:  # concerted transport with chemical conversion
            z = self.g[h]
            forward = 1 <= x <= 4 and y == 9 and z == 0
            check(forward or (x == 10 and y == 0 and 5 <= z <= 8), "concerted move")
            if forward:
                updates = {i: 10, j: 0, h: x+4}
                self.carrier(i, h, x, x+4)
                self.carrier(j, i, 9, 10)
            else:
                updates = {i: z-4, j: 9, h: 0}
                self.carrier(h, i, z, z-4)
                self.carrier(i, j, 10, 9)
        for p, v in updates.items():
            self.g[p] = v
        if edge >= 0:
            self.pulse[(2 if a == 7 else 0) + self.bits[edge]] += 1
            self.bits[edge] ^= 1
        self.ac[a] += 1
        if a in CHEM:
            (self.fw if forward else self.rv)[a] += 1
        check(self.matches(row), "trace state")
        e, k, _, _ = self.grid.state(*row[-2:])
        check((e-self.e, k-self.k, work) == (de, dk, w), "event energy/contacts/work")
        self.t, self.e, self.k = t, e, k
        self.work += w
        self.rh = fnv(self.rh, [t, a, i, o, de, dk, w, edge])
        if updates:
            # The legacy site ledger sees coupled chemistry as slot 3.
            slot, direction = (3, o // 4) if a == 7 else (a, o)
            self.sh = fnv(self.sh, chain([t, slot, i, direction, de, w],
                                         (p*11+v for p, v in updates.items())))

    def matches(self, row):
        return self.g == [int(s, 11) for s in row[-2]] and self.bits == list(map(int, row[-1]))

    def checkpoint(self, row, values):
        check(self.matches(row), "replayed configuration")
        check(values[1:4] == [self.e, self.k, self.work], "replayed energetics")
        check(values[7:11] == self.pulse, "replayed births/deaths")
        check(values[19:] == self.cross + self.chem + self.ac + self.fw + self.rv + self.flow,
              "replayed cumulative ledgers")


def plan():
    for mode in (1, 2):
        for seed in range(138101, 138109):
            yield f"l2_{mode}_{seed}", (2, 0, 30_000_000)
        for bath in (0, 1):
            for seed in range(138201, 138209):
                yield f"l8_{mode}_{bath}_{seed}", (8, bath, 1_000_000)
            yield f"obs_{mode}_{bath}", (8, bath, 100_000)


def audit(base, size, bath, ticks):
    grid = Grid(size*size)
    final = base.with_suffix(".final")
    terminal, rh, sh, rng = final.read_text(encoding="ascii").splitlines()
    check(all(0 <= int(h) <= MASK for h in (rh, sh)), "terminal event hashes")
    state = list(map(int, rng.split()))
    check(len(state) >= 312 and all(0 <= v <= MASK for v in state), "mt19937_64 state")
    replay = None
    if base.name.startswith("obs_"):
        silent = base.with_name(base.name.replace("obs_", "silent_")).with_suffix(".final")
        check(final.read_bytes() == silent.read_bytes(), "observer effect")
        replay = Replay(grid, bath)
        events = iter(base.with_suffix(".trace").read_text(encoding="ascii").splitlines())
        event = next(events, None)
    prev = [0]*55
    baths = {bath}
    with base.with_suffix(".snap").open(encoding="ascii") as snapshots:
        for line in snapshots:
            row = line.split()
            check(len(row) == 57, "snapshot width")
            prev = check_frame(grid, row, prev, baths)
            if replay:
                while event is not None and int(event.split(maxsplit=1)[0]) <= prev[0]:
                    replay.accept(event.split())
                    event = next(events, None)
                replay.checkpoint(row, prev)
    check(prev[0] == ticks, "terminal time")
    check(row == terminal.split(), "terminal snapshot differs")
    summary = {"snapshots": ticks//STEP, "accepted": sum(prev[27:35])}
    if replay:
        check(event is None, "trailing events")
        check((replay.rh, replay.sh) == (int(rh), int(sh)), "event hashes")
        summary.update(replayed=sum(replay.ac), silent_identical=True, hashes_match=True)
    return summary


def main(out):
    runs = dict(plan())
    observed = {path.stem for path in out.glob("*.snap")}
    check(observed == runs.keys(), f"unexpected or missing runs {observed ^ runs.keys()}")
    audited = {}
    for name, spec in runs.items():
        try:
            audited[name] = audit(out / name, *spec)
        except Exception as exc:
            raise ValueError(f"{name}: {exc}") from exc
    result = {
        "pass": True,
        "snapshots": sum(v["snapshots"] for v in audited.values()),
        "replayed_events": sum(v.get("replayed", 0) for v in audited.values()),
        "observer_pairs": sum("replayed" in v for v in audited.values()),
        "runs": audited,
    }
    (out / "ledger.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in result.items() if k != "runs"})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
