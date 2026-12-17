"""The direct welcome URL stays outside discovery and respects the app mount."""
import asyncio
from pathlib import Path
import sys
import unittest
from urllib.parse import urljoin

from starlette.requests import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from site_journey import header
from welcome_route import welcome_entry


def get(path, query="", agent="browser"):
    return asyncio.run(welcome_entry(Request({
        "type": "http", "method": "GET", "scheme": "https", "path": path,
        "headers": [(b"host", b"example.org"), (b"user-agent", agent.encode())],
        "query_string": query.encode(),
    })))


class WelcomeEntryTests(unittest.TestCase):
    def test_unlisted(self):
        for page in ("home", "welcome", "impact", "contact"):
            self.assertNotIn("page=welcome", header(page, ""))
        self.assertIn('Route("/welcome", welcome_entry', (Path(__file__).resolve().parents[1] / "app.py").read_text())

    def test_short_link_and_cloud_prefix(self):
        for prefix in ("/", "/~/+/"):
            for suffix in ("welcome", "welcome/"):
                path = prefix + suffix
                response = get(path, "embed=true&page=analytics&token=secret")
                self.assertEqual(response.status_code, 302)
                self.assertEqual(urljoin(path, response.headers["location"]),
                                 prefix + "?page=welcome&embed=true&source=outreach")
                self.assertIn("noindex", response.headers["x-robots-tag"])

    def test_attribution_and_preview(self):
        self.assertEqual(get("/welcome", "source=linkedin").headers["location"],
                         "./?page=welcome&source=linkedin")
        preview = get("/welcome", "source=test", "LinkedInBot/1.0")
        self.assertEqual(preview.status_code, 200)
        self.assertIn(b'https://jairribeiro.com/welcome', preview.body)
        self.assertIn(b'noindex', preview.body)
        self.assertNotIn(b'source=test', preview.body)
