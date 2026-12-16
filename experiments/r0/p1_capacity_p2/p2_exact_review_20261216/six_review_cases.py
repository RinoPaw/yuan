"""Offline negative tests only; no real IDs, random draws, chains or new rules."""
from contextlib import redirect_stdout
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from math import comb
from pathlib import Path
import re
import runpy
import sys

OLD_CASES = "5e54201d3f3f744bbad17ead45e3a3140cde45a1ad7304488e993dca22cf85eb"
REVIEW = ["METADATA_ONLY_REVIEW_REQUIRED"]
NAMES = {"unresolved-alias", "ill-typed", "latent-batch-law"}
REFS = dict(root_law_ref="toy-law", isolation_ref="toy-scope",
            bath_ref="toy-constant", stream_ref="toy-map")
BASE = {"toy-space": "canonical-space"}


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit("audit input changed: " + str(path))
    return runpy.run_path(str(path))


def replay(cases, lint, n):
    """Capture precisely the older fixtures, not six freshly relabelled examples."""
    seen = []

    def tap(plan, rows):
        result = lint(plan, rows)
        seen.append((plan, deepcopy(rows), result))
        return result

    out = StringIO()
    with redirect_stdout(out):
        cases["checks"](tap, n)
    lines = out.getvalue().splitlines()
    assert len(lines) == 8 and len(seen) == 9 and seen[0][2] == REVIEW
    silent = {}
    for line, (plan, rows, result) in zip(lines, seen[1:]):
        count, name, codes, state = line.split()
        assert (count, codes, state) == (str(n), ",".join(result), "UNRESOLVED")
        if result == REVIEW:
            silent[name] = rows
        assert plan == seen[0][0]
    assert set(silent) == NAMES and silent["latent-batch-law"] == seen[0][1]
    return seen[0][0], silent


def toy_gate(lint, plan, rows, base_map):
    """Two targeted guards for these fixtures; external references/maps are mocks."""
    rows = deepcopy(rows)
    problems = set()
    for r in rows:
        if type(r["fixed_empty"]) is not bool:
            problems.add("TYPE_BOOL")
        for name, expected in REFS.items():
            ref = r[name]
            if type(ref) is not str or not re.fullmatch(r"[A-Za-z0-9_.:/-]+", ref):
                problems.add("BAD_REF")
            elif ref != expected:
                problems.add("UNBOUND_REF")
        normalized = []
        for base, bits, lo, hi in r["streams"]:
            if base not in base_map:
                problems.add("UNMAPPED")
            else:
                normalized.append((base_map[base], bits, lo, hi))
        r["streams"] = normalized
    return sorted(problems) if problems else lint(plan, rows)


def audit(cases, lint, n):
    plan, rows = replay(cases, lint, n)
    alias = rows["unresolved-alias"]
    assert toy_gate(lint, plan, alias, BASE) == ["UNMAPPED"]
    same = {**BASE, "alias-of-toy-space": "canonical-space"}
    other = {**BASE, "alias-of-toy-space": "another-space"}
    assert toy_gate(lint, plan, alias, same) == ["M5"]
    assert toy_gate(lint, plan, alias, other) == REVIEW
    bad = rows["ill-typed"]
    assert toy_gate(lint, plan, bad, BASE) == ["BAD_REF", "TYPE_BOOL"]
    for fix, expected in [({"fixed_empty": True}, "BAD_REF"),
                          ({"root_law_ref": "toy-law"}, "TYPE_BOOL"),
                          ({"root_law_ref": "toy-law", "fixed_empty": False}, "M2"),
                          ({"root_law_ref": "unknown", "fixed_empty": True}, "UNBOUND_REF")]:
        copy = deepcopy(bad)
        copy[0].update(fix)
        assert toy_gate(lint, plan, copy, BASE) == [expected]
    assert toy_gate(lint, plan, rows["latent-batch-law"], BASE) == REVIEW
    print(n, "old 5 flagged + 3 review; alias UNMAPPED/same:M5/distinct:REVIEW;"
          " schema BAD_REF+TYPE_BOOL; latent REVIEW; all UNRESOLVED")


def extremum(n, q, expected):
    """Uniform subset conditional on count; no sampling or W evaluation."""
    m, v = n*q, n*(n-1)*q*q
    a = 1 + int((n-1)*q)
    wa, wb = (a*m-v)/a, (v-(a-1)*m)/(a+1)
    law = {0: 1-wa-wb, a: wa, a+1: wb}
    assert 2 <= a < n and min(law.values()) >= 0 and sum(law.values()) == 1
    assert all(Q((x-a)*(x-a-1), a*(a+1)) >= int(x == 0) for x in range(n+1))
    assert law[0] == (v-2*a*m+a*(a+1))/(a*(a+1)) == expected
    for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        mass = sum(pk*Q(comb(n-2, k-i-j), comb(n, k)) for k, pk in law.items()
                   if 0 <= k-i-j <= n-2)
        assert mass == q**(i+j)*(1-q)**(2-i-j)
    print(n, "q", q, "P(X=k)", " ".join(f"{k}:{pk}" for k, pk in law.items()),
          "iid-zero %.10f" % float((1-q)**n))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (1, 3):
        raise SystemExit("no -O; optional arguments: independence_cases.py mother_audit.py")
    root = Path(__file__).resolve().parent.parent
    src, old = (map(Path, sys.argv[1:]) if len(sys.argv) == 3 else
                (root/"p2_first_hit_usage_20261216"/"independence_cases.py",
                 root/"p2_evidence_route_20261216"/"mother_audit.py"))
    cases = pinned(src, OLD_CASES)
    lint = pinned(old, cases["SHA"])["lint"]
    for n, at_10, at_boundary in [(32, Q(27, 125), Q(7621, 33750)),
                                   (39, Q(181, 1000), Q(55327, 300000))]:
        audit(cases, lint, n)
        extremum(n, Q(1, 10), at_10)
        extremum(n, Q(29, 300), at_boundary)
