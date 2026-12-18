import unittest
from dataclasses import replace

import identity_interface_0139 as fixture


class SyntheticObserver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.expected = fixture.windows()

    def test_founder_export_has_witness(self):
        record = fixture.observe(fixture.attach(self.raw, fixture.overlays(True)))
        self.assertEqual(record["verdict"], "WITNESS")
        self.assertEqual(record["first"], [634, "Y01", "Y@244", "X02", "X@634"])
        self.assertEqual((record["founder_X_export"], record["founder_Y_export"]), (343, 513))

    def test_later_y_export_does_not_show_takeover(self):
        record = fixture.observe(fixture.attach(self.raw, fixture.overlays(False)))
        self.assertEqual(record["verdict"], "NOT_OBSERVED_IN_WINDOW")
        self.assertEqual(record["tick634_reader"], ["Y00", "Y@0"])
        self.assertTrue(record["founder_Y_present_at_end"])

    def test_identical_projection_has_same_order_bytes_and_legacy_fields(self):
        first, second = (fixture.attach(self.raw, fixture.overlays(value)) for value in (True, False))
        self.assertEqual(fixture.strip(first), fixture.strip(second))
        self.assertEqual(fixture.strip(first), self.raw)
        for history in (first, second):
            self.assertEqual(fixture.legacy_stats(fixture.strip(history)), self.expected)
        self.assertNotEqual(fixture.observe(first)["verdict"], fixture.observe(second)["verdict"])

    def test_cannot_invent_continuity_after_export(self):
        bad = fixture.overlays(True)
        bad[634] = replace(bad[634], reader_material="Y00", reader_spell="Y@0")
        with self.assertRaisesRegex(ValueError, "reader not continuously active at 634"):
            fixture.observe(fixture.attach(self.raw, bad))

    def test_missing_identity_is_not_backfilled(self):
        bad = fixture.overlays(True)
        del bad[513]
        with self.assertRaisesRegex(ValueError, "missing/extra observer event"):
            fixture.attach(self.raw, bad)

    def test_active_spell_cannot_reappear_as_its_own_successor(self):
        bad = fixture.overlays(True)
        bad[634] = replace(bad[634], active_spell="X@392")
        with self.assertRaisesRegex(ValueError, "reused or unavailable activation at 634"):
            fixture.observe(fixture.attach(self.raw, bad))


if __name__ == "__main__":
    unittest.main(verbosity=2)
