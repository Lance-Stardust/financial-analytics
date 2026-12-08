"""Check representative values transcribed from Microsoft's annual-report tables."""

import json
from pathlib import Path
import unittest


DATA = Path(__file__).resolve().parents[1] / "public" / "data" / "dashboard.json"


class OfficialAnnualReportChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = json.loads(DATA.read_text(encoding="utf-8"))["series"]

    def test_annual_report_statement_anchors(self):
        # Consolidated statements, USD millions, years ended June 30.
        # FY2017 uses the restated comparative columns in the FY2018 report.
        # https://www.microsoft.com/investor/reports/ar18/index.html
        # https://www.microsoft.com/investor/reports/ar22/index.html
        # https://www.microsoft.com/investor/reports/ar26/index.html
        fixtures = {
            "2017": dict(revenue=96571, net_income=25489, assets=250312, equity=87711),
            "2022": dict(revenue=198270, net_income=72738, assets=364840, liabilities=198298,
                         equity=166542, operating_cash_flow=89035, investing_cash_flow=-30311,
                         financing_cash_flow=-58876, cash_ending=13931),
            "2026": dict(revenue=331839, net_income=133749, assets=758376, liabilities=315989,
                         equity=442387, operating_cash_flow=182935, investing_cash_flow=-139500,
                         financing_cash_flow=-52546, cash_ending=20935),
        }
        for year, expected in fixtures.items():
            for metric, amount in expected.items():
                with self.subTest(year=year, metric=metric):
                    self.assertEqual(self.series[metric][year], amount)

    def test_independent_fy2026_computations(self):
        # Official FY2026 consolidated statements include FY2025 comparative balances.
        annual = {identifier: series.get("2026") for identifier, series in self.series.items()}
        self.assertAlmostEqual(annual["gross_margin"], 225465 / 331839, places=9)
        self.assertAlmostEqual(annual["roa"], 133749 / ((619003 + 758376) / 2), places=9)
        self.assertAlmostEqual(annual["roe"], 133749 / ((343479 + 442387) / 2), places=9)
        self.assertAlmostEqual(annual["dupont_roe"], annual["roe"], places=9)
        self.assertAlmostEqual(annual["current_ratio"], 207710 / 168825, places=9)
        self.assertEqual(annual["free_cash_flow"], 182935 - 115948)
        self.assertEqual(annual["cash_ending"], 30242 + 182935 - 139500 - 52546 - 196)


if __name__ == "__main__":
    unittest.main()
