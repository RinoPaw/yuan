from fractions import Fraction as F
import unittest
from match_selectivity_0221 import BASE_J, CAP, MAX_CLOCK, match, obs


class FixedGrid(unittest.TestCase):
    def test_only_identity_match(self):
        self.assertEqual(match(1),1)
        self.assertEqual(match(2),None)
        self.assertEqual(match(3),None)
        self.assertEqual(obs(),obs(a=match(1)))
        self.assertEqual(obs()["active"],F(1,2))

    def test_upper_bound_and_gaps(self):
        self.assertEqual(CAP/BASE_J,MAX_CLOCK)
        self.assertIsNone(match(MAX_CLOCK))
        self.assertEqual(obs(whole=2)["J"]-CAP,F(10,153))
        self.assertEqual(obs(whole=3)["J"]-CAP,F(47,306))

    def test_original_unmatched_controls(self):
        self.assertEqual(obs(a=3)["p"],tuple(F(x,88) for x in (10,31,28,19)))
        self.assertEqual((obs(a=3)["J"],obs(a=3)["active"]),(F(9,88),F(47,88)))
        self.assertEqual((obs(whole=3)["J"],obs(whole=3)["active"]),(F(9,34),F(1,2)))

    def test_equilibrium_and_heat_removal(self):
        for a in (1,3):
            eq=obs(z=1,a=a)
            self.assertEqual((eq["J"],eq["p"],eq["inverse"]),(0,(F(1,4),)*4,4))
            opened=obs(a=a,thermal=False)
            self.assertEqual((opened["J"],opened["power"],opened["inverse"]),(0,0,3))
            self.assertEqual(opened["p"],tuple(F(x,13) for x in (1,4,4,4)))
            self.assertIsNone(opened["affinity"])

    def test_original_affinity_and_material(self):
        for q in (obs(),obs(a=3),obs(whole=3)):
            self.assertEqual((q["residual"],q["norm"],q["inverse"]),(0,1,4))
            self.assertAlmostEqual(q["affinity"],q["work"],places=12)


if __name__=="__main__":
    unittest.main(verbosity=2)
