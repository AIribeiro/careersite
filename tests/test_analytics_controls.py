from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


class AnalyticsControlTests(unittest.TestCase):
    def test_short_reporting_windows_are_public_and_read_only(self) -> None:
        import page_analytics

        self.assertEqual(page_analytics.REPORTING_WINDOW_LABELS["last_hour"], "Last hour")
        self.assertEqual(page_analytics.REPORTING_WINDOW_LABELS["today"], "Today")
        source = (ROOT / "src/page_analytics_v2.py").read_text(encoding="utf-8")
        self.assertIn(
            "initialize_editorial_reporting_period(st.session_state)", source
        )
        aggregate_overview = (ROOT / "src/page_public_portfolio_overview.py").read_text(
            encoding="utf-8"
        )
        self.assertIn("initialize_editorial_reporting_period(st.session_state)", aggregate_overview)
        self.assertNotIn('st.session_state[WINDOW_KEY] = "this_week"', aggregate_overview)
        self.assertIn("Return to automatic reporting period", aggregate_overview)
        self.assertIn("on_change=remember_reporting_period", source)
        # The current reporting window selects the first period with data
        # (last hour, Today, then progressively longer) instead of a fixed 7d.

        hour_payload = page_analytics._dashboard_payload("last_hour")
        today_payload = page_analytics._dashboard_payload("today")
        month_payload = page_analytics._dashboard_payload("30d")

        self.assertEqual(hour_payload["p_window"], "last_hour")
        self.assertEqual(today_payload["p_window"], "today")
        self.assertEqual(
            month_payload,
            {
                "p_token": page_analytics.PUBLIC_DASHBOARD_TOKEN,
                "p_days": 30,
                "p_window": "days",
            },
        )

        source = (ROOT / "src/page_analytics.py").read_text(encoding="utf-8")
        self.assertNotIn("Access code", source)
        self.assertNotIn("Open analytics", source)
        self.assertNotIn("Log out", source)
        self.assertNotIn("Reset analytics to a new zero baseline", source)
        self.assertNotIn("_reset_analytics", source)
        self.assertNotIn("site_admin_auth", source)
        self.assertNotIn("site_admin_store", source)

    def test_extended_first_party_metrics_are_present(self) -> None:
        client = (ROOT / "src/site_analytics.py").read_text(encoding="utf-8")
        dashboard = (ROOT / "src/page_analytics.py").read_text(encoding="utf-8")

        for token in (
            "jair_statistics_choice_v1", "CONSENT_GATE_JS",
            "tracking_version: 9", "utm_campaign", "session_id",
        ):
            self.assertIn(token, client)
        payload = client.split("const payload = {{", 1)[1].split("}};", 1)[0]
        for restored in ("device_type:", "browser_family:", "os_family:",
                         "session_elapsed_ms:", "engaged_ms:", "hover_ms:"):
            self.assertIn(restored, payload)
        for restored in ("timezone:", "viewport_width:", "screen_width:",
                         "viewport_height:", "screen_height:", "referrer_host:",
                         "connection_type:", "orientation:"):
            self.assertIn(restored, payload)
        for excluded in ("hardware_concurrency:", "device_memory_gb:"):
            self.assertNotIn(excluded, payload)
        for label in ("Recorded audience actions", "Page opens", "Article opens",
                      "Clicks & navigation", "CV downloads",
                      "Audio starts / completes"):
            self.assertIn(label, dashboard)

        for label in (
            "Career site intelligence",
            "Session trend",
            "Depth of exploration",
            "Device mix",
            "Operating systems",
            "Country",
            "Browser language",
            "Job-search sources",
            "Active time distribution",
            "Sessions by hour",
            "Sessions by weekday",
            "Page exploration",
            "About & profile pages",
            "Credentials & Certifications",
            "Speaking & Publications",
        ):
            self.assertIn(label, dashboard)

        self.assertIn("No raw IP addresses", dashboard)
        self.assertIn("Duration unconfirmed", dashboard)
        self.assertIn("median_active_seconds", dashboard)
        self.assertIn("avg_active_seconds", dashboard)
        self.assertIn('DASHBOARD_RPC = "careersite_analytics_dashboard_v2"', dashboard)
        self.assertIn("FIRST_HEARTBEAT_MS = 5000", client)
        self.assertIn("HEARTBEAT_MS = 10000", client)
        self.assertIn("SESSION_TIMEOUT_MS = 30 * 60 * 1000", client)
        self.assertIn("jair_hq_last_active_v3", client)
        self.assertIn("browser_automation", client)  # QA traffic is retained and filtered at reporting time.
        self.assertIn("application", client)
        self.assertIn("test", client)
        self.assertIn("st.vega_lite_chart", dashboard)
        self.assertNotIn("st.dataframe", dashboard)
        self.assertIn("localStorage", client)
        self.assertIn("if (choice() !== 'yes')", client)
        self.assertIn("def _page_rows", dashboard)
        self.assertIn('data.get("pages", [])', dashboard)

    def test_duration_format_never_labels_positive_subsecond_time_as_zero(self) -> None:
        import page_analytics

        self.assertEqual(page_analytics._seconds(0), "—")
        self.assertEqual(page_analytics._seconds(0.03), "<1s")
        self.assertEqual(page_analytics._seconds(0.9), "<1s")
        self.assertEqual(page_analytics._seconds(1.1), "1s")

    def test_page_rows_hide_zero_activity_and_normalize_counts(self) -> None:
        import page_analytics

        rows = [
            {
                "page": "home",
                "page_label": "Home",
                "page_family": "Core",
                "sessions": "2",
                "page_views": "3",
            },
            {
                "page": "contact",
                "page_label": "Contact",
                "page_family": "Core",
                "sessions": 0,
                "page_views": 0,
            },
        ]

        prepared = page_analytics._page_rows(rows)

        self.assertEqual(len(prepared), 1)
        self.assertEqual(prepared[0]["page"], "home")
        self.assertEqual(prepared[0]["sessions"], 2)
        self.assertEqual(prepared[0]["page_views"], 3)
        self.assertIsInstance(prepared[0]["sessions"], int)
        self.assertIsInstance(prepared[0]["page_views"], int)

    def test_campaign_labels_keep_tracking_values_stable(self) -> None:
        import page_analytics

        rows = [
            {
                "channel": "LinkedIn",
                "source": "linkedin",
                "campaign": "dailyquote",
                "sessions": "3",
                "engaged_sessions": "2",
                "evidence_verified_sessions": "1",
                "hiring_intent_sessions": "0",
            }
        ]

        prepared = page_analytics._campaign_rows(rows)

        self.assertEqual(prepared[0]["campaign"], "dailyquote")
        self.assertEqual(prepared[0]["campaign_label"], "Daily Quotes")
        self.assertEqual(prepared[0]["sessions"], 3)

        malformed = page_analytics._campaign_rows(
            [
                {
                    "channel": "LinkedIn",
                    "source": "linkedin?role=dailyquote",
                    "campaign": "untagged",
                    "sessions": 1,
                }
            ]
        )
        self.assertEqual(malformed[0]["campaign_label"], "Daily Quotes")

        attribution = page_analytics._attribution_rows(
            [{"attribution_source": "linkedin?role=dailyquote", "sessions": 1}]
        )
        self.assertEqual(attribution[0]["attribution_source"], "linkedin")

    def test_dashboard_has_no_user_authentication_gate(self) -> None:
        dashboard = (ROOT / "src/page_analytics.py").read_text(encoding="utf-8")
        wrapper = (ROOT / "src/page_analytics_v2.py").read_text(encoding="utf-8")
        article = (ROOT / "src/page_article_analytics.py").read_text(encoding="utf-8")

        self.assertIn('PUBLIC_DASHBOARD_TOKEN = "public-readonly-v1"', dashboard)
        self.assertNotIn("careersite_analytics_access_code", dashboard)
        self.assertNotIn("careersite_analytics_reset_pending", dashboard)
        self.assertNotIn("Access code", dashboard)
        self.assertNotIn("access_code", article)
        self.assertNotIn("careersite_analytics_access_code", wrapper)
        self.assertIn("render_article_analytics()", wrapper)



if __name__ == "__main__":
    unittest.main()
