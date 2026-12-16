#!/usr/bin/env python3
"""C2352, 469d8f1: deterministic geometry audit of archived arm 0/1; no sampling."""
import hashlib
import sys
from functools import lru_cache
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with assertions enabled")

CLOCK = 1_000_000
HEX = "0123456789abcdef"
NEAR = [[-1] * 4 for _ in range(64)]
EDGE = [[-1] * 4 for _ in range(64)]
NEIGH = [[] for _ in range(64)]
e = 0
for i in range(64):
    for d, j, ok in ((0, i + 1, i % 8 < 7), (3, i + 8, i < 56)):
        if ok:
            NEAR[i][d], NEAR[j][d ^ 2] = j, i
            EDGE[i][d] = EDGE[j][d ^ 2] = e
            e += 1
assert e == 112
for i in range(64):
    NEIGH[i] = [(d, j, EDGE[i][d]) for d, j in enumerate(NEAR[i]) if j >= 0]


@lru_cache(None)
def port_pairs(x, z, d, occupied_x, occupied_z):
    """Only for *nonbonded* nodes. Scan all nine native u, not just u=8."""
    bits = 0
    for u in range(9):
        a, b = divmod(u, 3)
        if (1 <= x <= 8 and 1 <= z <= 8
                and (x - 1) % 4 != d and (z - 1) % 4 != (d + 2) % 4
                and a < 2 + (x >= 5) and b < 2 + (z >= 5)
                and not (occupied_x >> a & 1) and not (occupied_z >> b & 1)):
            bits |= 1 << u
    return bits


def audit(root, arm, rep, hashes, c1):
    stem = f"e4/a{arm}_{rep}"

    def lines(ext):
        data = (root / (stem + ext)).read_bytes()
        assert hashlib.sha256(data).hexdigest() == hashes[stem + ext], (stem, ext)
        return data.splitlines()

    trace, cps = lines(".trace"), lines(".physical")
    assert len(cps) == 201, stem
    s, used, bond = [0]*64, [0]*64, [0]*112
    cache = [(0, 0)] * 64

    def examine(i):
        x = s[i]
        if not 1 <= x <= 4:
            return 0, 0
        fuels = [d for d, j, _ in NEIGH[i] if s[j] == 9]
        if not fuels:
            return 0, 0
        # j:F -> W cannot create a material pair. New pairs can touch only i.
        # For all fuel choices, the same before/after site masks apply.
        assert used[i] < 4, (stem, t, i)
        opened = 0
        for d, k, e in NEIGH[i]:
            if bond[e]:
                continue  # a slot-6 key there could only remove the existing edge
            z = s[k]
            pre = port_pairs(x, z, d, used[i], used[k])
            post = port_pairs(x + 4, z, d, used[i], used[k])
            assert pre & ~post == 0, (stem, t, i, d)
            direct = pre == 0 and post != 0
            pred = (used[i].bit_count() == 2 and 1 <= z <= 8
                    and x != d + 1 and (z - 1) % 4 != d ^ 2
                    and used[k].bit_count() < 2 + (z >= 5))
            assert direct == pred, (stem, t, i, d, "predicate")
            opened += direct
        if opened:
            assert opened == 1 and len(NEIGH[i]) == 4 and fuels == [x-1], (stem, t, i)
        return len(fuels), opened

    accepted = actual = actual_gate = 0
    last = cp = keys = gated = exposure = gate_exposure = 0

    def checkpoint():
        rec = cps[cp].split()
        assert int(rec[0]) == cp*5000 and int(rec[24]) == accepted, (stem, cp)
        encoded = "".join(HEX[v] for v in s + bond).encode()
        assert rec[1] == encoded, (stem, cp, "material/assigned ports")
        # Verify local cache and degree/port consistency independently at each anchor.
        seen = [0]*64
        for y in range(64):
            for d, z, e in NEIGH[y]:
                if bond[e] == 0:
                    continue
                a, b = divmod(bond[e] - 1, 3)
                p = a if y < z else b
                assert 1 <= s[y] <= 8 and (s[y]-1) % 4 != d
                assert p < 2 + (s[y] >= 5) and not seen[y] & (1 << p)
                seen[y] |= 1 << p
        assert seen == used
        full = [examine(y) for y in range(64)]
        assert full == cache and keys == sum(a for a,b in full) and gated == sum(b for a,b in full)

    for line in trace:
        t, slot, i, d, u = map(int, line.split())
        assert last < t <= CLOCK and 0 <= i < 64 and 0 <= slot <= 6
        while cp * 5000 < t:
            checkpoint()
            cp += 1
        # s is the state before ticks last+1 ... t, including accepted tick t.
        exposure += (t-last)*keys
        gate_exposure += (t-last)*gated
        x = s[i]
        changes = [i]
        if slot < 6:
            assert u == 0
        if slot in (0, 3, 6):
            assert 0 <= d < 4
            j = NEAR[i][d]
            assert j >= 0
            changes.append(j)
        if slot == 0:
            assert x and not s[j] and not used[i]
            s[i], s[j] = 0, x
        elif slot == 1:
            assert 1 <= x <= 8 and 0 <= d < 4
            s[i] = x - (x-1) % 4 + d
            for h, _, e in NEIGH[i]:
                assert not bond[e] or d != h
        elif slot == 2:
            assert 1 <= x <= 8 and d == 0 and not used[i] & 4
            s[i] += 4 if x < 5 else -4
        elif slot == 3:
            assert 1 <= x <= 8
            if x < 5:
                assert s[j] == 9 and cache[i][0] > 0
                actual += 1
                actual_gate += cache[i][1]
                s[i], s[j] = x+4, 10
            else:
                assert s[j] == 10 and not used[i] & 4
                s[i], s[j] = x-4, 9
        elif slot == 4:
            assert len(NEIGH[i]) < 4 and 0 <= d <= 6
            if d == 6:
                assert (1 <= x <= 4 or x in (9, 10)) and not used[i]
                s[i] = 0
            else:
                assert not x
                s[i] = d+1 if d < 4 else d+5
        elif slot == 5:
            assert 0 <= d < 16 and d//4 != d%4
            j, k = NEAR[i][d//4], NEAR[i][d%4]
            assert j >= 0 and k >= 0
            changes += [j, k]
            if x == 10:
                assert not s[j] and 5 <= s[k] <= 8 and not used[k]
                s[i], s[j], s[k] = s[k]-4, 9, 0
            else:
                assert 1 <= x <= 4 and s[j] == 9 and not s[k] and not used[i]
                s[i], s[j], s[k] = 10, 0, x+4
        else:
            assert 0 <= u <= 8
            e = EDGE[i][d]
            p, q = divmod(u, 3)
            val = 1 + (u if i < j else 3*q+p)
            if bond[e]:
                assert bond[e] == val and used[i] & (1 << p) and used[j] & (1 << q)
                bond[e] = 0
            else:
                assert port_pairs(x, s[j], d, used[i], used[j]) & (1 << u)
                bond[e] = val
            used[i] ^= 1 << p
            used[j] ^= 1 << q
        # Keys depend solely on source material/mask and nearest neighbours'
        # material/masks plus incident edges. Every edge change dirties both ends.
        dirty = set(changes)
        for z in changes:
            dirty.update(k for _, k, _ in NEIGH[z])
        for z in dirty:
            a, b = examine(z)
            oa, ob = cache[z]
            keys += a - oa
            gated += b - ob
            cache[z] = a, b
        accepted += 1
        last = t
    exposure += (CLOCK-last)*keys
    gate_exposure += (CLOCK-last)*gated
    while cp*5000 <= CLOCK:
        checkpoint()
        cp += 1
    assert cp == 201 and actual == c1[arm, rep], (stem, cp, actual, c1[arm, rep])
    return exposure, gate_exposure, actual, actual_gate


def main(root, manifest, baseline):
    assert hashlib.sha256(manifest).hexdigest() == "7f49eef9baa98ee0e2f05e4b66b1527775c5c5fca46f3e3e2a6dcb7d90070e09"
    assert hashlib.sha256(baseline).hexdigest() == "0e584abbc9bfc21e06680785c77dbbdb4efc4d93a111c8b6b0390db99007327f"
    hashes = {p:h for h,p in map(str.split, manifest.decode().splitlines())}
    c1 = {}
    for line in baseline.decode().splitlines()[2:18]:
        a, k, n, native, plus = map(int, line.split()[:5])
        assert n == 201
        c1[a,k] = plus
    print("arm rep legal3+_key_ticks opening_key_ticks accepted3+ opening_accepted3+")
    for arm in (0, 1):
        rows = []
        for rep in range(8):
            row = audit(root, arm, rep, hashes, c1)
            print(arm, rep, *row, flush=True)
            rows.append(row)
        print(arm, "all", *map(sum, zip(*rows)))
    print("16 chains: 32 SHA256 matches, 3216 checkpoint state/acceptance matches, 16 C1 gross matches")


if __name__ == "__main__":
    p = Path(__file__).parent
    main(Path(sys.argv[1]), (p/"SHA256SUMS").read_bytes(), (p/"C1_REACTION_HAZARD.txt").read_bytes())
