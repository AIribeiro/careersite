"""Contracts for the unlisted, hiring-focused professional introduction."""
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_welcome import welcome
from site_components import CV_DOWNLOAD_NAME
from site_journey import URL
from site_portfolio_continuation import inject_portfolio_continuation


class Actions(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.links = {}
        self.sections = []
        self.feed(body)

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == "a":
            self.links[info["data-hq-event"]] = info
        if tag == "section":
            self.sections.append(info["data-analytics-section"])


class WelcomePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("site_journey.query", return_value={"page": "welcome"}):
            cls.html = welcome()
        cls.body = cls.html.split('<main class="welcome-page">')[1].split('</main>')[0]
        cls.actions = Actions(cls.body)

    def test_route_and_shared_design(self):
        main = (ROOT / "main.py").read_text()
        self.assertIn('elif PAGE == "welcome":', main)
        self.assertIn("render_page = welcome", main)
        self.assertIn('data-journey="welcome"', self.html)
        self.assertIn("<footer", self.html)
        self.assertNotIn('href="?page=welcome', self.html)
        self.assertEqual(inject_portfolio_continuation(self.html, "welcome"), self.html)
        self.assertIn("Career guide", inject_portfolio_continuation("<main></main>", "home"))

    def test_analytics_route_and_privacy(self):
        aggregate = (ROOT / "src/site_aggregate_traffic.py").read_text()
        meta = (ROOT / "src/site_meta.py").read_text()
        self.assertIn('"welcome"', aggregate)
        self.assertIn("page === 'welcome' ? 'noindex,follow'", meta)

    def test_five_sections_focus_on_employment(self):
        self.assertEqual(self.actions.sections, [
            "welcome-introduction", "welcome-capabilities", "welcome-examples",
            "welcome-recommendations", "welcome-connect",
        ])
        self.assertNotIn("welcome-directory", self.body)
        self.assertNotIn("?page=readers", self.body)
        self.assertNotIn("advisory", self.body.split('data-analytics-section="welcome-connect"')[0])
        self.assertIn("No sponsorship required", self.body)
        self.assertEqual(re.findall(r"<dd>(.*?)</dd>", self.body), ["80+", "100+", "4,000+", "100+"])

    def test_executive_cv_and_direct_contact(self):
        links = self.actions.links
        for position in ("intro", "closing"):
            item = links["cv_download_executive_welcome_" + position]
            self.assertEqual(item["href"], "app/static/Jair_Ribeiro_CV.pdf")
            self.assertEqual(item["download"], CV_DOWNLOAD_NAME)
        for key in ("email_welcome_intro", "email_welcome"):
            self.assertEqual(links[key]["href"], "mailto:jair@jairribeiro.com")
        self.assertEqual(links["linkedin_welcome"]["href"], "https://www.linkedin.com/in/jairribeiro")

    def test_evidence_and_recommendations_match_sources(self):
        links = self.actions.links
        for chapter in ("ai-portfolio-decisions", "operational-governance", "customer-interview-analyzer"):
            self.assertEqual(links["welcome_case_" + chapter.replace("-", "_")]["href"], URL[chapter])
        self.assertEqual(links["welcome_recommendations"]["href"], URL["recommendations"])
        archive = json.loads((ROOT / "data/linkedin_recommendations.json").read_text(encoding="utf-8"))
        quotes = {item["name"]: item["quote"] for item in archive["reviews"]}
        excerpts = re.findall(r'<blockquote>“(.*?)”</blockquote>\s*<figcaption><strong>(.*?)</strong>', self.body)
        self.assertEqual([name for _, name in excerpts], ["Marco Autorino", "Claes Sandros"])
        for excerpt, name in excerpts:
            self.assertIn(unescape(excerpt), quotes[name])
