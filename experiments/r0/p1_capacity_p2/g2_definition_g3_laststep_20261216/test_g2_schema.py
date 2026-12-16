"""Synthetic candidate G2 receipt checker. No file inputs, RNG or physics."""
from dataclasses import dataclass, replace
from hashlib import sha256
from json import dumps
import unittest


class Reject(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise Reject(code)


@dataclass(frozen=True)
class Plan:
    scope: tuple = ("SYNTH", "mother-1", "arm-A", "branch-1")
    H: int = 12
    h: int = 3
    rule: str = "first_per_inside_anchor_in_frozen_window"
    clock: str = "native_proposal"
    target: str = "synthetic_P_to_A_then_native_port2_use"
    first_scope: str = "within_window_not_lifetime"


def plan_sha(plan):
    return sha256(dumps(vars(plan), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class Ticket:
    scope: tuple
    t: int
    op: str
    kind: str
    slot: int = -1
    carrier: str = ""
    fuel: str = ""
    endpoints: tuple = ()


def certify(plan, frozen_pin, tickets, initial_p, initial_f, expected_joins=None):
    """Validate only a normalized synthetic tape; no native-key legality engine."""
    require(plan_sha(plan) == frozen_pin, "PLAN_CHANGED")
    require(plan.rule == "first_per_inside_anchor_in_frozen_window"
            and plan.clock == "native_proposal" and 0 < plan.h < plan.H, "BAD_PLAN")
    require([r.t for r in tickets] == list(range(1, plan.H + 1)), "COVERAGE_GAP")
    phase = {c: "P" for c in initial_p}
    used_carriers = set(phase)
    fuel_state = {f: ("F", False, "initial") for f in initial_f}
    used_resources = set(fuel_state)
    require(len(phase) == len(initial_p) and len(fuel_state) == len(initial_f)
            and all(c.startswith("i:") for c in phase)
            and all(f.startswith("i:") for f in fuel_state), "DUPLICATE_ORIGIN")
    by_carrier = {}
    segment = {}
    born = {}
    edges = set()
    commits = set()
    links = {}
    all_uses = 0
    consumed = []
    stable_moves = set()

    for r in tickets:
        require(r.scope == plan.scope, "CROSS_SCOPE")
        require(r.op and r.op not in commits, "REUSED_OPERATION")
        commits.add(r.op)
        c, f = r.carrier, r.fuel
        if r.kind == "idle":
            require(r.slot == -1 and not (c or f or r.endpoints), "IDLE_PAYLOAD")
            continue
        if r.kind == "in_p":
            require(r.slot == 4 and c == f"inP:{r.t}"
                    and c not in used_carriers, "REENTRY_ANCHOR")
            phase[c] = "P"
            used_carriers.add(c)
            continue
        if r.kind == "out_p":
            require(r.slot == 4 and phase.get(c) == "P"
                    and not any(c == k for edge in edges for k, _ in edge), "BAD_CARRIER_EXIT")
            del phase[c]
            continue
        if r.kind in ("in_f", "in_w"):
            require(r.slot == 4 and f == f"inQ:{r.t}"
                    and f not in used_resources, "RESOURCE_REENTRY_ANCHOR")
            fuel_state[f] = ("F" if r.kind == "in_f" else "W", False, "entry")
            used_resources.add(f)
            continue
        if r.kind in ("out_f", "out_w"):
            require(r.slot == 4 and f in fuel_state
                    and fuel_state[f][0] == ("F" if r.kind == "out_f" else "W"), "BAD_RESOURCE_EXIT")
            del fuel_state[f]
            continue
        if r.kind == "move":
            require(r.slot == 0 and (c in phase or f in fuel_state), "MOVE_WITHOUT_LINEAGE")
            stable_moves.add(r.t)
            continue
        if r.kind in ("forward", "reverse"):
            forward = r.kind == "forward"
            require(r.slot in (2, 3, 5) and phase.get(c) == ("P" if forward else "A"),
                    "WRONG_P_A_TRANSITION")
            if not forward:
                require(not any((c, 2) in edge for edge in edges), "BOUND_THIRD_PORT")
            if r.slot == 2:
                require(not f, "SLOT2_WITH_RESOURCE")
                source = "spontaneous"
            else:
                require(f in fuel_state, "RESOURCE_UNPROVED")
                s, recycled, origin = fuel_state[f]
                require(s == ("F" if forward else "W"), "RESOURCE_PHASE")
                if forward:
                    source = "regenerated_F" if recycled else origin + "_observed_F"
                    consumed.append((r.t, f, source))
                    fuel_state[f] = ("W", recycled, origin)
                else:
                    fuel_state[f] = ("F", True, origin)
                    source = ""
            if forward:
                first = c not in by_carrier
                by_carrier[c] = by_carrier.get(c, 0) + 1
                born[r.t] = (c, first, source)
                phase[c] = "A"
                segment[c] = r.t
            else:
                phase[c] = "P"
                segment.pop(c, None)
            continue
        if r.kind in ("bind", "unbind"):
            require(r.slot == 6 and len(r.endpoints) == 2, "WRONG_USE_EVENT")
            edge = tuple(sorted(r.endpoints))
            require(edge[0][0] != edge[1][0], "ONE_CARRIER_TWO_ENDPOINTS")
            require(all(k in phase and type(p) is int and 0 <= p < (3 if phase[k] == "A" else 2)
                        for k, p in edge), "PHYSICAL_ENDPOINT_MISSING")
            if r.kind == "unbind":
                require(edge in edges, "MISSING_REAL_EDGE")
                edges.remove(edge)
            else:
                require(not any(e in live for live in edges for e in edge), "OCCUPIED_OR_DUPLICATE_PORT")
                edges.add(edge)
                all_uses += 1
                for k, p in edge:
                    if p != 2 or k not in segment:
                        continue
                    t = segment[k]
                    if t <= plan.H - plan.h and 0 < r.t - t <= plan.h:
                        links.setdefault(t, (r.t, k, p))
            continue
        raise Reject("UNKNOWN_RECORD")

    realized = tuple((birth, *use) for birth, use in sorted(links.items()))
    if expected_joins is not None:
        require(tuple(expected_joins) == realized, "UNSUPPORTED_OR_MISSING_JOIN")
    return {
        "N": len(born), "first": sum(p[1] for p in born.values()),
        "reactivation": sum(not p[1] for p in born.values()),
        "tail": sum(t > plan.H-plan.h for t in born),
        "D6": all_uses, "J": len(links), "J_first": sum(born[t][1] for t in links),
        "joins": realized, "resources": tuple(consumed),
        "moves": len(stable_moves), "binding": "SYNTHETIC_ONLY",
    }


ARMS = ("Z0", "ZS", "Z1")
CONTRASTS = {"ZS-Z0", "Z1-ZS", "Z1-Z0", "interaction"}


def tag_stop(planned, observed, *, unit, comparable, physical_witness, simultaneous_ci, epsilon):
    """Gate for hand-supplied synthetic simultaneous intervals, not an estimator."""
    if unit != "independent_mother_history" or not comparable:
        return "BLOCKED_DESIGN"
    if set(planned) != set(ARMS) or set(observed) != set(ARMS):
        return "BLOCKED_DOSE"
    if len({planned[a] for a in ARMS}) != 1 or planned != observed:
        return "BLOCKED_DOSE"
    if physical_witness is True:
        return "STOP_PHYSICAL_PERTURBATION"
    if physical_witness is not False:
        return "HOLD_PHYSICAL_COVERAGE_MISSING"
    if epsilon <= 0 or set(simultaneous_ci) != CONTRASTS:
        return "BLOCKED_INTERVAL"
    if not all(lo <= hi for lo, hi in simultaneous_ci.values()):
        return "BLOCKED_INTERVAL"
    if any(lo >= epsilon or hi <= -epsilon for lo, hi in simultaneous_ci.values()):
        return "STOP_EXCEEDS_MARGIN"
    if not all(-epsilon < lo <= hi < epsilon for lo, hi in simultaneous_ci.values()):
        return "HOLD_EQUIVALENCE_UNRESOLVED"
    return "SCOPED_EQUIVALENCE_NOT_KERNEL_PROOF"


class Tests(unittest.TestCase):
    def make(self, plan, content):
        # Every t, even a known-idle synthetic proposal, has one receipt.
        return [Ticket(plan.scope, t, f"op{t}", **content.get(t, {"kind": "idle"}))
                for t in range(1, plan.H+1)]

    def setup_case(self):
        p = Plan()
        data = {
            1: dict(kind="forward", slot=3, carrier="i:x", fuel="i:f"),
            2: dict(kind="reverse", slot=3, carrier="i:x", fuel="i:f"),
            3: dict(kind="forward", slot=3, carrier="i:x", fuel="i:f"),
            4: dict(kind="bind", slot=6, endpoints=(("i:x", 2), ("i:y", 0))),
            5: dict(kind="unbind", slot=6, endpoints=(("i:y", 0), ("i:x", 2))),
            6: dict(kind="reverse", slot=2, carrier="i:x"),
            7: dict(kind="out_p", slot=4, carrier="i:x"),
            8: dict(kind="in_p", slot=4, carrier="inP:8"),
            9: dict(kind="forward", slot=2, carrier="inP:8"),
            10: dict(kind="bind", slot=6, endpoints=(("inP:8", 2), ("i:y", 0))),
        }
        return p, self.make(p, data)

    def validate(self, p, rows, **kw):
        return certify(p, plan_sha(p), rows, ("i:x", "i:y"), ("i:f",), **kw)

    def test_lifecycle_and_reagent_cycle(self):
        p, rows = self.setup_case()
        r = self.validate(p, rows)
        self.assertEqual((r["N"], r["first"], r["reactivation"], r["D6"], r["J"], r["J_first"]),
                         (3, 2, 1, 2, 2, 1))
        self.assertEqual(r["resources"], ((1, "i:f", "initial_observed_F"), (3, "i:f", "regenerated_F")))
        self.assertEqual(r["joins"], ((3, 4, "i:x", 2), (9, 10, "inP:8", 2)))

    def test_earlier_episode_cannot_claim_late_use(self):
        p, rows = self.setup_case()
        with self.assertRaisesRegex(Reject, "UNSUPPORTED_OR_MISSING_JOIN"):
            self.validate(p, rows, expected_joins=((1, 4, "i:x", 2), (9, 10, "inP:8", 2)))

    def test_reentry_cannot_reuse_old_anchor(self):
        p, rows = self.setup_case()
        rows[7] = replace(rows[7], carrier="i:x")
        with self.assertRaisesRegex(Reject, "REENTRY_ANCHOR"):
            self.validate(p, rows)

    def test_reentry_cannot_borrow_prior_epoch(self):
        p, rows = self.setup_case()
        with self.assertRaisesRegex(Reject, "UNSUPPORTED_OR_MISSING_JOIN"):
            self.validate(p, rows, expected_joins=((3, 4, "i:x", 2), (3, 10, "inP:8", 2)))

    def test_first_definition_cannot_be_changed_after_pin(self):
        p, rows = self.setup_case()
        with self.assertRaisesRegex(Reject, "PLAN_CHANGED"):
            certify(replace(p, rule="first_that_later_used"), plan_sha(p), rows, ("i:x", "i:y"), ("i:f",))

    def test_missing_proposal_and_cross_scope(self):
        p, rows = self.setup_case()
        with self.assertRaisesRegex(Reject, "COVERAGE_GAP"):
            self.validate(p, rows[:1] + rows[2:])
        rows[3] = replace(rows[3], scope=("other",))
        with self.assertRaisesRegex(Reject, "CROSS_SCOPE"):
            self.validate(p, rows)

    def test_same_operation_not_new_use(self):
        p, rows = self.setup_case()
        rows[3] = replace(rows[3], op=rows[2].op)
        with self.assertRaisesRegex(Reject, "REUSED_OPERATION"):
            self.validate(p, rows)

    def test_last_h_censored_but_boundary_use_counts(self):
        p = Plan(H=6, h=2)
        a = self.make(p, {4: dict(kind="forward", slot=2, carrier="i:x"),
                          6: dict(kind="bind", slot=6, endpoints=(("i:x", 2), ("i:y", 0)))})
        b = self.make(p, {5: dict(kind="forward", slot=2, carrier="i:x"),
                          6: dict(kind="bind", slot=6, endpoints=(("i:x", 2), ("i:y", 0)))})
        self.assertEqual((self.validate(p, a)["J"], self.validate(p, a)["tail"]), (1, 0))
        r = self.validate(p, b)
        self.assertEqual((r["N"], r["D6"], r["J"], r["tail"]), (1, 1, 0, 1))

    def test_one_edge_can_use_two_births(self):
        p = Plan()
        rows = self.make(p, {1: dict(kind="forward", slot=2, carrier="i:x"),
                             2: dict(kind="forward", slot=2, carrier="i:y"),
                             3: dict(kind="bind", slot=6, endpoints=(("i:x", 2), ("i:y", 2)))})
        r = self.validate(p, rows)
        self.assertEqual((r["D6"], r["J"]), (1, 2))

    def test_tag_gate_both_dose_and_equivalence(self):
        schedule = ((2, "site-A", 1),)
        dose = {a: schedule for a in ARMS}
        good = {x: (-0.05, 0.05) for x in CONTRASTS}
        fields = dict(unit="independent_mother_history", comparable=True, physical_witness=False,
                      simultaneous_ci=good, epsilon=0.1)
        self.assertEqual(tag_stop(dose, dose, **fields), "SCOPED_EQUIVALENCE_NOT_KERNEL_PROOF")
        self.assertEqual(tag_stop(dose, dict(dose, Z1=((3, "site-A", 1),)), **fields), "BLOCKED_DOSE")
        self.assertEqual(tag_stop(dose, dose, **dict(fields, unit="frame")), "BLOCKED_DESIGN")
        self.assertEqual(tag_stop(dose, dose, **dict(fields, physical_witness=True)),
                         "STOP_PHYSICAL_PERTURBATION")
        self.assertEqual(tag_stop(dose, dose, **dict(fields, physical_witness=None)),
                         "HOLD_PHYSICAL_COVERAGE_MISSING")
        self.assertEqual(tag_stop(dose, dose, **dict(fields, simultaneous_ci=dict(good, interaction=(0.11, 0.3)))),
                         "STOP_EXCEEDS_MARGIN")
        self.assertEqual(tag_stop(dose, dose, **dict(fields, simultaneous_ci=dict(good, interaction=(-0.2, 0.2)))),
                         "HOLD_EQUIVALENCE_UNRESOLVED")


if __name__ == "__main__":
    unittest.main()
