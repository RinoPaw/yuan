"""Only manufactured inputs; two modes and read-during-write failure observations."""
import json
from pathlib import Path
import tempfile
import unittest

from failiso_0529 import (
    Aborted, Attempt, Clock, DEFAULT_TICK, EVENTS, FAULTS, NAMES, SideWriteFailure,
    Writer, digest, encode, example, expected_notes, run,
)


class Spec(unittest.TestCase):
    def setUp(self):
        self.ctx = tempfile.TemporaryDirectory(prefix="0529-test-")
        self.addCleanup(self.ctx.cleanup)
        self.root = Path(self.ctx.name)
        self.h = example(self.root, "healthy", "A")

    def cases(self):
        for mode in "AB":
            for fault in FAULTS:
                for at in range(1, len(EVENTS) + 1):
                    with self.subTest(mode=mode, fault=fault, at=at):
                        x = example(self.root, f"{mode}-{fault}-{at}", mode, fault, at)
                        yield mode, fault, at, x

    def test_atomic_before_half_and_flush_even_while_stage_exists(self):
        for _, fault, at, x in self.cases():
            phase, size, seen = x.writer.probes[0]
            self.assertEqual((phase, seen), (fault, tuple(range(1, at))))
            n = len(encode(expected_notes(at)[at]))
            self.assertEqual(size, {"before": 0, "half": n // 2, "flush": n}[fault])
            self.assertEqual(x.writer.read(), expected_notes(at - 1))
            self.assertEqual(list(x.writer.tmp.iterdir()), [])

    def test_incomplete_is_out_of_band_no_identity_guesses_or_silent_later_write(self):
        for _, fault, at, x in self.cases():
            self.assertEqual((x.incomplete, x.error), (at, f"{fault}@{at}"))
            self.assertEqual(x.writer.calls, list(range(1, at + 1)))
            with self.assertRaisesRegex(SideWriteFailure, "closed"):
                x.writer.write(at + 1, {"active_spell": "invented"})
            self.assertEqual(x.writer.read(), expected_notes(at - 1))

    def test_reject_a_deliberately_resumed_writer_negative_control(self):
        x = example(self.root, "unsafe-control", "A", "half", DEFAULT_TICK)
        x.writer.blocked = False  # deliberately break ONLY this test's writer
        x.writer.write(DEFAULT_TICK + 1, expected_notes(DEFAULT_TICK + 1)[DEFAULT_TICK + 1])
        self.assertIn(DEFAULT_TICK + 1, x.writer.read())
        self.assertNotEqual(x.writer.read(), expected_notes(DEFAULT_TICK - 1))
        self.assertEqual(x.clock.rows, self.h.clock.rows)  # old bytes alone miss this violation

    def test_whole_run_abort_is_explicit_after_failed_ticket(self):
        x = Attempt(Clock(), Writer(self.root / "stop"))
        with self.assertRaisesRegex(Aborted, "whole run stopped") as err:
            run(x, "B", "before")
        self.assertIsInstance(err.exception.__cause__, SideWriteFailure)
        self.assertEqual((err.exception.tick, len(x.clock.rows)), (DEFAULT_TICK, DEFAULT_TICK))
        self.assertLess(len(x.clock.rows), len(self.h.clock.rows))

    def test_mode_a_full_mode_b_prefix_equal_bytes_and_hash(self):
        for mode, _, at, x in self.cases():
            rows = self.h.clock.rows if mode == "A" else self.h.clock.rows[:at]
            self.assertEqual(x.clock.rows, rows)
            self.assertEqual(digest(x.clock.wire()), digest(b"".join(rows)))
            self.assertTrue(all(len(json.loads(r)) == 16 for r in rows))
            if mode == "B" and at < len(EVENTS):
                self.assertNotEqual(x.clock.wire(), self.h.clock.wire())

    def test_draw_equality_checks_names_values_order_and_multiplicity(self):
        for mode, _, at, x in self.cases():
            n = len(EVENTS) if mode == "A" else at
            independently_listed = [(i, name, value) for i, e in enumerate(EVENTS[:n], 1)
                                    for name, value in zip(NAMES, e[0])]
            self.assertEqual(x.clock.draws, independently_listed)
            self.assertEqual(x.clock.draws, self.h.clock.draws[:n * len(NAMES)])
            if mode == "B" and at < len(EVENTS):
                self.assertNotEqual(x.clock.draws, self.h.clock.draws)

    def test_fresh_rerun_cannot_reuse_stale_stage_or_mutate_failed_attempt(self):
        for mode in "AB":
            x = example(self.root, f"first-{mode}", mode, "half")
            stale = x.writer.tmp / "leftover.tmp"
            stale.write_bytes(b'{"tick":')  # model unpublished residue after an interruption
            with self.assertRaises(FileExistsError):
                Writer(x.writer.root)
            y = example(self.root, f"new-{mode}", mode)
            self.assertEqual(y.clock.rows, self.h.clock.rows)
            self.assertEqual(y.writer.read(), self.h.writer.read())
            self.assertEqual(x.writer.read(), expected_notes(DEFAULT_TICK - 1))
            self.assertEqual(stale.read_bytes(), b'{"tick":')

    def test_side_off_has_identical_full_legacy_wire_and_draws(self):
        off = Clock()
        for tick, e in enumerate(EVENTS, 1):
            off.seal(tick, e)
        self.assertEqual((off.wire(), off.draws), (self.h.clock.wire(), self.h.clock.draws))


if __name__ == "__main__":
    unittest.main()
