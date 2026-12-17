import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_lab_boq import DEFAULT_DEMO_BOQ, estimate_lab_boq
from unitree_lab_boq.cli import main as cli_main


class TestLabBoqEstimator(unittest.TestCase):
    def test_01_demo_warns_only_for_custom_quote_and_un383_cao(self) -> None:
        report = estimate_lab_boq(copy.deepcopy(DEFAULT_DEMO_BOQ))
        self.assertEqual(report.status, "WARN")
        self.assertEqual(report.robot_unit_count, 3)
        self.assertEqual(report.spare_battery_count, 4)
        self.assertEqual(report.custom_quote_only_items, 1)
        self.assertGreater(report.preowned_savings_usd, 0.0)
        codes = {f.code for f in report.findings}
        self.assertIn("CUSTOM_QUOTE_REQUIRED_ITEMS", codes)
        self.assertIn("UN383_CAO_CRATING_REMINDER", codes)

    def test_02_fully_quoted_sub300wh_passes_clean(self) -> None:
        cfg = {
            "proposal_id": "clean_pass",
            "grant_cap_usd": 40000.0,
            "import_duty_and_vat_pct": 10.0,
            "freight_and_un383_crating_usd": 1200.0,
            "commissioning_reserve_pct": 5.0,
            "semester_lead_weeks": 8,
            "require_lowlevel_sdk2": True,
            "items": [
                {
                    "sku": "go2_edu",
                    "category": "quadruped",
                    "edition": "edu",
                    "qty": 2,
                    "pricing_mode": "user_quote",
                    "unit_price_usd": 10000.0,
                    "battery_wh": 295.0,
                    "spare_batteries_included": 2,
                }
            ],
        }
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.findings, [])
        self.assertEqual(report.quoted_equipment_usd, 20000.0)

    def test_03_non_edu_air_or_pro_in_sdk2_grant_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["items"][2]["edition"] = "air"
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("NON_EDU_SKU_IN_SDK2_GRANT", {f.code for f in report.findings})

    def test_04_h1_2_or_h2_in_stage_dance_use_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["intended_use"] = "commercial_stage_dance"
        cfg["items"][0]["sku"] = "h1_2_humanoid"
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("RESEARCH_PLATFORM_MISAPPLIED_TO_STAGE_DANCE", {f.code for f in report.findings})

    def test_05_high_wh_with_zero_freight_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["freight_and_un383_crating_usd"] = 0.0
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("MISSING_UN383_CAO_FREIGHT_BUDGET", {f.code for f in report.findings})

    def test_06_over_grant_cap_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["grant_cap_usd"] = 50000.0
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("OVER_GRANT_CAP", {f.code for f in report.findings})

    def test_07_high_cap_utilization_warns_above_90pct(self) -> None:
        cfg = {
            "proposal_id": "tight_cap",
            "grant_cap_usd": 22000.0,
            "import_duty_and_vat_pct": 0.0,
            "freight_and_un383_crating_usd": 600.0,
            "commissioning_reserve_pct": 0.0,
            "items": [
                {
                    "sku": "go2_edu",
                    "category": "quadruped",
                    "edition": "edu",
                    "qty": 2,
                    "pricing_mode": "user_quote",
                    "unit_price_usd": 10000.0,
                    "spare_batteries_included": 2,
                }
            ],
        }
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "WARN")
        self.assertIn("HIGH_CAP_UTILIZATION", {f.code for f in report.findings})

    def test_08_insufficient_spare_batteries_warns(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["items"][0]["spare_batteries_included"] = 0
        cfg["items"][2]["spare_batteries_included"] = 1
        report = estimate_lab_boq(cfg)
        self.assertIn("INSUFFICIENT_SPARE_BATTERIES", {f.code for f in report.findings})

    def test_09_insufficient_semester_lead_time_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["semester_lead_weeks"] = 2
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("INSUFFICIENT_SEMESTER_LEAD_TIME", {f.code for f in report.findings})

    def test_10_custom_quote_only_keeps_new_line_none(self) -> None:
        cfg = {
            "proposal_id": "h1_2_custom_quote",
            "grant_cap_usd": 200000.0,
            "items": [
                {
                    "sku": "h1_2_research_kit",
                    "category": "humanoid",
                    "edition": "edu",
                    "qty": 1,
                    "pricing_mode": "custom_quote_only",
                    "spare_batteries_included": 1,
                }
            ],
        }
        report = estimate_lab_boq(cfg)
        self.assertEqual(report.quoted_equipment_usd, 0.0)
        self.assertIsNone(report.lines[0].new_line_usd)
        self.assertEqual(report.custom_quote_only_items, 1)

    def test_11_nan_price_or_empty_items_fails_closed(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["grant_cap_usd"] = float("nan")
        with self.assertRaises(ValueError):
            estimate_lab_boq(cfg)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg2["items"] = []
        with self.assertRaises(ValueError):
            estimate_lab_boq(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        self.assertEqual(cli_main(["demo", "--strict"]), 1)
        cfg = copy.deepcopy(DEFAULT_DEMO_BOQ)
        cfg["grant_cap_usd"] = 10000.0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "overcap.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 1)


if __name__ == "__main__":
    unittest.main()
