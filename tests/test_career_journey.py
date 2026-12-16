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

    def test_closing_guide_has_each_destination_once(self):
        for index, key in enumerate(journey.GUIDE):
            q = dict(parse_qsl(urlsplit(journey.URL[key]).query))
            markup = journey.closing(q["page"], q)
            self.assertEqual(markup.count('aria-label="Career guide"'), 1)
            self.assertEqual(markup.count('aria-current="step"'), 1)
            self.assertNotIn('class="jr-back"', markup)
            self.assertNotIn('class="jr-end"', markup)
            for other in journey.GUIDE:
                url = journey.URL[other].replace("&", "&amp;")
                self.assertEqual(markup.count('href="' + url + '"'), int(key != other))
            self.assertEqual(markup.count(">Previous</small>"), int(index > 0))
            self.assertEqual(markup.count(">Next</small>"), int(index < len(journey.GUIDE)-1))
        home = journey.closing("home", {})
        self.assertEqual(home.count('aria-label="Career guide"'), 1)
        self.assertIn(">Recommended next</small>", home)

    def test_all_public_routes_have_one_navigation_footer(self):
        for key in journey.LABEL:
            q = dict(parse_qsl(urlsplit(journey.URL[key]).query))
            page = q.get("page", key)
            with self.subTest(key=key):
                markup = journey.closing(page, q)
                self.assertEqual(markup.count('aria-label="Career guide"'), 1)
                self.assertNotIn('class="jr-back"', markup)
                for step in journey.GUIDE:
                    href = journey.URL[step].replace("&", "&amp;")
                    self.assertLessEqual(markup.count('href="' + href + '"'), 1)
        with patch("site_portfolio_continuation.query", return_value={}):
            doc = inject_portfolio_continuation("<main>Home</main>", "home")
            self.assertEqual(doc.count('aria-label="Career guide"'), 1)
            self.assertEqual(doc, inject_portfolio_continuation(doc, "home"))

    def test_case_continuation_does_not_repeat_related_links(self):
        from portfolio_operating_evidence import case_cards
        for key, card in case_cards(standalone=True).items():
            closing = journey.closing("impact", {"chapter": key})
            self.assertEqual(closing.count('aria-label="Career guide"'), 1)
            for destination in (journey.PARENT[key], journey.recommendation(key)):
                url = journey.URL[destination].replace("&", "&amp;")
                self.assertEqual((card + closing).count('href="' + url + '"'), 1)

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

    def test_career_renders_with_new_client_delivery_link(self):
        import page_impact
        with patch("page_impact.query", return_value={"chapter": "career"}), \
             patch("page_impact.nav", return_value=""), \
             patch("page_impact.footer", return_value=""), \
             patch("page_impact.portfolio_next_navigation", return_value=""):
            doc = page_impact.impact()
        self.assertIn('id="role-ibm"', doc)
        self.assertIn("?page=impact&amp;chapter=client-engagement-delivery", doc)

    def test_warm_deploy_refreshes_registry_before_consumers(self):
        import site_journey_refresh as refresh
        from types import ModuleType
        from unittest.mock import call
        registry = ModuleType("site_journey")
        renderer = ModuleType("page_impact")
        with patch.dict(sys.modules, {"site_journey": registry, "page_impact": renderer}), \
             patch.object(refresh, "_MODULES", ("site_journey", "page_impact")), \
             patch.object(refresh, "_source_revision", return_value=((1, 2),)), \
             patch.object(refresh, "_revision", None), \
             patch.object(refresh.importlib, "invalidate_caches"), \
             patch.object(refresh.importlib, "reload") as reload:
            self.assertTrue(refresh.refresh_journey_modules())
            self.assertEqual(reload.call_args_list, [call(registry), call(renderer)])
            self.assertFalse(refresh.refresh_journey_modules())
            self.assertEqual(reload.call_count, 2)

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

