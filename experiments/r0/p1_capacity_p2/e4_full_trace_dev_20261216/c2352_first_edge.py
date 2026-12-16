#!/usr/bin/env python3
"""C2352: first actual y–z binding after an archived slot 3+ opens the pair."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

from c2352_gate import CLOCK, EDGE, HEX, NEAR, NEIGH, port_pairs

if not __debug__:
    raise SystemExit("Run with assertions enabled")

REASONS = (
    "edge_created", "old_edge_lost", "carrier_left", "y_deactivated",
    "contact_lost", "third_port_elsewhere", "z_no_free_port", "identity_unknown",
    "window_end",
)


def material(x):
    return 1 <= x <= 8


def geo(x, z, d):
    return material(x) and material(z) and (x - 1) % 4 != d and (z - 1) % 4 != (d ^ 2)


@dataclass(frozen=True)
class Start:
    t: int
    y: int
    z: int
    f: int
    dyz: int
    eyz: int
    y_id: int
    z_id: int
    old: tuple


class Replay:
    def __init__(self):
        self.s = [0] * 64
        self.ids = [0] * 64  # unique per chain: slot-4 entry clock of each material
        self.bond = [0] * 112
        self.used = [0] * 64

    def opening(self, t, y, f):
        if self.used[y] != 3:  # both P ordinary ports, and no third port, are occupied
            return None
        x, found, old = self.s[y], [], []
        for d, z, e in NEIGH[y]:
            if self.bond[e]:
                assert self.ids[z] > 0 and geo(x, self.s[z], d)
                old.append((e, self.bond[e], z, self.ids[z]))
            else:
                pre = port_pairs(x, self.s[z], d, self.used[y], self.used[z])
                post = port_pairs(x+4, self.s[z], d, self.used[y], self.used[z])
                assert pre == 0
                if post:
                    found.append((d, z, e))
        assert len(old) == 2 and len(found) <= 1
        if not found:
            return None
        d, z, e = found[0]
        assert len(NEIGH[y]) == 4 and NEAR[y][x-1] == f and self.ids[y] > 0 and self.ids[z] > 0
        return Start(t, y, z, f, d, e, self.ids[y], self.ids[z], tuple(old))

    def apply(self, t, slot, i, d, u):
        s, ids, b, used = self.s, self.ids, self.bond, self.used
        x = s[i]
        assert 0 <= slot <= 6 and (slot == 6 or u == 0)
        if slot in (0, 3, 6):
            assert 0 <= d < 4
            j = NEAR[i][d]
            assert j >= 0
        start = None
        added = -1
        if slot == 0:
            assert x and s[j] == 0 and used[i] == 0 and ids[j] == 0
            s[i], s[j], ids[i], ids[j] = 0, x, 0, ids[i]
        elif slot == 1:
            assert material(x) and 0 <= d < 4
            assert EDGE[i][d] < 0 or not b[EDGE[i][d]]
            s[i] = x - (x-1) % 4 + d
        elif slot == 2:
            assert material(x) and d == 0 and not (used[i] & 4)
            s[i] += 4 if x <= 4 else -4
        elif slot == 3:
            assert material(x)
            if x <= 4:
                assert s[j] == 9
                start = self.opening(t, i, j)
                s[i], s[j] = x+4, 10
            else:
                assert s[j] == 10 and not (used[i] & 4)
                s[i], s[j] = x-4, 9
        elif slot == 4:
            assert len(NEIGH[i]) < 4 and 0 <= d <= 6
            if d == 6:
                assert (1 <= x <= 4 or x in (9,10)) and used[i] == 0
                s[i], ids[i] = 0, 0
            else:
                assert s[i] == 0 and ids[i] == 0
                s[i], ids[i] = (d+1, t) if d < 4 else (d+5, 0)
        elif slot == 5:
            assert 0 <= d < 16 and d//4 != d%4
            j, k = NEAR[i][d//4], NEAR[i][d%4]
            assert j >= 0 and k >= 0 and ids[j] == 0
            if 1 <= x <= 4:
                assert s[j] == 9 and s[k] == 0 and used[i] == 0 and ids[k] == 0 and ids[i] > 0
                s[i], s[j], s[k], ids[i], ids[k] = 10, 0, x+4, 0, ids[i]
            else:
                assert x == 10 and s[j] == 0 and 5 <= s[k] <= 8 and used[k] == 0 and ids[i] == 0 and ids[k] > 0
                s[i], s[j], s[k], ids[i], ids[k] = s[k]-4, 9, 0, ids[k], 0
        else:
            assert 0 <= u < 9 and geo(x, s[j], d)
            e = EDGE[i][d]
            p, q = divmod(u, 3)
            val = 1 + (u if i < j else 3*q+p)
            if b[e]:
                assert b[e] == val and used[i] & (1 << p) and used[j] & (1 << q)
                b[e] = 0
            else:
                assert port_pairs(x, s[j], d, used[i], used[j]) & (1 << u)
                b[e] = val
                added = e
            used[i] ^= 1 << p
            used[j] ^= 1 << q
        return start, added

    def end(self, p, added):
        s, ids, b, used = self.s, self.ids, self.bond, self.used
        y, z, d, e = p.y, p.z, p.dyz, p.eyz
        if (material(s[y]) and ids[y] <= 0) or (material(s[z]) and ids[z] <= 0):
            return "identity_unknown"
        if ids[y] != p.y_id or ids[z] != p.z_id:
            return "carrier_left"
        if any(b[e0] != code or ids[j] != j_id for e0, code, j, j_id in p.old):
            return "old_edge_lost"
        if not 5 <= s[y] <= 8:
            return "y_deactivated"
        if not geo(s[y], s[z], d):
            return "contact_lost"
        if b[e]:
            assert added == e
            a, c = divmod(b[e]-1, 3)
            assert (a if y < z else c) == 2
            return "edge_created"
        if used[y] & 4:
            return "third_port_elsewhere"
        if not port_pairs(s[y], s[z], d, used[y], used[z]):
            assert used[z].bit_count() == 2 + (s[z] >= 5)
            return "z_no_free_port"
        return None


def audit(root, arm, rep, manifest, expect):
    stem = f"e4/a{arm}_{rep}"

    def read_sha(ext):
        data = (root/(stem+ext)).read_bytes()
        assert sha256(data).hexdigest() == manifest[stem+ext], (stem, ext)
        return data.splitlines()

    trace, cps = read_sha(".trace"), read_sha(".physical")
    assert len(cps) == 201, stem

    state = Replay()
    active, rows = {}, []
    last = cp = accepted = n = 0

    def check():
        rec = cps[cp].split()
        assert int(rec[0]) == cp*5000 and int(rec[24]) == accepted, (stem, "checkpoint", cp)
        assert rec[1] == "".join(HEX[v] for v in state.s+state.bond).encode(), (stem, "state", cp)
        assert all(material(x) == (seq > 0) for x,seq in zip(state.s,state.ids)), (stem, "carrier", cp)
        living = [seq for seq in state.ids if seq]
        assert len(living) == len(set(living)), (stem, "duplicate carrier", cp)

    for line in trace:
        t, slot, i, d, u = map(int, line.split())
        assert last < t <= CLOCK and 0 <= i < 64, (stem, t, "clock/key")
        while cp*5000 < t:
            check()
            cp += 1
        start, added = state.apply(t, slot, i, d, u)
        for y, p in list(active.items()):
            reason = state.end(p, added)
            if reason:
                rows.append((p, t, t-p.t, reason, slot, i, d, u))
                del active[y]
        if start:
            assert start.y not in active and state.end(start, added) is None, (stem, t, "open")
            active[start.y] = start
            n += 1
        last = t
        accepted += 1
    while cp*5000 <= CLOCK:
        check()
        cp += 1
    assert cp == 201 and n == expect, (stem, cp, n, expect)
    for p in active.values():
        rows.append((p, CLOCK, CLOCK-p.t, "window_end", -1, -1, -1, -1))
    assert n == len(rows), stem
    alias = next((r for r in rows if r[3] == "third_port_elsewhere"), None)
    assert alias is None, (stem, "geometrically impossible competing third-port edge", alias)
    return sorted(rows, key=lambda x:x[0].t)


def main(root, manifest, opening_results):
    assert sha256(manifest).hexdigest() == "7f49eef9baa98ee0e2f05e4b66b1527775c5c5fca46f3e3e2a6dcb7d90070e09"
    assert sha256(opening_results).hexdigest() == "9a0f90c9fe8a951b03733cd70ca7f389acc1c1109b966db60db446dca060afca"
    manifests = {p:h for h,p in map(str.split, manifest.decode().splitlines())}
    opening = {}
    for row in opening_results.decode().splitlines()[1:]:
        parts = row.split()
        if len(parts) == 6 and parts[1].isdigit():
            opening[int(parts[0]),int(parts[1])] = int(parts[-1])
    assert len(opening) == 16 and sum(opening.values()) == 596
    collected = {}
    for arm in (0,1):
        for rep in range(8):
            collected[arm,rep] = audit(root,arm,rep,manifests,opening[arm,rep])
    assert sum(map(len,collected.values())) == 596
    print("verified 32 SHA256 inputs, 3216 physical checkpoints, 16 opening-count baselines")
    print("arm rep opening", *REASONS)
    for arm in (0,1):
        group = Counter()
        for rep in range(8):
            counts = Counter(r[3] for r in collected[arm,rep])
            print(arm,rep,sum(counts.values()),*(counts[r] for r in REASONS))
            group += counts
        print(arm,"all",sum(group.values()),*(group[r] for r in REASONS))
    print("arm rep opened_t y z f y_entry_t z_entry_t old_edge:code:site:entry_t terminated_t ticks reason slot anchor direction u")
    for (arm,rep),rows in collected.items():
        for p,t,dt,reason,slot,i,d,u in rows:
            old = ",".join(":".join(map(str,item)) for item in p.old)
            print(arm,rep,p.t,p.y,p.z,p.f,p.y_id,p.z_id,old,t,dt,reason,slot,i,d,u)


if __name__ == "__main__":
    p = Path(__file__).parent
    main(Path(sys.argv[1]), (p/"SHA256SUMS").read_bytes(), (p/"C2352_GATE.txt").read_bytes())
