#!/usr/bin/env python3
"""P2-1B scope supplement: exact counts, not a Markov matrix or a simulation.
Run without -O. Standard library only; no engine import, randomness, or I/O inputs.
"""
from functools import lru_cache
from itertools import permutations
from math import perm, prod

if not __debug__:
    raise RuntimeError("keep assertions enabled")

# L2 native (NATIVE_L2_EVENT_COUNTS_20261216.txt); comparison only, not DP inputs.
expected = {
    "A":  (679127, 27680, 4630720, 1877184, 61024, 474288, 704, 6326176, 0),
    "A2": (217457, 21200, 1644064, 802016, 38848, 271248, 704, 1523968, 0),
    "A3": (1801825, 35600, 11382240, 7012480, 119200, 779280, 704, 19310400, 0),
}


def census(L, name, vp, va):
    N = L * L
    vertices = range(N)
    idx = lambda r, c: r*L+c
    neighbours = [tuple(idx(r+dr, c+dc) for dr, dc in
                         ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if 0 <= r+dr < L and 0 <= c+dc < L)
                  for r in range(L) for c in range(L)]
    arcs = [(i, j) for i in vertices for j in neighbours[i]]
    edges = [(i, j) for i, j in arcs if i < j]
    assert len(edges) == 2*L*(L-1)
    # Legal orientation choices, injective port labels, and three non-material
    # codes when degree zero. M: either flip direction tied to current species.
    degrees = range(5)
    D = (1, 0, 0, 0, 0)
    P = tuple((4-d)*perm(vp, d) for d in degrees)
    A = tuple((4-d)*perm(va, d) for d in degrees)
    W = tuple(P[d]+A[d]+3*D[d] for d in degrees)
    M = tuple(2*(4-d)*perm(min(vp, va), d) for d in degrees)
    R = tuple(max(0, 3-d)*(P[d]+A[d]) for d in degrees)
    T = tuple(d*W[d] for d in degrees)
    B = W[1:]+(0,)  # one specified contact with a free port, link absent
    # Sum equivalent marked-site partition functions only after reducing the
    # orientation/port alphabet. Symmetries preserve open boundary and degree.
    sym = []
    for swap in (False, True):
        for flipr in (False, True):
            for flipc in (False, True):
                g = []
                for i in vertices:
                    r, c = divmod(i, L)
                    if swap:
                        r, c = c, r
                    g.append(idx(L-1-r if flipr else r, L-1-c if flipc else c))
                sym.append(g)
    nfront = 1 << (L+1)
    rowmask = (1 << L)-1
    steps = []
    for i in vertices:
        r, c = divmod(i, L)
        steps.append((c < L-1, r < L-1))

    @lru_cache(None)
    def evaluate(marks, cut):
        # The next N square-grid vertices are processed in row-major order.
        # Low L bits are incoming vertical links in a FIFO; bit L is west.
        weights = [W]*N
        for i, f in marks:
            weights[i] = f
        vals = [0]*nfront
        vals[0] = 1
        for i, (east, south) in enumerate(steps):
            nxt = [0]*nfront
            if cut and i == cut[0]:
                if cut[1] == i+1:
                    east = False
                else:
                    assert cut[1] == i+L
                    south = False
            h = weights[i]
            for s, v in enumerate(vals):
                if not v:
                    continue
                deg = (s & 1)+(s >> L)
                t = (s & rowmask) >> 1
                nxt[t] += v*h[deg]
                if east:
                    nxt[t | (1 << L)] += v*h[deg+1]
                if south:
                    nxt[t | (1 << (L-1))] += v*h[deg+1]
                if east and south:
                    nxt[t | (3 << (L-1))] += v*h[deg+2]
            vals = nxt
        assert not any(vals[1:])
        return vals[0]

    def Z(*marks, cut=()):
        assert len(dict(marks)) == len(marks)
        return evaluate(*min((tuple(sorted((g[i], f) for i, f in marks)),
                              tuple(sorted(g[i] for i in cut))) for g in sym))

    n = Z()
    triples = [(i, j, k) for i in vertices for j, k in permutations(neighbours[i], 2)]
    birth = sum(Z((i, B), (j, B), cut=(i, j)) for i, j in arcs)
    death = sum(Z((i, T)) for i in vertices)
    assert birth == death == 2*sum(n-Z(cut=e) for e in edges)
    slots = (
        10*sum(Z((i, D), (j, D)) for i, j in arcs),
        sum(Z((i, R)) for i in vertices),
        sum(Z((i, M)) for i in vertices),
        sum(Z((i, M), (j, D)) for i, j in arcs),
        12*sum(Z((i, D)) for i in vertices if len(neighbours[i]) < 4),
        8*sum(Z((i, D), (j, D), (k, D)) for i, j, k in triples),
        birth + death, 0,
    )
    if L == 2:
        assert (n,)+slots == expected[name]
    if L <= 3:
        # Direct cross-check: all edge subsets, no frontier or symmetry.
        total = 0
        cnt = [0]*8
        for mask in range(1 << len(edges)):
            d = [0]*N
            for b, (i, j) in enumerate(edges):
                if mask >> b & 1:
                    d[i] += 1
                    d[j] += 1
            w = prod(W[k] for k in d)
            if not w:
                continue
            total += w
            for i in vertices:
                k = d[i]
                rest = w//W[k]
                cnt[1] += rest*R[k]
                cnt[2] += rest*M[k]
                if k == 0 and len(neighbours[i]) < 4:
                    cnt[4] += rest*12
                for j in neighbours[i]:
                    if not d[j]:
                        cnt[3] += rest//11*M[k]
                        if not k:
                            cnt[0] += rest//11*10
            cnt[5] += sum(not (d[i] or d[j] or d[k]) for i, j, k in triples)*8*w//11**3
            cnt[6] += 4*w*mask.bit_count()
        assert (total, tuple(cnt)) == (n, slots)
    raw = 11**N*10**len(edges)
    assert 0 < n < raw and all(x >= 0 and x % 2 == 0 for x in slots)
    print(L, name, raw, n, raw-n, *slots, birth, death, flush=True)


print("# L model raw valid invalid s0 s1 s2 s3 s4 s5 s6 s7 birth6 death6")
for size in (2, 3, 8):
    for model, p, a in (("A", 2, 3), ("A2", 2, 2), ("A3", 3, 3)):
        census(size, model, p, a)
print("PASS L2_native=3 L2_L3_direct_edge_subsets=6 birth_death_cut_identities=9")
