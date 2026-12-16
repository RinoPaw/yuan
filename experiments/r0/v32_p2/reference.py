"""Independent lifted L2 enumerator. Compare both baths and modes at each proposal key.

Reads channels_{0,1}.txt produced by the native enumerator, never uses them
to define the expected state space, transition support, rates or reverse keys.
"""
from pathlib import Path
from itertools import product
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
from math import log
import json
import sys

import numpy as np

BASE = Path(__file__).resolve().parents[3] / "docs/research/m4-v3-unified-physics-20261212/check_spec.py"
UNIFORM = 0.3958472145555219
DENOM = 8 * 4 * 84
ATOL = 2e-15


def load_base():
    # The independent V3 specification provides unlifted C2 chemistry.
    spec = spec_from_file_location("v3_reference", BASE)
    module = module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


def enumerate_lifted():
    base = load_base()
    ns = base.neighbors(2)
    edges = [(i, ns[i][d], d) for i in range(4) for d in (0, 3) if ns[i][d] >= 0]
    assert edges == [(0, 1, 0), (0, 2, 3), (1, 3, 3), (2, 3, 0)]
    lookup = {}
    adjacent = {}
    for k, (i, j, d) in enumerate(edges):
        bit = 1 << k
        lookup[i, d] = lookup[j, (d+2) % 4] = bit
        adjacent[bit] = sum(1 << h for h, (p, r, _) in enumerate(edges)
                            if h != k and ({p, r} & {i, j}))

    sites = list(product(range(11), repeat=4))
    code = {x: j for j, x in enumerate(sites)}
    eligible = [sum(1 << h for h, (i, j, d) in enumerate(edges)
                    if base.contact(x[i], x[j], d)) for x in sites]
    index = np.full((len(sites), 16), -1, dtype=np.int32)
    states = []
    for n, x in enumerate(sites):
        e = base.energy(x, edges)
        counts = base.counts(x)
        for mask in range(16):
            if mask & ~eligible[n]:
                continue
            index[n, mask] = len(states)
            states.append((n, mask, e, eligible[n].bit_count(), *counts, mask.bit_count()))
    assert len(states) == 43553
    st = dict(zip(("n", "mask", "E", "K", "M", "F", "W", "A", "B"),
                  np.asarray(states, dtype=np.int32).T))

    def rows():
        for n, x in enumerate(sites):
            options = []
            for key, y, rev, q in base.channels(x, ns, 2, 2):
                a, i, o = key
                options.append((key, code[y], rev, q, 0, None))
                if a == 3:
                    # Chemical transition, using a different neighbor for the bit.
                    for d in range(4):
                        bit = lookup.get((i, d), 0)
                        if d != o and bit & eligible[n]:
                            k = (7, i, 4*o+d)
                            options.append((k, code[y], k, 7, bit, base.act(x[i])))
            for (i, d), bit in lookup.items():
                if bit & eligible[n]:
                    k = (6, i, d)
                    options.append((k, n, k, 21, bit, None))
            options.sort(key=lambda item: item[0])
            for mask, src in enumerate(index[n]):
                if src < 0:
                    continue
                for key, target, rev, q, flip, must_be_bound in options:
                    if must_be_bound is not None and bool(mask & flip) != must_be_bound:
                        continue
                    dst = index[target, mask ^ flip]
                    if dst < 0:
                        continue  # A site move cannot erase a bound relation.
                    nbr = (mask & adjacent[flip]).bit_count() if key[0] == 7 else 0
                    yield src, dst, *key, *rev, q, nbr

    channels = np.fromiter(rows(), dtype=np.dtype((np.int32, 10)))
    ch = dict(zip(("src", "dst", "a", "i", "o", "ra", "ri", "ro", "q", "nbr"), channels.T))
    return st, ch


def audit_support(st, ch):
    src, dst, a, q = (ch[k] for k in ("src", "dst", "a", "q"))
    # Encode the proposal key, retaining distinct anchors even for parallel edges.
    forward = ((src*8 + a)*4 + ch["i"])*16 + ch["o"]
    inverse = ((dst*8 + ch["ra"])*4 + ch["ri"])*16 + ch["ro"]
    assert np.all(np.diff(forward) > 0)
    rev = np.searchsorted(forward, inverse).astype(np.int32)
    assert np.all(rev < len(src)) and np.array_equal(forward[rev], inverse)
    assert np.array_equal(rev[rev], np.arange(len(src)))
    assert np.array_equal(dst[rev], src) and np.all(src != dst)
    assert np.array_equal(a, ch["ra"]) and np.array_equal(q, q[rev])
    assert np.array_equal(q, np.take([21, 21, 84, 21, 12, 7, 21, 7], a))
    mass = np.bincount(src, weights=q, minlength=len(st["n"]))
    assert np.all((mass > 0) & (mass <= DENOM))
    assert np.array_equal(ch["nbr"], ch["nbr"][rev])
    assert np.all((ch["nbr"] >= 0) & (ch["nbr"] <= 4))

    d = {k: x[dst] - x[src] for k, x in st.items() if k not in ("n", "mask")}
    dm, df, dw, da, db = (d[k] for k in ("M", "F", "W", "A", "B"))
    exchange = a == 4
    chem = (a == 3) | (a == 5) | (a == 7)
    assert np.all((abs(dm) + abs(df) + abs(dw))[exchange] == 1)
    assert np.all(dm[~exchange] == 0)
    assert np.array_equal(abs(da), (a == 2) | chem)
    assert np.array_equal(dw[~exchange], (da * chem)[~exchange])
    assert np.array_equal(df[~exchange], -dw[~exchange])
    assert np.array_equal(abs(db), (a == 6) | (a == 7))
    assert np.all(db[a == 7] == da[a == 7])
    assert np.all(d["K"][(a == 6) | (a == 7)] == 0)
    flip = st["mask"][src] ^ st["mask"][dst]
    assert np.all((flip & (flip-1)) == 0) and np.array_equal(flip != 0, abs(db) == 1)
    return d, rev, {"states": len(mass), "channels": len(src),
                    "by_slot": np.bincount(a).tolist(),
                    "slot7_neighbors": np.bincount(ch["nbr"][a == 7], minlength=5).tolist(),
                    "proposal_denominator": DENOM, "max_proposal_mass": mass.max()/DENOM}


def audit_bath(out, bath, st, ch, d, rev):
    src, dst, a, q, nbr = (ch[k] for k in ("src", "dst", "a", "q", "nbr"))
    de, dk = d["E"], d["K"]
    mf, mw = (24, -12) if bath else (6, 6)
    w = (a == 4) * (-20*d["M"] + mf*d["F"] + mw*d["W"])
    assert np.array_equal(w, -w[rev])
    z = (de-w)/20 + dk*log(2)
    metropolis = np.exp(np.minimum(-z, 0))
    pu = metropolis * np.where(a == 7, UNIFORM, 1.)
    pc = metropolis * np.where(a == 7, (1.+nbr)/5, 1.)
    stats = {}
    for label, p in (("uniform", pu), ("context", pc)):
        assert np.all((p > 0) & (p <= 1))
        residual = np.max(np.abs(np.log(p) - np.log(p[rev]) + z))
        assert residual <= 1e-12
        stats[label + "_max_log_ratio_residual"] = float(residual)

    actual = np.loadtxt(out / f"channels_{bath}.txt", dtype=np.float64)
    assert actual.shape == (len(a), 17), (bath, actual.shape, len(a))
    cols = (st["n"][src], st["mask"][src], a, ch["i"], ch["o"], st["n"][dst],
            st["mask"][dst], ch["ra"], ch["ri"], ch["ro"], q, de, dk, w, nbr, pu, pc)
    for j, expected in enumerate(cols):
        error = np.abs(actual[:, j] - expected)
        fail = ~(error <= (ATOL if j >= 15 else 0))
        if fail.any():
            r = int(fail.argmax())
            raise ValueError(f"bath {bath}, row {r+1}, column {j+1}: got {actual[r,j]}, expected {expected[r]}")
        if j >= 15:
            stats[("uniform" if j == 15 else "context") + "_max_native_error"] = float(error.max())
    np.savez_compressed(out / f"ref_{bath}.npz", src=src, dst=dst, a=a, q=q, de=de,
                        dk=dk, w=w, nbr=nbr, pu=pu, pc=pc, rev_i=rev)
    stats["native_rows_checked"] = len(actual)
    return stats


def main(out):
    if not __debug__:
        raise RuntimeError("Use a Python interpreter with assertions enabled")
    if not out.is_absolute() or not out.is_dir():
        raise ValueError("Use an existing absolute output path")
    st, ch = enumerate_lifted()
    d, rev, stats = audit_support(st, ch)
    stats["check_spec_sha256"] = sha256(BASE.read_bytes()).hexdigest()
    stats["uniform_c"] = UNIFORM
    stats["acceptance_atol"] = ATOL
    np.savez_compressed(out / "states.npz", **st)
    for bath in (0, 1):
        stats[("EQ", "DRIVE")[bath]] = audit_bath(out, bath, st, ch, d, rev)
    report = json.dumps(stats, indent=2, allow_nan=False)
    (out / "reference.json").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
