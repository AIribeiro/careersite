"""Reader Management and aggregate registration KPI regressions."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from portfolio_reader_kpi import reader_registration_kpi
from page_owner_reader_management import (
    _effective_mailing, _csv_bytes, _admin_action, _verify_owner,
)


class ReaderManagementTests(unittest.TestCase):
    def source(self, p):
        return (ROOT / p).read_text(encoding="utf-8")

    def test_public_kpi_respects_period_and_lifetime(self):
        html = reader_registration_kpi("today", {"registered": 2, "lifetime": 12})
        self.assertIn("Registered Readers", html)
        self.assertIn("New registrations · Today", html)
        self.assertIn("2 of 12 lifetime readers", html)
        self.assertNotIn("john@example.com", html)
        self.assertIn("Verified membership", html)
        all_html = reader_registration_kpi("all", {"registered": 12, "lifetime": 12})
        self.assertIn("New registrations · All", all_html)
        unavailable = reader_registration_kpi("today", None)
        self.assertIn("Registration service temporarily unavailable", unavailable)
        self.assertNotIn(">0</strong>", unavailable)

    def test_public_dashboard_uses_same_filter_and_refresh(self):
        src = self.source("src/page_public_portfolio_overview.py")
        self.assertIn('reader_registration_totals(str(window))', src)
        self.assertIn('reader_registration_kpi(str(window), reader_counts)', src)
        self.assertIn('reader_registration_totals.clear()', src)
        self.assertIn('st.html(portfolio_metric_grid(cards))', src)
        kpi = self.source("src/portfolio_reader_kpi.py")
        self.assertIn('"careersite_registered_reader_counts_v1"', kpi)
        self.assertIn('"p_window": window', kpi)
        self.assertNotIn("portfolio_reader_profiles?select", kpi)

    def test_mailing_eligibility_requires_explicit_optin_timestamp(self):
        readers = [
            {"user_id": "a", "email": "eligible@example.com",
             "newsletter_opt_in": True, "newsletter_consent_at": "2026-11-12",
             "consent_notice_version": "2026-11-reader-v1"},
            {"user_id": "b", "email": "no-consent@example.com",
             "newsletter_opt_in": False, "newsletter_consent_at": None},
            {"user_id": "c", "email": "suppressed@example.com",
             "newsletter_opt_in": True, "newsletter_consent_at": "2026-11-12",
             "consent_notice_version": "2026-11-reader-v1"},
            {"user_id": "d", "email": "suspended@example.com",
             "newsletter_opt_in": True, "newsletter_consent_at": "2026-11-12",
             "consent_notice_version": "2026-11-reader-v1"},
            {"user_id": "e", "email": "no-timestamp@example.com",
             "newsletter_opt_in": True, "newsletter_consent_at": None},
        ]
        controls = {
            "c": {"mailing_suppressed": True},
            "d": {"account_status": "suspended"},
        }
        self.assertEqual([p["user_id"] for p in _effective_mailing(readers, controls)], ["a"])

    def test_mailing_csv_sanitizes_formula_inputs(self):
        output = _csv_bytes(
            ["First name", "Email"],
            [["=SUM(1,2)", "john@example.com"],
             ["+calc", "@attack"]],
        ).decode("utf-8-sig")
        self.assertIn("'=SUM(1,2)", output)
        self.assertIn("'+calc", output)
        self.assertIn("'@attack", output)

    def test_live_owner_validation_rejects_nonowner(self):
        with patch("page_owner_reader_management._request_json",
                   return_value={"email": "visitor@example.com"}):
            with self.assertRaises(PermissionError):
                _verify_owner({"access_token": "a-valid-looking-token"})
        with patch("page_owner_reader_management._request_json",
                   return_value={"email": "jair.ribeiro@outlook.it"}):
            self.assertEqual(_verify_owner({"access_token": "safe"}), "safe")

    def test_admin_mutations_call_atomic_audited_rpc_only(self):
        with patch("page_owner_reader_management._request_json",
                   return_value={"account_status": "suspended",
                                 "user_id": "00000000-0000-0000-0000-000000000002"}) as request:
            _admin_action("owner-token", "00000000-0000-0000-0000-000000000002",
                          "suspend")
            self.assertIn("rpc/portfolio_reader_admin_action_v1",
                          request.call_args.args[1])
            self.assertEqual(
                request.call_args.kwargs["payload"]["p_action"], "suspend")
            self.assertEqual(
                request.call_args.kwargs["token"], "owner-token")
        with self.assertRaises(ValueError):
            _admin_action("owner-token", "id", "newsletter_opt_in")

    def test_private_workspace_cannot_be_opened_by_anonymous_visitor(self):
        src = self.source("src/page_analytics_v2.py")
        self.assertIn('"readers": "Reader Management"', src)
        self.assertIn('if workspace == "readers":', src)
        self.assertIn("render_owner_reader_management(owner)", src)
        from page_analytics_v2 import _resolve_workspace
        for destination in ("private", "cms", "linkedin", "readers", "advisory", "studio-feedback"):
            self.assertEqual(_resolve_workspace(destination, False), "public")
            self.assertEqual(_resolve_workspace(destination, True), destination)
        self.assertEqual(_resolve_workspace("unknown", True), "public")
        backoffice = self.source("src/page_owner_reader_management.py")
        self.assertIn('_verify_owner(session)', backoffice)
        self.assertIn('Consent timestamp', backoffice)
        self.assertIn('account_status', backoffice)
        self.assertIn('mailing_suppressed', backoffice)
        self.assertIn('portfolio_reader_admin_action_v1', backoffice)
        self.assertNotIn("service_role", backoffice)
        self.assertNotIn("smtp", backoffice.lower())

    def test_unprovided_professional_fields_do_not_render_as_noise(self):
        from page_owner_reader_management import _professional_sections, _reader_name
        blank = {"first_name": "Marco", "last_name": "Paulo", "interests": []}
        self.assertEqual(_reader_name(blank), "Marco Paulo")
        self.assertEqual(sum(len(v) for _, v in _professional_sections(blank)), 0)
        filled = {
            "organization": "Example Group", "job_title": "AI Director",
            "city": "Gothenburg", "country": "Sweden",
            "interests": ["AI leadership", "Governance"],
        }
        groups = _professional_sections(filled)
        self.assertEqual(sum(len(v) for _, v in groups), 4)
        self.assertIn(("Location", "Gothenburg, Sweden"), groups[1][1])
        self.assertIn(("Topics of interest", "AI leadership, Governance"), groups[2][1])

    def test_editorial_eligibility_distinguishes_consent_and_suppression(self):
        from page_owner_reader_management import _editorial_state
        profile = {"newsletter_opt_in": False}
        self.assertEqual(_editorial_state(profile, {}), "No editorial opt-in")
        profile["newsletter_opt_in"] = True
        self.assertEqual(_editorial_state(profile, {}), "Opt-in record incomplete")
        profile["newsletter_consent_at"] = "2026-11-15T15:00:00Z"
        profile["consent_notice_version"] = "reader-v1"
        self.assertEqual(_editorial_state(profile, {}), "Eligible for editorial updates")
        self.assertEqual(_editorial_state(profile, {"mailing_suppressed": True}),
                         "Mailing suppressed")
        self.assertEqual(_editorial_state(profile, {"account_status": "suspended"}),
                         "Excluded · account suspended")

    def test_reader_detail_uses_concise_tabs_and_safe_escape(self):
        src = self.source("src/page_owner_reader_management.py")
        self.assertIn('"Professional context", "Reading activity", "Consent & privacy"', src)
        self.assertIn('from html import escape', src)
        self.assertIn('escape(str(value or "")[:500], quote=True)', src)
        self.assertIn('if not sections:', src)
        self.assertNotIn('"**Professional role:** "', src)

    def test_suspended_reader_cannot_reach_complete_briefing(self):
        src = self.source("src/page_reader_native.py")
        self.assertIn("rpc/portfolio_reader_member_status_v1", src)
        self.assertIn('if status != "active":', src)
        self.assertIn('st.session_state.pop("reader_native_session", None)', src)
        self.assertIn("from page_reader_native import _session",
                      self.source("src/site_cms.py"))


if __name__ == "__main__":
    unittest.main()
