import copy
import json
from pathlib import Path
import unittest
from family_report_2351 import extend_report, family_metrics, joint_target, read_tickets

ROOT = Path(__file__).resolve().parent


class ReportTest(unittest.TestCase):
    def test_stock_release_has_no_internal_net_production(self):
        x = family_metrics([24, 24], [24-18, 24-18], [[0, 0, 0, 18]] * 2)
        self.assertEqual(x["X"], dict(net_internal_J=0, net_export_E=18, delta_inventory=-18))
        self.assertEqual(x["X"], x["Y"])
        self.assertFalse(joint_target(x))
        print("PASS fixture A: stock-only fails with J=0, E=18; delta_inventory=J-E")

    def test_both_families_produce_and_export(self):
        x = family_metrics([24, 24], [24, 24], [[18, 0, 0, 18]] * 2)
        self.assertEqual(x["X"], dict(net_internal_J=18, net_export_E=18, delta_inventory=0))
        self.assertEqual(x["X"], x["Y"])
        self.assertTrue(joint_target(x))
        with self.assertRaisesRegex(ValueError, "delta_inventory"):
            family_metrics([24, 24], [24-18, 24], [[18, 0, 0, 18]] * 2)
        print("PASS fixture B: both families have J=E=18, pass; wrong inventory rejected")

    def test_crossing_changes_material_but_not_decision(self):
        init, mid, end = [2, 1, 24, 20, 1, 5100], [1, 1, 24, 21, 1, 5100], [0, 1, 24, 22, 1, 5100]
        first, second = [[0, 0, 0, 1], [0, 0, 0, 0]], [[0, 0, 0, 2], [0, 0, 0, 0]]
        # Reporting fixture only: two accepted outward swaps take the bath from K_X=20 to 22.
        tickets = [[0, "fixture", 1, 2, 0, 0, 0, 0, "X:out", 1, "accepted",
                    init, mid, first, [0, 0], None],
                   [0, "fixture", 2, 2, 0, 0, 0, 0, "X:out", 1, "accepted",
                    mid, end, second, [0, 0], "capacity-censor"]]
        legacy = dict(pilot_rows=[dict(pair=0, arm="fixture", ticks=2, exit="capacity-censor",
                                      end=end, four_counts_order_Iplus_Iminus_R_L=second,
                                      fuel_in_out=[0, 0])])
        row = extend_report(legacy, tickets)["pilot_rows"][0]
        self.assertEqual(row["material_including_crossing"]["by_family"]["X"]["net_export_E"], 2)
        self.assertEqual(row["decision_before_first_crossing"]["by_family"]["X"]["net_export_E"], 1)
        self.assertEqual(row["material_including_crossing"]["through_tick"], 2)
        self.assertEqual(row["decision_before_first_crossing"]["through_tick"], 1)
        self.assertNotIn("material_including_crossing", legacy["pilot_rows"][0])
        print("PASS crossing fixture: separate material and pre-crossing views; input unchanged")

    def test_legacy_report_keys_and_values_are_preserved(self):
        legacy = json.loads((ROOT / "first-batch.json").read_text())
        result = extend_report(legacy, read_tickets(ROOT / "first-batch.jsonl.gz.b64"))
        reduced = copy.deepcopy(result)
        for row in reduced["pilot_rows"]:
            material = row.pop("material_including_crossing")
            decision = row.pop("decision_before_first_crossing")
            self.assertEqual(material["through_tick"], decision["through_tick"])
            self.assertEqual(material["by_family"], decision["by_family"])
            self.assertEqual(set(material["by_family"]), {"X", "Y"})
        self.assertEqual(reduced, legacy)
        print("PASS all legacy summary fields preserved; per-family decision/material agree on zero-censor archive")


if __name__ == "__main__":
    unittest.main()
