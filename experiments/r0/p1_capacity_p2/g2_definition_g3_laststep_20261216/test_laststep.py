"""Timed G3 paper traces; no simulator, filesystem I/O, seeds or randomness."""
from dataclasses import dataclass, replace
from fractions import Fraction
import unittest

ARMS = tuple((int(a), int(b)) for a, b in ("00", "01", "10", "11"))
X0, X1, Y1 = "old-x/x*#0", "fresh-x/x*#1", "y/y*#1"
S, OTHER = "directed-s", "independent-native"
PROCESS = "downstream-other"


@dataclass(frozen=True)
class Ticket:
    scope: tuple
    tick: int
    kind: str
    aspect: str
    sources: tuple = ()
    reason: str = ""


def paper(model, y, s, mother="m"):
    """Create ordered record literals according to a paper truth table."""
    scope = (mother, (y, s), "unbroken-segment")
    def ev(t, k, a, src=(), reason=""):
        return Ticket(scope, t, k, a, src, reason)
    rows = [ev(1, "born", Y1, (X0,)), ev(3, "lost", X0)]
    if model == "joint" and y and s:
        rows.append(ev(4, "born", X1, (Y1, S)))
    if model in ("Y-only", "redundant") and y:
        rows.append(ev(4, "born", X1, (Y1,)))
    if model in ("S-only", "redundant") and s:
        if any(r.kind == "born" and r.aspect == X1 for r in rows):
            rows.append(ev(6, "blocked", X1, (S,), "aspect-already-present"))
        else:
            rows.append(ev(6, "born", X1, (S,)))
    if model == "unrelated":
        rows.append(ev(5, "born", X1, (OTHER,)))
    if any(r.kind == "born" and r.aspect == X1 for r in rows):
        rows.append(ev(8, "use", X1, (X1, PROCESS)))
    return rows


def audit(rows, complete=True, matched=True):
    """Conservative fixture statuses, not a scientific claim about real data."""
    if not matched:
        return "BLOCKED"
    birth = next((t for t in rows if t.kind == "born" and t.aspect == X1), None)
    use = next((t for t in rows if t.kind == "use" and t.aspect == X1), None)
    if birth is not None and use is not None:
        if birth.scope != use.scope or birth.tick >= use.tick:
            return "REJECT_LINK"
    if not complete:
        return "UNKNOWN"
    if birth is None:
        return "UNKNOWN" if use is not None else "NO_BIRTH_IN_FIXTURE"
    if use is None or use.sources != (X1, PROCESS):
        return "UNKNOWN"
    if birth.sources == (S,):
        return "EXTERNAL"
    if birth.sources == (Y1, S):
        return "JOINT_LAST_EVENT_LOGGED"
    if birth.sources == (OTHER,):
        return "THIRD_ROUTE"
    if birth.sources == (Y1,):
        ybirth = next((t for t in rows if t.kind == "born" and t.aspect == Y1), None)
        q = next((t for t in rows if t.kind == "lost" and t.aspect == X0), None)
        if ybirth is None or q is None:
            return "UNKNOWN"
        if not (ybirth.scope == q.scope == birth.scope and
                ybirth.tick < q.tick < birth.tick and ybirth.sources == (X0,)):
            return "REJECT_LINK"
        if any(t.scope == birth.scope and t.kind == "lost" and t.aspect == Y1
               and ybirth.tick < t.tick < birth.tick for t in rows):
            return "REJECT_LINK"
        return "NATIVE_RETURN_CANDIDATE"
    return "UNKNOWN"


def end(rows):
    return int(any(t.kind == "use" and t.aspect == X1 for t in rows))


def four(model):
    return tuple(end(paper(model, *arm)) for arm in ARMS)


def means(models):
    return tuple(Fraction(sum(cs), len(cs)) for cs in zip(*(four(m) for m in models)))


def inter(z):
    return z[3]-z[2]-z[1]+z[0]


def backup_receipt(natural, backup):
    blocked = [t for t in natural if t.kind == "blocked" and t.sources == (S,)
               and t.reason == "aspect-already-present"]
    n = next((t for t in natural if t.kind == "born" and t.aspect == X1), None)
    b = next((t for t in backup if t.kind == "born" and t.aspect == X1), None)
    return bool(n and b and blocked and n.sources == (Y1,) and b.sources == (S,)
                and n.scope[0] == b.scope[0] and n.scope[1] == (1, 1)
                and b.scope[1] == (0, 1) and blocked[0].scope == n.scope
                and n.tick < blocked[0].tick == b.tick)


class PaperCase(unittest.TestCase):
    def test_preemption_actual_and_backup_different(self):
        natural, backup = paper("redundant", 1, 1), paper("redundant", 0, 1)
        self.assertTrue(backup_receipt(natural, backup))
        self.assertEqual(audit(natural), "NATIVE_RETURN_CANDIDATE")
        self.assertEqual(audit(backup), "EXTERNAL")

    def test_backup_without_blocked_ticket_not_proven_preemption(self):
        natural = [t for t in paper("redundant", 1, 1) if t.kind != "blocked"]
        self.assertFalse(backup_receipt(natural, paper("redundant", 0, 1)))
        self.assertEqual(audit(natural), "NATIVE_RETURN_CANDIDATE")

    def test_losing_external_route_cannot_supply_natural_origin(self):
        natural = paper("redundant", 1, 1)
        self.assertTrue(any(t.kind == "blocked" and t.sources == (S,) for t in natural))
        self.assertFalse(any(t.kind == "born" and t.aspect == X1 and
                             t.sources == (S,) for t in natural))

    def test_joint_is_not_direct_endogenous(self):
        self.assertEqual(four("joint"), (0, 0, 0, 1))
        self.assertEqual(audit(paper("joint", 1, 1)), "JOINT_LAST_EVENT_LOGGED")

    def test_redundant_same_11_different_counterfactuals(self):
        self.assertEqual(four("redundant"), (0, 1, 1, 1))
        self.assertEqual(four("joint")[-1], four("redundant")[-1])

    def test_equal_means_different_necessity(self):
        one = ["joint", "redundant"]
        two = ["Y-only", "S-only"]
        self.assertEqual(means(one), means(two))
        self.assertEqual(means(one), (0, Fraction(1,2), Fraction(1,2), 1))
        self.assertEqual(inter(means(one)), 0)
        self.assertNotEqual(tuple(map(four, one)), tuple(map(four, two)))

    def test_false_interaction_from_prestate_splice(self):
        self.assertEqual(inter(four("unrelated")), 0)
        self.assertEqual(inter(four("never")), 0)
        naive = tuple(end(paper("unrelated" if i==3 else "never", *arm))
                      for i, arm in enumerate(ARMS))
        self.assertEqual(naive, (0, 0, 0, 1))
        self.assertEqual(inter(naive), 1)
        self.assertEqual(audit(paper("unrelated", 1, 1), matched=False), "BLOCKED")

    def test_other_route_remains_distinct(self):
        self.assertEqual(audit(paper("unrelated", 0, 0)), "THIRD_ROUTE")

    def test_cross_history_and_cross_epoch_not_joined(self):
        base = paper("Y-only", 1, 1)
        for scope in (("other-mother",(1,1),"unbroken-segment"),
                      ("m",(0,1),"unbroken-segment"),
                      ("m",(1,1),"after-reset")):
            rows = base[:-1] + [replace(base[-1], scope=scope)]
            self.assertEqual(audit(rows), "REJECT_LINK")

    def test_same_tick_use_not_later(self):
        base = paper("Y-only", 1, 1)
        self.assertEqual(audit(base[:-1]+[replace(base[-1], tick=4)]), "REJECT_LINK")

    def test_missing_gap_is_not_zero(self):
        self.assertEqual(audit(paper("never", 0, 0)), "NO_BIRTH_IN_FIXTURE")
        self.assertEqual(audit(paper("never", 0, 0), complete=False), "UNKNOWN")
        self.assertEqual(audit(paper("Y-only", 1, 1)[1:]), "UNKNOWN")

    def test_lost_y_cannot_be_reused_via_label(self):
        base = paper("Y-only", 1, 1)
        added = Ticket(base[0].scope, 2, "lost", Y1)
        self.assertEqual(audit(base[:1]+[added]+base[1:]), "REJECT_LINK")

if __name__ == "__main__":
    unittest.main(verbosity=2)
