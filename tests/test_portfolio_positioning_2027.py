"""Approved business-facing positioning retains evidence, CV and advisory routes."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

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

    def test_welcome_leads_with_work_and_preserves_contact_and_cv(self):
        page = source("page_welcome.py")
        self.assertIn("I help organisations put AI and data to work in everyday operations", page)
        self.assertIn("How I work with teams", page)
        self.assertIn("AI governance and operating models", page)
        self.assertIn("Open to permanent and interim leadership roles across Sweden", page)
        self.assertIn('href="{escape(URL["cases"])}" target="_self" data-hq-event="welcome_explore_work"', page)
        self.assertLess(page.index("Explore my work →"), page.index('_download("intro", "text")'))
        self.assertIn('_download("closing", "ghost")', page)
        self.assertIn('data-hq-event="email_welcome_intro"', page)
        self.assertIn('data-hq-event="email_welcome"', page)
        self.assertIn("an AI prototype that translated and summarised customer interviews", page)
        self.assertIn("welcome-capabilities-grid", page)

    def test_warm_deploy_refreshes_every_positioning_renderer(self):
        import site_journey_refresh as refresh
        updated = (
            "home_employer_strip", "page_certifications", "page_presence",
            "portfolio_operating_evidence", "page_home", "page_welcome",
            "page_impact", "page_cv_downloads", "page_ai_data_governance",
            "page_public_services", "page_work_value_loop", "page_handbooks",
            "thinking_landing", "page_thinking", "site_meta",
        )
        self.assertTrue(set(updated) <= set(refresh._MODULES))
        self.assertLess(refresh._MODULES.index("thinking_landing"),
                        refresh._MODULES.index("page_thinking"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "src").mkdir()
            (root / "data").mkdir()
            (root / "data/market_signals_publication_history.json").write_text("[]")
            root = root / "src"
            for name in refresh._MODULES:
                (root / (name + ".py")).write_text("# renderer")
            (root / "site_journey.css").write_text("/* style */")
            loaded = {name: object() for name in refresh._MODULES}
            with patch.object(refresh, "_ROOT", root), patch.object(refresh, "_revision", None), \
                    patch.dict(sys.modules, loaded), patch.object(refresh.importlib, "reload") as reload:
                self.assertTrue(refresh.refresh_journey_modules())
                self.assertEqual(reload.call_count, len(loaded))
                self.assertFalse(refresh.refresh_journey_modules())
                (root / "page_public_services.py").write_text("# new advisory copy")
                self.assertTrue(refresh.refresh_journey_modules())
                self.assertEqual(reload.call_count, len(loaded) * 2)


if __name__ == "__main__":
    unittest.main()
