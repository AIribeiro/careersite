"""Unit and widget regression tests for first-contact Advisory registration."""
from __future__ import annotations
import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class AdvisoryRegistrationTests(unittest.TestCase):
    def source(self, path: str) -> str:
        return (ROOT / path).read_text(encoding="utf-8")

    def test_modules_parse(self):
        for name in ("src/page_advisory_portal.py", "src/page_reader_native.py"):
            ast.parse(self.source(name), filename=name)

    def test_verified_intake_and_privacy_guards(self):
        from page_advisory_portal import _validate_intake
        valid = {
            "first_name": "Alex",
            "last_name": "Morgan",
            "organization": "Example Company",
            "role_title": "Chief Strategy Officer",
            "decision_context": "Evaluate whether to scale two AI pilots.",
            "advisory_focus": "AI strategy and investment priorities",
            "decision_horizon": "1–3 months",
        }
        result = _validate_intake(valid)
        self.assertEqual(result["last_name"], "Morgan")
        self.assertEqual(result["decision_horizon"], "1–3 months")
        for invalid in (
            {**valid, "last_name": ""},
            {**valid, "organization": ""},
            {**valid, "role_title": ""},
            {**valid, "decision_context": "short"},
            {**valid, "advisory_focus": "unregistered-option"},
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    _validate_intake(invalid)

    def test_privacy_notice_links_use_branded_domain(self):
        from page_advisory_portal import PRIVACY_NOTICE_URL
        self.assertEqual(
            PRIVACY_NOTICE_URL,
            "https://jairribeiro.com/?page=privacy",
        )
        source = self.source("src/page_advisory_portal.py")
        self.assertNotIn("](?page=privacy)", source)
        self.assertGreaterEqual(
            source.count("[Privacy & Data notice]({PRIVACY_NOTICE_URL})"),
            3,
        )
        self.assertNotIn('st.checkbox("I have read the Privacy & Data notice.")', source)

    def test_registration_widget_tree(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(
            str(ROOT / "tests" / "advisory_registration_smoke_app.py"),
            default_timeout=30,
        ).run()
        self.assertFalse(app.exception, [str(x.message) for x in app.exception])
        self.assertTrue(any("Advisory account" == x.label for x in app.radio))
        labels = [x.label for x in app.text_input]
        self.assertEqual(labels, ["First name *", "Email address *"])
        self.assertFalse(app.text_area)
        self.assertFalse(app.selectbox)
        self.assertFalse(app.checkbox, "Privacy notice is information, not consent")
        self.assertTrue(any("Send verification link · Continue registration" in x.label for x in app.button))

    def test_returning_advisory_sign_in_does_not_demand_registration(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(
            str(ROOT / "tests" / "advisory_registration_smoke_app.py"),
            default_timeout=30,
        ).run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("Sign in to advisory").run()
        self.assertFalse(app.exception, [str(x.message) for x in app.exception])
        labels = [x.label for x in app.text_input]
        self.assertIn("Email address", labels)
        self.assertNotIn("Organization *", labels)
        self.assertNotIn("Professional email *", labels)


    def test_authenticated_login_explicitly_clears_stale_form(self):
        """The old form must vanish before rendering an authenticated shell."""
        from unittest.mock import patch
        from page_advisory_portal import _finish_advisory_authentication
        actions = []

        class LoginSurface:
            def empty(self):
                actions.append("clear old sign-in form")

        with patch("page_advisory_portal.st.session_state", {"advisory_auth_mode": "Sign in to advisory"}), \
             patch("page_advisory_portal.st.rerun", side_effect=lambda: actions.append("rerun")):
            _finish_advisory_authentication(LoginSurface())
        self.assertEqual(actions, ["clear old sign-in form", "rerun"])

    def test_advisory_signin_uses_stable_replaceable_auth_surface(self):
        source = self.source("src/page_advisory_portal.py")
        self.assertIn("auth_surface = st.empty()", source)
        self.assertIn("with auth_surface.container():", source)
        self.assertIn("_advisory_login(auth_surface)", source)
        self.assertIn("_finish_advisory_authentication(auth_surface)", source)
        self.assertLess(
            source.index("auth_surface.empty()", source.index("def _finish_advisory_authentication")),
            source.index("st.rerun()", source.index("def _finish_advisory_authentication")),
        )

    def test_password_setup_widget_is_first_step_after_email_confirmation(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(
            str(ROOT / "tests" / "advisory_password_setup_smoke_app.py"),
            default_timeout=30,
        ).run()
        self.assertFalse(app.exception, [str(x.message) for x in app.exception])
        labels = [x.label for x in app.text_input]
        self.assertIn("New or existing password", labels)
        self.assertIn("Confirm password", labels)
        self.assertTrue(any("activate my account" in x.label for x in app.button))
        self.assertFalse(app.radio)

    def test_advisory_password_amr_is_checked_by_authenticated_rpc(self):
        from unittest.mock import patch
        from page_advisory_portal import _password_authenticated
        session = {"access_token": "test-not-real"}
        with patch("page_advisory_portal._request_json", return_value=True) as call:
            self.assertTrue(_password_authenticated(session))
            self.assertIn("portfolio_advisory_password_session_v1", call.call_args.args[1])
            self.assertEqual(call.call_args.kwargs["token"], "test-not-real")
        with patch("page_advisory_portal._request_json", return_value=False):
            self.assertFalse(_password_authenticated(session))

    def test_confirmation_link_uses_password_setup_not_otp_code(self):
        source = self.source("src/page_advisory_portal.py")
        self.assertIn("_consume_query_verification()", source)
        self.assertIn("_first_password_form(session, user)", source)
        self.assertIn('with st.form("advisory_first_password"', source)
        self.assertIn('with st.form("advisory_existing_password"', source)
        self.assertIn('_set_reader_password(session, str(password))', source)
        self.assertIn('_password_signin(str(user["email"]).strip().lower(), str(password))', source)
        self.assertNotIn('with st.form("advisory_email_code")', source)
        self.assertNotIn('Email my sign-in link', source)
        self.assertIn('Send verification link · Continue registration', source)
        self.assertIn('with st.form("advisory_password_signin"', source)

    def test_supabase_same_password_is_idempotent_for_advisory_activation(self):
        from unittest.mock import patch
        from page_advisory_portal import (
            _complete_advisory_password_setup, _existing_password_error,
        )
        session = {"access_token": "test-token"}
        user = {"id": "test-id", "email": "example@company.test"}
        existing = RuntimeError(
            "Supabase request failed (422): New password should be different from the old password."
        )
        self.assertTrue(_existing_password_error(existing))
        self.assertTrue(_existing_password_error(RuntimeError("same_password")))
        self.assertFalse(_existing_password_error(RuntimeError("invalid_token")))
        with patch("page_advisory_portal._set_reader_password", side_effect=existing) as update:
            with patch("page_advisory_portal._password_signin", return_value={"id": "test-id"}) as signin:
                self.assertTrue(
                    _complete_advisory_password_setup(session, user, "validpassphrase123")
                )
                update.assert_called_once_with(session, "validpassphrase123")
                signin.assert_called_once_with("example@company.test", "validpassphrase123")

    def test_new_password_success_and_signin_failure_are_distinguished(self):
        from unittest.mock import patch
        from page_advisory_portal import (
            _complete_advisory_password_setup, AdvisoryPasswordSigninPending,
        )
        session = {"access_token": "test-token"}
        user = {"id": "test-id", "email": "example@company.test"}
        with patch("page_advisory_portal._set_reader_password", return_value=None):
            with patch("page_advisory_portal._password_signin", return_value={"id": "test-id"}):
                self.assertFalse(
                    _complete_advisory_password_setup(session, user, "newpassphrase123")
                )
        with patch("page_advisory_portal._set_reader_password", return_value=None):
            with patch("page_advisory_portal._password_signin", side_effect=RuntimeError("temporary")):
                with self.assertRaises(AdvisoryPasswordSigninPending):
                    _complete_advisory_password_setup(session, user, "newpassphrase123")
        with patch("page_advisory_portal._set_reader_password", side_effect=RuntimeError("invalid JWT")):
            with patch("page_advisory_portal._password_signin") as signin:
                with self.assertRaisesRegex(RuntimeError, "invalid JWT"):
                    _complete_advisory_password_setup(session, user, "newpassphrase123")
                signin.assert_not_called()

    def test_password_activation_can_resume_without_repeating_update(self):
        source = self.source("src/page_advisory_portal.py")
        self.assertIn('"advisory_password_saved_user_id"', source)
        self.assertIn('with st.form("advisory_finish_password_signin"', source)
        self.assertIn('st.session_state["advisory_password_saved_user_id"] = account_id', source)
        self.assertIn("class AdvisoryPasswordSigninPending", source)
        self.assertIn("def _complete_advisory_password_setup(", source)

    def test_reader_magic_link_cannot_open_advisory_account(self):
        source = self.source("src/page_advisory_portal.py")
        self.assertLess(source.index("if not _password_authenticated(session):",
                                     source.index("def render_advisory_portal")),
                        source.index("_get_advisory_profile(session, user)",
                                     source.index("def render_advisory_portal")))
        self.assertIn("Verified email is identity proof, not permission to use Advisory", source)


if __name__ == "__main__":
    unittest.main()
