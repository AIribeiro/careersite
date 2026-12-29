"""Verify the public Thinking-to-Advisory path without live service calls."""
from datetime import datetime, timezone
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import thinking_advisory as advisory
from advisory_service_visibility import SERVICE_LABELS
from page_public_services import _ADVISORY_DEFAULT_ORDER
from thinking_landing import landing


class ThinkingAdvisoryTest(unittest.TestCase):
    def test_links_and_images(self):
        order = _ADVISORY_DEFAULT_ORDER
        self.assertIn("work-value-loop", order)
        with patch.object(advisory, "service_visibility", return_value=dict.fromkeys(SERVICE_LABELS, True)), \
                patch("page_public_services._advisory_order_for_hour", return_value=order):
            html = landing()
        self.assertEqual(html.count('id="thinking-advisory"'), 1)
        self.assertEqual(html.count('href="?page=thinking#thinking-advisory"'), 1)
        self.assertEqual(html.count('data-hq-event="thinking_format_advisory"'), 1)
        section = html.split('id="thinking-advisory"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="?page=advisory"', section)
        self.assertEqual(section.count('<img '), len(order))
        self.assertEqual(section.count('class="ta-card ta-featured"'), 1)
        featured, _, edition = advisory._latest(order, datetime.now(timezone.utc))
        self.assertIn(f'class="ta-card ta-featured" href="?page={featured}"', section)
        previous = -1
        for page in (featured, *(p for p in order if p != featured)):
            href = f'href="?page={page}"'
            self.assertEqual(section.count(href), 1)
            position = section.index(href)
            self.assertGreater(position, previous)
            previous = position
            path = advisory.SERVICES[page][0]
            if page == advisory.MARKET:
                path = edition["perspectives"]["executive"]["preview_files"][0]["path"].removeprefix("static/")
            self.assertIn(f'src="app/static/{path}"', section[position:].split('</a>')[0])
            self.assertTrue((Path(__file__).resolve().parents[1] / "static" / path).is_file())

    def test_newest_visible_publication_wins_even_with_lower_traffic(self):
        rows = [
            {"key": "editorial:renewal", "date": "2027-01-03T19:00:00Z", "href": "?page=advisory-renewal"},
            {"key": "page:future", "date": "2027-03-01", "href": "?page=work-value-loop"},
            {"key": "page:paused", "date": "2027-01-05", "href": "?page=advisory-rollout"},
            {"key": "page:draft", "date": "2027-01-06", "href": "?page=work-value-loop", "status": "draft"},
        ]
        visible = ["work-value-loop", advisory.MARKET, "advisory-renewal"]
        now = datetime(2027, 1, 7, tzinfo=timezone.utc)
        with patch.object(advisory, "_releases", return_value=rows), \
                patch.object(advisory, "publication_catalogue", return_value=(
                    {"status": "published", "published_on": "2026-12-28"},
                    {"status": "withdrawn", "published_on": "2027-01-06"},
                    {"status": "published", "published_on": "2027-02-01"},
                )):
            self.assertEqual(advisory._latest(visible, now)[0], "advisory-renewal")
            self.assertEqual(advisory._latest(visible[:2], now)[0], advisory.MARKET)
            self.assertEqual(advisory._latest(visible[:1], now)[0], "work-value-loop")

    def test_paused_and_unavailable(self):
        with patch.object(advisory, "service_visibility", return_value={"market-signals": True}), \
                patch("page_public_services._advisory_order_for_hour", side_effect=OSError):
            html = advisory.advisory_collection()
        self.assertEqual(html.count('<img '), 2)
        self.assertIn('ta-featured" href="?page=advisory-market-signals"', html)
        self.assertIn('?page=advisory-market-signals', html)
        self.assertNotIn('?page=advisory-decision', html)
        with patch.object(advisory, "service_visibility", side_effect=RuntimeError):
            html = advisory.advisory_collection()
        self.assertEqual(html.count('<img '), 1)
        self.assertIn('ta-featured" href="?page=work-value-loop"', html)
        self.assertIn('?page=work-value-loop', html)
        self.assertIn('href="?page=advisory"', html)
