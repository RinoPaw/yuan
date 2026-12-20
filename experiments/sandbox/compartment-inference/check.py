"""Check 1601 C aggregates and an exact, deliberately planted readout example."""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
import json
from math import isclose
from pathlib import Path
from statistics import mean

N, HALF, STEPS = 24, 12, 192
PAIRS = list(permutations(range(N), 2))
D = len(PAIRS)


def check_archive():
    archive = Path(__file__).resolve().parents[1] / "digital-compartments-1601" / "paired.json"
    data = json.loads(archive.read_text(encoding="utf-8"))
    rows = data["paired_records"]
    assert len(rows) == 16
    values = defaultdict(list)
    for row in rows:
        c = row["C"]
        for arm in "CSGPF":
            r = row[arm]
            assert isclose(r["own0"] - r["own8"], r["gabs"], abs_tol=1e-12)
            assert isclose(r["spec8"] - r["spec0"], r["gspec"], abs_tol=1e-12)
            if arm != "C":
                values["C-" + arm].append(c["gspec"] - r["gspec"])
        values["abs"].append(c["gabs"])
        values["specific"].append(c["gspec"])
    assert values.keys() == data["gates"].keys()
    for name, gains in sorted(values.items()):
        gate = data["gates"][name]
        wins = sum(x > 0 for x in gains)
        passed = mean(gains) >= 0.01 and wins >= 13
        assert isclose(mean(gains), gate["mean"], abs_tol=1e-12)
        assert wins == gate["positive"] and passed == gate["pass_gate"]
        print(f"{name}: {mean(gains):+.9f} {wins}/16 pass={passed}")
    print(f"other distance reduction: {mean(values['abs']) - mean(values['specific']):+.9f}")
    for arm in "SGPF":
        diffs = [sum(r[arm][key] != r["C"][key] for r in rows) for key in ("own0", "spec0")]
        print(f"{arm} vs C, different own0/spec0 counts: {diffs}")


def gain(mode):
    # k slots have the parent color. All initial colored witnesses remain colored.
    mass = {HALF: 1}
    denom = 1
    for _ in range(STEPS):
        nxt = defaultdict(int)
        for k, weight in mass.items():
            valid = {"live": k, "frozen": HALF, "off": 0}[mode]
            ways = (N - k) * valid
            assert 0 <= ways <= D
            nxt[k] += weight * (D - ways)
            if ways:
                nxt[k + 1] += weight * ways
        mass = nxt
        denom *= D
        assert sum(mass.values()) == denom and HALF <= min(mass) <= max(mass) <= N
    # Of seven decoys, three match the parent and four have the opposite color.
    return Fraction(4 * sum((k - HALF) * w for k, w in mass.items()), 7 * N * denom)


def write(target, witness):
    return witness if target == 2 and witness in (0, 1) else target


def two_draws(color, live):
    initial = [color] * HALF + [2] * HALF
    effects = 0
    for i, j in PAIRS:
        state = initial.copy()
        state[i] = write(initial[i], initial[j])
        reads = state if live else initial
        for t, w in PAIRS:
            # Same second target, mask only the first write's contribution as witness.
            effects += write(state[t], reads[w]) != write(state[t], initial[w])
    return Fraction(effects, D**2)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to keep verification enabled")
    check_archive()
    frozen = Fraction(2, 7) * (1 - Fraction(D - HALF, D)**STEPS)
    assert gain("off") == 0 and gain("frozen") == frozen > 0
    for mode in ("off", "frozen", "live"):
        print(f"{mode} specificity gain: {float(gain(mode)):.9f}")
    direct = Fraction(HALF**2 * (HALF - 1), D**2)
    for color, live in product((0, 1), (False, True)):
        p = two_draws(color, live)
        assert p == (direct if live else 0)
        print(f"color={color} live={live} direct effect: {p} ({float(p):.9f})")
