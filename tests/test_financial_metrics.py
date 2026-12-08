"""Formula unit tests and independently transcribed FY2026 audit anchors."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_dashboard import (
    check_identities,
    compound_growth,
    growth,
    operating_metrics,
    positive_ratio,
    read_normalized,
)

DATA = ROOT / "public" / "data"


class MetricLogicTest(unittest.TestCase):
    def test_denominator_and_growth_edge_cases(self):
        self.assertIsNone(positive_ratio(100, None))
        self.assertIsNone(positive_ratio(100, 0))
        self.assertIsNone(positive_ratio(100, -8))
        self.assertIsNone(positive_ratio(None, 100))
        self.assertEqual(positive_ratio(0, 100), 0)
        self.assertEqual(positive_ratio(-10, 100), -0.1)
        self.assertEqual(growth(0, 100), -1)
        self.assertAlmostEqual(growth(-10, 100), -1.1)
        self.assertIsNone(growth(80, -100))
        self.assertIsNone(growth(80, 0))
        self.assertIsNone(compound_growth(-200, 10, 5))
        self.assertIsNone(compound_growth(0, 10, 5))
        self.assertIsNone(compound_growth(100, 0, 5))
        self.assertAlmostEqual(compound_growth(32, 1, 5), 1)

    def test_average_uses_contiguous_years_and_requires_both_values(self):
        amounts = {
            2016: {"assets": 150, "equity": 60},
            2017: {"assets": 250, "equity": 140, "revenue": 400, "net_income": 40},
            2019: {"assets": 350, "equity": 200, "revenue": 500, "net_income": 90},
        }
        result = operating_metrics(amounts, {})
        self.assertAlmostEqual(result[2017]["roe"], 40 / 100)
        self.assertAlmostEqual(result[2017]["roa"], 40 / 200)
        self.assertAlmostEqual(result[2017]["asset_turnover"], 400 / 200)
        self.assertAlmostEqual(result[2017]["equity_multiplier"], 200 / 100)
        self.assertAlmostEqual(result[2017]["dupont_roe"], result[2017]["roe"])
        for key in ("roe", "roa", "asset_turnover", "equity_multiplier", "dupont_roe", "revenue_growth"):
            self.assertIsNone(result[2019][key], key)

    def test_missing_borrowings_do_not_become_zero(self):
        amounts = {
            2025: {"long_term_debt": 30, "current_long_term_debt": 2, "finance_lease_liability": 20},
            2026: {"long_term_debt": 21, "current_long_term_debt": 6, "short_term_debt": 0,
                   "finance_lease_liability": 45},
        }
        result = operating_metrics(amounts, {})
        self.assertIsNone(result[2025]["interest_bearing_debt"])
        self.assertEqual(result[2026]["interest_bearing_debt"], 27)

    def test_segment_yoy_requires_explicit_comparability(self):
        key = "segment_intelligent_cloud_revenue"
        amounts = {2023: {key: 50}, 2024: {key: 60}, 2025: {key: 90}, 2026: {key: 120}}
        groups = {(2023, key): "", (2024, key): "new", (2025, key): "new", (2026, key): "new"}
        result = operating_metrics(amounts, groups)
        self.assertIsNone(result[2023]["segment_cloud_growth"])
        self.assertIsNone(result[2024]["segment_cloud_growth"])
        self.assertAlmostEqual(result[2025]["segment_cloud_growth"], 0.5)
        self.assertAlmostEqual(result[2026]["segment_cloud_growth"], 1 / 3)

    def test_reconciliation_distinguishes_missing_and_failed_inputs(self):
        raw = {2026: {
            "assets": 203_000_000, "liabilities": 75_000_000, "equity": 125_000_000,
            "operating_cash_flow": 165_000_000, "investing_cash_flow": -75_000_000,
            "financing_cash_flow": -99_000_000, "fx_effect": 1_000_000,
            "net_cash_change": -8_000_000, "cash_beginning": 108_000_000,
            "cash_ending": 100_000_000, "cash_and_equivalents": 100_000_000,
        }}
        checks = {row["check"]: row for row in check_identities(operating_metrics(raw, {}), [2026])}
        self.assertEqual(checks["资产 = 负债 + 权益"]["status"], "fail")
        self.assertEqual(checks["毛利润 = 营业收入 − 营业成本"]["status"], "na")
        self.assertEqual(checks["现金净变动 = 经营 + 投资 + 筹资现金流 + 汇率影响"]["status"], "pass")
        self.assertEqual(checks["期末现金 = 期初现金 + 现金净变动"]["status"], "pass")

    def test_restructuring_reconciles_operating_income(self):
        raw = {2017: {
            "gross_profit": 55_000_000, "research_and_development": 5_000_000,
            "sales_and_marketing": 4_000_000, "general_and_administrative": 3_000_000,
            "restructuring_expense": 2_000_000, "operating_income": 41_000_000,
        }}
        checks = {row["check"]: row for row in check_identities(operating_metrics(raw, {}), [2017])}
        self.assertEqual(checks["营业利润 = 毛利润 − 已列示经营费用"]["delta"], 0)

    def test_annual_source_reader_rejects_bad_units_quarters_and_duplicate_keys(self):
        base = {"year": "2026", "statement": "income", "key": "revenue", "value": "10",
                "unit": "USD", "source_id": "ar26", "period_start": "2025-07-01",
                "period_end": "2026-06-30"}
        scenarios = (
            ([base, base], "Duplicate"),
            ([dict(base, unit="EUR")], "Unexpected monetary unit"),
            ([dict(base, period_start="2026-04-01")], "Nonannual duration"),
            ([dict(base, period_end="2026-03-31")], "Nonfiscal end"),
            ([dict(base, source_id="")], "Missing official provenance"),
        )
        for records, message in scenarios:
            with self.subTest(message=message), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "normalized.csv"
                with path.open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(base))
                    writer.writeheader()
                    writer.writerows(records)
                with self.assertRaisesRegex(ValueError, message):
                    read_normalized(path)


@unittest.skipUnless((DATA / "dashboard.json").exists(), "Run python scripts/build_dashboard.py after data acquisition")
class PublishedFinancialDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((DATA / "dashboard.json").read_text(encoding="utf-8"))
        cls.series = cls.data["series"]

    def test_latest_amounts_match_official_printed_statements(self):
        # https://www.microsoft.com/investor/reports/ar26/index.html
        # Audit sections: Income Statements, Balance Sheets, Cash Flows Statements, Notes 3, 14 and 18.
        anchors = {
            "revenue": 331839, "gross_profit": 225465, "operating_income": 155237,
            "net_income": 133749, "assets": 758376, "liabilities": 315989,
            "equity": 442387, "current_assets": 207710, "current_liabilities": 168825,
            "operating_cash_flow": 182935, "investing_cash_flow": -139500,
            "financing_cash_flow": -52546, "capital_expenditure": 115948,
            "fx_effect": -196, "net_cash_change": -9307, "interest_expense": 3051,
            "finance_lease_liability": 66594,
            "segment_productivity_revenue": 139996, "segment_intelligent_cloud_revenue": 137791,
            "segment_personal_computing_revenue": 54052,
        }
        for key, amount in anchors.items():
            self.assertEqual(self.series[key]["2026"], amount, key)

    def test_latest_metrics_match_independent_calculation(self):
        anchors = {
            "gross_margin": 225465 / 331839,
            "net_margin": 133749 / 331839,
            "roa": 133749 / ((758376 + 619003) / 2),
            "roe": 133749 / ((442387 + 343479) / 2),
            "quick_ratio": (20935 + 55908 + 80876) / 168825,
            "interest_bearing_debt": 9227 + 31067,
            "interest_coverage": 155237 / 3051,
            "asset_turnover": 331839 / ((758376 + 619003) / 2),
            "days_receivable": 365 * ((80876 + 69905) / 2) / 331839,
            "cash_conversion_cycle": -33.404948343390146,
            "revenue_growth": 331839 / 281724 - 1,
            "operating_cash_to_net_income": 182935 / 133749,
            "free_cash_flow": 182935 - 115948,
        }
        for key, amount in anchors.items():
            self.assertAlmostEqual(self.series[key]["2026"], amount, places=10, msg=key)

    def test_live_dashboard_reconciles_and_preserves_missing_values(self):
        years = self.data["years"]
        self.assertEqual(years, list(range(2017, 2027)))
        self.assertEqual(self.data["quality"]["summary"]["fail"], 0)
        self.assertEqual(self.data["quality"]["summary"]["pass"] + self.data["quality"]["summary"]["na"],
                         len(self.data["quality"]["checks"]))
        self.assertIsNone(self.series["segment_cloud_growth"]["2024"])
        self.assertIn("呈报口径", self.data["missing"]["segment_cloud_growth"]["2024"])
        for year in years:
            for key in ("revenue", "net_income", "assets", "equity", "operating_cash_flow", "free_cash_flow"):
                self.assertIsNotNone(self.series[key][str(year)], (year, key))
            for row in self.data["rows"]:
                if row["year"] != year or row["value"] is None:
                    continue
                self.assertTrue(row["source_url"].startswith("https://"), row)
                self.assertAlmostEqual(row["value"] * 1_000_000, row["raw_value"], places=3, msg=row["key"])

    def test_metric_export_matches_published_dashboard(self):
        with (DATA / "metrics.csv").open(encoding="utf-8-sig", newline="") as stream:
            items = list(csv.DictReader(stream))
        self.assertEqual(len(items), len(self.series) * len(self.data["years"]))
        for item in items:
            amount = float(item["value"]) if item["value"] else None
            self.assertEqual(amount, self.series[item["key"]][item["year"]], item)
            if amount is None:
                self.assertTrue(item["na_reason"], item)


if __name__ == "__main__":
    unittest.main()
