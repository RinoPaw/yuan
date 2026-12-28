import unittest
from fractions import Fraction as F

from power_0349 import ARM_SE, DELTA, PAIR_SE, minimum, multiplier, paired_variance, source_lock


class TestPower0349(unittest.TestCase):
    def test_original_records(self):
        source_lock()

    def test_all_cells_minimal(self):
        expected = (((48,107), (19,43), (172,386)), ((18,39), (7,16), (63,141)))
        for se, grid in zip(PAIR_SE, expected):
            for delta, cells in zip(DELTA, grid):
                for z, target in zip((2,3), cells):
                    n = minimum(paired_variance(se), delta, z)
                    self.assertEqual(target, n)
                    threshold = 8 * (z * F(se))**2
                    self.assertLess((n - 1) * F(delta)**2, threshold)
                    self.assertGreaterEqual(n * F(delta)**2, threshold)

    def test_scheduler_units(self):
        self.assertEqual(minimum(F("1.32")**2, "0.5", 3), 63)
        self.assertEqual(minimum(paired_variance("1.32"), "0.5", 3), 502)
        self.assertEqual(minimum(paired_variance(ARM_SE[0][1]), "0.5", 3), 502)

    def test_multiplier_is_relative_to_eight(self):
        self.assertEqual([multiplier(n) for n in (7,8,63,107,141,386,502)],
                         ["0.8750","1.000","7.875","13.38","17.63","48.25","62.75"])
