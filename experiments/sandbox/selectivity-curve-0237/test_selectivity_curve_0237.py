import unittest
from fractions import Fraction as F
from math import log
from selectivity_curve_0237 import CMAX, PTS, SUP, endpoint, finite_point, measure, solve_multiplier


class ExactCurve(unittest.TestCase):
    def test_domain_and_endpoint_exclusion(self):
        self.assertEqual(CMAX,F(34,27))
        self.assertEqual(solve_multiplier(1),1)
        self.assertIsNone(solve_multiplier(CMAX))
        self.assertIsNone(solve_multiplier(2))
        self.assertIsNone(solve_multiplier(3))
        self.assertGreater(solve_multiplier(CMAX-F(1,10**6)),1)

    def test_four_exact_requested_finite_points(self):
        diffs=[]
        for _,c in PTS:
            a,s,g,r,d=finite_point(c)
            self.assertGreater(a,1)
            self.assertEqual(r,0)
            self.assertEqual((s["stationary_residual"],g["stationary_residual"]),(0,0))
            self.assertEqual(g["active"],F(1,2))
            self.assertEqual(d,F(3,14)*(c-1))
            self.assertEqual((s["norm"],s["reverse"]),(1,"4/4"))
            self.assertAlmostEqual(s["affinity"],log(4),places=12)
            self.assertAlmostEqual(s["bath_work"],log(4),places=12)
            diffs.append(d)
        self.assertEqual(sorted(diffs),diffs)
        self.assertGreater(diffs[1],F(1,10**6))

    def test_supremum_only_as_limiting_flow(self):
        p,j,b,d=endpoint()
        self.assertEqual((p,j,b,d),((F(1,9),F(1,3),F(1,3),F(2,9)),(SUP,)*4,0,F(1,18)))
        self.assertLess(finite_point(CMAX-F(1,10**5))[-1],d)

    def test_original_controls(self):
        for a in (1,3):
            self.assertEqual((measure(a=F(a),z=1)["J"],measure(a=F(a),z=1)["active"]),(0,F(1,2)))
            opened=measure(a=F(a),heat=False)
            self.assertEqual((opened["J"],opened["bath_power"],opened["reverse"]),(0,0,"3/3"))
        self.assertEqual(measure(a=F(3))["active"],F(47,88))

    def test_matched_bath_power_is_equal(self):
        for _,c in PTS:
            _,s,g,_,_=finite_point(c)
            self.assertEqual(g["J"],s["J"])
            self.assertEqual(g["bath_power"],s["bath_power"])


if __name__=="__main__":
    unittest.main(verbosity=2)
