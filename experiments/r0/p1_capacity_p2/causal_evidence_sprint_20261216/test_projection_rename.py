"""Pinned paper receipts and a reversible, report-only X/Y rename. No simulation."""
import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
import runpy
import sys
import unittest

PIN = "c96b9b50ae63dbf77faa49541cb2974afa142bde"
EXPECT = ((3, 4, "i:x", 2), (9, 10, "inP:8", 2))
ROLE = {"i:x": "X", "inP:8": "X", "i:y": "Y"}
SWAP = {"X": "Y", "Y": "X"}


def bind_without_role_labels(plan, tickets):
    """Second reading of only this certified paper fixture, not an event engine."""
    live_start, accepted = {}, {}
    for b in tickets:
        if b.kind == "forward":
            live_start[b.carrier] = b.t
        if b.kind in ("reverse", "out_p"):
            live_start.pop(b.carrier, None)
        if b.kind != "bind" or b.slot != 6:
            continue
        for anchor, port in b.endpoints:
            if port == 2 and anchor in live_start:
                t = live_start[anchor]
                if t <= plan.H-plan.h and 0 < b.t-t <= plan.h:
                    accepted.setdefault(t, (t, b.t, anchor, port))
    return tuple(v for _, v in sorted(accepted.items()))


def raw_digest(plan, tickets):
    payload = {"plan": asdict(plan), "tickets": [asdict(t) for t in tickets]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def display(ledger, alias):
    return tuple((*row, alias[row[2]]) for row in ledger)


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.fixture = LEGACY["Tests"]()
        self.plan, self.raw = self.fixture.setup_case()
        self.raw = tuple(self.raw)

    def test_fixed_raw_and_blind_join(self):
        summary = self.fixture.validate(self.plan, self.raw)
        self.assertEqual(summary["binding"], "SYNTHETIC_ONLY")
        self.assertEqual((summary["N"], summary["D6"], summary["J"]), (3, 2, 2))
        self.assertEqual(bind_without_role_labels(self.plan, self.raw), EXPECT)
        self.assertEqual(summary["joins"], EXPECT)

    def test_role_bijection_changes_display_not_raw(self):
        pre = raw_digest(self.plan, self.raw)
        verified = bind_without_role_labels(self.plan, self.raw)
        a = display(verified, ROLE)
        b = display(verified, {k: SWAP[v] for k, v in ROLE.items()})
        self.assertNotEqual(a, b)
        self.assertEqual(tuple((*v[:-1], SWAP[v[-1]]) for v in b), a)
        self.assertEqual(tuple(v[:-1] for v in b), EXPECT)
        # Two distinct physical sources may have the same reporting role.
        self.assertEqual(len({v[2] for v in b}), 2)
        self.assertEqual(len({v[-1] for v in b}), 1)
        self.assertEqual(raw_digest(self.plan, self.raw), pre)

    def test_closed_earlier_episode_not_rescued_by_shared_role(self):
        with self.assertRaisesRegex(LEGACY["Reject"], "UNSUPPORTED_OR_MISSING_JOIN"):
            self.fixture.validate(self.plan, self.raw, expected_joins=(
                (1, 4, "i:x", 2), EXPECT[1]))

    def test_physical_replacement_of_activation_changes_port_support(self):
        changed = list(self.raw)
        changed[2] = replace(changed[2], kind="idle", slot=-1, carrier=None, fuel=None)
        with self.assertRaisesRegex(LEGACY["Reject"], "PHYSICAL_ENDPOINT_MISSING"):
            self.fixture.validate(self.plan, changed)

    def test_reentry_anchored_to_new_object(self):
        changed = list(self.raw)
        changed[7] = replace(changed[7], carrier="i:x")
        with self.assertRaisesRegex(LEGACY["Reject"], "REENTRY_ANCHOR"):
            self.fixture.validate(self.plan, changed)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    raw = src.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != PIN:
        raise SystemExit(f"unapproved fixture bytes: {blob}")
    LEGACY = runpy.run_path(str(src))
    p, rows = LEGACY["Tests"]().setup_case()
    print(f"paper input git blob {blob}; canonical receipt sha256 {raw_digest(p, rows)}",
          flush=True)
    unittest.main(argv=[sys.argv[0]], verbosity=2)
