"""E4 only. Check integer projections of existing snapshots; never draw RNG or run physics."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import tarfile

if not __debug__:
    raise RuntimeError("verification requires assertions enabled")

RAW_SHA = "74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b"
V2_SHA = "7d470f4cca7a0acd0ec747daf4990463d60cf3cdc1e3104dbd7bad9380009ea3"
ARM = ("A/EQ", "A/DRIVE", "A2/EQ", "A2/DRIVE", "A3/EQ", "A3/DRIVE")
CELLS = range(64)
NEIGHBORS = [{j for j in CELLS if abs(i // 8 - j // 8) + abs(i % 8 - j % 8) == 1}
             for i in CELLS]
INNER = [int(0 < i // 8 < 7 and 0 < i % 8 < 7) for i in CELLS]
EDGES = [(i, j) for i in CELLS for j in sorted(NEIGHBORS[i]) if j > i]
TRIPLES = {(INNER[i], INNER[j], INNER[k]) for i in CELLS
           for j in NEIGHBORS[i] for k in NEIGHBORS[i] - {j}}
assert len(EDGES) == 112
assert len(TRIPLES) == 7 and (0, 1, 1) not in TRIPLES
assert len({(i, j) for i, j, _ in TRIPLES}) == 4


@lru_cache(None)
def sums5(plus, minus):
    """All signed inner-indicator sums (I,J,K) of slot 5, ignoring time and state."""
    if not plus + minus:
        return {(0, 0, 0)}
    sign = 1 if plus else -1
    last = sums5(plus - int(plus > 0), minus - int(plus == 0))
    return {(a + sign*i, b + sign*j, c + sign*k)
            for a, b, c in last for i, j, k in TRIPLES}


def regional_possible(d, p2, p3, p5):
    """Exact feasibility in the projected region/slot count model only."""
    n0, _, n2, n3, _, n5, _, _ = d[32:]
    cm, cf, cw, ca, rm, rf, rw, ra = d[24:32]
    assert rm == 0 and rw == -rf and cm % 2 == 0
    for i, j, k in sums5(p5, n5 - p5):
        # F and W at slot 3's neighbor; A at slot 2 or slot 3's anchor.
        rx = rw - i - j
        ay = ra - i - k
        if rx % 2 or ay % 2 or not p3 - n3 <= rx // 2 <= p3:
            continue
        if not p3 + p2 - n3 - n2 <= ay // 2 <= p3 + p2:
            continue
        # Residual signed crossings of A,F,W by slot 0, in doubled units.
        a, f, w = ca - (k - i), cf - (i - j), cw - (i - j)
        p = cm - 2*(k - i) - a
        if all(z % 2 == 0 for z in (p, a, f, w)) and sum(map(abs, (p, a, f, w))) <= 2*n0:
            return True
    return False


def marked(snapshot):
    """Return geometric edge plus ordered pair of port indices, and trivalent count."""
    s = bytes.fromhex(" ".join("0"+z for z in snapshot.decode()))
    assert len(s) == 176 and max(s[:64]) <= 10 and max(s[64:]) <= 9
    deg = Counter()
    keys = set()
    for (i, j), z in zip(EDGES, s[64:]):
        if z:
            keys.add((i, j, *divmod(z - 1, 3)))
            deg.update((i, j))
    assert max(deg.values(), default=0) <= 3
    return keys, sum(z == 3 for z in deg.values())


def check(b, a, k, stats):
    rows = b.splitlines()
    assert len(rows) == 201
    observed = 0
    possible_upper = 0
    for n, row in enumerate(rows):
        r = row.split()
        assert len(r) == 356 and int(r[0]) == 5000*n
        y, ty = marked(r[1])
        v = list(map(int, r[2:42]))
        assert v[2] == len(y) and ty <= v[23] <= 64
        assert a // 2 != 1 or v[23] == 0
        observed = max(observed, ty)
        if n == 0:
            assert not y and not any(v) and int(r[43]) == 2026121625 + 8*a + k
            x, tx, u = y, ty, v
            continue
        d = [t - s for s, t in zip(u, v)]
        bplus, bminus, acc, peak_inc = d[20:24]
        n0, n1, n2, n3, n4, n5, n6, n7 = d[32:]
        assert min(d[20:24]+d[32:]) >= 0 and not n7
        assert acc == sum(d[32:]) <= 5000 and n6 == bplus + bminus
        # Every slot 4 acceptance inserts/removes one boundary species.
        xm, xf, xw, xa, c, s = d[11:17]
        rest = n4 - abs(xm) - abs(xf) - abs(xw)
        assert xa == 0 and rest >= 0 and rest % 2 == 0
        assert d[3:7] == [xm, xf-c, xw+c, c+s]
        assert all(d[24+j]+d[28+j] == 2*d[7+j] for j in range(4))
        assert d[17] == -20*xm + (24*xf-12*xw if a % 2 else 6*(xf+xw))
        assert d[0] == d[17] + d[18] and d[1] == d[19]
        # Net S pins slot 2 sign counts; C pins combined 3+5 signs only.
        assert abs(s) <= n2 and (n2+s) % 2 == 0
        assert abs(c) <= n3+n5 and (n3+n5+c) % 2 == 0
        p2, p35 = (n2+s)//2, (n3+n5+c)//2
        options = range(max(0, p35-n3), min(n5, p35)+1)
        fit = [p5 for p5 in options if regional_possible(d, p2, p35-p5, p5)]
        assert fit
        # Marked edge symmetric difference; not a claim of carrier identity.
        born, lost = len(y-x), len(x-y)
        excess = bplus-born
        assert excess == bminus-lost and excess >= 0 and d[2] == born-lost
        # Only slot 6 changes degree, and touches two vertices at most.
        bound = min(64, tx+2*bplus, ty+2*bminus, (2*(len(x)+bplus))//3)
        if a // 2 == 1:
            bound = 0
        assert max(tx, ty) <= bound and (not peak_inc or v[23] <= bound)
        possible_upper = max(possible_upper, bound)
        stats.update(intervals=1, accepted=acc, birth=bplus, death=bminus,
                     newly_present=born, newly_absent=lost,
                     paired_excess=excess, with_excess=int(excess > 0),
                     common_keys=len(x & y), retained_min=max(0, len(x & y)-excess),
                     slot5=n5, active5=int(n5 > 0), amb35=int(len(options)>1),
                     amb35reg=int(len(fit)>1), narrowed=int(len(fit)<len(options)),
                     min5plus=min(fit), max5plus=max(fit),
                     empty=int(acc == 0), singleton=int(acc == 1))
        stats["acc_min"] = min(stats.get("acc_min", 5000), acc)
        stats["acc_max"] = max(stats["acc_max"], acc)
        x, tx, u = y, ty, v
    assert observed <= v[23] <= possible_upper
    stats.update(chains=1, checkpoints=len(rows), tri_seen=int(observed>0),
                 tri_logged=int(v[23]>0), peak_seen=int(observed==v[23]),
                 peak_bounded=int(observed==possible_upper))
    stats["max_observed"] = max(stats["max_observed"], observed)
    stats["max_logged"] = max(stats["max_logged"], v[23])


def main(p, raw):
    manifest = (p/"native_engineering_20261216/v2/RAW_OUTPUT_SHA256SUMS").read_bytes()
    assert sha256(manifest).hexdigest() == V2_SHA and sha256(raw.read_bytes()).hexdigest() == RAW_SHA
    index = {n: h for h, n in (z.split() for z in manifest.decode().splitlines())}
    files = {f"e4/a{a}_{k}.physical": (a, k) for a in range(6) for k in range(8)}
    assert {n for n in index if n.startswith("e4/")} == set(files)
    by_arm = [Counter() for _ in ARM]
    with tarfile.open(raw, "r|gz") as tf:
        for m in tf:
            if m.isfile() and m.name.startswith("e4/"):
                assert not m.name.endswith(".trace")
                if m.name.endswith(".physical"):
                    a, k = files.pop(m.name)
                    buf = tf.extractfile(m).read()
                    assert sha256(buf).hexdigest() == index[m.name]
                    check(buf, a, k, by_arm[a])
    assert not files
    cols = list(by_arm[0])
    total = {j: (min if j=="acc_min" else max if j in ("acc_max", "max_observed", "max_logged") else sum)
             (s[j] for s in by_arm) for j in cols}
    print("E4-only: raw SHA and v2 manifest pinned; 48/48 physical files matched; no E4 trace")
    print("metric", *ARM, "total")
    for j in cols:
        print(j, *(s[j] for s in by_arm), total[j])
    print("INTERVAL_PROJECTIONS_MATCH; no chain, RNG draw, event reconstruction or gate decision")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
