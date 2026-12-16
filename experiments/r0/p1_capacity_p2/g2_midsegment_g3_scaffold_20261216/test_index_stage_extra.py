#!/usr/bin/env python3
"""Synthetic QA/freshness add-on for the pinned index rehearsal. No corpus I/O."""
import copy
import hashlib
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

PIN = "ec9f79e74637b1118a3bca491115a8e3cf27e546559775ec2f504b8f8d920d64"
if len(sys.argv) != 2:
    raise SystemExit("Pass only the pinned synthetic harness source.")
source = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(source).hexdigest() != PIN:
    raise SystemExit("Not the pinned synthetic harness.")
old = types.ModuleType("pinned_index_toy")
exec(compile(source, "<pinned synthetic harness>", "exec"), old.__dict__)
POLICY = "toy-qc-v1"


class Guard:
    """Test double for a distinct QA evidence store and cooperative publication fence."""
    def __init__(self, demo):
        self.d = demo
        self.trust = {}
        self.principals = {"independent": "toy-qc", "operator-alias": "toy-operator"}
        self.operator = "toy-operator"

    def receipt(self, parent, ref, targets):
        m, pages = self.d.inspect(ref)
        return {"parent": list(parent), "candidate": list(ref), "authority": m["authority"],
                "policy": POLICY, "reviewer": "independent",
                "docs": {str(i): {"source": self.d.auth[i-1]["source"],
                                  "pages": [p for p, _ in pages[i]],
                                  "text_sha": old.sha(old.canonical(pages[i])),
                                  "required_manual": [8] if i == 181 else [],
                                  "manual_ok": [8] if i == 181 else []}
                         for i in targets}}

    def toy_store(self, payload):
        # Stand-in only: authority is an external, immutable receipt reference in production.
        data = old.canonical(payload)
        ref = old.sha(data)
        self.trust[ref] = data
        return ref

    def check_within_lock(self, parent, ref, targets, receipt_ref):
        old.check(self.d.current() == parent, "STALE_PARENT")
        _, before = self.d.inspect(parent)
        manifest, pages = self.d.inspect(ref)
        old.check(manifest["parent"] == list(parent), "WRONG_PARENT")
        diff = {i for i in set(before) | set(pages) if before.get(i) != pages.get(i)}
        old.check(diff == set(targets) and manifest["targets"] == sorted(targets),
                  "OUT_OF_SCOPE_DELTA")
        old.check(receipt_ref in self.trust, "NO_INDEPENDENT_QA")
        import json
        observed = json.loads(self.trust[receipt_ref])
        reviewer = observed["reviewer"]
        old.check(self.principals.get(reviewer) not in (None, self.operator),
                  "QA_CONTROL_CONFLICT")
        expected = self.receipt(parent, ref, targets)
        expected["reviewer"] = reviewer
        for i in targets:
            row = observed["docs"].get(str(i), {})
            old.check(set(expected["docs"][str(i)]["required_manual"]).issubset(
                row.get("manual_ok", [])), "MANUAL_PAGE_UNVERIFIED")
        old.check(observed == expected, "QA_SCOPE_MISMATCH")

    def publish(self, parent, ref, targets, receipt_ref, between_checks=None):
        with self.d.lock():
            self.check_within_lock(parent, ref, targets, receipt_ref)
            if between_checks:
                between_checks()    # deterministic synthetic fault point, never a live hook
            self.check_within_lock(parent, ref, targets, receipt_ref)
            self.d.set_pointer(ref)
            try:
                old.check(self.d.current() == ref, "POINTER_MOVED_DURING_POSTCHECK")
                self.d.inspect(ref)
            except old.Hold as exc:
                # Do not revert another writer. A real release must additionally
                # prevent readers reaching inconsistent bytes from the outset.
                old.check(self.d.current() == ref, "POSTCHECK_POINTER_MOVED_NO_ROLLBACK")
                self.d.inspect(parent)
                self.d.set_pointer(parent)
                raise old.Hold("POSTCHECK_ROLLED_BACK") from exc


class SyntheticAddOn(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="yuan-index-extra-SYNTHETIC-")
        self.addCleanup(temp.cleanup)
        self.d = old.Demo(Path(temp.name))
        self.g = Guard(self.d)
        self.parent = self.d.base

    def stage(self, name, targets, changed=False):
        changes = {}
        for i in targets:
            pages = [(p, old.syn_text(i, p)) for p in range(1, old.TARGETS[i] + 1)]
            if changed:
                pages[0] = (1, pages[0][1] + " altered toy text")
            changes[i] = ("TOY_QA_OK", self.d.auth[i-1]["source"], pages)
        return self.d.stage(name, self.parent, changes)

    def drift(self, ref):
        # Change only a synthetic artefact; keep the original seal so checking must stop.
        p = self.d.path(ref[0]) / "index.db"
        with p.open("ab") as f:
            f.write(b"synthetic fault")

    def test_bound_qa_positive_control(self):
        targets = {319, 320}
        ref = self.stage("g1", targets)
        receipt = self.g.toy_store(self.g.receipt(self.parent, ref, targets))
        self.g.publish(self.parent, ref, targets, receipt)
        self.assertEqual(len(self.d.inspect(self.d.current())[1]), 307)

    def test_baseline_proves_consistency_but_needs_external_qa(self):
        ref = self.stage("g1", {319})
        with self.assertRaisesRegex(old.Hold, "NO_INDEPENDENT_QA"):
            self.g.publish(self.parent, ref, {319}, "self_asserted")
        self.assertEqual(self.d.current(), self.parent)
        # Existing harness deliberately has no external QA distinction.
        self.d.publish(self.parent, ref, {319})
        self.assertEqual(self.d.current(), ref)

    def test_same_source_and_pages_do_not_transfer_old_text_review(self):
        targets = {319}
        past = self.stage("g1", targets)
        receipt = self.g.toy_store(self.g.receipt(self.parent, past, targets))
        new = self.stage("g2", targets, changed=True)
        with self.assertRaisesRegex(old.Hold, "QA_SCOPE_MISMATCH"):
            self.g.publish(self.parent, new, targets, receipt)
        self.assertEqual(self.d.current(), self.parent)

    def test_signed_toy_receipt_can_still_lack_manual_page_8(self):
        targets = {181}
        ref = self.stage("g1", targets)
        attestation = self.g.receipt(self.parent, ref, targets)
        attestation["docs"]["181"]["manual_ok"] = []
        receipt = self.g.toy_store(attestation)
        with self.assertRaisesRegex(old.Hold, "MANUAL_PAGE_UNVERIFIED"):
            self.g.publish(self.parent, ref, targets, receipt)
        self.assertEqual(self.d.current(), self.parent)

    def test_separately_named_operator_cannot_attest_qa(self):
        ref = self.stage("g1", {320})
        attestation = self.g.receipt(self.parent, ref, {320})
        attestation["reviewer"] = "operator-alias"
        receipt = self.g.toy_store(attestation)
        with self.assertRaisesRegex(old.Hold, "QA_CONTROL_CONFLICT"):
            self.g.publish(self.parent, ref, {320}, receipt)

    def test_in_lock_drift_before_final_compare_stops_pointer(self):
        ref = self.stage("g1", {319})
        receipt = self.g.toy_store(self.g.receipt(self.parent, ref, {319}))
        with self.assertRaisesRegex(old.Hold, "MEMBER_CHANGED"):
            self.g.publish(self.parent, ref, {319}, receipt,
                           between_checks=lambda: self.drift(ref))
        self.assertEqual(self.d.current(), self.parent)

    def test_last_window_is_not_excluded_by_old_cooperative_lock(self):
        ref = self.stage("g1", {319})
        pointer = self.d.set_pointer

        def toy_fault(target):
            if target == ref:
                self.drift(ref)
            pointer(target)

        with patch.object(self.d, "set_pointer", side_effect=toy_fault):
            self.d.publish(self.parent, ref, {319})
        self.assertEqual(self.d.current(), ref)
        with self.assertRaisesRegex(old.Hold, "MEMBER_CHANGED"):
            self.d.inspect(ref)

    def test_last_window_postcheck_restores_only_unchanged_pointer(self):
        ref = self.stage("g1", {320})
        receipt = self.g.toy_store(self.g.receipt(self.parent, ref, {320}))
        pointer = self.d.set_pointer

        def toy_fault(target):
            if target == ref:
                self.drift(ref)
            pointer(target)

        with patch.object(self.d, "set_pointer", side_effect=toy_fault):
            with self.assertRaisesRegex(old.Hold, "POSTCHECK_ROLLED_BACK"):
                self.g.publish(self.parent, ref, {320}, receipt)
        self.assertEqual(self.d.current(), self.parent)
        self.assertEqual(len(self.d.inspect(self.parent)[1]), 305)

    def test_postcheck_does_not_clobber_a_different_pointer(self):
        ref = self.stage("g1", {319})
        other = self.stage("g2", {320})
        receipt = self.g.toy_store(self.g.receipt(self.parent, ref, {319}))
        pointer = self.d.set_pointer

        def toy_fault(target):
            pointer(other if target == ref else target)

        with patch.object(self.d, "set_pointer", side_effect=toy_fault):
            with self.assertRaisesRegex(old.Hold, "POSTCHECK_POINTER_MOVED_NO_ROLLBACK"):
                self.g.publish(self.parent, ref, {319}, receipt)
        self.assertEqual(self.d.current(), other)
        self.assertEqual(len(self.d.inspect(other)[1]), 306)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
