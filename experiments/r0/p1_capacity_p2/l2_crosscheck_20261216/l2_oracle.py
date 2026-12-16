#!/usr/bin/env python3
"""Independent, deterministic 2x2 P2 oracle and lossless per-key comparator.

No imported simulator, no dynamics, no RNG.  Draft 0.3 sections 2-6 and 8.
Local site admissibility is factorized at *fixed endpoint labels*. The legal
grid alphabet product then generates all microstates once, including states
with no exits. Proposed rewrites are checked against these local alphabets.
Little-endian ABI: state, target, key, inverse, q numerator, dE,dK,dM,dF,dW,
dA,dB, workEQ,workDR, slot6 sign, acceptEQ,acceptDR,pEQ,pDR.
"""
import argparse
import hashlib
import itertools
import json
import math
import platform
import sys
from pathlib import Path
import numpy as np
import zstandard as zstd

if not __debug__:
    raise RuntimeError("Run with assertions enabled, not python -O")

MODELS = {"A": (2, 3), "A2": (2, 2), "A3": (3, 3)}
D = 8 * 4 * 84 * 9
EDGE = [(0, 1, 0), (0, 2, 3), (1, 3, 3), (2, 3, 0)]
NB = [{} for _ in range(4)]
for b, (i, j, d) in enumerate(EDGE):
    NB[i][d] = (j, b)
    NB[j][d ^ 2] = (i, b)
BOUNDARY_OPTIONS = [1, 2, 3, 4, 9, 10]
INT_FIELDS = "x y key inverse q dE dK dM dF dW dA dB workEQ workDR sign".split()
FLOAT_FIELDS = "accEQ accDR pEQ pDR".split()
RECORD = np.dtype(list(zip(INT_FIELDS + FLOAT_FIELDS,
                          ["<u4"]*2 + ["<u2"]*3 + ["i1"]*10 + ["<f8"]*4)))
assert RECORD.itemsize == 56
BAD = np.uint32(0xffffffff)
LN2 = math.log(2.0)


def pack(i, slot, d=0, u=0):
    return (i << 11) | (slot << 8) | (d << 4) | u


def envelope():
    keys = []
    for i in range(4):
        for slot in range(8):
            dirs = {0: range(4), 1: range(4), 2: [0], 3: range(4),
                    4: range(7), 5: [4*f+v for f in range(4) for v in range(4) if f != v],
                    6: range(4), 7: [0]}[slot]
            for d in dirs:
                for u in range(9 if slot == 6 else 1):
                    keys.append((i, slot, d, u))
    packed = np.array([pack(*k) for k in keys], dtype="<u2")
    assert len(packed) == 276 and np.all(packed[1:] > packed[:-1])
    div = np.bincount([s for i, s, d, u in keys])
    assert np.all(D % (8 * div) == 0)
    weights = D // (8 * div)
    assert int(weights[7]) * 4 == D//8  # clock-only disabled slot
    weights[7] = 0
    assert weights.tolist() == [189,189,756,189,108,63,21,0]
    return keys, packed, weights.astype("<u2")


KEYS, PACKED, Q = envelope()


def prepare_grid_tables():
    """Full E and K at each 16-bit grid, never incremental neighborhood sums."""
    ids = np.arange(65536)
    s = np.array([(ids >> (4*i)) & 15 for i in range(4)], dtype=np.int16)
    mat, active = (s >= 1) & (s <= 8), (s >= 5) & (s <= 8)
    res = (s == 9) | (s == 10)
    e = (12*active - 4*(s == 10)).sum(axis=0)
    k = np.zeros_like(e)
    for i, j, d in EDGE:
        pair = mat[i] & mat[j]
        contact = pair & (((s[i]-1) % 4) != d) & (((s[j]-1) % 4) != (d ^ 2))
        k += contact
        e -= 3*pair + 13*contact + 12*(contact & active[i] & active[j])
        e -= 2*((mat[i] & res[j]) | (res[i] & mat[j]))
    counts = [c.sum(axis=0) for c in (mat, s == 9, s == 10, active)]
    table = np.column_stack([e, k] + counts).astype(np.int16)
    hist = np.bincount(k[(s <= 10).all(axis=0)]).tolist()
    assert hist == [4097, 5456, 3552, 1280, 256]
    return table


GRID = prepare_grid_tables()
LABELS = np.stack([(np.arange(65536, dtype=np.int32) >> (4*b)) & 15 for b in range(4)])
BONDS = np.count_nonzero(LABELS, axis=0).astype(np.int8)
MASKS = np.sum((LABELS > 0) * np.array([1, 2, 4, 8])[:, None], axis=0)


def alphabets(model):
    """allowed[i,s,h]: with edge nibbles h fixed, may cell i have value s?"""
    vp, va = MODELS[model]
    allowed = np.ones((4, 11, 65536), dtype=bool)
    for i in range(4):
        ends = []
        for d, (j, b) in NB[i].items():
            nib = LABELS[b]
            # -1 means no port requested.
            port = np.where(nib == 0, -1, (nib - 1)//3 if i < j else (nib - 1)%3)
            ends.append(port)
            for s in range(11):
                cap = vp if 1 <= s <= 4 else va if 5 <= s <= 8 else 0
                ok = (nib <= 9) & (port < cap) & ((nib == 0) | ((s-1) % 4 != d))
                allowed[i, s] &= ok
        p, q = ends
        allowed[i] &= (p < 0) | (p != q)
    return allowed


def state_set(model, allowed):
    """List by edge nibbles, then by sorted grid inside each block."""
    possible = np.flatnonzero(allowed.any(axis=1).all(axis=0))
    alph = (allowed.astype(np.uint16) * (1 << np.arange(11))[:, None]).sum(axis=1)
    cache, parts = {}, []
    for h in possible:
        signature = tuple(alph[:, h])
        if signature not in cache:
            g = np.zeros(1, dtype=np.uint32)
            for i in range(4):
                letters = np.flatnonzero(allowed[i, :, h]).astype(np.uint32)
                g = ((letters[:, None] << (4*i)) | g[None, :]).ravel()
            cache[signature] = g
        parts.append(cache[signature] | np.uint32(int(h) << 16))
    x = np.concatenate(parts).astype("<u4")
    assert np.all(x[1:] > x[:-1])
    # Independently group by (relation subset, grid) and check every fibre's
    # falling factorial, not just the sum over all 43,553 macro projections.
    tags = (MASKS[x >> 16] << 16) | (x & 65535)
    mult = np.bincount(tags)
    macros = np.flatnonzero(mult)
    assert len(macros) == 43553
    vp, va = MODELS[model]
    deg = np.zeros((4, len(macros)), dtype=int)
    for b, (i, j, _) in enumerate(EDGE):
        inc = (macros >> (16+b)) & 1
        deg[i] += inc
        deg[j] += inc
    expected = np.ones(len(macros), dtype=int)
    for i in range(4):
        s = (macros >> (4*i)) & 15
        cap = np.where(s <= 4, vp, va)
        assert np.all((deg[i] == 0) | ((s >= 1) & (s <= 8)))
        expected *= np.where(deg[i] >= 1, cap, 1)*np.where(deg[i] >= 2, cap-1, 1)
    assert np.array_equal(expected, mult[macros])
    return x


def successors(x, allowed):
    """Return every legal successor in source-major, packed-key-major order."""
    h = x >> 16
    n = len(x)
    s = np.stack([(x >> (4*i)) & 15 for i in range(4)])
    tgt = np.full((n, len(KEYS)), BAD, dtype=np.uint32)
    rev = np.broadcast_to(PACKED, tgt.shape).copy()
    for col, (i, slot, d, u) in enumerate(KEYS):
        a = s[i]
        P, A = (a >= 1) & (a <= 4), (a >= 5) & (a <= 8)
        if slot in (0, 3, 6):
            if d not in NB[i]:
                continue
            j, b = NB[i][d]
        if slot == 0:
            ok = (a != 0) & (s[j] == 0) & allowed[i, 0, h]
            y = x ^ (a << (4*i)) ^ (a << (4*j))
            rev[:, col] = pack(j, 0, d ^ 2)
        elif slot == 1:
            t = 1 + d + 4*A.astype(np.uint32)
            ok = (P | A) & (a != t) & allowed[i, t, h]
            y = x ^ ((a ^ t) << (4*i))
            rev[:, col] = pack(i, 1) | (((a + 3) % 4) << 4)
        elif slot in (2, 3):
            # 1..4 -> 5..8 and vice versa. Invalid letters in unused positions
            # still need an in-range lookup, hence a safe dummy 0.
            t = np.where(P, a + 4, np.where(A, a - np.uint32(4), 0))
            ok = (P | A) & allowed[i, t, h]
            y = x ^ ((a ^ t) << (4*i))
            if slot == 3:
                ok &= (P & (s[j] == 9)) | (A & (s[j] == 10))
                y ^= np.uint32((9 ^ 10) << (4*j))
        elif slot == 4:
            if d < 6:
                ok = a == 0
                y = x | np.uint32(BOUNDARY_OPTIONS[d] << (4*i))
                rev[:, col] = pack(i, 4, 6)
            else:
                ok = (P | (a == 9) | (a == 10)) & allowed[i, 0, h]
                y = x ^ (a << (4*i))
                rev[:, col] = pack(i, 4) | ((a - np.where(P, 1, 5).astype(np.uint32)) << 4)
        elif slot == 5:
            f, v = divmod(d, 4)
            if f not in NB[i] or v not in NB[i]:
                continue
            j, t = NB[i][f][0], NB[i][v][0]
            fw = P & (s[j] == 9) & (s[t] == 0) & allowed[i, 0, h]
            bw = (a == 10) & (s[j] == 0) & (s[t] >= 5) & (s[t] <= 8) & allowed[t, 0, h]
            ok = fw | bw
            p = np.where(fw, a, s[t] - np.uint32(4))
            y = x ^ ((p ^ 10) << (4*i)) ^ np.uint32(9 << (4*j)) ^ ((p + 4) << (4*t))
        elif slot == 6:
            code = 1 + (u if i < j else 3*(u % 3) + u//3)
            # XOR toggles a specific endpoint pair. A wrong occupied pair
            # must be rejected even if its XOR would form another valid label.
            before = LABELS[b, h]
            changed = h ^ np.uint32(code << (4*b))
            ok = (before == 0) | (before == code)
            ok &= allowed[i, a, changed] & allowed[j, s[j], changed]
            y = x ^ np.uint32(code << (16+4*b))
        else:
            continue
        tgt[ok, col] = y[ok]
    rows, cols = np.nonzero(tgt != BAD)
    return rows, cols, tgt[rows, cols], rev[rows, cols]


def records(x, allowed):
    rows, cols, y, rev = successors(x, allowed)
    r = np.empty(len(y), dtype=RECORD)
    orig = x[rows]
    r["x"], r["y"], r["key"], r["inverse"] = orig, y, PACKED[cols], rev
    slot = (PACKED[cols] >> 8) & 7
    r["q"] = Q[slot]
    delta = GRID[y & 65535] - GRID[orig & 65535]
    assert not np.any(orig == y) and np.all(np.abs(delta) < 128)
    for name, value in zip("dE dK dM dF dW dA".split(), delta.T):
        r[name] = value
    b0, b1 = BONDS[orig >> 16], BONDS[y >> 16]
    r["dB"] = b1-b0
    r["sign"] = np.where(slot == 6, np.where(b1 > b0, 1, -1), 0)
    assert np.array_equal(r["sign"], r["dB"])
    dE, dK, dM, dF, dW, dA = delta.T
    assert not np.any((slot != 4) & ((dM != 0) | (dF != -dW)))
    chem = (slot == 3) | (slot == 5)
    assert np.all((~chem) | ((dA == dW) & (abs(dA) == 1)))
    for bath, muF, muW in [("EQ", 6, 6), ("DR", 24, -12)]:
        work = np.where(slot == 4, -20*dM + muF*dF + muW*dW, 0)
        r["work"+bath] = work
        z = (dE-work)/20 + dK*LN2
        acc = np.exp(-np.maximum(0, z))
        r["acc"+bath] = acc
        r["p"+bath] = (r["q"] / D)*acc
    return rows, r


# Scalar libm on a small integer lattice, avoiding per-event Python calls.
# Independently monitor NumPy SIMD exp last-bit differences. No fit to observations.
ACC = np.array([[math.exp(-max(0.0, v/20 + k*LN2)) for k in range(-4, 5)]
                for v in range(-160, 161)])


def flatten(x, key):
    return (x.astype(np.uint64) << 16) | key


def scalar_check(r, stats):
    for b in ("EQ", "DR"):
        e = r["dE"].astype(np.int16) - r["work"+b]
        k = r["dK"]
        assert np.max(abs(e)) <= 160 and np.max(abs(k)) <= 4
        a = ACC[e+160, k+4]
        diff = np.abs(a - r["acc"+b])
        stats["simd_vs_scalar_count_"+b] += int(np.count_nonzero(diff))
        stats["simd_vs_scalar_max_"+b] = max(stats["simd_vs_scalar_max_"+b], float(diff.max()))
        assert np.max(diff) <= 2e-15
        r["acc"+b] = a
        r["p"+b] = r["q"]/D * a
        # By full-state inverse lookup below the reverse has opposite deltas,
        # same q and reversed boundary work. Recompute the log ratio per key.
        back = (r["q"]/D)*ACC[160-e, 4-k]
        residual = np.abs(np.log(r["p"+b]/back) + e/20 + k*LN2)
        stats["max_ldb_"+b] = max(stats["max_ldb_"+b], float(residual.max()))
        assert np.all(residual <= 1e-12)


def row_check(rows, r, n, stats):
    q = r["q"].astype(float)
    weights = np.bincount(rows, q, minlength=n)
    assert np.all(weights <= D)
    stats["max_q_num"] = max(stats["max_q_num"], int(weights.max()))
    stats["isolated"] += int(np.count_nonzero(weights == 0))
    for b in ("EQ", "DR"):
        leave = np.bincount(rows, r["p"+b], minlength=n)
        reject = np.bincount(rows, q*(1-r["acc"+b]), minlength=n)
        stay = (D - weights + reject)/D
        err = float(np.max(np.abs(stay + leave - 1)))
        assert err <= 1e-12 and np.all(stay >= 0)
        stats["max_row_"+b] = max(stats["max_row_"+b], err)
        stats["min_self_"+b] = min(stats["min_self_"+b], float(stay.min()))


def native_blocks(stream, max_sources):
    """Group native rows by Python state cut points, not by Python row counts."""
    tail = np.empty(0, RECORD)
    eof = False
    for limit in max_sources:
        batch = []
        while True:
            if not len(tail) and not eof:
                data = stream.read(65536 * RECORD.itemsize)
                if not data:
                    eof = True
                else:
                    tail = np.frombuffer(data, dtype=RECORD)
            if eof:
                break
            stop = np.searchsorted(tail["x"], limit, side="right")
            batch.append(tail[:stop])
            tail = tail[stop:]
            if len(tail):
                break
        yield np.concatenate(batch) if batch else np.empty(0, RECORD)
    if len(tail) or stream.read(1):
        raise ValueError("Extra native record(s) beyond last legal state")


def describe(rec):
    return {k: rec[k].item() for k in RECORD.names}


def compare(r, raw, stats, diff_file):
    """Exact integer/per-key match and absolute tolerance for each FP field.
    Emit every non-bitwise pair on a platform with different rounding.
    """
    if np.array_equal(r.view("u1"), raw.view("u1")):
        return
    p, n = (flatten(z["x"], z["key"]) for z in (r, raw))
    if not np.all(n[:-1] < n[1:]):
        raise ValueError("Native output unsorted or duplicate keys")
    common, pi, ni = np.intersect1d(p, n, assume_unique=True, return_indices=True)
    for lab, vals, idx in (("only_python", r, pi), ("only_native", raw, ni)):
        missing = np.ones(len(vals), dtype=bool)
        missing[idx] = False
        stats[lab] += int(missing.sum())
        for rec in vals[missing]:
            print(json.dumps({"cause": lab, "event": describe(rec)}), file=diff_file)
    a, b = r[pi], raw[ni]
    neq = np.zeros(len(common), dtype=bool)
    hard = np.zeros(len(common), dtype=bool)
    for f in INT_FIELDS + FLOAT_FIELDS:
        neq |= a[f] != b[f]
        if f in INT_FIELDS:
            hard |= a[f] != b[f]
        else:
            err = np.abs(a[f] - b[f])
            hard |= ~(err <= 2e-15)
            stats["max_native_abs_"+f] = max(stats["max_native_abs_"+f], float(err.max(initial=0)))
    stats["field_fail"] += int(hard.sum())
    stats["fp_tails"] += int(np.count_nonzero(neq & ~hard))
    for i in np.flatnonzero(neq):
        print(json.dumps({"cause": "field_mismatch" if hard[i] else "within_fp_tolerance",
                          "python": describe(a[i]), "native": describe(b[i])}), file=diff_file)


def check_inverse(source, reverse):
    """No probabilistic hashes: check the actual inverse value for every key."""
    p = np.frombuffer(source, dtype="<u8")
    n = np.frombuffer(reverse, dtype="<u8")
    assert len(p) == len(n) and np.all(p[:-1] < p[1:])
    for start in range(0, len(n), 262144):
        s = slice(start, start+262144)
        pos = np.searchsorted(p, n[s])
        assert np.all(pos < len(p))
        assert np.array_equal(p[pos], n[s]) and np.array_equal(n[pos], p[s])


def verify(model, native, out, block, emit):
    from contextlib import ExitStack
    allowed = alphabets(model)
    x = state_set(model, allowed)
    assert np.array_equal(x, np.fromfile(native / (model+".states"), dtype="<u4"))
    assert np.array_equal(PACKED, np.fromfile(native / (model+".keys"), dtype="<u2"))
    stats = dict(model=model, states=len(x), macro_fibres=43553, keys_per_source=len(KEYS),
                 proposal_labels=len(x)*len(KEYS), clock_slot7=len(x)*4, denominator=D,
                 max_q_num=0, isolated=0, birth=0, death=0, field_fail=0, fp_tails=0,
                 only_python=0, only_native=0, states_sha256=hashlib.sha256(x).hexdigest(),
                 envelope_sha256=hashlib.sha256(PACKED).hexdigest())
    for b in ("EQ", "DR"):
        for f in ("simd_vs_scalar_count_", "simd_vs_scalar_max_", "max_row_", "max_ldb_"):
            stats[f+b] = 0
        stats["min_self_"+b] = 1
    for f in FLOAT_FIELDS:
        stats["max_native_abs_"+f] = 0
    src, rev = bytearray(), bytearray()
    slot_counts = np.zeros(8, dtype=np.int64)
    sha, sha_native = hashlib.sha256(), hashlib.sha256()
    with ExitStack() as stack:
        incoming = stack.enter_context(zstd.open(native/(model+".records.zst"), "rb"))
        diffs = stack.enter_context((out/(model+".diff.jsonl")).open("w"))
        if emit:
            stream = stack.enter_context(zstd.open(out/(model+".python.records.zst"), "wb"))
            x.tofile(out/(model+".python.states"))
            PACKED.tofile(out/(model+".python.keys"))
        blocks = range(0, len(x), block)
        limits = (x[min(j+block, len(x))-1] for j in blocks)
        # strict=True advances native_blocks to its trailing-byte check.
        for start, raw in zip(blocks, native_blocks(incoming, limits), strict=True):
            sub = x[start:start+block]
            rows, r = records(sub, allowed)
            scalar_check(r, stats)
            row_check(rows, r, len(sub), stats)
            compare(r, raw, stats, diffs)
            src.extend(flatten(r["x"], r["key"]).astype("<u8", copy=False).tobytes())
            rev.extend(flatten(r["y"], r["inverse"]).astype("<u8", copy=False).tobytes())
            slot_counts += np.bincount((r["key"] >> 8) & 7, minlength=8)
            stats["birth"] += int(np.count_nonzero(r["dB"] == 1))
            stats["death"] += int(np.count_nonzero(r["dB"] == -1))
            sha.update(r)
            sha_native.update(raw)
            if emit:
                stream.write(r.tobytes())
    assert stats["birth"] == stats["death"] and stats["birth"]*2 == slot_counts[6]
    check_inverse(src, rev)
    stats["inverse_checks"] = len(src)//8
    stats["slots"] = slot_counts.tolist()
    stats["legal"] = int(slot_counts.sum())
    stats["illegal_or_disabled"] = len(x)*len(KEYS) - stats["legal"]
    stats["python_records_sha256"] = sha.hexdigest()
    stats["native_records_sha256"] = sha_native.hexdigest()
    stats["per_key"] = "FAIL" if any(stats[k] for k in ("only_native","only_python","field_fail")) else "PASS"
    return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--native", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=MODELS)
    ap.add_argument("--block", type=int, default=8192)
    ap.add_argument("--emit", action="store_true", help="Also save compressed Python records")
    args = ap.parse_args()
    if args.out.resolve() == args.native.resolve():
        raise ValueError("Use a different output directory")
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"Python {platform.python_version()}; numpy {np.__version__}; zstandard {zstd.__version__}")
    passed = True
    for m in args.models:
        result = verify(m, args.native, args.out, args.block, args.emit)
        output = json.dumps(result, sort_keys=True, indent=2, allow_nan=False)
        print(output, flush=True)
        (args.out/(m+".oracle.json")).write_text(output+"\n")
        passed &= result["per_key"] == "PASS"
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

