"""Exact G3 factorial truth-table fixtures; no engine, randomness or I/O."""
from fractions import Fraction as F
import unittest

ARMS = ("00", "01", "10", "11")
PATTERNS = {
    "redundant": (0, 1, 1, 1),
    "joint": (0, 0, 0, 1),
    "Y only": (0, 0, 1, 1),
    "S only": (0, 1, 0, 1),
    "unrelated": (1, 1, 1, 1),
    "interference": (0, 1, 1, 0),
}


def contrast(p):
    a, b, c, d = map(F, p)
    return c-a, d-b, b-a, d-c, d-c-b+a


def means(rows):
    if not rows:
        raise ValueError("no common support")
    return tuple(F(sum(z), len(z)) for z in zip(*rows, strict=True))


def support_status(eligibility, matched_offers=True):
    if not matched_offers:
        return "BLOCKED", ()
    verified = tuple(k for k, flags in eligibility.items()
                     if all(v is True for v in flags))
    if verified:
        return "COMMON", verified
    if any(all(flag is not False for flag in z) for z in eligibility.values()):
        return "BLOCKED", ()
    return "NA_STRUCTURAL", ()


def necessary_and_positive(row, role):
    """At a fixed paper prestate, a success exists and none without role."""
    relevant = {"Y": (0, 1), "S": (0, 2)}[role]
    return any(row) and not any(row[k] for k in relevant)


def marginal_necessity_bound(p_success, p_after_cut):
    a, b = F(p_success), F(p_after_cut)
    return max(F(0), a-b), min(a, 1-b)


class PaperFactorial(unittest.TestCase):
    def test_interactions(self):
        self.assertEqual(tuple(contrast(z)[-1] for z in PATTERNS.values()),
                         (-1, 1, 0, 0, 0, -2))

    def test_conditional_contrasts(self):
        self.assertEqual(contrast(PATTERNS["joint"]), (0, 1, 0, 1, 1))
        self.assertEqual(contrast(PATTERNS["redundant"]), (1, 0, 1, 0, -1))
        self.assertEqual(contrast(PATTERNS["Y only"]), (1, 1, 0, 0, 0))

    def test_unit_necessity(self):
        self.assertEqual(
            {k: tuple(necessary_and_positive(x, z) for z in ("Y", "S"))
             for k, x in PATTERNS.items()},
            {"joint": (True, True), "redundant": (False, False),
             "Y only": (True, False), "S only": (False, True),
             "unrelated": (False, False), "interference": (False, False)},
        )

    def test_a_group_without_success_cannot_pass_necessity(self):
        self.assertFalse(necessary_and_positive((0, 0, 0, 0), "Y"))

    def test_same_means_different_individual_necessity(self):
        a = [PATTERNS["joint"], PATTERNS["redundant"]]
        b = [PATTERNS["Y only"], PATTERNS["S only"]]
        self.assertEqual(means(a), means(b))
        self.assertEqual(means(a), (0, F(1, 2), F(1, 2), 1))
        self.assertEqual(contrast(means(a))[-1], 0)
        type_map = lambda t: [tuple(necessary_and_positive(x, z)
                                   for z in ("Y", "S")) for x in t]
        self.assertNotEqual(type_map(a), type_map(b))

    def test_mismatched_support_fakes_joint_necessity(self):
        all_potential = {"M-": (0, 0, 0, 0), "M+": (1, 1, 1, 1)}
        self.assertTrue(all(contrast(row)[-1] == 0 for row in all_potential.values()))
        samples = ("M-", "M-", "M-", "M+")
        naive = tuple(all_potential[m][j] for j, m in enumerate(samples))
        self.assertEqual(naive, PATTERNS["joint"])
        self.assertEqual(contrast(naive)[-1], 1)
        only_legal = {"M-": (True, True, True, False), "M+": (False, False, False, True)}
        self.assertEqual(support_status(only_legal), ("NA_STRUCTURAL", ()))
        self.assertRaises(ValueError, means, [])

    def test_missing_support_not_structural_impossibility(self):
        unknown = {"M-": (True, True, True, None), "M+": (None, None, None, True)}
        self.assertEqual(support_status(unknown), ("BLOCKED", ()))

    def test_same_eligible_mother_must_also_match_offers(self):
        sample = {"good": (True, True, True, True), "ineligible": (True, False, True, True)}
        self.assertEqual(support_status(sample), ("COMMON", ("good",)))
        self.assertEqual(support_status(sample, matched_offers=False), ("BLOCKED", ()))

    def test_marginal_bounds_not_individual_necessity(self):
        self.assertEqual(marginal_necessity_bound(F(1, 2), F(1, 2)), (0, F(1, 2)))
        self.assertEqual(marginal_necessity_bound(F(3, 4), F(1, 2)), (F(1, 4), F(1, 2)))
        response_same = [(0, 0), (1, 1)]
        response_opposite = [(0, 1), (1, 0)]
        self.assertEqual(means(response_same), means(response_opposite))
        count = lambda a: sum(p == (1, 0) for p in a)
        self.assertEqual((count(response_same), count(response_opposite)), (0, 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
