"""Finite paper fixtures for G3 four-arm removal; no engine, files or RNG."""
import unittest

ARMS = ((0, 0), (0, 1), (1, 0), (1, 1))
MODELS = {
    "unrelated": lambda y, s: True,
    "internal": lambda y, s: y,
    "external": lambda y, s: s,
    "redundant": lambda y, s: y or s,
    "joint": lambda y, s: y and s,
}


def outcomes(model):
    return tuple(int(model(y, s)) for y, s in ARMS)


def contrasts(values):
    a, b, c, d = values
    return c - a, b - a, d - c - b + a


def adjudicate(*, common, supply, proper_switch, origin, birth, use,
               cut_confirmed=False):
    """Classify a witness, not the arm's statistical effect or G3."""
    if common is False:
        return "NA_STRUCTURAL"
    if common is not True or supply is not True or proper_switch is not True:
        return "BLOCKED"
    if cut_confirmed:
        return "REJECT_SPLICE"
    if birth is None or use is None:
        return "UNKNOWN"
    if any(a is not None and b is not None and a != b
           for a, b in zip(birth[:4], use[:4])):
        return "REJECT_SPLICE"
    if birth[4] is not None and use[4] is not None and birth[4] >= use[4]:
        return "REJECT_SPLICE"
    if any(x is None for x in (*birth, *use)):
        return "UNKNOWN"
    return {
        "internal_from_raw": "CANDIDATE_ENDOGENOUS",
        "prepared_input": "EXTERNAL_FINISHED",
        "external_write_after_raw_ingress": "EXTERNAL_WRITE",
        "joint_verified": "MIXED_ROUTE_NOT_DIRECT",
        "unrelated_internal": "NO_DESIGNATED_RETURN_IN_WITNESS",
    }.get(origin, "UNKNOWN")


class PaperOnly(unittest.TestCase):
    birth = ("run", "mother", "arm", "epoch", 2)
    use = ("run", "mother", "arm", "epoch", 3)

    def classify(self, **changes):
        data = dict(common=True, supply=True, proper_switch=True,
                    origin="internal_from_raw", birth=self.birth, use=self.use)
        return adjudicate(**(data | changes))

    def test_arm_cells(self):
        self.assertEqual({k: outcomes(f) for k, f in MODELS.items()}, {
            "unrelated": (1, 1, 1, 1), "internal": (0, 0, 1, 1),
            "external": (0, 1, 0, 1), "redundant": (0, 1, 1, 1),
            "joint": (0, 0, 0, 1),
        })

    def test_all_share_baseline(self):
        self.assertTrue(all(outcomes(f)[-1] for f in MODELS.values()))

    def test_contrasts(self):
        self.assertEqual({k: contrasts(outcomes(f)) for k, f in MODELS.items()}, {
            "unrelated": (0, 0, 0), "internal": (1, 0, 0),
            "external": (0, 1, 0), "redundant": (1, 1, -1),
            "joint": (0, 0, 1),
        })

    def test_both_off_zero_does_not_mean_each_needed(self):
        self.assertEqual(outcomes(MODELS["redundant"]), (0, 1, 1, 1))

    def test_reference_alternative_positive_both_off(self):
        self.assertEqual(outcomes(MODELS["unrelated"])[0], 1)
        self.assertEqual(self.classify(origin="unrelated_internal"),
                         "NO_DESIGNATED_RETURN_IN_WITNESS")

    def test_reject_cross_arm(self):
        self.assertEqual(self.classify(use=("run", "mother", "other", "epoch", 3)),
                         "REJECT_SPLICE")

    def test_reject_proven_reset(self):
        self.assertEqual(self.classify(cut_confirmed=True), "REJECT_SPLICE")

    def test_reject_use_as_birth(self):
        self.assertEqual(self.classify(use=self.birth), "REJECT_SPLICE")

    def test_keep_missing_unknown(self):
        self.assertEqual(self.classify(use=None), "UNKNOWN")
        self.assertEqual(self.classify(origin="joint_or_unresolved"), "UNKNOWN")

    def test_partial_metadata_is_not_proven_splice(self):
        self.assertEqual(self.classify(use=("run", "mother", "arm", None, 3)),
                         "UNKNOWN")
        self.assertEqual(self.classify(use=("run", "mother", "arm", "epoch", None)),
                         "UNKNOWN")
        self.assertEqual(self.classify(use=("run", "mother", "other", None, 3)),
                         "REJECT_SPLICE")

    def test_supply_and_switch(self):
        self.assertEqual(self.classify(supply=False), "BLOCKED")
        self.assertEqual(self.classify(proper_switch=False), "BLOCKED")
        self.assertEqual(self.classify(common=False), "NA_STRUCTURAL")
        self.assertEqual(self.classify(common=None), "BLOCKED")

    def test_origin_with_same_terminal_use(self):
        self.assertEqual(self.classify(), "CANDIDATE_ENDOGENOUS")
        self.assertEqual(self.classify(origin="prepared_input"), "EXTERNAL_FINISHED")
        self.assertEqual(self.classify(origin="joint_verified"), "MIXED_ROUTE_NOT_DIRECT")
        self.assertEqual(self.classify(origin="external_write_after_raw_ingress"), "EXTERNAL_WRITE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
