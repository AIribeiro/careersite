"""Approved business-facing positioning retains evidence, CV and advisory routes."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from portfolio_operating_evidence import home_evidence


def source(name):
    return (ROOT / "src" / name).read_text(encoding="utf-8")


class CaseLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == "a" and info.get("class") == "home-evidence-card-link":
            self.links.append(info["href"])


class PortfolioPositioningTests(unittest.TestCase):
    def test_home_invites_conversation_and_retains_cv(self):
        page = source("page_home.py")
        self.assertIn("I lead AI and data initiatives with the teams responsible for products, services and operations.", page)
        self.assertIn("What would you like to change?", page)
        self.assertIn('data-hq-event="email_home_conversation"', page)
        self.assertIn('data-hq-event="cv_choices_home"', page)
        self.assertIn('data-hq-event="cv_download_executive_home"', page)
        self.assertNotIn("Discuss an enterprise AI or Data leadership role.", page)

    def test_case_cards_use_expanded_chapters_and_bounded_evidence(self):
        content = home_evidence()
        parser = CaseLinks()
        parser.feed(content)
        self.assertEqual(parser.links, [
            "?page=impact&chapter=customer-interview-analyzer",
            "?page=impact&chapter=ai-portfolio-decisions",
            "?page=impact&chapter=ai-adoption-learning",
            "?page=impact&chapter=operational-governance",
        ])
        self.assertIn("prototype that translated and summarised customer interviews", content)
        self.assertIn("business teams kept responsibility for delivery", content)
        self.assertIn("4,000+", content)

    def test_contact_and_advisory_keep_distinct_routes(self):
        contact = source("page_cv_downloads.py")
        advisory = source("page_public_services.py")
        self.assertIn("What would you like your team to <b>do differently?</b>", contact)
        self.assertIn('data-hq-event="contact_personal_route"', contact)
        self.assertIn('data-hq-event="contact_advisory_route"', contact)
        self.assertIn('data-hq-event="email_advisory_leadership"', advisory)
        self.assertIn('data-hq-event="advisory_email_final"', advisory)
        self.assertIn("pro-bono", advisory)

    def test_metrics_keep_common_labels(self):
        home = source("page_home.py")
        contact = source("page_cv_downloads.py")
        for label in ("Shared priorities", "AI projects and prototypes",
                      "Analytics operations", "Practical AI skills"):
            self.assertIn(label, home)
            self.assertIn(label, contact)


if __name__ == "__main__":
    unittest.main()
