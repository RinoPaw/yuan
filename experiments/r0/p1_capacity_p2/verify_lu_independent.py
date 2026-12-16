"""Check retained A/EQ packages against e70c926. Static, stdlib only; never execute archive code."""
import ast
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from struct import unpack
from sys import argv
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Do not disable assertions")
p2, original, derived = map(Path, argv[1:])


def H(b):
    return sha256(b).hexdigest()


def strict_rows(b):
    rows = [line.split("  ", 1) for line in b.decode().splitlines()]
    mapping = {name: digest for digest, name in rows}
    assert len(mapping) == len(rows)
    return mapping


def package(path, outer, n):
    data = path.read_bytes()
    assert H(data) == outer
    with ZipFile(BytesIO(data)) as z:
        names = z.namelist()
        assert len(names) == len(set(names)) == n + 1
        entries = strict_rows(z.read("SHA256SUMS"))
        assert set(names) == {"SHA256SUMS", *entries}
        files = {name: z.read(name) for name in entries}
        assert {name: H(b) for name, b in files.items()} == entries
    print("ZIP", outer, "members", n, "outer/CRC/SHA/sets OK")
    return files


prefix = "eq_lu_candidate_20261216/"
anchor = (p2 / "P2_HOLD_1044_SHA256SUMS").read_bytes()
assert H(anchor) == "764300012e48a76cb6518cee561c8ab369213a313f2201efb2afad992e62355d"
pins = strict_rows(anchor)
git = {name[len(prefix):]: (p2 / name).read_bytes() for name in pins if name.startswith(prefix)}
assert set(git) == {"README.md", "PROPOSAL.md", "pair.json", "pair_lu.py"}
assert all(pins[prefix + name] == H(b) for name, b in git.items())
assert H((p2 / "PROTOCOL.md").read_bytes()) == "e6dde4e773b8af5a9c0af8a06c5973438c78088214fd346ac30aed41e7026833"
report = json.loads(git["pair.json"])
orig = package(original, report["raw_sha256"], 37)
pack = package(derived, "cbb84088876c6734b2e90465e1ed1b17ff725ac9e11604d61128e5958ea059ba", 8)
assert H(derived.read_bytes()).encode() in git["README.md"]
assert (p2 / "PROTOCOL.md").read_bytes() != orig["PROTOCOL.md"]
for key in ("pair.json", "pair_lu.py"):
    assert pack[key] == git[key]
    print(key, H(pack[key]), "byte-identical")
for group, n in (("paired_sha256", 6), ("unpaired_sha256", 3), ("context_only_sha256", 5)):
    items = report[group]
    assert len(items) == n and all(H(orig[key]) == value for key, value in items.items())
    for key in items:
        if group == "paired_sha256":
            assert pack["raw/" + key] == orig[key]
        else:
            assert "raw/" + key not in pack
    print(group, n, "OK")
assert set(pack) == {"pair.json", "pair_lu.py"} | {"raw/" + k for k in report["paired_sha256"]}


def read_eq(name):
    [record] = [line[5:] for line in orig[name].splitlines() if line.startswith(b"EQ 0 {")]
    return json.loads(record)


first, retry = map(read_eq, ["solve0.log", "solve0_retry.log"])
assert retry == json.loads(orig["0.result.json"])["EQ"]
assert len(orig["solve0.log"]) == 1259 and b"EQ CG converged" in orig["solve0_retry.log"]
assert len(first) == len(report["rows"]) == 27 and set(first) == set(retry) == {r[0] for r in report["rows"]}
for key, dep, calc, init, cg, matches, same in report["rows"]:
    assert first[key] == init == calc and retry[key] == cg and matches
    assert (init != cg) == dep and same == (not dep)
assert sum(first[k] != retry[k] for k in first) == 15
old = json.loads(orig["0.supplement.json"])
assert len(old) == len(report["supplement_rows"]) == 3 and set(old) == {r[0] for r in report["supplement_rows"]}
for k, dep, derived_now, unpaired, same in report["supplement_rows"]:
    assert old[k] == unpaired and (unpaired != derived_now) == dep == (k == "grid_L1") and dep != same
print("27 fields bound to initial log, 15 differ from retry; sole supplement mismatch grid_L1")

# No solver, snapshot iterates, NumPy or BLAS. Parse the fixed binary64 format explicitly.
raw = pack["raw/0.eq.npy"]
assert raw[:8] == b"\x93NUMPY\x01\x00"
off = 10 + int.from_bytes(raw[8:10], "little")
assert ast.literal_eval(raw[10:off].decode("ascii")) == {
    "descr": "<f8", "fortran_order": False, "shape": (15284,)}
x = list(map(D.from_float, unpack("<15284d", raw[off:])))
assert min(x) > 0


def rows(suffix):
    for line in pack["raw/0." + suffix].splitlines():
        yield tuple(map(int, line.split()))


with localcontext() as ctx:
    ctx.prec = 75
    mult, energy, weights = {}, {}, {}
    # Per-state Gibbs weights, normalized by summing over orbits, not a macro table.
    for a, m, E, K, M, F, W, A, B in rows("states"):
        assert a == len(mult) and m > 0
        mult[a] = m
        energy[a] = (E, K, M, F, W, A, B)
        weights[a] = (D(-E - 20*M + 6*F + 6*W)/20).exp() / (2 ** K)
    assert len(mult) == len(x) and sum(mult.values()) == 679127
    Z = sum(weights[i]*m for i, m in mult.items())
    assert abs(sum(x)-1) < D("1e-12")
    delta = {i: x[i]/m - weights[i]/Z for i, m in mult.items()}
    streams, intersections = Counter(), Counter()
    macro, grid = defaultdict(D), defaultdict(D)
    labels = {b: (g, tuple(v)) for b, g, *v in rows("macro")}
    for i, b, c in rows("projection"):
        assert c > 0 and labels[b][1] == energy[i]
        streams[i] += c
        intersections[b] += c
        macro[b] += c * delta[i]
        grid[b//16] += c * delta[i]
    assert streams == mult and intersections == {b: z[0] for b, z in labels.items()}
    assert len(macro) == 43553 and len(grid) == 14641
    distances = {}
    for k, bins in (("macro_L1", macro), ("grid_L1", grid)):
        val = sum(map(abs, bins.values()))
        lo, hi = map(D, report["ideal_gibbs_outward_intervals"][k])
        assert lo <= val <= hi
        print(k, format(val, ".30E"), "inside archived rational interval")
        distances[k] = val
    assert D.from_float(old["grid_L1"]) < distances["grid_L1"] <= distances["macro_L1"]
    print("old_grid_L1", old["grid_L1"], "not the present ideal projection; no writer ID")
    # Validate the specific saved-mass witness; this is not a new threshold.
    i, j, slot, q = report["saved_mass_DB_diagnostic_only"]["orbit_pair_slot_q"]
    assert (i, j, slot, q) == (1774, 10019, 4, 108) and (i, j, slot, q) in rows("events")
    witness = abs((x[i]*mult[j]*weights[j]/(x[j]*mult[i]*weights[i])).ln())
    assert witness > D("1e-12")
    print("one saved-mass log discrepancy", i, j, format(witness, ".24E"), "FLAG")
print("Audit only. Historical mixed record remains unsigned; no solver identity inferred.")
