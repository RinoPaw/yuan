"""Static regression only. No draw, chain, release switch or trusted registry."""
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

REVIEW = ["METADATA_ONLY_REVIEW_REQUIRED"]
BASE, ALIAS = "toy-space", "alias-of-toy-space"
TOY = {BASE: ("A", 16, 0)}
SHA = "83b33607e4ec8ea59412f2e03a05f8c5b505f0001b313491bf37fccf39a9725f"


def guard(lint, plan, rows, mapping, bindings):
    """Closed fixtures: only signed offsets in a shared unit and width.
    mapping and bindings are external test doubles, not authentication.
    Unrecognized coordinates, missing/malformed records and exceptions stop review.
    """
    clean = deepcopy(rows)
    flags = set()
    try:
        for r in clean:
            if type(r["fixed_empty"]) is not bool:
                flags.add("TYPE_BOOL")
            for key in ("root_law_ref", "isolation_ref", "bath_ref", "stream_ref"):
                ref = r[key]
                if type(ref) is not str or not ref.strip():
                    flags.add("BAD_REF")
                elif ref != bindings.get(key):
                    flags.add("UNBOUND_REF")
            for key in ("root", "prefix", "bath", "other"):
                if type(r[key]) is not set or any(
                        type(t) is not str or not t.strip() for t in r[key]):
                    flags.add("BAD_ANCESTOR")
            norm = []
            for base, width, lo, hi in r["streams"]:
                if base not in mapping:
                    flags.add("UNMAPPED")
                    continue
                space, bits, offset = mapping[base]
                if (type(space) is not str or not space.strip()
                        or any(type(x) is not int for x in (bits, width, lo, hi, offset))
                        or width != bits or not 1 <= bits <= 4096
                        or not 0 <= lo < hi <= (1 << bits)
                        or not 0 <= lo + offset < hi + offset <= (1 << bits)):
                    flags.add("BAD_COORDINATES")
                    continue
                norm.append((space, bits, lo + offset, hi + offset))
            r["streams"] = norm
        return sorted(flags) if flags else lint(plan, clean)
    except (KeyError, TypeError, ValueError, OverflowError):
        return ["MALFORMED"]


def test(old, cases, lint, n):
    plan, data = old["replay"](cases, lint, n)
    bad, alias, clean = (data[s] for s in
                         ("ill-typed", "unresolved-alias", "latent-batch-law"))

    def check(rows, mapping=TOY, bindings=old["REFS"]):
        return guard(lint, plan, rows, mapping, bindings)

    assert check(bad) == ["BAD_REF", "TYPE_BOOL"]
    assert check(clean) == REVIEW
    copy = deepcopy(clean)
    copy[0]["root"] = {" "}
    assert old["toy_gate"](lint, plan, copy, old["BASE"]) == REVIEW
    assert check(copy) == ["BAD_ANCESTOR"]
    # A registered string outside an older toy ASCII whitelist.
    copy = deepcopy(clean)
    for r in copy:
        r["root_law_ref"] = "审计/根律"
    assert old["toy_gate"](lint, plan, copy, old["BASE"]) == ["BAD_REF"]
    assert check(copy) == ["UNBOUND_REF"]
    assert check(copy, bindings={**old["REFS"], "root_law_ref": "审计/根律"}) == REVIEW
    copy[0].pop("root")
    assert check(copy) == ["MALFORMED"]
    assert check(alias) == ["UNMAPPED"]
    assert check(alias, {**TOY, ALIAS: ("B", 16, 0)}) == REVIEW
    assert check(alias, {**TOY, ALIAS: ("A", 16, 0)}) == ["M5"]
    assert check(alias, {**TOY, ALIAS: ("A", 16, 1)}) == ["M5"]  # third mother
    assert check(alias, {**TOY, ALIAS: ("A", 17, 1)}) == ["BAD_COORDINATES"]
    for lo, hi, delta, naive, exact in [
            (7, 15, 1, ["M5"], REVIEW), (8, 16, -1, REVIEW, ["M5"])]:
        copy = deepcopy(alias)
        copy[1]["streams"] = [(ALIAS, 16, lo, hi)]
        assert check(copy, {**TOY, ALIAS: ("A", 16, 0)}) == naive
        assert check(copy, {**TOY, ALIAS: ("A", 16, delta)}) == exact
    print(n, "type/refs, ancestor, offsets, latent REVIEW: UNRESOLVED")

    # Independent tightness check: integer majorant and matching factorial moments.
    q = Q(29, 300)
    assert q + (1-q)*Q(1, 271) == Q(1, 10)
    law = ({0: Q(7621,33750), 3: Q(58,16875), 4: Q(8671,11250)} if n == 32
           else {0: Q(55327,300000), 4: Q(18473,60000), 5: Q(38077,75000)})
    assert sum(law.values()) == 1 and min(law.values()) >= 0
    assert sum(k*w for k,w in law.items()) == n*q
    assert sum(k*(k-1)*w for k,w in law.items()) == n*(n-1)*q*q
    a = min(k for k in law if k)
    majorant = [Q((k-a)*(k-a-1), a*(a+1)) for k in range(n+1)]
    assert all(x >= int(k == 0) for k,x in enumerate(majorant))
    assert sum(majorant[k]*w for k,w in law.items()) == law[0]
    assert (1-q)**n < Q(1, 25 if n == 32 else 50) < law[0]
    print(n, "pairwise sharp maximum", law[0], "at", q, "abstract law only")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (1, 4):
        raise SystemExit("no -O; optional paths: six_review_cases.py independence_cases.py mother_audit.py")
    root = Path(__file__).resolve().parent.parent
    base, src, audit = (map(Path, sys.argv[1:]) if len(sys.argv) == 4 else (
        root/"p2_exact_review_20261216"/"six_review_cases.py",
        root/"p2_first_hit_usage_20261216"/"independence_cases.py",
        root/"p2_evidence_route_20261216"/"mother_audit.py"))
    if sha256(base.read_bytes()).hexdigest() != SHA:
        raise SystemExit("review fixture script changed")
    old = run_path(str(base))
    cases = old["pinned"](src, old["OLD_CASES"])
    lint = old["pinned"](audit, cases["SHA"])["lint"]
    for n in (32, 39):
        test(old, cases, lint, n)
