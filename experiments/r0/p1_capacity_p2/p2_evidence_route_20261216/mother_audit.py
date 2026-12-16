"""Static necessary checks only. No engine, RNG, keys, trajectories or execution switches."""
from fractions import Fraction as Q
from math import comb


def exact():
    # Recompute all four masses for two specified bits under uniform placement.
    n = 32
    law = {0: Q(27, 125), 4: Q(90, 125), 5: Q(8, 125)}
    assert sum(law.values()) == 1
    assert all(Q((s-4)*(s-5), 20) >= int(s == 0) for s in range(n+1))
    pair = {}
    for b, c in [(0,0), (0,1), (1,0), (1,1)]:
        pair[b,c] = sum(p*Q(comb(n-2, s-b-c), comb(n, s))
                        for s, p in law.items() if 0 <= s-b-c <= n-2)
    assert list(pair.values()) == [Q(k,100) for k in (81,9,9,1)]
    m = n*Q(1,10)
    v = n*(n-1)*Q(1,100)
    assert (v-8*m+20)/20 == law[0]
    print("pair 00,01,10,11:", *(str(p) for p in pair.values()))
    print("max-zero", law[0], "iid-zero", float(Q(9,10)**n),
          "common-bath-zero", float((1+Q(4,5)**n)/2))


def lint(plan, rows):
    """One bath; normalized abstract records. Caller supplies the externally fixed ID list."""
    n = len(plan)
    errors = set()
    if n not in (32,39) or len(set(plan)) != n or [r["id"] for r in rows] != list(plan):
        errors.add("M0")
    observed = set()
    spans = {}
    for r in rows:
        if not r["root_law_ref"]:
            errors.add("M1")
        for name in ("root", "prefix", "bath", "other"):
            refs = r[name]  # sets of ALL primitive random draw IDs, not seed hashes
            if not isinstance(refs, set) or not all(isinstance(x,str) and x for x in refs):
                raise ValueError("invalid ancestry")
        if not r["root"] or not r["isolation_ref"]:
            errors.add("M1")
        if r["prefix"] or not r["fixed_empty"]:
            errors.add("M2")   # S1 starts at the fixed empty state, no burn-in
        if not r["bath_ref"] or not r["bath"] <= r["root"]:
            errors.add("M3")
        if not r["other"] <= r["root"]:
            errors.add("M1")
        ancestors = r["root"] | r["prefix"] | r["bath"] | r["other"]
        if observed & ancestors:
            errors.add("M4")
        observed.update(ancestors)
        if not r["streams"] or not r["stream_ref"]:
            errors.add("M5")
        for base, bits, lo, hi in r["streams"]:
            if not base or any(type(x) is not int for x in (bits,lo,hi)) or not (
                    1 <= bits <= 4096 and 0 <= lo < hi <= (1 << bits)):
                errors.add("M5")
                continue
            spans.setdefault(base, []).append((lo,hi,bits))
    for group in spans.values():
        group.sort()
        if len({t[2] for t in group}) != 1 or any(
                a[1] > b[0] for a,b in zip(group, group[1:])):
            errors.add("M5")
    return sorted(errors) or ["METADATA_ONLY_REVIEW_REQUIRED"]


def selftest():
    from copy import deepcopy
    for n in (32,39):
        ids = tuple("label"+str(i) for i in range(n))
        # Symbolic fixtures only. No assignment of actual roots, counters or seeds.
        rows = [dict(id=i, root_law_ref="stub", isolation_ref="stub", root={i},
                     prefix=set(), fixed_empty=True, bath_ref="stub", bath=set(),
                     other=set(), stream_ref="stub", streams=[("toy",8,j,j+1)])
                for j,i in enumerate(ids)]
        assert lint(ids,rows) == ["METADATA_ONLY_REVIEW_REQUIRED"]
        assert "M0" in lint(ids, rows[1:])
        for code, mutation in [
            ("M0",dict(id=ids[0])), ("M1",dict(root_law_ref="")),
            ("M2",dict(prefix={"fork"})), ("M3",dict(bath={"shared"})),
            ("M4",dict(root={ids[0]})), ("M5",dict(streams=[("toy",8,0,1)])),
            ("M5",dict(streams=[("toy",8,255,257)]))]:
            bad = deepcopy(rows)
            bad[1].update(mutation)
            assert code in lint(ids,bad)
        print("symbolic fixtures", n, "valid-shape=review-only; rejected 8/8")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required: do not use -O")
    exact()
    selftest()
