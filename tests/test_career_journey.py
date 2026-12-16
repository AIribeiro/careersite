"""Navigation contracts for the public portfolio and member links."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import site_journey as journey
from site_portfolio_continuation import inject_portfolio_continuation


class CareerJourneyTests(unittest.TestCase):
    def test_guide_order_and_destinations(self):
        expected = ("career", "cases", "people", "recommendations", "contact")
        self.assertEqual(journey.GUIDE, expected)
        for i, step in enumerate(expected):
            q = dict(parse_qsl(urlsplit(journey.URL[step]).query))
            self.assertEqual(journey.destination(q["page"], q), step)
            self.assertEqual(journey.recommendation(step), expected[i+1] if i<4 else "")
            self.assertEqual(journey.guide(step).count('aria-current="step"'), 1)
        for case in journey.CASES:
            self.assertIn(case, journey.CHAPTERS["impact"])

    def test_client_delivery_case_is_discoverable(self):
        from portfolio_operating_evidence import case_cards, impact_evidence
        key = "client-engagement-delivery"
        self.assertIn(key, journey.CASES)
        self.assertEqual(journey.destination("impact", {"chapter": key}), key)
        self.assertEqual(set(journey.CASES), set(case_cards()))
        self.assertIn('id="client-engagement-delivery"', impact_evidence())
        self.assertIn("contractual deliverables", case_cards()[key])
        self.assertIn("#role-ibm", case_cards()[key])
        self.assertIn("Client engagement &amp; delivery", journey.header("impact", ""))

    def test_warm_release_refresh_repairs_stale_client_route(self):
        import page_impact
        import site_journey_release as release

        key = "client-engagement-delivery"
        # Reproduce a cached pre-release route table alongside the new page.
        with patch.object(release, "_previous", None):
            release.refresh_journey_release()
            journey.LABEL.pop(key)
            journey.URL.pop(key)
            try:
                with self.assertRaises(KeyError):
                    page_impact._career()
            finally:
                # A changed release refreshes the registry before its consumers.
                with patch.object(release, "_previous", None):
                    self.assertTrue(release.refresh_journey_release())
            self.assertIn("chapter=client-engagement-delivery", page_impact._career())
            with patch("page_impact.query", return_value={"chapter": "career"}), patch(
                "page_impact.nav", return_value=""
            ), patch("page_impact.footer", return_value=""), patch(
                "page_impact.portfolio_next_navigation", return_value=""
            ):
                self.assertIn('id="role-ibm"', page_impact.impact())
            with patch("page_impact.query", return_value={"chapter": key}), patch(
                "page_impact.nav", return_value=""
            ), patch("page_impact.footer", return_value=""), patch(
                "page_impact.portfolio_next_navigation", return_value=""
            ):
                self.assertIn('id="client-engagement-delivery"', page_impact.impact())
            self.assertFalse(release.refresh_journey_release())

    def test_article_and_archive_context(self):
        for article, key in (("sweden-is-adopting-ai-where-it-matters", "ai-adoption-learning"),
                             ("ai-investment", "ai-portfolio-decisions"),
                             ("enterprise-ai-governance", "ai-data-governance")):
            with patch("site_portfolio_continuation.query", return_value={}):
                doc = inject_portfolio_continuation("<main></main>", "thinking", article_slug=article)
                self.assertEqual(doc, inject_portfolio_continuation(doc, "thinking"))
                self.assertIn(journey.URL[key].replace("&", "&amp;"), doc)
        self.assertEqual(journey.destination("thinking", {"weekly_ai":"archive"}), "weekly")
        self.assertEqual(journey.destination("thinking", {"article":"weekly-ai-week-48"}), "issue")

    def test_services_and_unknown_chapters(self):
        self.assertEqual(journey.destination("work-value-demo", {"view":"assess"}), "assess")
        self.assertEqual(journey.destination("readers", {"methodology":"work-value-loop"}), "workspace")
        self.assertEqual(journey.destination("impact", {"chapter":"unknown"}), "impact")
        with patch("site_journey.query", return_value={"page":"home"}):
            menu = journey.header("home","")
            self.assertNotIn("?page=analytics",menu)
            self.assertNotIn("?page=admin",menu)
            self.assertIn("?page=contact",menu)
            self.assertIn("?page=thinking&amp;weekly_ai=archive",menu)
            self.assertIn("?page=work-value-loop",menu)
            self.assertIn("AI &amp; Data Governance",menu)

