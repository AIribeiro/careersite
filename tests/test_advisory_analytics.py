import asyncio
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from starlette.requests import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from advisory_analytics import PAGES, activity_rows, advisory_visit_rows, record_workspace
from portfolio_metric_cards import _card, _download_markup
import market_preview_delivery as delivery


def card(pages, events):
    rows = advisory_visit_rows(pages)
    return _card(dict(title="Advisory", category="Services", measure="Views",
                      views=sum(r["Views"] for r in rows), sessions=0, items=len(rows),
                      item_unit="destinations", rank_title="Page views", rows=rows,
                      advisory_activity=activity_rows({"activity": events})), 5)


class AdvisoryAnalyticsTests(unittest.TestCase):
    def test_all_active_pages_and_no_unrelated_or_zero_rows(self):
        pages = [dict(Slug=slug, Views=i+1) for i, slug in enumerate(PAGES)]
        pages.extend([dict(Slug="home", Views=10), dict(Slug="advisory-quiet", Views=0)])
        html = card(pages, [])
        self.assertIn("Market Signals", html)
        self.assertIn("AI Decision Studio · Case Lab", html)
        self.assertEqual(html.count('<li class="pv-card__item">'), len(PAGES))
        self.assertNotIn("Quiet", html)
        self.assertNotIn("PDF downloads", html)
        self.assertNotIn("Content", pages[0])

    def test_downloads_only_and_one_sided_measures(self):
        for kind, other in [("preview", "Full"), ("full", "Preview")]:
            html = card([], [dict(kind=kind, item="market-jobseeker", n=4),
                             dict(kind=other.lower(), item="market-executive", n=0)])
            self.assertIn("Market Signals · Jobseeker", html)
            self.assertIn(kind.title() + " downloads", html)
            self.assertNotIn(other + " downloads", html)
            self.assertNotIn("Market Signals · Executive", html)
            self.assertNotIn(">0<", html)
            self.assertNotIn("No activity", html)
        self.assertIn("No activity", card([], []))
        self.assertNotIn(">0<", card([], []))

    def test_both_editions_and_member_opens(self):
        html = card([], [dict(kind="open", item="rollout", n=3),
                         dict(kind="full", item="market-executive", n=1),
                         dict(kind="preview", item="market-jobseeker", n=2)])
        self.assertIn("Member workspace opens", html)
        self.assertIn("AI Rollout Readiness Advisor", html)
        self.assertIn("Executive", html)
        self.assertIn("Jobseeker", html)
        self.assertNotIn(">0<", html)
        self.assertEqual(_download_markup({"preview": 0, "full": 0}), "")

    @patch("advisory_analytics.record_activity")
    def test_navigation_dedupes_widget_reruns(self, record):
        state = {}
        for view in ["workshop", "workshop", "market-signals", "workshop"]:
            record_workspace(view, {"access_token": "test"}, state)
        self.assertEqual(record.call_count, 3)

    @patch("advisory_analytics.record_activity")
    def test_preview_delivery_excludes_probes_resumes_and_errors(self, record):
        async def send(message):
            pass

        async def fetch(persona, method="GET", headers=()):
            scope = dict(type="http", method=method, headers=list(headers),
                         path_params={"edition": "2026-12-28", "perspective": persona})
            response = await delivery.market_preview_download(Request(scope))
            await response(scope, None, send)

        with tempfile.TemporaryDirectory() as folder, patch.object(delivery, "PREVIEW_DIR", Path(folder)):
            for persona in ("executive", "jobseeker"):
                path = Path(folder) / delivery.PREVIEWS["2026-12-28", persona]
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"%PDF-123456789")
                asyncio.run(fetch(persona, "HEAD"))
                asyncio.run(fetch(persona, headers=[(b"range", b"bytes=4-")]))
                asyncio.run(fetch(persona, headers=[(b"sec-purpose", b"prefetch")]))
                asyncio.run(fetch("unknown"))
                record.assert_not_called()
                asyncio.run(fetch(persona))
                record.assert_called_once_with("preview", "market-" + persona)
                record.reset_mock()
