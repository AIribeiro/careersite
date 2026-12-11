from pathlib import Path
import unittest
from unittest.mock import patch
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

class NewsletterJourneyTests(unittest.TestCase):
    def test_native_route_and_diagnostics(self):
        main = (ROOT / "main.py").read_text()
        self.assertIn('elif PAGE == "newsletter":', main)
        self.assertIn('"work-value-demo", "newsletter"}', main)
        self.assertIn('render_newsletter()', main)

    def test_thinking_cta_and_existing_callback(self):
        thinking = (ROOT / "src/page_thinking.py").read_text()
        reader = (ROOT / "src/page_reader_native.py").read_text()
        from thinking_reader_invitation import reader_invitation
        invitation = reader_invitation()
        landing = (ROOT / "src/thinking_landing.py").read_text()
        self.assertEqual(invitation.count('href="?page=newsletter"'), 1)
        self.assertEqual(invitation.count('href="?page=readers"'), 1)
        self.assertIn("One free account. Two ways to engage.", invitation)
        self.assertIn('data-hq-event="thinking_format_newsletter">Newsletter</a>', landing)
        self.assertEqual(landing.count("{reader_invitation()}"), 1)
        self.assertNotIn('data-analytics-section="thinking-newsletter"', thinking)
        self.assertIn('target = _callback_origin(destination) + "/?page=" + destination', reader)
        self.assertIn('else "newsletter" if st.query_params.get("page") == "newsletter"', reader)

    def test_real_native_chrome_renders(self):
        from site_native_shell import native_header, native_footer
        header = native_header("thinking")
        footer = native_footer("thinking")
        self.assertIn("native-shell-header", header)
        self.assertIn("st-key-newsletter_landing", header)
        self.assertNotIn("<h1>", header)  # Landing owns its editorial hero.
        self.assertIn("Return to Thinking", footer)
        self.assertIn("Reader Library", footer)
        self.assertIn("Privacy &amp; data", footer)

    def test_anonymous_newsletter_render(self):
        from streamlit.testing.v1 import AppTest
        # Exercise the actual Streamlit form and both real shell functions.
        # No production authentication, network calls or email sends.
        script = (
            "from unittest.mock import patch\n"
            "import page_newsletter as newsletter\n"
            "with patch.object(newsletter, '_session', return_value=(None, None)), "
            "patch.object(newsletter, 'mount_native_masked_mobile_fix'):\n"
            "    newsletter.render_newsletter()\n"
        )
        app = AppTest.from_string(script, default_timeout=20).run()
        self.assertEqual(len(app.exception), 0, [str(e.message) for e in app.exception])
        self.assertIn("Email address", [widget.label for widget in app.text_input])
        self.assertIn("Subscribe and confirm my email", [widget.label for widget in app.button])

    def test_new_and_existing_subscriber_consent(self):
        import page_newsletter as n
        session = {"access_token": "test-token"}
        user = {"id": "test-user"}
        cases = [
            (False, None, True, True),
            (True, "2026-11-reader-v1", True, True),
            (True, n.NEWSLETTER_CONSENT_VERSION, True, False),
            (True, n.NEWSLETTER_CONSENT_VERSION, False, True),
            (False, None, False, False),
        ]
        for opted, version, desired, changed in cases:
            with self.subTest(opted=opted, version=version, desired=desired):
                with patch.object(n, "_register_profile", return_value={"newsletter_opt_in": opted, "consent_notice_version": version}), patch.object(n, "_request_json") as req, patch.object(n, "_log_consent") as log:
                    n._change_subscription(session, user, desired)
                    self.assertEqual(req.called, changed)
                    self.assertEqual(log.called, changed)
                    if changed:
                        payload = req.call_args.kwargs["payload"]
                        self.assertEqual(payload["newsletter_opt_in"], desired)
                        self.assertEqual(payload["consent_notice_version"], n.NEWSLETTER_CONSENT_VERSION if desired else None)
                        self.assertEqual(bool(payload["newsletter_consent_at"]), desired)
                        self.assertEqual(log.call_args.kwargs["version"], n.NEWSLETTER_CONSENT_VERSION)

    def test_back_office_uses_consent_scope(self):
        from page_owner_reader_management import _reader_origin_tag
        self.assertEqual(_reader_origin_tag({"acquisition_source": "newsletter"}), "origin:newsletter")
        admin = (ROOT / "src/page_owner_reader_management.py").read_text()
        self.assertIn('p.get("consent_notice_version") == NEWSLETTER_CONSENT_VERSION', admin)

if __name__ == "__main__":
    unittest.main()
