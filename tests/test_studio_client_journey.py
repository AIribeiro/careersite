"""Regression coverage for the progressive AI Decision Studio welcome."""
import unittest
from unittest.mock import patch

from page_work_value_loop import work_value_loop, JOURNEY_VIEWS
from site_reader_navigation import _parse_portfolio_route
from site_portfolio_continuation import inject_portfolio_continuation


class StudioClientJourneyTests(unittest.TestCase):
    def render(self, view):
        with patch("work_value_registration.mark"), patch(
            "advisory_service_visibility.service_enabled", return_value=False
        ):
            document = work_value_loop(view=view)
            self.assertEqual(inject_portfolio_continuation(document, "work-value-loop"), document)
            return document.split("<main", 1)[1].split("</main>", 1)[0]

    def test_welcome_is_short_and_all_choices_are_reachable(self):
        html = self.render("")
        self.assertIn("Create my free workspace", html)
        self.assertIn("Try a public assessment", html)
        self.assertIn("Download Executive Guide (PDF)", html)
        self.assertEqual(html.count('class="wvl-entry-card"'), 3)
        self.assertEqual(html.count("<section "), 2)
        for view in JOURNEY_VIEWS:
            self.assertIn("view=" + view, html)
        for heading in ("480 h", "Business Value Contract", "Will I lose my assessment", "Executive Workbench"):
            self.assertNotIn(heading, html)
        self.assertIn("page=readers&amp;methodology=work-value-loop", html)
        self.assertIn("page=work-value-demo&amp;view=assess", html)

    def test_existing_content_is_redistributed(self):
        expected = {
            "approach": ("Why this approach matters", "Business Value Contract", "Assess what AI adds"),
            "assessment": ("Quick assessment", "Business assessment", "Enterprise assessment"),
            "case-preview": ("1,800 eligible vehicle returns", "480 h", "Capacity is not cash savings"),
            "tools": ("Guided assessment", "User Handbook", "Executive Workbench", "Decision Engine", "Executive Advisory"),
            "access": ("Will I lose my assessment", "Do I need to share company data", "Is the methodology validated", "Free access. No payment details."),
        }
        for view, phrases in expected.items():
            with self.subTest(view=view):
                html = self.render(view)
                for phrase in phrases:
                    self.assertIn(phrase, html)
                self.assertIn('href="?page=work-value-loop"', html)
                self.assertIn("Create my free workspace", html)

    def test_same_session_navigation_and_unknown_route(self):
        for view in JOURNEY_VIEWS:
            self.assertEqual(
                _parse_portfolio_route("?page=work-value-loop&view=" + view),
                {"page": "work-value-loop", "view": view},
            )
        self.assertIsNone(_parse_portfolio_route("?page=work-value-loop&view=unknown"))
        self.assertIsNone(_parse_portfolio_route("?page=work-value-loop&view=approach&token_hash=secret"))
        self.assertIsNone(_parse_portfolio_route("?page=readers&view=approach"))
        self.assertEqual(self.render("unknown"), self.render(""))


if __name__ == "__main__":
    unittest.main()
