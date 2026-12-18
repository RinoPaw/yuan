#!/usr/bin/env python3
import unittest
from dataclasses import replace
from fractions import Fraction as F
import math

from fixture_0111 import CASES, EPS, GateFailure, generator, obs


class FixtureTests(unittest.TestCase):
    def test_exact_against_closed_form_and_material(self):
        for case in CASES:
            with self.subTest(case=case.name):
                row = obs(case)
                formula = (F(case.clock*(case.z-1), 1) /
                           (4*(3+F(1,case.c))+(case.z-1)*(5+F(1,case.c)))
                           if case.thermal else F(0))
                self.assertEqual(row["target_p"], row["p"])
                self.assertEqual(set(row["edge_J"].values()), {str(formula)})
                self.assertEqual(row["stationary_residual_max"], "0")
                self.assertEqual(row["probability_sum"], "1")
                self.assertEqual(row["max_abs_target_error"], "0")
                self.assertEqual(row["inverse_material_pairs"], "4/4" if case.thermal else "3/3")
                self.assertEqual(row["directed_material_events"], "8/8" if case.thermal else "6/6")

    def test_missing_thermal_has_no_ring_and_no_bath_power(self):
        for i in (4, 5):
            case = CASES[i]
            q, rates = generator(case)
            row = obs(case)
            self.assertEqual((q[0][3], q[3][0]), (0, 0))
            self.assertEqual(rates[-1], (0, 0))
            self.assertIsNone(row["ring_affinity"])
            self.assertIsNone(row["ring_bath_work"])
            self.assertEqual(row["net_bath_F_W_per_time"], ["0", "0"])
            self.assertEqual(row["bath_power"], 0)

    def test_closed_ring_affinity_and_clock_negative_control(self):
        base, accelerated_locally, all_fast = [obs(CASES[i]) for i in (2, 3, 6)]
        for r in (base, accelerated_locally, all_fast):
            self.assertEqual(r["ring_bath_F_W"], [1, -1])
            self.assertEqual(r["ring_rate_ratio"], "4")
            self.assertAlmostEqual(r["ring_affinity"], math.log(4), delta=EPS)
            self.assertAlmostEqual(r["ring_affinity"], r["ring_bath_work"], delta=EPS)
            self.assertAlmostEqual(r["entropy_per_time"], r["bath_power"], delta=EPS)
        self.assertEqual(base["p"], all_fast["p"])
        self.assertEqual(base["active_share"], all_fast["active_share"])
        self.assertEqual(base["feed_F_rates"], accelerated_locally["feed_F_rates"])
        self.assertEqual(accelerated_locally["active_share"], "47/88")
        self.assertEqual((F(accelerated_locally["target_J"])/F(base["target_J"]))-1, F(7,44))
        self.assertEqual(F(all_fast["target_J"]), 3*F(base["target_J"]))

    def test_wrong_target_fails_closed(self):
        with self.assertRaisesRegex(GateFailure, "net current target gate"):
            obs(replace(CASES[2], expected_j=F(0)))


if __name__ == "__main__":
    unittest.main()
