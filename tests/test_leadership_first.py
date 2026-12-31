"""Public journey, attribution, quote integrity and selective reading."""
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_home import home
from page_certifications import certifications
from page_cv_downloads import cv_downloads
from page_welcome import welcome
from site_journey import URL
from html import unescape


class LeadershipFirst(unittest.TestCase):
    def test_order_links_and_approved_excerpts(self):
        with patch("page_home.home_featured_article", return_value="EDITORIAL"), patch("site_journey.query", return_value={}):
            doc = home().split("<main>")[1]
            intro = welcome()
        positions = [doc.index(item) for item in (
            'class="hero home-hero"', 'id="leadership-in-practice"', 'class="home-scope"',
            'id="team-lesson"', 'Former Chief People Officer', 'My former direct manager', 'id="career-employers-title"', 'EDITORIAL')]
        self.assertEqual(positions, sorted(positions))
        reviews = json.loads((ROOT / "data/linkedin_recommendations.json").read_text())["reviews"]
        originals = {r["name"]: r["quote"] for r in reviews}
        roles = {"Former Chief People Officer": "Marco Autorino", "My former direct manager": "Claes Sandros"}
        visible = re.sub(r"<[^>]*>", "", doc.split('id="leadership-in-practice"')[1].split('class="career-employers"')[0])
        for private_name in ("MSX", "Volvo", *roles.values()):
            self.assertNotIn(private_name, visible)
        for markup in (doc, intro):
            self.assertIn("permanent and interim leadership roles across Sweden", markup)
            self.assertIn("about-professional-conversation.webp", markup)
            self.assertIn(URL["recommendations"], unescape(markup))
            excerpts = re.findall(r'<blockquote>“(.*?)”</blockquote>\s*<figcaption><strong>(.*?)</strong>', markup)
            self.assertEqual(len(excerpts), 2)
            for quote, name in excerpts:
                self.assertIn(unescape(quote), originals[roles.get(name, name)])
        self.assertEqual(doc.count('data-hq-event="home_evidence_'), 4)
        self.assertEqual(doc.count('data-hq-event="home_case_'), 4)
        self.assertIn('data-hq-event="cv_download_executive_home"', doc)
        self.assertIn('href="?page=impact&amp;chapter=cases"', doc)

    def test_certificates_and_contact(self):
        with patch("site_journey.query", return_value={}):
            cert = certifications()
            contact = cv_downloads()
        self.assertEqual(cert.count('class="learning-group"'), 3)
        opening = cert.split('<details class="learning-group">')[0]
        self.assertEqual(opening.count("Verify credential ↗"), 3)
        self.assertEqual(opening.count('data-hq-event="impact_learning_'), 3)
        self.assertIn("EITCA/AI Artificial Intelligence Academy", cert)
        self.assertIn("OpenAI", cert)
        self.assertLess(contact.index('id="cv-downloads"'), contact.index('<section class="ledger"'))
        self.assertIn("permanent and interim", contact)
        for key in ("impact_contact_cases", "contact_personal_route", "contact_advisory_route"):
            self.assertIn('data-hq-event="' + key + '"', contact)
