"""Native Streamlit reader membership.

Community Cloud can serve the Starlette GET pages but currently returns 500 on
custom HTML POSTs (even with a zero-data probe). This version performs form
submission and verification through Streamlit's supported widget channel. All
Supabase requests are issued from Python with the public/publishable API key and
the verified user's access token; no service-role key is needed.

For email links set Confirm signup + Magic Link templates to point to:
{{ .RedirectTo }}&token_hash={{ .TokenHash }}&type=email
For password recovery use: {{ .RedirectTo }}&token_hash={{ .TokenHash }}&type=recovery
Reader callback: https://jairribeiro.com/?page=readers.
Advisory callback: https://advisory.jairribeiro.com/?page=advisory-access.
Both must be allowlisted in Supabase Authentication URL Configuration.
Optionally include {{ .Token }} in each email for manual code verification.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from html import escape as html_escape
from urllib.parse import urlencode, urlsplit

import streamlit as st

from reader_membership import (
    CONSENT_VERSION,
    NEWSLETTER_CONSENT_VERSION,
    EMAIL,
    _clean_slug,
    _log_consent,
    _pdf_for_article,
    _refresh,
    _register_profile,
    _utc_now,
    _verified_user,
    has_briefing_pdf,
)
from site_assets import READERS_EMAIL, PRIVACY_EMAIL
from site_analytics import ANALYTICS_URL
from site_reader_shell import reader_footer, reader_header
from site_embedded_mobile import mount_reader_dialog_mobile_fix
from site_cms import _request_json, _rest_url, fetch_published_articles
from thinking_articles import BASE_URL

LOG = logging.getLogger("careersite.reader")

BRANDED_PREMIUM_ORIGIN = "https://jairribeiro.com"
ADVISORY_CALLBACK_ORIGIN = "https://advisory.jairribeiro.com"


def _host_origin() -> str:
    """Public-facing canonical origin for premium Reader and Advisory URLs.

    Never derive redirects from an untrusted Host header or arbitrary input.
    All premium verification links use the root branded domain.
    Supabase Auth must allowlist the root URL and its callback routes.
    """
    # The dedicated staging launcher owns its fixed, test-only callback.
    # A stale production setting can never restore the Streamlit host.
    if os.environ.get("PORTFOLIO_READER_CALLBACK_ORIGIN", "").strip() == (
        "https://jairribeiro-reader-test.streamlit.app"
    ):
        return "https://jairribeiro-reader-test.streamlit.app"
    return BRANDED_PREMIUM_ORIGIN


def _callback_origin(destination: str) -> str:
    """Fixed HTTPS callback by membership; never derived from Host headers."""
    if destination == "advisory-access":
        return ADVISORY_CALLBACK_ORIGIN
    if destination == "readers":
        return _host_origin()
    raise ValueError("Unsupported account callback destination.")


def _request_password_recovery(email: str, *, destination: str = "advisory-access") -> None:
    """Send true Supabase recovery email, not a passwordless OTP sign-in link."""
    address = str(email or "").strip().lower()
    if not EMAIL.fullmatch(address):
        raise ValueError("Enter a valid email address.")
    target = _callback_origin(destination) + "/?page=" + destination
    url = ANALYTICS_URL.rstrip("/") + "/auth/v1/recover?" + urlencode(
        {"redirect_to": target}
    )
    _request_json("POST", url, payload={"email": address}, timeout=12)


def _accept_reader_session(session: dict) -> dict:
    """Validate email and account status before accepting an Auth session."""
    if not isinstance(session, dict) or not session.get("access_token") or not session.get("refresh_token"):
        raise RuntimeError("Authentication did not establish a reader session.")
    token = str(session["access_token"])
    user = _verified_user(token)
    status = _request_json(
        "POST", _rest_url("rpc/portfolio_reader_member_status_v1"),
        token=token, payload={}, timeout=10,
    )
    if status != "active":
        raise ValueError("Reader account access is unavailable.")
    _register_profile(session, user)
    st.session_state["reader_native_session"] = session
    st.session_state["reader_native_user"] = user
    st.session_state.pop("reader_native_sent_email", None)
    # Issue one short-lived server-held ticket for a same-origin HttpOnly
    # cookie. Never move Supabase refresh tokens into browser JavaScript.
    from site_member_persistence import queue_member_session_cookie
    queue_member_session_cookie(session, user)
    if st.query_params.get("methodology") == "work-value-loop":
        from work_value_registration import mark, PREFIX as JOIN_PREFIX
        st.session_state[JOIN_PREFIX+"verified_now"]=True
        mark("access_verified")
    return user


def _verify(payload: dict) -> dict:
    session = _request_json(
        "POST", ANALYTICS_URL.rstrip("/") + "/auth/v1/verify",
        payload=payload, timeout=12,
    )
    return _accept_reader_session(session)


def _password_signin(email: str, password: str) -> dict:
    """Use Supabase Auth, never a local password table or credential cookie."""
    if not EMAIL.fullmatch(str(email or "").strip().lower()) or not password:
        raise ValueError("Valid email and password required.")
    session = _request_json(
        "POST", ANALYTICS_URL.rstrip("/") + "/auth/v1/token?grant_type=password",
        payload={"email": email.strip().lower(), "password": password},
        timeout=12,
    )
    return _accept_reader_session(session)


def _set_reader_password(session: dict, new_password: str) -> None:
    """Supabase Auth owns the secret; never persist it in reader profiles."""
    if len(new_password) < 12 or len(new_password) > 128:
        raise ValueError("Choose a password between 12 and 128 characters.")
    updated = _request_json(
        "PUT", ANALYTICS_URL.rstrip("/") + "/auth/v1/user",
        token=str(session["access_token"]),
        payload={"password": new_password}, timeout=12,
    )
    if not isinstance(updated, dict) or not updated.get("id"):
        raise RuntimeError("The password change was not confirmed.")


def _session() -> tuple[dict | None, dict | None]:
    session = st.session_state.get("reader_native_session")
    if not isinstance(session, dict):
        return None, None
    try:
        expiration = int(session.get("expires_at") or 0)
        if expiration <= time.time() + 90:
            if session.get("_cookie_backed") and not session.get("refresh_token"):
                # The fresh rotating refresh token is kept strictly in the
                # HttpOnly cookie. The HTTP bridge will renew on the next run.
                st.session_state.pop("reader_native_session", None)
                st.session_state.pop("reader_native_user", None)
                st.session_state.pop("member_restore_checked", None)
                st.session_state["member_restore_nonce"] = (
                    int(st.session_state.get("member_restore_nonce", 0)) + 1
                )
                st.rerun()
            session = _refresh(str(session.get("refresh_token") or ""))
            st.session_state["reader_native_session"] = session
            from site_member_persistence import queue_member_session_cookie
            queue_member_session_cookie(session, _verified_user(str(session["access_token"])))
        user = _verified_user(str(session.get("access_token") or ""))
        # Administrative access suspensions are enforced server-side on every
        # verified reader check. The RPC exposes only the caller's own status,
        # not internal owner notes, tags or mailing suppression.
        status = _request_json(
            "POST", _rest_url("rpc/portfolio_reader_member_status_v1"),
            token=str(session["access_token"]), payload={}, timeout=10,
        )
        if status != "active":
            st.session_state["reader_native_flash"] = (
                "error",
                "This reader account cannot access complete briefings. "
                "Please contact the portfolio owner.",
            )
            st.session_state.pop("reader_native_session", None)
            st.session_state.pop("reader_native_user", None)
            return None, None
        return session, user
    except (RuntimeError, ValueError, TimeoutError, KeyError) as exc:
        LOG.warning("Reader session refresh failed: %s", type(exc).__name__)
        st.session_state.pop("reader_native_session", None)
        st.session_state.pop("reader_native_user", None)
        # Another tab may have rotated the HTTP-only refresh cookie already.
        # Recheck the browser cookie once instead of forcing an email login.
        if session.get("refresh_token") or session.get("_cookie_backed"):
            st.session_state.pop("member_restore_checked", None)
            st.session_state["member_restore_nonce"] = (
                int(st.session_state.get("member_restore_nonce", 0)) + 1
            )
        return None, None


def _logout_member_session(session: dict) -> bool:
    """Revoke only this Supabase session, then clear both private workspaces.

    Reader and Advisory share one Auth identity. Removing local state must work
    even when the Auth API cannot be reached; no token goes into a URL or HTML.
    """
    revoked = False
    token = str(session.get("access_token") or "")
    if token:
        try:
            _request_json(
                "POST", ANALYTICS_URL.rstrip("/") + "/auth/v1/logout?scope=local",
                token=token, payload={}, timeout=10,
            )
            revoked = True
        except (RuntimeError, ValueError, TimeoutError, KeyError) as exc:
            LOG.warning("Member sign-out revocation unavailable: %s", type(exc).__name__)

    # Clear identity, draft and widget values before another account signs in
    # using this WebSocket. Do not touch owner/CMS sessions or public analytics.
    for key in list(st.session_state):
        if isinstance(key, str) and key.startswith(
            ("reader_", "advisory_", "rollout_", "scorecard_", "wvl_online_", "wvl_member_", "wvl_progress_", "wvl_follow_")
        ):
            st.session_state.pop(key, None)
    for key in ("view", "request", "pdf", "access", "signin"):
        st.query_params.pop(key, None)
    # The server can revoke this token, but a browser may also hold a
    # separate HttpOnly session cookie. Clear it before private pages render.
    from site_member_persistence import begin_member_browser_signout
    begin_member_browser_signout()
    st.session_state["reader_native_flash"] = (
        ("success", "Signed out of your Reader and Advisory account.")
        if revoked else
        ("warning", "Signed out of this browser. Supabase could not confirm "
         "server-side sign-out; the session may remain valid until it expires.")
    )
    return revoked


def member_logout_toolbar(session: dict, user: dict, *, context: str) -> None:
    """A visible, touch-friendly account control above private page content."""
    if context not in {"reader", "advisory"}:
        raise ValueError("Unsupported member sign-out context")
    identity, action = st.columns([5, 1.25], vertical_alignment="center")
    with identity:
        st.caption("SIGNED IN · " + str(user.get("email") or "Verified member"))
    with action:
        if st.button(
            "Sign out", key=context + "_member_signout",
            icon=":material/logout:", type="secondary", width="stretch",
            help="Signs out of both Reader Library and Advisory on this browser.",
        ):
            _logout_member_session(session)
            st.rerun()


def _briefing_access_request() -> tuple[str, str]:
    """Only accept a validated slug and first-party access/PDF intent."""
    page = st.query_params.get("page", "")
    article = st.query_params.get("article", "")
    pdf_flag = st.query_params.get("pdf", "")
    access_flag = st.query_params.get("access", "")
    if not all(isinstance(x, str) for x in (page, article, pdf_flag, access_flag)):
        return "", ""
    if page != "briefing" or (pdf_flag != "1" and access_flag != "1"):
        return "", ""
    slug = _clean_slug(article)
    return (slug, "pdf" if pdf_flag == "1" else "access") if slug else ("", "")


def _request_email(first_name: str, email: str, subscribe: bool, returning: bool, *, destination: str = "readers", resource_kind: str = "briefing", advisory_intake: dict | None = None) -> None:
    if destination not in {"readers", "advisory-access"}:
        raise ValueError("Unsupported account destination.")
    target = _callback_origin(destination) + "/?page=" + destination
    studio = (destination == "readers" and st.query_params.get("page") == "readers"
              and st.query_params.get("methodology") == "work-value-loop")
    if studio:
        target += "&methodology=work-value-loop"
    # Preserve the selected volume through email confirmation and passwordless
    # sign-in, including when the secure link opens in another browser tab.
    if destination == "readers" and st.query_params.get("page") == "readers" and not studio:
        from handbook_reader_access import HANDBOOKS
        handbook = str(st.query_params.get("handbook") or "")
        if handbook in HANDBOOKS:
            target += "&" + urlencode({"handbook": handbook})
    requested, purpose = _briefing_access_request() if destination == "readers" else ("", "")
    page = "briefing" if requested else ""
    if not requested and st.query_params.get("page") == "thinking" and st.query_params.get("access") == "1":
        requested = _clean_slug(st.query_params.get("article", ""))
        page, purpose = "thinking", "access"
    if requested:
        # Preserve the specific publication after email verification even
        # if the reader opens the secure link in a fresh browser tab.
        # Add same-host briefing callback patterns to the Supabase allowlist.
        target = _callback_origin(destination) + "/?" + urlencode({
            "page": page, "article": requested,
            "pdf" if purpose == "pdf" else "access": "1",
        })
    url = ANALYTICS_URL.rstrip("/") + "/auth/v1/otp?" + urlencode({"redirect_to": target})
    data = {} if returning else {
        "reader_first_name": first_name,
        "reader_editorial_opt_in": bool(subscribe),
        "reader_notice_version": NEWSLETTER_CONSENT_VERSION if subscribe and (st.query_params.get("page") == "newsletter" or destination == "readers") else CONSENT_VERSION,
        "reader_acquisition_source": (
            "advisory" if destination == "advisory-access"
            else "newsletter" if st.query_params.get("page") == "newsletter"
            else "decision_studio" if studio
            else "weekly_ai" if resource_kind == "weekly_ai"
            else "articles" if resource_kind == "article"
            else "briefings"
        ),
    }
    if destination == "advisory-access" and not returning and advisory_intake:
        # Staged profile fields are not used for authorization. Revalidate
        # after verifying the user's email, before writing the protected profile.
        fields = {
            "first_name": 80,
            "last_name": 80,
            "organization": 180,
            "role_title": 160,
            "decision_context": 1200,
            "advisory_focus": 90,
            "decision_horizon": 60,
        }
        data["advisory_intake_v1"] = True
        for field, limit in fields.items():
            data["advisory_" + field] = str(advisory_intake.get(field) or "").strip()[:limit]
    _request_json("POST", url, payload={
        "email": email, "create_user": not returning, "data": data,
    }, timeout=12)
    st.session_state["reader_native_sent_email"] = email
    if studio:
        from work_value_registration import mark
        mark("signin_email_sent" if returning else "registration_email_sent")

def _consume_query_verification() -> None:
    token = st.query_params.get("token_hash", "")
    if isinstance(token, list):
        token = token[0] if token else ""
    if not token:
        return
    auth_type = st.query_params.get("type", "email")
    # Remove the one-time secret before rendering content or invoking analytics.
    st.query_params.pop("token_hash", None)
    st.query_params.pop("type", None)
    if not isinstance(token, str) or len(token) > 512 or not re.fullmatch(r"[A-Za-z0-9._~-]{20,512}", token):
        st.session_state["reader_native_flash"] = ("error", "Invalid verification link. Request a new email.")
        return
    destination = str(st.query_params.get("page", "readers"))
    permitted = {"email", "recovery"} if destination == "advisory-access" else {"email"}
    if auth_type not in permitted:
        st.session_state["reader_native_flash"] = ("error", "Unsupported verification link. Request a new email.")
        return
    try:
        user = _verify({"token_hash": token, "type": auth_type})
        if auth_type == "recovery" and destination == "advisory-access":
            st.session_state["advisory_recovery_verified"] = True
        destination = str(st.query_params.get("page", "readers"))
        # Preserve an explicit Advisory registration independently of Reader
        # membership, even when the user has not yet set a password.
        if destination == "advisory-access":
            meta = user.get("user_metadata") if isinstance(user.get("user_metadata"), dict) else {}
            if meta.get("advisory_intake_v1") is True:
                try:
                    session = st.session_state.get("reader_native_session")
                    _request_json(
                        "POST",
                        _rest_url("portfolio_advisory_intents?on_conflict=user_id"),
                        token=str(session["access_token"]),
                        payload={
                            "user_id": str(user["id"]),
                            "email": str(user["email"]).strip().lower(),
                            "source": "self_signup",
                        },
                        prefer="resolution=ignore-duplicates", timeout=12,
                    )
                except (RuntimeError, ValueError, TimeoutError, KeyError, TypeError):
                    LOG.warning("Verified Advisory registration intent could not be recorded.")
        st.session_state["reader_native_flash"] = (
            "success",
            "Password-reset email verified. Choose a new password below."
            if auth_type == "recovery"
            else "Email verified. Set your password to activate your advisory account."
            if destination == "advisory-access"
            else "Email verified. Welcome to AI Decision Studio."
            if st.query_params.get("methodology") == "work-value-loop"
            else "Email verified. Welcome to your reader library.",
        )
    except (RuntimeError, ValueError, TimeoutError):
        st.session_state["reader_native_flash"] = ("error", "The verification link has expired or could not be confirmed. Request a new email.")

def _login(requested_title: str = "", *, resource_kind: str = "briefing") -> None:
    from handbook_release import handbooks_available, RELEASE_LABEL
    studio = (st.query_params.get("page") == "readers" and st.query_params.get("methodology") == "work-value-loop")
    if studio:
        from work_value_registration import PREFIX as JOIN_PREFIX, stage_for_email, bind_local_email, mark
        mark("join_viewed")
        st.html("""<div class="reader-join-heading"><span class="reader-join-eyebrow">AI DECISION STUDIO · YOUR WORKSPACE</span>
        <h2>Continue working on your business problem.</h2>
        <p>Create a free private workspace to save assessments and improvement plans, organize actions, record evidence and test results, review actual outcomes and download decision documents. Open the full Workbench when your decision requires formal review.</p></div>""")
        local=st.session_state.get(JOIN_PREFIX+"local")
        if local:
            st.caption("YOUR CURRENT ASSESSMENT")
            st.text(local["draft"]["project"])
            st.text(local["draft"]["outcome"])
            from work_value_currency import currency_of
            st.caption("Assessment currency: "+currency_of(local["draft"]))
            st.caption("After verification, resume these inputs in the same session or choose optional temporary transfer below to recover them in a new tab. No permanent assessment is saved during registration.")
            st.download_button("Keep an optional backup of my assessment",json.dumps(local["draft"],ensure_ascii=False,indent=2),"AI_Decision_Studio_Guided_Draft.json","application/json",key="wvl_join_backup",on_click="ignore")
    elif requested_title and resource_kind == "handbook":
        if handbooks_available():
            st.markdown("### Read the complete handbook")
            st.write("Create a free reader account and confirm your email, or sign in if you already have one. You can then download **" + requested_title + "** and the other four volumes in The State of AI in Sweden.")
        else:
            st.markdown("### Be ready for the handbook release")
            st.write(f"The complete **{requested_title}** handbook and the other four volumes launch on {RELEASE_LABEL}. Create your free reader account and confirm your email ahead of the release.")
    elif requested_title and resource_kind == "weekly_ai":
        st.markdown("### Register for free or sign in to read the full Weekly AI edition")
        st.write(
            "You have read the public summary. A free reader account lets you "
            "continue with **" + requested_title +
            "**, its original sources and business implications. "
            "Narration is available when published."
        )
    elif requested_title and resource_kind == "article":
        st.markdown("### Register for free or sign in to read the full article")
        st.write(
            "Continue beyond the public summary to read **" + requested_title +
            "** in full, including the evidence, references and practical implications."
        )
    elif requested_title:
        st.markdown("### Register for free or sign in to read the full briefing")
        st.write(
            "Continue beyond the public preview of **" + requested_title +
            "** with the full decision analysis and original infographic, "
            "where available."
        )
    else:
        handbook_intro = ("Download complete Executive Handbooks and read new Executive AI Briefings, leadership articles and Weekly AI from publication day."
                          if handbooks_available() else
                          f"The five complete Executive Handbooks launch on {RELEASE_LABEL}. Register now and read new Executive AI Briefings, leadership articles and Weekly AI from publication day.")
        st.html(f"""<div class="reader-join-heading">
        <span class="reader-join-eyebrow">YOUR FREE READER ACCOUNT</span>
        <h2>Get all five Executive Handbooks and early access to new writing.</h2>
        <p>{handbook_intro}
        Revisit saved briefings and download available infographics.</p>
        </div>""")
    st.caption(
        "Free registration · Email verification · No payment details · "
        "Editorial emails only if you choose them."
    )

    returning = st.radio(
        "Reader status", ["Register for free", "I already have an account"],
        index=1 if str(st.query_params.get("signin", "")) == "1" else 0,
        horizontal=True, label_visibility="collapsed", key=("reader_native_studio_mode_" + ("signin" if st.query_params.get("signin") == "1" else "register")) if studio else "reader_native_mode",
    ) == "I already have an account"

    if returning:
        method = st.radio(
            "Sign-in method", ["Email and password", "Email verification code"],
            horizontal=True, key="reader_signin_method",
        )
        if method == "Email and password":
            with st.form("reader_password_signin_form", clear_on_submit=True):
                email = st.text_input(
                    "Email address", max_chars=254,
                    placeholder="you@example.com", key="reader_password_email",
                )
                password = st.text_input(
                    "Password", type="password", max_chars=128,
                    key="reader_password_secret",
                )
                sign_in = st.form_submit_button("Sign in to my workspace" if studio else "Sign in to my library", type="primary")
            if sign_in:
                try:
                    if studio:bind_local_email(str(email or ""))
                    _password_signin(str(email or "").strip(), str(password or ""))
                    st.rerun()
                except (RuntimeError, ValueError, TimeoutError, KeyError):
                    # Keep failures generic: do not reveal registered addresses.
                    st.error("Could not sign in. Check your credentials or use email verification.")
            st.caption(
                "No password yet, or forgotten it? Select Email verification code "
                "above. After signing in, set a password in My Profile."
            )
            st.caption(f"Reader support: {READERS_EMAIL} · [Privacy notice](?page=privacy)")
            if studio:
                from studio_feedback import render_feedback
                render_feedback("access")
            return

    with st.form("reader_native_login_form"):
        first = st.text_input("First name", max_chars=80, disabled=returning)
        email = st.text_input("Email address", max_chars=254, placeholder="you@example.com")
        subscribe = st.checkbox(
            "Send me the Thinking newsletter: briefings, articles, Weekly AI and additional subscriber-only content (optional).",
            value=False, disabled=returning,
        )
        keep_draft = False
        if studio and local:
            keep_draft = st.checkbox("Temporarily hold my de-identified assessment for this email address so I can resume after verification (expires after 24 hours). I am authorized to transfer these inputs.",value=False,key="wvl_progress_join_consent")
            st.caption("If you decline, you can still register or sign in. Keep this tab open or export a backup before leaving; opening the verification link in a new tab may lose the draft.")
        sent = st.form_submit_button(
            ("Send verification link · Continue my work" if studio else "Send verification link · Continue reading") if not returning else "Email me a sign-in link",
            type="primary",
        )
    st.caption("We will email a verification link. No newsletter subscription is required.")
    if sent:
        first = str(first or "").strip()
        email = str(email or "").strip().lower()
        if (not returning and not first) or len(first) > 80 or not EMAIL.fullmatch(email):
            st.error("Enter your first name and a valid email address.")
        else:
            try:
                if studio:
                    bind_local_email(email)
                    if local and keep_draft:
                        if not stage_for_email(email,returning):
                            raise RuntimeError("Temporary transfer is unavailable.")
                        st.session_state[JOIN_PREFIX+"staged"]=True
                _request_email(first, email, bool(subscribe), returning, resource_kind=resource_kind)
                st.success("Check your inbox for a verification email.")
            except (RuntimeError, ValueError, TimeoutError):
                st.error("We could not confirm the requested draft transfer or email. Try again, or continue without temporary transfer and keep a portable backup." if studio else "We couldn't send the verification email. Try again or contact reader support.")
    if st.session_state.get("reader_native_sent_email"):
        st.success("Open the secure link in your email. No code to type.")
        with st.expander("Having trouble with the link? Enter the email code."):
            st.caption(
                "The email code must contain at least six digits, as required "
                "by the authentication provider. The email link is the easiest option."
            )
            with st.form("reader_native_code_form"):
                code = st.text_input(
                    "Email verification code", max_chars=10,
                    placeholder="Code shown in your email",
                )
                verified = st.form_submit_button("Verify code")
            if verified:
                code = str(code or "").strip()
                if not re.fullmatch(r"\d{6,10}", code):
                    st.error("Enter the numeric code shown in the email (six or more digits).")
                else:
                    try:
                        _verify({
                            "email": st.session_state["reader_native_sent_email"],
                            "token": code,
                            "type": "email",
                        })
                        st.rerun()
                    except (RuntimeError, ValueError, TimeoutError):
                        st.error("The code was invalid or expired. Request a new email.")
    st.caption(
        "Your verified email lets you return to your private assessments. Editorial emails are optional." if studio else
        "Your verified email keeps your saved reading and infographic history with your "
        "free account. Editorial emails require a separate, optional choice."
    )
    st.caption(f"Questions about access? {READERS_EMAIL} · [Privacy notice](?page=privacy)")
    if studio:
        from studio_feedback import render_feedback
        render_feedback("access")


def _record_download(token: str, user_id: str, slug: str) -> None:
    try:
        _request_json("POST", _rest_url("portfolio_reader_downloads"),
                      token=token,
                      payload={"user_id": user_id,
                               "article_slug": slug,
                               "source": "pdf_download"})
    except (RuntimeError, ValueError, TimeoutError):
        LOG.warning("Unable to record a native reader PDF download.")

def _record_worksheet_download(token: str, user_id: str, slug: str) -> None:
    """Track Excel Decision Advisor downloads separately from infographic PDFs."""
    try:
        _request_json(
            "POST", _rest_url("portfolio_reader_downloads"), token=token,
            payload={"user_id": user_id, "article_slug": slug,
                     "source": "decision_record_download"},
        )
    except (RuntimeError, ValueError, TimeoutError):
        LOG.warning("Unable to record an Excel Decision Advisor download.")


_READER_TOPICS = (
    "AI strategy", "AI governance", "Responsible AI", "AI adoption",
    "AI agents", "AI value and ROI", "Data governance",
    "Data and analytics leadership", "AI operating models",
    "Leadership and organizational change", "Process improvement",
    "EU AI regulation",
)
_READER_LEVELS = (
    "", "Individual contributor", "Manager", "Senior Manager", "Head of function",
    "Director", "VP / Executive", "C-suite", "Founder / Owner",
    "Consultant / Advisor", "Research / Academia", "Other",
)
_READER_SIZES = (
    "", "1–49", "50–249", "250–999", "1,000–4,999",
    "5,000–19,999", "20,000+", "Not applicable",
)
_READER_GOALS = (
    "", "Professional development", "Leading AI adoption",
    "Developing AI strategy or governance", "Evaluating enterprise AI",
    "Research / education", "Exploring business collaboration", "Other",
)
_READER_STAGES = (
    "", "Exploring", "Experimenting / pilots", "Scaling adoption",
    "Established enterprise capability", "Not applicable / unsure",
)


def _profile_option(options: tuple[str, ...], value: object) -> int:
    """Preserve a user's chosen option; missing older values map to blank."""
    return options.index(str(value or "")) if str(value or "") in options else 0


def _profile_url(raw: str, *, linkedin: bool = False) -> str:
    """Accept only https public professional links; never arbitrary schemes."""
    from urllib.parse import urlsplit
    value = str(raw or "").strip()
    if not value:
        return ""
    try:
        parts = urlsplit(value)
    except ValueError as exc:
        raise ValueError("Enter a valid HTTPS website.") from exc
    if (
        parts.scheme.lower() != "https" or not parts.hostname or
        parts.username or parts.password or any(ch.isspace() for ch in value)
    ):
        raise ValueError("Professional links must use HTTPS.")
    if linkedin and (parts.hostname.lower() not in {"linkedin.com", "www.linkedin.com"}):
        raise ValueError("Use your LinkedIn profile URL.")
    if len(value) > 350:
        raise ValueError("Professional links cannot exceed 350 characters.")
    return value


def _render_preferences(session: dict, profile: dict, user: dict) -> None:
    st.markdown("#### Your professional profile")
    st.caption(
        "All professional fields are optional except first name. They help me "
        "understand the decisions and topics readers work on when choosing future "
        "resources. Your details are not public; this is not a mailing-list subscription."
    )
    with st.form("reader_native_preferences"):
        st.markdown("**About you**")
        a, b = st.columns(2)
        with a:
            first = st.text_input("First name", value=str(profile.get("first_name") or ""), max_chars=80)
        with b:
            last = st.text_input("Last name (optional)", value=str(profile.get("last_name") or ""), max_chars=80)
        a, b = st.columns(2)
        with a:
            job_title = st.text_input("Job title / professional role", value=str(profile.get("job_title") or ""), max_chars=160)
            role_level = st.selectbox(
                "Professional level", _READER_LEVELS,
                index=_profile_option(_READER_LEVELS, profile.get("role_level")),
            )
        with b:
            organization = st.text_input("Company / organization", value=str(profile.get("organization") or ""), max_chars=180)
            industry = st.text_input("Industry / sector", value=str(profile.get("industry") or ""), max_chars=100)
        size = st.selectbox(
            "Organization size (employees)", _READER_SIZES,
            index=_profile_option(_READER_SIZES, profile.get("organization_size")),
        )
        a, b = st.columns(2)
        with a:
            country = st.text_input("Country", value=str(profile.get("country") or ""), max_chars=100)
        with b:
            city = st.text_input("City / region", value=str(profile.get("city") or ""), max_chars=100)
        preferred_language = st.text_input(
            "Preferred reading language", value=str(profile.get("preferred_language") or ""),
            max_chars=70, placeholder="e.g. English",
        )
        a, b = st.columns(2)
        with a:
            linkedin = st.text_input(
                "LinkedIn profile URL", value=str(profile.get("linkedin_url") or ""),
                max_chars=350, placeholder="https://www.linkedin.com/in/...",
            )
        with b:
            website = st.text_input(
                "Professional website", value=str(profile.get("professional_website") or ""),
                max_chars=350, placeholder="https://...",
            )
        st.divider()
        st.markdown("**Your interests and current context**")
        old_topics = profile.get("interests") or []
        selected_interests = st.multiselect(
            "Executive AI topics you follow (up to 10)",
            _READER_TOPICS,
            default=[topic for topic in old_topics if topic in _READER_TOPICS][:10],
        )
        a, b = st.columns(2)
        with a:
            reading_goal = st.selectbox(
                "What brings you to these briefings?", _READER_GOALS,
                index=_profile_option(_READER_GOALS, profile.get("reading_goal")),
            )
        with b:
            ai_stage = st.selectbox(
                "AI adoption stage in your organization", _READER_STAGES,
                index=_profile_option(_READER_STAGES, profile.get("ai_adoption_stage")),
            )
        challenge = st.text_area(
            "Leadership question or AI challenge (optional)",
            value=str(profile.get("primary_challenge") or ""),
            max_chars=600, height=95,
            help="Share only professional context you are comfortable providing.",
        )
        st.divider()
        st.markdown("**Editorial communication**")
        subscribed = st.checkbox(
            "Receive the Thinking newsletter, including subscriber-only editorial content",
            value=bool(profile.get("newsletter_opt_in")),
            help="Optional. Changing your profile never subscribes you automatically.",
        )
        saved = st.form_submit_button("Save my profile", type="primary")
    if saved:
        first = first.strip()
        if not first:
            st.error("First name is required.")
            return
        try:
            linkedin_value = _profile_url(linkedin, linkedin=True)
            site_value = _profile_url(website)
            if len(selected_interests) > 10:
                raise ValueError("Select up to 10 interests.")
            before = bool(profile.get("newsletter_opt_in"))
            payload = {
                "first_name": first, "last_name": last.strip(),
                "job_title": job_title.strip(), "organization": organization.strip(),
                "industry": industry.strip(), "role_level": role_level,
                "organization_size": size, "country": country.strip(),
                "city": city.strip(), "preferred_language": preferred_language.strip(),
                "linkedin_url": linkedin_value, "professional_website": site_value,
                "interests": selected_interests, "reading_goal": reading_goal,
                "ai_adoption_stage": ai_stage, "primary_challenge": challenge.strip(),
                "newsletter_opt_in": bool(subscribed),
                "newsletter_consent_at": (
                    _utc_now() if subscribed and not before
                    else profile.get("newsletter_consent_at") if subscribed else None
                ),
                "consent_notice_version": ((profile.get("consent_notice_version") or CONSENT_VERSION) if before else NEWSLETTER_CONSENT_VERSION) if subscribed else None,
                "updated_at": _utc_now(),
            }
            _request_json(
                "PATCH", _rest_url("portfolio_reader_profiles?user_id=eq." + str(user["id"])),
                token=str(session["access_token"]), payload=payload,
            )
            if before != bool(subscribed):
                _log_consent(str(session["access_token"]), str(user["id"]), bool(subscribed), "preferences", version=NEWSLETTER_CONSENT_VERSION)
            st.success("Your profile has been updated.")
            st.rerun()
        except (RuntimeError, ValueError, TimeoutError):
            st.error("The profile couldn't be saved. Check your links and try again.")


def _render_password_settings(session: dict) -> None:
    with st.expander("Account security · Password", expanded=False):
        st.write(
            "Set a password after verifying your email once. On future visits "
            "you can sign in with your email and password without requesting an OTP."
        )
        with st.form("reader_set_password", clear_on_submit=True):
            password = st.text_input(
                "New password", type="password", max_chars=128,
                help="Use at least 12 characters. A long, unique passphrase is recommended.",
            )
            confirm = st.text_input("Confirm new password", type="password", max_chars=128)
            change = st.form_submit_button("Set or update password", type="primary")
        if change:
            if password != confirm:
                st.error("The passwords do not match.")
            else:
                try:
                    _set_reader_password(session, str(password))
                    st.success("Password saved. Use email and password next time you sign in.")
                except ValueError as exc:
                    st.error(str(exc))
                except (RuntimeError, TimeoutError, KeyError):
                    st.error(
                        "The password could not be changed. You may need recent email "
                        "verification. Sign in with an email code and try again."
                    )
        st.caption(
            "Forgot your password? Use the email verification option to access "
            "your account, then set a new password here. "
            f"For help, email {READERS_EMAIL}."
        )


def _reader_collection(
    session: dict, user: dict, table: str, *, order: str, limit: int = 200,
) -> list[dict]:
    """Read only this verified user's rows; RLS independently enforces scope."""
    if table not in {"portfolio_reader_downloads", "portfolio_reader_saved_briefings"}:
        raise ValueError("Unsupported reader collection.")
    from urllib.parse import quote
    user_id = str(user["id"])
    result = _request_json(
        "GET", _rest_url(
            table + "?select=*&user_id=eq." + quote(user_id, safe="")
            + "&order=" + order + "&limit=" + str(min(limit, 200))
        ),
        token=str(session["access_token"]),
    )
    if not isinstance(result, list):
        raise RuntimeError("Reader collection could not be loaded.")
    return [row for row in result if isinstance(row, dict)]


def _update_saved(session: dict, user: dict, slug: str, *, saved: bool) -> None:
    from urllib.parse import quote
    clean = _clean_slug(slug)
    if not clean:
        raise ValueError("Invalid briefing identifier.")
    target = "portfolio_reader_saved_briefings"
    token = str(session["access_token"])
    if saved:
        _request_json("POST", _rest_url(target), token=token,
                      payload={"user_id": str(user["id"]), "article_slug": clean})
    else:
        _request_json(
            "DELETE", _rest_url(
                target + "?user_id=eq." + quote(str(user["id"]), safe="")
                + "&article_slug=eq." + quote(clean, safe="")
            ), token=token,
        )


def _record_first_complete_read() -> None:
    """Count a real complete-edition opening, never a preview or browse click."""
    session = st.session_state.get("reader_native_session")
    user = st.session_state.get("reader_native_user")
    if not isinstance(session, dict) or not isinstance(user, dict):
        return
    uid = str(user.get("id") or "")
    if not uid or st.session_state.get("reader_onboarding_first_read_logged") == uid:
        return
    from site_onboarding_measurement import record_first_value
    if record_first_value(
        str(session.get("access_token") or ""), uid, "reader", "first_full_read"
    ):
        st.session_state["reader_onboarding_first_read_logged"] = uid


def _open_reader_content(slug: str, kind: str = "executive briefing") -> None:
    """Open genuine full published content without another authentication step."""
    clean = _clean_slug(slug)
    if not clean:
        return
    _record_first_complete_read()
    page = "briefing" if kind.casefold() == "executive briefing" else "thinking"
    st.query_params.from_dict({"page": page, "article": clean})
    st.rerun()


def _open_reader_briefing(slug: str) -> None:
    """Preserve existing briefing links and record their first actual opening."""
    _open_reader_content(slug, "executive briefing")


def _reader_pdf_controls(
    session: dict, user: dict, slug: str, *, view: str,
) -> None:
    if not has_briefing_pdf(slug):
        st.caption("An A4 infographic PDF is not published for this edition.")
        return
    selected_key = "reader_native_prepared"
    if st.button("Prepare infographic PDF", key="reader_prepare_" + view):
        st.session_state[selected_key] = (view, slug)
    if st.session_state.get(selected_key) != (view, slug):
        return
    try:
        with st.spinner("Preparing your A4 infographic"):
            pdf = _pdf_for_article(slug)
        if pdf:
            st.download_button(
                "Download A4 infographic",
                data=pdf,
                file_name=(f"{slug}-vector-a4-v4.pdf" if slug == "would-you-fund-the-same-ai-initiatives-today" else f"{slug}-executive-infographic.pdf"),
                mime="application/pdf",
                type="primary",
                key="reader_download_" + view,
                on_click=_record_download,
                args=(session["access_token"], str(user["id"]), slug),
            )
        else:
            st.warning("This infographic is temporarily unavailable.")
    except (RuntimeError, ValueError, TimeoutError, OSError):
        st.error("The infographic could not be prepared.")


def _renewal_worksheet_download(session: dict, user: dict, *, key: str) -> None:
    """Reader library: generate Excel only for the active verified reader."""
    from briefing_renewal_excel import build_decision_advisor_xlsx, SLUG, FILE_NAME, MIME
    verified_session, verified_user = _session()
    if (not verified_session or not verified_user or
            str(verified_user.get("id")) != str(user.get("id"))):
        st.info("Sign in to access the Excel Decision Advisor.")
        return
    try:
        st.download_button(
            "Download Excel Decision Advisor (.xlsx)",
            data=build_decision_advisor_xlsx(),
            file_name=FILE_NAME,
            mime=MIME,
            type="primary",
            key="renewal_record_" + key,
            on_click=_record_worksheet_download,
            args=(str(verified_session["access_token"]), str(verified_user["id"]), SLUG),
            use_container_width=True,
        )
    except (RuntimeError, ValueError, OSError):
        st.error("The Excel Decision Advisor could not be prepared.")


def _reader_section_header(kicker: str, title: str, description: str) -> None:
    """Consistent editorial introduction for every private library section."""
    st.html(
        '<header class="reader-section-header">'
        '<span class="reader-section-kicker">' + html_escape(kicker) + '</span>'
        '<h3>' + html_escape(title) + '</h3>'
        '<p>' + html_escape(description) + '</p>'
        '</header>'
    )


def _reader_selected_edition(
    session: dict, user: dict, articles: list, saved_slugs: set[str],
    *, view: str,
) -> None:
    """Compact, easy-to-scan edition cards with primary reading actions."""
    if not articles:
        st.info(
            "Nothing to show here yet. Browse All briefings to discover a "
            "perspective worth returning to." if view == "saved"
            else "No briefings match your search. Try a broader topic."
        )
        return
    st.caption(f"{len(articles)} briefing" + ("" if len(articles) == 1 else "s") + " in this view")
    page_size = 5
    page_count = (len(articles) + page_size - 1) // page_size
    page = (
        st.selectbox(
            "Browse library pages", range(page_count),
            format_func=lambda i: f"Page {i + 1} of {page_count}",
            key="reader_catalog_page_" + view,
        ) if page_count > 1 else 0
    )
    offset = int(page) * page_size
    for article in articles[offset: offset + page_size]:
        slug = _clean_slug(str(article.slug))
        if not slug:
            continue
        pdf_available = has_briefing_pdf(slug)
        with st.container(border=True, key="reader_edition_" + view + "_" + slug):
            topic = str(article.category or "Executive AI").strip()
            st.caption("EXECUTIVE AI BRIEFING · " + topic)
            st.markdown("#### " + str(article.title))
            subtitle = str(article.subtitle or article.excerpt or "").strip()
            if subtitle:
                st.write(subtitle)
            st.caption(
                str(article.published_label) + "  ·  Full edition included"
                + ("  ·  A4 infographic available" if pdf_available else "")
            )
            left, right = st.columns([1.15, 1], gap="small")
            with left:
                if st.button(
                    "Read complete briefing", type="primary",
                    key="reader_open_" + view + "_" + slug,
                    use_container_width=True,
                ):
                    _open_reader_briefing(slug)
            with right:
                saved = slug in saved_slugs
                label = "Remove from saved" if saved else "Save to my library"
                if st.button(
                    label, key="reader_save_" + view + "_" + slug,
                    use_container_width=True,
                ):
                    try:
                        _update_saved(session, user, slug, saved=not saved)
                        st.rerun()
                    except (RuntimeError, ValueError, TimeoutError):
                        st.error("Your reading list couldn't be updated. Please try again.")
            if pdf_available:
                _reader_pdf_controls(session, user, slug, view=view + "_" + slug)
            if slug == "would-you-fund-the-same-ai-initiatives-today":
                st.caption("Also included: Excel Decision Advisor · interactive recommendation and instructions")
                _renewal_worksheet_download(session, user, key="catalog_" + view + "_" + slug)


def _render_handbooks(session: dict, user: dict) -> bool:
    """Prepare full PDFs only inside the verified native reader session."""
    from handbook_reader_access import HANDBOOKS, download_name, load_full_handbook, record_handbook_download
    from handbook_release import handbooks_available, RELEASE_LABEL, RELEASE_CTA
    selected = str(st.query_params.get("handbook") or "")
    focused = selected in HANDBOOKS
    if focused:
        slug = selected
        from thinking_handbooks import VOLUMES
        number, title, cover, _, description, pages = next(v for v in VOLUMES if v[3] == slug)
        st.html(
            '<section class="reader-handbook-focus"><img src="app/static/' + html_escape(cover, quote=True)
            + '" alt="Handbook cover" width="864" height="1221"><div>'
            + '<span class="reader-hb-kicker">EXECUTIVE HANDBOOKS · VOLUME ' + number + '</span>'
            + '<h2>' + html_escape(title) + '</h2><p>The State of AI in Sweden · 2027 series</p>'
            + '<p>' + html_escape(description) + '</p></div></section>'
        )
    else:
        st.markdown("### Executive Handbooks — The State of AI in Sweden")
        st.caption("Your free reader account includes all five handbooks." if handbooks_available() else f"All five complete handbooks launch on {RELEASE_LABEL}.")
        slug = st.selectbox("Choose a handbook", list(HANDBOOKS),
            format_func=lambda key: HANDBOOKS[key][0], key="reader_handbook_choice")
    title, _, page_count = HANDBOOKS[slug]
    filename = download_name(slug)
    from thinking_handbooks import SERIES_EDITION
    edition = SERIES_EDITION
    st.caption(f"{edition} · {page_count} pages · English · Full PDF")
    if not handbooks_available():
        st.session_state.pop("reader_prepared_handbook", None)
        st.button(RELEASE_CTA, disabled=True, key="handbook_release_pending_" + slug)
        from handbook_preview_delivery import preview_href
        st.markdown("[Download free preview](" + preview_href(slug) + ")")
        st.markdown("[Browse all Executive Handbooks](?page=handbooks)" +
                    (" · [Open reader library](?page=readers)" if focused else ""))
        return focused
    # When a first-party cookie is available, prefer a route that checks
    # membership at the actual HTTP request. Keep the native verified-session
    # path available for masked domains and browsers that refuse cookies.
    cookie_ready = bool(session.get("_cookie_backed") or
                        st.session_state.get("member_cookie_attach_status") == "saved")
    if cookie_ready:
        st.markdown("[Download full handbook PDF](/handbooks/download/" + slug + ".pdf)")
    key = "reader_prepared_handbook"
    prepare_label = "Prepare alternative download" if cookie_ready else "Prepare full handbook PDF"
    if st.button(prepare_label, key="prepare_handbook_" + slug, type="secondary" if cookie_ready else "primary"):
        st.session_state[key] = (str(user["id"]), slug)
    if st.session_state.get(key) == (str(user["id"]), slug):
        try:
            # The active membership is checked on every render by _session().
            # Supabase also enforces confirmed-email, active-profile RLS on the
            # PDF bytes. Never cache or put full bytes in public source assets.
            with st.spinner("Preparing your full handbook"):
                data = load_full_handbook(str(session["access_token"]), slug)
            if data:
                st.download_button("Download full handbook PDF", data=data,
                    file_name=filename, mime="application/pdf", type="primary",
                    key="download_handbook_" + slug, on_click=record_handbook_download,
                    args=(str(session["access_token"]), str(user["id"]), slug),
                    use_container_width=True)
            else:
                st.warning("This handbook is temporarily unavailable.")
        except (RuntimeError, ValueError, TimeoutError, OSError):
            st.error("The full handbook could not be prepared. Please try again.")
    if focused:
        st.markdown("[Browse all Executive Handbooks](?page=handbooks) · [Open reader library](?page=readers)")
    else:
        st.markdown("[Explore the series and free previews](?page=handbooks)")
    return focused


def _library(session: dict, user: dict) -> None:
    """Member hub: full catalog, saved editions, PDF history, profile."""
    try:
        profile = _register_profile(session, user)
    except (RuntimeError, ValueError, TimeoutError):
        st.error("Your verified account could not be loaded.")
        return

    # Focused native product workspace: verified session and registered profile
    # already established. No custom browser route or cookie handoff is needed.
    if str(st.query_params.get("methodology") or "") == "work-value-loop":
        from page_work_value_member import render_workspace
        render_workspace(session, user)
        return

    if _render_handbooks(session, user):
        return

    first = str(profile.get("first_name") or "").strip()
    welcome = ("Welcome back, " + first + "." if first else "Welcome to your reader library.")
    st.html(
        '<section class="reader-member-welcome" aria-label="Reader welcome">'
        '<span class="reader-member-eyebrow">YOUR READER LIBRARY</span>'
        '<h2>' + html_escape(welcome) + '</h2>'
        '<p>Independent perspectives on AI strategy, accountability and adoption, '
        'with complete editions, saved reading and original decision visuals '
        'within easy reach.</p></section>'
    )

    st.html('<section style="background:#f9f7f2;border-left:3px solid #b17b58;padding:14px 20px;margin:12px 0 20px;color:#173149"><strong>Thinking newsletter</strong><p style="margin:5px 0 8px">Articles, Executive AI Briefings, Weekly AI and additional subscriber-only editorial material. Newsletter subscriptions are optional and separate from Reader access.</p><a href="/?page=newsletter" target="_self" style="color:#805137;font-weight:700">Manage my newsletter subscription →</a></section>')

    # Editorial handoff to the independent market-intelligence service.
    # Visibility is controlled by Advisory; Reader membership alone does not
    # bypass the verified Advisory account requirement.
    from advisory_service_visibility import service_enabled as _market_enabled
    if _market_enabled("market-signals"):
        st.html("""
        <section style="background:#F9F7F2;border:1px solid #DDD7CE;
          border-left:4px solid #B17B58;padding:18px 22px;margin:12px 0 20px;
          color:#173149;line-height:1.6" aria-label="Market intelligence">
          <span style="font-size:10px;letter-spacing:.14em;color:#996749;font-weight:800">
            NEW · EXECUTIVE MARKET REVIEW
          </span>
          <h3 style="font:500 24px/1.23 Georgia,serif;margin:8px 0">
            AI &amp; Data Market Signals
          </h3>
          <p style="font-size:13px;color:#526477;margin:6px 0 11px">
            Explore verified Swedish AI adoption, leadership demand and
            Data capabilities. Challenge the interpretation and download
            a cited executive decision brief.
          </p>
          <a href="?page=advisory-access&amp;view=market-signals" target="_self"
             style="color:#194C70;font-size:13px;font-weight:800;
                    text-decoration:underline;text-underline-offset:4px"
             data-hq-event="reader_market_review_open">
            Explore the executive market review
          </a>
        </section>
        """)

    try:
        published = list(fetch_published_articles())
        published.sort(key=lambda a: str(a.published_at or a.created_at or ""),
                       reverse=True)
        articles = [
            item for item in published
            if str(item.kind).strip().casefold() == "executive briefing"
            and _clean_slug(str(item.slug))
        ]
    except (RuntimeError, ValueError, TimeoutError):
        st.error("The published library catalog is temporarily unavailable.")
        published, articles = [], []

    collection_error = False
    try:
        saved = _reader_collection(
            session, user, "portfolio_reader_saved_briefings",
            order="saved_at.desc",
        )
        downloaded = _reader_collection(
            session, user, "portfolio_reader_downloads",
            order="downloaded_at.desc",
        )
    except (RuntimeError, ValueError, TimeoutError):
        collection_error = True
        saved, downloaded = [], []
    if collection_error:
        st.warning("Saved briefings or download history could not be loaded.")

    saved_slugs = {str(row.get("article_slug") or "") for row in saved}
    by_slug = {str(article.slug): article for article in articles}
    unique_downloads: dict[str, dict] = {}
    for row in downloaded:
        if str(row.get("source") or "pdf_download") in {"decision_record_download", "handbook_download"}:
            continue
        slug = str(row.get("article_slug") or "")
        if slug and slug not in unique_downloads:
            unique_downloads[slug] = row

    # User-chosen topics outrank profile interests; only real published
    # editions are offered. The selector requires no new account fields.
    from site_onboarding_guidance import (
        select_reader_first_read, value_path_html,
    )
    selected_topic = st.selectbox(
        "What would help you most today? (optional)",
        ("Recommended for me",) + _READER_TOPICS,
        key="reader_onboarding_selected_topic",
        help="This selection updates the recommended edition and is not saved "
             "to your professional profile.",
    )
    requested_slug = (
        _clean_slug(st.query_params.get("article", ""))
        if st.query_params.get("page") == "readers" else ""
    )
    recommended, reason = select_reader_first_read(
        published, profile, requested_slug=requested_slug,
        selected_topic=(
            selected_topic if selected_topic != "Recommended for me" else ""
        ),
    )
    first_visit = not saved_slugs and not unique_downloads
    with st.container(border=True, key="reader_first_value_panel"):
        st.caption(
            "START WITH A COMPLETE EDITION" if first_visit
            else "YOUR NEXT RECOMMENDED PERSPECTIVE"
        )
        if recommended is not None:
            st.markdown(
                "### A useful decision starts with the full reasoning."
                if first_visit else "### Continue with a relevant perspective."
            )
            st.write(str(recommended.title))
            st.caption(reason)
            st.html(value_path_html(
                "A topic or preview, without the full reasoning.",
                "The complete published perspective, supporting evidence "
                "and questions to use in an executive discussion.",
            ))
            st.caption(
                "Full editorial access is included with your account. "
                "Reading does not subscribe you to emails or commit you to a service."
            )
            if st.button(
                "Open this complete edition", type="primary",
                key="reader_onboarding_open_first", width="stretch",
            ):
                _open_reader_content(
                    str(recommended.slug), str(recommended.kind),
                )
        else:
            st.markdown("### Browse a different topic.")
            st.write(
                reason or "The catalog is temporarily unavailable. "
                "Your saved library and account remain accessible."
            )

    st.html(
        '<section class="reader-member-stats" aria-label="Your library at a glance">'
        '<div class="reader-member-stat"><strong class="reader-member-number">'
        + str(len(articles)) + '</strong><span class="reader-member-stat-label">'
        'Complete briefings</span></div>'
        '<div class="reader-member-stat"><strong class="reader-member-number">'
        + str(len(saved_slugs)) + '</strong><span class="reader-member-stat-label">'
        'Saved for later</span></div>'
        '<div class="reader-member-stat"><strong class="reader-member-number">'
        + str(len(unique_downloads)) + '</strong><span class="reader-member-stat-label">'
        'Infographics in your history</span></div></section>'
    )
    st.caption("Choose a collection below. Your membership stays active as you explore.")
    st.html(
        '<div class="reader-tab-hint"><strong>YOUR COLLECTIONS</strong>'
        '<span>Swipe to see all seven sections →</span></div>'
    )

    collections = ["All briefings", "Articles", "Weekly AI", "Methods", "Saved", "My PDFs", "My profile"]
    if str(st.query_params.get("methodology") or "") == "work-value-loop":
        collections.remove("Methods")
        collections.insert(0, "Methods")
    tabs = dict(zip(collections, st.tabs(collections)))
    all_tab, articles_tab, weekly_tab, methods_tab, saved_tab, pdf_tab, profile_tab = (
        tabs[label] for label in ("All briefings", "Articles", "Weekly AI", "Methods", "Saved", "My PDFs", "My profile")
    )
    with methods_tab:
        _reader_section_header(
            "DECISION TOOLKITS · INCLUDED WITH YOUR FREE MEMBERSHIP",
            "AI Decision Studio",
            "Take one business process from a question about AI to a structured decision.",
        )
        from page_work_value_member import render_entry
        render_entry()
    with weekly_tab:
        _reader_section_header(
            "WEEKLY AI · EXECUTIVE PERSPECTIVES",
            "What changed this week — and why it matters.",
            "A concise reading or listening perspective on developments worth "
            "examining in your own business. The latest edition is included "
            "with your reader membership.",
        )
        from thinking_weekly_brief import sorted_editions, edition_label
        from weekly_ai_reader_access import weekly_ai_is_premium
        try:
            weekly_catalogue = list(fetch_published_articles())
            weekly_issues = sorted_editions(weekly_catalogue)
        except (RuntimeError, ValueError, TimeoutError):
            weekly_issues = []
            st.warning("Weekly AI is temporarily unavailable. Your other collections remain accessible.")
        if weekly_issues:
            weekly_search = st.text_input(
                "Find a Weekly AI edition",
                placeholder="Search a week, headline or topic",
                key="reader_weekly_search",
            ).strip().casefold()
            matching_weekly = [
                item for item in weekly_issues
                if weekly_search in (
                    str(item.title) + " " + str(item.subtitle or "") + " "
                    + str(item.excerpt or "") + " " + str(item.category or "")
                ).casefold()
            ]
            st.caption(f"{len(matching_weekly)} edition" + ("" if len(matching_weekly) == 1 else "s") + " in this view")
            page_size = 6
            pages = max(1, (len(matching_weekly) + page_size - 1) // page_size)
            current = (
                st.selectbox(
                    "Browse Weekly AI pages", range(pages),
                    format_func=lambda i: f"Page {i + 1} of {pages}",
                    key="reader_weekly_page",
                )
                if pages > 1 else 0
            )
            for item in matching_weekly[int(current) * page_size:(int(current) + 1) * page_size]:
                slug = _clean_slug(str(item.slug))
                if not slug:
                    continue
                with st.container(border=True, key="reader_edition_weekly_" + slug):
                    premium = weekly_ai_is_premium(item, published=weekly_catalogue)
                    st.caption(
                        edition_label(item) + " · " +
                        ("EARLY ACCESS · FULL EDITION" if premium else "OPEN ARCHIVE")
                    )
                    st.markdown("#### " + str(item.title))
                    st.write(str(item.excerpt or item.subtitle or ""))
                    if st.button(
                        "Read this Weekly AI edition", type="primary",
                        use_container_width=True, key="reader_weekly_open_" + slug,
                    ):
                        _open_reader_content(slug, str(item.kind))
            if not matching_weekly:
                st.info("No edition matches your search. Try a broader topic.")
        else:
            st.info("No Weekly AI editions are published yet.")

    with articles_tab:
        _reader_section_header(
            "ARTICLES · LEADERSHIP JUDGMENT",
            "Longer perspectives behind the decisions.",
            "Explore the evidence, assumptions and operating trade-offs behind "
            "enterprise AI. Your membership includes complete Premium Articles "
            "alongside the open editorial archive.",
        )
        from article_access import is_editorial_article, article_is_locked
        try:
            editorial = [
                item for item in fetch_published_articles()
                if is_editorial_article(item) and _clean_slug(str(item.slug))
            ]
        except (RuntimeError, ValueError, TimeoutError):
            editorial = []
            st.warning("The article collection is temporarily unavailable.")
        editorial.sort(key=lambda a: str(a.published_at or ""), reverse=True)
        if editorial:
            article_search = st.text_input(
                "Find an article",
                placeholder="Search a topic, decision or title",
                key="reader_articles_search",
            ).strip().casefold()
            matching_editorial = [
                item for item in editorial
                if article_search in (
                    str(item.title) + " " + str(item.subtitle or "") + " "
                    + str(item.excerpt or "") + " " + str(item.category or "")
                ).casefold()
            ]
            st.caption(f"{len(matching_editorial)} article" + ("" if len(matching_editorial) == 1 else "s") + " in this view")
            page_size = 6
            pages = max(1, (len(matching_editorial) + page_size - 1) // page_size)
            current = (
                st.selectbox(
                    "Browse article pages", range(pages),
                    format_func=lambda i: f"Page {i + 1} of {pages}",
                    key="reader_articles_page",
                )
                if pages > 1 else 0
            )
            for item in matching_editorial[int(current) * page_size:(int(current) + 1) * page_size]:
                slug = _clean_slug(str(item.slug))
                if not slug:
                    continue
                with st.container(border=True, key="reader_edition_article_" + slug):
                    premium = article_is_locked(item, published=editorial)
                    st.caption(
                        str(item.published_label) + " · "
                        + ("PREMIUM ARTICLE · FULL ACCESS" if premium else "OPEN ACCESS")
                    )
                    st.markdown("#### " + str(item.title))
                    st.write(str(item.subtitle or item.excerpt or ""))
                    if st.button(
                        "Read complete article", type="primary",
                        use_container_width=True, key="reader_article_open_" + slug,
                    ):
                        _open_reader_content(slug, str(item.kind))
            if not matching_editorial:
                st.info("No articles match your search. Try another phrase.")
        else:
            st.info("No articles are published yet.")

    with all_tab:
        _reader_section_header(
            "THE COMPLETE BRIEFING LIBRARY",
            "A reference library for consequential AI decisions.",
            "Work through the questions behind AI investments, ownership, "
            "governance, adoption and business value. Every published briefing "
            "is available here in full.",
        )
        search = st.text_input(
            "Find a briefing", placeholder="Search a title, executive decision or topic",
            key="reader_find_briefing",
        ).strip().casefold()
        matching = [
            article for article in articles
            if search in (
                str(article.title) + " " + str(article.category or "") + " "
                + str(article.subtitle or "") + " " + str(article.excerpt or "")
            ).casefold()
        ]
        _reader_selected_edition(
            session, user, matching, saved_slugs, view="all",
        )

    with saved_tab:
        _reader_section_header(
            "YOUR PERSONAL READING LIST",
            "Keep the decisions worth revisiting.",
            "Return to the briefings you have saved for discussion, "
            "reference or a decision ahead. Remove any title when it no longer "
            "belongs in your reading list.",
        )
        # The server returns most recently saved first; preserve that order.
        saved_articles = [
            by_slug[str(row.get("article_slug") or "")]
            for row in saved
            if str(row.get("article_slug") or "") in by_slug
        ]
        _reader_selected_edition(
            session, user, saved_articles, saved_slugs, view="saved",
        )

    with pdf_tab:
        _reader_section_header(
            "YOUR DECISION VISUALS",
            "Your infographic collection.",
            "Find the original A4 briefing visuals you have previously "
            "downloaded. Prepare a fresh copy whenever you need one "
            "for your own review or discussion.",
        )
        # This permanent member-only tool is available even before a first
        # download appears in the reader's history.
        if "would-you-fund-the-same-ai-initiatives-today" in by_slug:
            with st.container(border=True, key="reader_featured_renewal_record"):
                st.caption("FILLABLE A4 PDF · MEMBER DECISION TOOL")
                st.markdown("#### AI Portfolio Renewal · Executive Decision Record")
                st.write(
                    "Compare an existing AI initiative with its strongest alternative. "
                    "Record future value, constraints, decision ownership and the "
                    "review evidence in one editable A4 worksheet."
                )
                _renewal_worksheet_download(session, user, key="pdf_collection")
        available_downloads = [
            (by_slug[slug], row) for slug, row in unique_downloads.items()
            if slug in by_slug
        ]
        if not available_downloads:
            st.info(
                "No infographic downloads in your history yet. "
                "Open an Executive AI Briefing to find its available A4 visual."
            )
        else:
            pdf_search = st.text_input(
                "Find a downloaded infographic",
                placeholder="Search your briefing visuals",
                key="reader_pdf_search",
            ).strip().casefold()
            matching_pdfs = [
                (article, row) for article, row in available_downloads
                if pdf_search in (
                    str(article.title) + " " + str(article.category or "")
                ).casefold()
            ]
            st.caption(
                f"{len(matching_pdfs)} infographic"
                + ("" if len(matching_pdfs) == 1 else "s")
                + " in your download history"
            )
            pdf_page_size = 5
            pdf_pages = max(1, (len(matching_pdfs) + pdf_page_size - 1) // pdf_page_size)
            pdf_page = (
                st.selectbox(
                    "Browse PDF history pages", range(pdf_pages),
                    format_func=lambda i: f"Page {i + 1} of {pdf_pages}",
                    key="reader_pdf_history_page",
                )
                if pdf_pages > 1 else 0
            )
            for article, row in matching_pdfs[
                int(pdf_page) * pdf_page_size:(int(pdf_page) + 1) * pdf_page_size
            ]:
                slug = _clean_slug(str(article.slug))
                if not slug:
                    continue
                last_download = str(row.get("downloaded_at") or "")[:10] or "Date unavailable"
                times = sum(
                    1 for event in downloaded
                    if str(event.get("article_slug") or "") == slug
                )
                with st.container(border=True, key="reader_resource_" + slug):
                    st.caption(
                        "EXECUTIVE INFOGRAPHIC · "
                        + str(article.category or "Enterprise AI")
                    )
                    st.markdown("#### " + str(article.title))
                    st.caption(
                        "Last downloaded: " + last_download
                        + " · " + str(times) + " previous download"
                        + ("" if times == 1 else "s")
                    )
                    st.caption("Download again from the original briefing's A4 visual.")
                    if st.button(
                        "Open related briefing",
                        key="reader_pdf_open_" + slug,
                        use_container_width=False,
                    ):
                        _open_reader_briefing(slug)
                    _reader_pdf_controls(
                        session, user, slug, view="history_" + slug,
                    )
            if not matching_pdfs:
                st.info("No saved PDF matches that search. Try another topic.")

    with profile_tab:
        _reader_section_header(
            "YOUR ACCOUNT & READING PREFERENCES",
            "A library that stays yours.",
            "Manage how you return to your reading, the professional topics "
            "you follow and whether you receive editorial emails. "
            "Profile information is not displayed publicly.",
        )
        email = html_escape(str(user.get("email") or ""))
        joined = html_escape(str(profile.get("created_at") or "")[:10] or "Not recorded")
        updates = "On — by your choice" if profile.get("newsletter_opt_in") else "Off"
        st.html(
            '<section class="reader-account-summary" aria-label="Membership overview">'
            '<div><span>READER IDENTITY</span><strong>' + email + '</strong>'
            '<small>Verified email</small></div>'
            '<div><span>MEMBER SINCE</span><strong>' + joined + '</strong>'
            '<small>Free account</small></div>'
            '<div><span>EDITORIAL EMAILS</span><strong>' + updates + '</strong>'
            '<small>Your preference, managed below</small></div></section>'
        )
        with st.expander("Edit my professional profile and editorial interests", expanded=False):
            _render_preferences(session, profile, user)
        _render_password_settings(session)
        st.caption(
            f"Account support: {READERS_EMAIL} · Privacy requests: {PRIVACY_EMAIL}. See [Privacy notice](?page=privacy)."
        )



def _dismiss_briefing_dialog() -> None:
    # Dismiss a prompt, not the reader's verified session.
    st.query_params.pop("pdf", None)
    st.query_params.pop("access", None)
    st.query_params.pop("signin", None)


@st.dialog("Executive AI Briefing · Free reader access", width="large",
           on_dismiss=_dismiss_briefing_dialog)
def _briefing_access_dialog(slug: str, title: str, purpose: str) -> None:
    """Passwordless full-edition access and the selected PDF in one dialog."""
    mount_reader_dialog_mobile_fix()
    st.html("""<style>
    [data-testid="stDialog"] [data-testid="stDialogContent"] {
      background:#fffdf8!important;color:#11151b;border-radius:3px;
      border:1px solid #d8c6b7;
    }
    [data-testid="stDialog"] h3 {
      font:500 29px/1.15 Georgia,serif!important;color:#0b1220!important;
    }
    [data-testid="stDialog"] button[kind="primary"] {
      background:#b86134!important;border-color:#b86134!important;
      color:#fff!important;border-radius:0!important;min-height:46px;
    }
    </style>""")
    if not slug:
        st.warning("This briefing is not available.")
        return
    notice = st.session_state.pop("reader_native_flash", None)
    if notice:
        (st.success if notice[0] == "success" else st.error)(notice[1])
    session, user = _session()
    if not session or not user:
        _login(title or "this Executive AI Briefing")
        return

    st.markdown("### Your complete briefing is unlocked")
    st.write(
        "The full edition and executive decision framework are now available "
        "on this page."
    )
    # The Excel decision tool is separate from the PDF infographic and
    # generated only inside this active verified-reader session.
    if slug == "would-you-fund-the-same-ai-initiatives-today":
        from briefing_renewal_excel import build_decision_advisor_xlsx, FILE_NAME, MIME
        st.markdown("**Executive Decision Advisor · Interactive Excel workbook**")
        st.caption("Guided inputs, calculated recommendation, executive decision log, worked example and instructions.")
        try:
            st.download_button(
                "Download Excel Decision Advisor (.xlsx)",
                data=build_decision_advisor_xlsx(),
                file_name=FILE_NAME,
                mime=MIME,
                type="primary",
                key="reader_renewal_record_download",
                on_click=_record_worksheet_download,
                args=(session["access_token"], str(user["id"]), slug),
                width="stretch",
            )
        except (RuntimeError, ValueError, OSError):
            st.error("The Excel Decision Advisor could not be prepared.")
    if has_briefing_pdf(slug):
        try:
            with st.spinner("Preparing the A4 infographic"):
                pdf = _pdf_for_article(slug)
            if pdf:
                st.download_button(
                    "Download A4 infographic",
                    data=pdf,
                    file_name=(f"{slug}-vector-a4-v4.pdf" if slug == "would-you-fund-the-same-ai-initiatives-today" else f"{slug}-executive-infographic.pdf"),
                    mime="application/pdf",
                    type="primary",
                    key="reader_dialog_download",
                    on_click=_record_download,
                    args=(session["access_token"], str(user["id"]), slug),
                )
            else:
                st.info("The infographic PDF is temporarily unavailable.")
        except (RuntimeError, ValueError, TimeoutError, OSError):
            st.info("The PDF could not be prepared; the full edition remains available.")
    else:
        st.caption("An A4 infographic PDF is not available for this edition.")
    st.caption("Signed in as " + str(user.get("email") or ""))
    if st.button("Continue reading the complete briefing", key="reader_dialog_close"):
        _dismiss_briefing_dialog()
        st.rerun()


def _dismiss_article_dialog() -> None:
    st.query_params.pop("access", None)
    st.query_params.pop("signin", None)


@st.dialog("Article · Free early access", width="large",
           on_dismiss=_dismiss_article_dialog)
def _article_access_dialog(slug: str, title: str) -> None:
    mount_reader_dialog_mobile_fix()
    session, user = _session()
    if not session or not user:
        _login(title or "this article", resource_kind="article")
        return
    st.markdown("### Full article unlocked")
    st.write("This account also opens every Executive AI Briefing.")
    st.caption("Signed in as " + str(user.get("email") or ""))
    if st.button("Continue reading the article", key="reader_article_dialog_close",
                 type="primary"):
        _dismiss_article_dialog()
        st.rerun()


def render_article_access_dialog(slug: str, title: str = "") -> None:
    clean = _clean_slug(slug)
    if clean:
        _article_access_dialog(clean, title)


@st.dialog("Weekly AI · Read the full edition", width="large",
           on_dismiss=_dismiss_article_dialog)
def _weekly_ai_access_dialog(slug: str, title: str) -> None:
    """Same free reader account, password and email verification as Briefings."""
    mount_reader_dialog_mobile_fix()
    session, user = _session()
    if not session or not user:
        _login(title or "this week's Weekly AI", resource_kind="weekly_ai")
        return
    st.markdown("### This week's complete Weekly AI is available")
    st.write("Earlier editions become public after seven days and a newer release. Your free account gives you immediate access.")
    st.caption("Signed in as " + str(user.get("email") or ""))
    if st.button("Continue to Weekly AI", key="reader_weekly_dialog_close",
                 type="primary"):
        _dismiss_article_dialog()
        st.rerun()


def render_weekly_ai_access_dialog(slug: str, title: str = "") -> None:
    clean = _clean_slug(slug)
    if clean and clean.startswith("weekly-ai-"):
        _weekly_ai_access_dialog(clean, title)


@st.dialog("AI Portfolio Renewal · Excel Decision Advisor", width="large")
def _renewal_worksheet_dialog(slug: str) -> None:
    """Provide workbook bytes only after active member and publication checks."""
    from briefing_renewal_excel import SLUG, FILE_NAME, MIME, build_decision_advisor_xlsx
    if slug != SLUG:
        st.error("This resource is not available.")
        return
    mount_reader_dialog_mobile_fix()
    session, user = _session()
    if not session or not user:
        _login("the Excel AI Portfolio Decision Advisor")
        return
    from site_cms import fetch_public_article
    article = fetch_public_article(slug)
    if (not article or article.status != "published"
            or article.kind != "Executive Briefing"):
        st.warning("This decision tool is not available.")
        return
    st.markdown("### AI Portfolio Renewal · Decision Advisor")
    st.write(
        "Enter the incumbent and credible alternative, future benefits and costs, "
        "scarce specialist capacity, evidence and risk. The workbook calculates "
        "a recommendation and explains the decision rules. Start in START HERE; "
        "the executive still owns the final recorded choice."
    )
    try:
        st.download_button(
            "Download Excel Decision Advisor (.xlsx)",
            data=build_decision_advisor_xlsx(),
            mime=MIME,
            file_name=FILE_NAME,
            type="primary", key="renewal_worksheet_download",
            on_click=_record_worksheet_download,
            args=(session["access_token"], str(user["id"]), slug),
            width="stretch",
        )
    except (RuntimeError, ValueError, OSError):
        st.error("The Excel decision workbook could not be prepared.")
    st.caption("Free with your verified reader account. No subscription required.")


def render_renewal_worksheet_dialog(slug: str) -> None:
    """Native, session-checked CTA for the selected Executive AI Briefing."""
    from briefing_renewal_worksheet import SLUG
    clean = _clean_slug(slug)
    if clean == SLUG:
        _renewal_worksheet_dialog(clean)


def render_briefing_access_dialog(slug: str, title: str = "",
                                  purpose: str = "access") -> None:
    """Authenticate for the specific edition, not a detached PDF library."""
    cleaned = _clean_slug(slug)
    if cleaned:
        _briefing_access_dialog(cleaned, title, purpose)


def render_reader_native() -> None:
    """Verified reader flow embedded in the real portfolio navigation and footer."""
    # Consume the single-use token BEFORE rendering the shared navigation logo
    # or any external media. The token must never leak in a Referer header.
    _consume_query_verification()
    staging = _host_origin().startswith("https://jairribeiro-reader-test.")
    methodology = str(st.query_params.get("methodology") or "") == "work-value-loop"
    from handbook_reader_access import HANDBOOKS
    selected_handbook = HANDBOOKS.get(str(st.query_params.get("handbook") or ""))
    st.html(reader_header(staging=staging, methodology=methodology,
                          handbook_title=selected_handbook[0] if selected_handbook else ""))
    with st.container(key="reader_flow"):
        # Same-page editorial CTA lands directly at the real Streamlit form.
        st.html('<span id="reader-access" aria-hidden="true"></span>')
        notice = st.session_state.pop("reader_native_flash", None)
        if notice and notice[0] == "success":
            st.success(notice[1])
        elif notice and notice[0] == "error":
            st.error(notice[1])
        elif notice and notice[0] == "warning":
            st.warning(notice[1])

        session, user = _session()
        if session and user:
            member_logout_toolbar(session, user, context="reader")
            _library(session, user)
        else:
            if selected_handbook:
                st.session_state["reader_handbook_choice"] = str(st.query_params.get("handbook"))
                _login(selected_handbook[0], resource_kind="handbook")
                st.markdown("[Back to the free handbook previews](?page=handbooks)")
            else:
                _login()
        st.divider()
        st.caption(
            "Reader registration confirms email access; it does not subscribe "
            "you to editorial updates. Download activity and preferences are "
            "stored with your verified reader account."
        )
        with st.expander("Reader privacy & account information"):
            st.write(
                "Jair Ribeiro is responsible for the personal information "
                "collected through this independent portfolio. We store your "
                "name, verified email, saved briefings and PDF download "
                "history to provide library access. Optional professional "
                "profile fields (role, organization, location, interests and "
                "leadership context) help us understand readers and improve "
                "future resources; these details are not displayed publicly."
            )
            st.write(
                "We use Supabase for authentication and reader records, and "
                "a transactional email provider for one-time access messages. "
                "Editorial emails are optional and are sent only when you "
                "affirmatively choose to subscribe; you can withdraw that "
                "preference in the reader library."
            )
            st.write(
                "AI Decision Studio: If you choose temporary draft transfer during registration, your de-identified inputs are held for the specified verified email for up to 24 hours. Only that verified Reader can resume or discard them. Permanent saving is separate and explicit. Save online stores your project name, assessment instruments, evidence text, work allocation, financial assumptions and workshop notes under your verified Reader account. Other readers cannot access these records; authorized administrators and providers may access them for necessary operations, security or legal requirements. Reopen, export or delete your saved copies in the toolkit. Use de-identified information and never save confidential or personal material without authorization. Backups may retain deleted information temporarily."
            )
            st.write(
                f"For account help, email {READERS_EMAIL}. For access, "
                f"correction, deletion or other privacy requests, email {PRIVACY_EMAIL}."
            )
            st.markdown("[Read the full privacy notice](?page=privacy)"
            )
    st.html(reader_footer(methodology=True) if methodology else reader_footer())
    # The branded masked domain can expose a desktop-sized iframe on phones.
    # Reader registration uses native Streamlit forms, so correct the whole app.
    from site_embedded_mobile import mount_native_masked_mobile_fix
    mount_native_masked_mobile_fix()
