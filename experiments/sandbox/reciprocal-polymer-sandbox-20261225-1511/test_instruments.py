"""B group deterministic fixtures, frozen before any core execution.
Explicit gate argument; never stochastic; stop if predecessor gate not authorized.
No runtime source modification, no seed generation, no historical file access.
See B_FROZEN_PREDICTIONS.md for independent expected values.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import math
import sys

from core import State, Event, enum, rate, bridge, apply, snapshot, validate

TOL = 1e-12
IDS = {"x": 0, "u": 1, "v": 2, "y": 3, "p": 0, "q": 1}
PERMS = tuple(p for p in itertools.permutations(range(4))
              if all(p[s ^ 1] == (p[s] ^ 1) for s in range(4)))


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def approx(actual, expected, label):
    check(math.isclose(actual, expected, rel_tol=TOL, abs_tol=TOL),
          f"{label}: actual={actual!r} expected={expected!r}")


def fixture(a=1, b=1, c=2, *, target=False, remote=2, swap=False, mapping=None):
    atoms = dict(IDS) if mapping is None else {i: mapping[s] for i, s in IDS.items()}
    edges = {("u", "q"): b, ("p", "v"): remote} if swap else {
        ("u", "v"): b, ("p", "q"): remote}
    if target:
        edges[("x", "y")] = 3
    contacts = {("u", "x"): (-a) % 4, ("v", "y"): c}
    return State(atoms=atoms, feed={}, fuels={"F": "F", "W": "W"}, fuel_feed={},
                 B=edges, C=contacts, capacity=8, fuel_capacity=2,
                 volume=1, fuel_volume=1, actuator=100)


def ev(kind, x="", y="", angle=0, fuel="", **kw):
    return Event(kind, x=x, y=y, angle=angle, fuel=fuel, **kw)


def act(state, event):
    ns, rec = apply(state, event, logging=True)
    check(rec["accepted"], f"rejected fixture event {event!r}: {rec!r}")
    return ns, rec


def g_value(state, x, y):
    ans = bridge(state, x, y)
    return 0 if ans is None else ans[-1]


def target_rate(state):
    return rate(state, ev("bond+", "x", "y", 3))


def c_gate():
    check(len(PERMS) == 8, "physical symmetry group must have 8 elements")
    base = fixture()
    baseline = {e: rate(base, e) for e in enum(base)}
    for p in PERMS:
        s = fixture(mapping=p)
        other = {e: rate(s, e) for e in enum(s)}
        check(other.keys() == baseline.keys(), f"physical symmetry channel set {p}")
        for e, q in baseline.items():
            approx(other[e], q, f"physical symmetry {p} {e}")
        check(g_value(s, "x", "y") == 1, f"physical symmetry g {p}")
    print(f"C1 all {len(PERMS)} physical permutations / {len(baseline)} channels each PASS")
    try:
        incompatible = fixture(mapping=(0, 2, 1, 3))
        validate(incompatible)
    except (ValueError, AssertionError):
        print("C1 non-automorphism with original contact edges rejected PASS")
    else:
        raise AssertionError("C1 non-automorphism preserves illegal contact state")
    n_align = 0
    for a, b, c in itertools.product(range(4), repeat=3):
        g = int((a+b+c) % 4 == 0)
        n_align += g
        s = fixture(a, b, c)
        prev = fixture(a, b, c, target=True)
        forward_b = ev("bond+", "x", "y", 3)
        forward_f = ev("fuel+", "x", "y", 3, "F")
        check(g_value(s, "x", "y") == g, f"held-out g {(a,b,c)}")
        approx(rate(s, forward_b), math.exp(g)/4, f"held-out thermal forward {(a,b,c)}")
        approx(rate(s, forward_f), math.exp(g)/4, f"held-out fuel forward {(a,b,c)}")
        approx(rate(prev, ev("bond-", "x", "y", 3)), math.exp(g-1)/4,
               f"held-out thermal reverse {(a,b,c)}")
        fuel_after, _ = act(s, forward_f)
        approx(rate(fuel_after, ev("fuel-", "x", "y", 3, "F")), math.exp(g-3)/4,
               f"held-out fuel reverse {(a,b,c)}")
        approx(target_rate(fixture(a, b, c, remote=3)), math.exp(g)/4,
               f"remote angle independence {(a,b,c)}")
    print(f"C2 64 frozen angle combinations with {n_align} aligned and four microchannels / remote perturbation PASS")
    twin = fixture(target=True)
    check(g_value(twin, "x", "y") == g_value(twin, "u", "v") == 1, "paper reciprocal witness")
    approx(rate(twin, ev("bond-", "x", "y", 3)), 0.25, "paper direction X")
    approx(rate(twin, ev("bond-", "u", "v", 1)), 0.25, "paper direction U")
    print("C2 paper dual witness PASS (only universal template kinetics)")
    shuffled = fixture(swap=True)
    check(shuffled.atoms == base.atoms and len(shuffled.B) == len(base.B)
          and shuffled.C == base.C, "topological control same composition and edges count")
    check(g_value(shuffled, "x", "y") == 0, "topological control g")
    approx(target_rate(shuffled), 0.25, "topological control target")
    print("C2 matched port rewiring removes bridge / rate falls to baseline PASS")
    print("C deterministic implementation fixtures PASS; no discovery roots, original-history holdout or net functional effect established.")
    return 0


def d_gate():
    orig = fixture()
    truth, rt = act(orig, ev("clamp", "u", "v", 1, t=0, hold=5))
    sham, rs = act(orig, ev("clamp", "p", "q", 1, t=0, hold=5))
    for other in (truth, sham):
        check(other.atoms == orig.atoms and other.fuels == orig.fuels
              and other.slots == orig.slots and other.feed == orig.feed
              and other.C == orig.C and other.B.keys() == orig.B.keys(),
              "material, slots, binding and fuel must be preserved")
    check(truth.B[("u","v")] == 2 and sham.B[("p","q")] == 3, "same angular intervention")
    check(truth.actuator == sham.actuator and truth.heat == sham.heat,
          "matched true and sham cost and heat")
    check(rt["work_external_spent"] == rs["work_external_spent"], "same recorded work")
    check(g_value(truth, "x", "y") == 0 and g_value(sham, "x", "y") == 1,
          "instant true/sham g")
    approx(target_rate(truth), 0.25, "instant true rate")
    approx(target_rate(sham), math.e/4, "instant sham rate")
    print(f"D instant true/sham: q={target_rate(truth):.12g}/{target_rate(sham):.12g}; work={rt['work_external_spent']}/{rs['work_external_spent']} PASS")
    # Frozen attack: old δ can still rotate at a time strictly inside the clamp hold.
    candidates = [e for e in enum(truth) if e.kind == "rotC" and
                  e.x == "v" and e.y == "y" and e.angle == -1]
    check(len(candidates) == 1, "legal old contact rotation absent; differs from 1431 law")
    rotation = ev("rotC", "v", "y", -1, t=1)
    bypass, rb = act(truth, rotation)
    check(("u", "v") in bypass.clamps and bypass.B == truth.B
          and bypass.atoms == truth.atoms and bypass.slots == truth.slots,
          "old bridge clamp should still hold during bypass")
    check(bypass.C[("v","y")] == 1, "old card angle 2->1")
    check(g_value(bypass, "x", "y") == 1, "predicted legal old-bridge bypass")
    approx(target_rate(bypass), math.e/4, "bypass recovers original risk")
    print(f"D frozen old-material counterexample: clamp={bypass.clamps!r}, B={bypass.B!r}, C={bypass.C!r}; q={target_rate(truth):.12g}->{target_rate(bypass):.12g}")
    print("D NO-GO: a permitted rotation of the same old contact restores original target risk during hold; no new atoms/structure or actual turnover.")
    print("No sustained-loss claim, no explicit probability estimate, no following E/F execution.")
    return 20


def source_setup():
    return State(atoms={"old0":0,"old1":1,"old2":2,"old3":3},
                 feed={"x":0,"u":1,"v":2,"y":3}, fuels={}, fuel_feed={},
                 capacity=8, fuel_capacity=1, volume=1, fuel_volume=1, actuator=100)


def sequence(ext=False, keep_old=False):
    s0 = source_setup()
    s = s0
    rr = []
    def step(e):
        nonlocal s
        s, rec = act(s, e)
        rr.append(rec)
    for old in list(s0.atoms):
        if keep_old and old == "old3":
            continue
        step(ev("exit", slot=s.slots.index(old), t=1))
    for atom in ("x","u","v","y"):
        step(ev("fab_enter" if ext else "enter", x=atom, t=2))
    if ext:
        step(ev("fab_bond", "u", "v", 1, t=3))
        step(ev("fab_bond", "x", "y", 3, t=3))
        step(ev("fab_contact", "u", "x", 3, t=3))
        step(ev("fab_contact", "v", "y", 2, t=3))
        step(ev("fab_in", ids=("x","u","v","y"), t=4))
    else:
        step(ev("contact+", "u", "x", 3, t=3))
        step(ev("contact+", "v", "y", 2, t=3))
        step(ev("bond+", "u", "v", 1, t=3))
        step(ev("bond+", "x", "y", 3, t=3))
    return s0, rr, s


def source_necessary(initial, records, final):
    # Independent judgment from actual partitions, actual graph change and snapshot coverage;
    # no use of an arm label, source tag, or core.audit.
    prior = snapshot(initial)
    old = set(prior["atoms"])
    raw, exited, completed, internal_b = set(), set(), set(), set()
    expected = 0
    for rec in records:
        expected += 1
        if rec["seq"] != expected or rec["before"] != prior:
            return False, "coverage/order mismatch"
        bef, aft = rec["before"], rec["after"]
        if not rec["accepted"]:
            return False, "unexpected rejection in deterministic fixture"
        inc = set(aft["atoms"]) - set(bef["atoms"])
        dec = set(bef["atoms"]) - set(aft["atoms"])
        if not dec <= set(aft["out"]):
            return False, "disappearance without out partition"
        exited |= dec
        # Inspect real preceding physical pools; do not trust kind or origin labels alone.
        for v in inc:
            if v in bef["feed"] and v not in aft["feed"]:
                raw.add(v)
            elif v in bef["fab"] and v not in aft["fab"]:
                completed.add(v)
            else:
                return False, "unaccounted source"
        for edge in set(aft["B"]) - set(bef["B"]):
            if set(edge) <= set(bef["atoms"]):
                internal_b.add(edge)
        prior = aft
    if prior != snapshot(final):
        return False, "final snapshot inconsistent"
    support = {"x","u","v","y"}
    if not old <= exited or old & set(prior["atoms"]):
        return False, "old material remains"
    if completed:
        return False, "completed external transfer"
    if not support <= raw or not set(prior["B"]) <= internal_b:
        return False, "support not reconstructed from internal transitions"
    return True, "material/source necessary condition only"


def e_gate():
    # This gate must not execute after a D failure. Only retained fixtures.
    for what, ext, old, exp in (("internal", False, False, True),
                                  ("old remains", False, True, False),
                                  ("external", True, False, False)):
        i, rr, f = sequence(ext=ext, keep_old=old)
        ok, reason = source_necessary(i, rr, f)
        check(ok == exp, f"E provenance {what}, {reason}")
        print(f"E {what}: accepted={ok}, {reason}")
        if what == "internal":
            for bad in (rr[:1]+rr[2:], list(reversed(rr))):
                ok, reason = source_necessary(i, bad, f)
                check(not ok, "missing/reordered source log should reject")
                print(f"E tamper: accepted={ok}, {reason}")
    print("E deterministic source necessary conditions only; no causal turnover or function asserted.")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gate", choices=("C", "D", "E"))
    args = parser.parse_args()
    return {"C":c_gate,"D":d_gate,"E":e_gate}[args.gate]()


if __name__ == "__main__":
    sys.exit(main())
