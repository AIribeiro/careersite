"""Verify the public Thinking-to-Advisory path without live service calls."""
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
        order = tuple(reversed(_ADVISORY_DEFAULT_ORDER))
        with patch.object(advisory, "service_visibility", return_value=dict.fromkeys(SERVICE_LABELS, True)), \
                patch("page_public_services._advisory_order_for_hour", return_value=order):
            html = landing()
        self.assertEqual(html.count('id="thinking-advisory"'), 1)
        self.assertEqual(html.count('href="?page=thinking#thinking-advisory"'), 1)
        self.assertEqual(html.count('data-hq-event="thinking_format_advisory"'), 1)
        section = html.split('id="thinking-advisory"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="?page=advisory"', section)
        self.assertEqual(section.count('<img '), len(order) + 1)
        previous = -1
        for page in ("work-value-loop", *order):
            href = f'href="?page={page}"'
            self.assertEqual(section.count(href), 1)
            position = section.index(href)
            self.assertGreater(position, previous)
            previous = position
            path = advisory.SERVICES[page][0]
            self.assertIn(f'src="app/static/{path}"', section[position:].split('</a>')[0])
            self.assertTrue((Path(__file__).resolve().parents[1] / "static" / path).is_file())

    def test_paused_and_unavailable(self):
        with patch.object(advisory, "service_visibility", return_value={"market-signals": True}), \
                patch("page_public_services._advisory_order_for_hour", side_effect=OSError):
            html = advisory.advisory_collection()
        self.assertEqual(html.count('<img '), 2)
        self.assertIn('?page=advisory-market-signals', html)
        self.assertNotIn('?page=advisory-decision', html)
        with patch.object(advisory, "service_visibility", side_effect=RuntimeError):
            html = advisory.advisory_collection()
        self.assertEqual(html.count('<img '), 1)
        self.assertIn('?page=work-value-loop', html)
        self.assertIn('href="?page=advisory"', html)
