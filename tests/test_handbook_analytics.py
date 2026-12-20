"""Handbook group uses canonical library views and honest volume-level reach."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from page_handbooks_analytics import handbook_card_spec, handbook_section_rows, handbook_cta_rows, normalize_download_report
from portfolio_metric_cards import portfolio_metric_grid
from thinking_handbooks import VOLUMES


class HandbookAnalyticsTests(unittest.TestCase):
    def test_group_only_counts_the_library_page(self):
        rows = [
            {"Slug": "home", "Content": "Home", "Views": 12, "Sessions": 9},
            {"Slug": "handbooks", "Content": "Handbooks", "Views": 5, "Sessions": 4},
            {"Slug": "readers", "Content": "Readers", "Views": 4, "Sessions": 3},
        ]
        card = handbook_card_spec(rows, 13)
        self.assertEqual((card["views"], card["sessions"], card["lifetime"]), (5, 4, 13))
        self.assertEqual(card["items"], len(VOLUMES))
        self.assertEqual(card["item_unit"], "published volumes")
        self.assertEqual(len(card["rows"]), 1)
        self.assertEqual(card["rows"][0]["Content"], "Executive Handbook Library")

    def test_zero_and_unknown_lifetime(self):
        card = handbook_card_spec([], None)
        self.assertEqual(card["views"], 0)
        self.assertEqual(card["sessions"], 0)
        self.assertIsNone(card["lifetime"])
        self.assertEqual(card["rows"], [])
        placeholder = dict(card, title="Other group")
        html = portfolio_metric_grid([placeholder] * 5 + [card])
        self.assertEqual(html.count('<section class="pv-card pv-card--compact"'), 6)
        self.assertIn("06 / Research", html)
        self.assertIn("Executive Handbooks analytics", html)
        self.assertIn("--pv-grid-columns:3", html)
        self.assertIn("Lifetime unavailable", html)

    def test_only_one_comparable_section_per_volume(self):
        rows = handbook_section_rows({"section_reach": [
            {"page": "handbooks", "section_key": "handbooks-series", "reached_sessions": 30},
            {"page": "handbooks", "section_key": "handbooks-retail", "reached_sessions": 4},
            {"page": "handbooks", "section_key": "retail-consumer-business", "reached_sessions": 12},
            {"page": "handbooks", "section_key": "handbooks-samples", "reached_sessions": 3},
            {"page": "thinking", "section_key": "handbooks-finance", "reached_sessions": 99},
        ]})
        self.assertEqual([x["Sample section reached · sessions"] for x in rows], [4, 3])
        self.assertEqual(len(handbook_section_rows({})), 0)

    def test_period_and_lifetime_download_totals_and_card(self):
        report = {"preview_tracking_since": "2026-12-20T09:00:00+00:00", "preview_partial_period": True,
                  "volumes": [
                     {"volume": v[3], "preview": i, "full": i % 2, "preview_lifetime": i+2, "full_lifetime": i % 2+1}
                     for i,v in enumerate(VOLUMES)
                  ]}
        downloads = normalize_download_report(report)
        self.assertEqual(downloads["preview"], 10)
        self.assertEqual(downloads["full"], 2)
        self.assertEqual(downloads["preview_lifetime"], 20)
        card = handbook_card_spec([{"Slug":"handbooks","Views":5,"Sessions":4}], 13, downloads)
        self.assertEqual(card["views"],5)
        html = portfolio_metric_grid([card]*6)
        self.assertIn("Preview downloads",html)
        self.assertIn("Full downloads",html)
        self.assertIn("20 lifetime",html)
        self.assertIn("Downloads by volume",html)
        self.assertIn("Public Services &amp; Healthcare",html)
        self.assertIn("Partial preview coverage",html)
        for row in report["volumes"]:
            row["preview"] = None
        before = normalize_download_report(report)
        self.assertIsNone(before["preview"])
        self.assertEqual(before["full"],2)
        self.assertEqual(before["preview_lifetime"],20)
        report["volumes"][0]["full"] = 100
        with self.assertRaises(ValueError):
            normalize_download_report(report)

    def test_preview_clicks_not_claimed_as_downloads(self):
        rows = handbook_cta_rows({"cta_placements": [
            {"element_key": "handbooks_preview_finance_hero", "placement": "handbooks:finance", "exposed_sessions": 4, "click_sessions": 2},
            {"element_key": "handbooks_full_access_finance_end", "placement": "handbooks:end", "exposed_sessions": 3, "click_sessions": 1},
            {"element_key": "handbooks_preview_invalid", "click_sessions": 8},
        ]})
        self.assertEqual([row["Action"] for row in rows], ["Preview PDF link", "Full-edition access link"])
        self.assertEqual([row["Click sessions"] for row in rows], [2, 1])


if __name__ == "__main__":
    unittest.main()
