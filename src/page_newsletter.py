"""Newsletter landing and verified subscription management on the Reader system."""
from __future__ import annotations

import streamlit as st
from reader_membership import EMAIL, NEWSLETTER_CONSENT_VERSION, _register_profile, _log_consent, _utc_now
from page_reader_native import _session, _request_email, _verify
from site_cms import _request_json, _rest_url
from site_native_shell import native_header, native_footer
from site_embedded_mobile import mount_native_masked_mobile_fix
from site_assets import READERS_EMAIL

HERO = """<style>
.newsletter-hero{background:#102539;color:#fffdfa;padding:clamp(28px,5vw,64px);border-top:4px solid #b17b58;margin:12px 0 24px}
.newsletter-hero .nl-kicker,.newsletter-section .nl-kicker{font:700 11px/1.5 system-ui,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:#b17b58}
.newsletter-hero .nl-kicker{color:#e4b898}
.newsletter-hero h1{color:#fffdfa!important;font:400 clamp(36px,5vw,62px)/1.07 Georgia,serif!important;letter-spacing:-.035em;margin:12px 0 18px;max-width:820px}
.newsletter-hero p{color:#e0e5e9;font:400 clamp(15px,2vw,19px)/1.65 system-ui,sans-serif;max-width:760px;margin:0 0 14px}
.newsletter-hero .nl-byline{color:#e9c7af;font-size:12px;margin:20px 0 0}
.newsletter-section{color:#173149;background:#f9f7f2;border:1px solid #ded7ce;padding:clamp(22px,4vw,36px);margin:24px 0}
.newsletter-section h2{color:#173149!important;font:400 clamp(26px,3vw,36px)/1.16 Georgia,serif!important;margin:10px 0 18px}
.newsletter-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.newsletter-grid article{border-top:1px solid #d6cec3;padding-top:16px;min-width:0}
.newsletter-grid h3{color:#173149!important;font:400 23px/1.2 Georgia,serif!important;margin:0 0 8px}
.newsletter-grid p,.newsletter-section p{color:#465a6b;font:400 15px/1.65 system-ui,sans-serif;margin:0 0 12px}
.newsletter-section a{color:#805137;font-weight:700}
@media(max-width:680px){.newsletter-grid{grid-template-columns:1fr;gap:14px}.newsletter-hero{padding:26px 20px}.newsletter-section{padding:22px 18px}}
</style>
<section class="newsletter-hero"><div class="nl-kicker">Jair Ribeiro / Thinking / Newsletter</div>
<h1>AI moves fast. Good decisions need perspective.</h1>
<p>Independent perspectives on AI, data and enterprise leadership — what is changing, what it means for business, and what leaders should question before they act.</p>
<p>The writing from Thinking, together with additional notes and decision resources prepared for subscribers.</p>
<p class="nl-byline">Written by Jair Ribeiro · Enterprise AI &amp; Data Leadership</p></section>"""

DETAILS = """<section class="newsletter-section"><div class="nl-kicker">Inside the newsletter</div>
<h2>For the decisions behind the technology.</h2><div class="newsletter-grid">
<article><h3>Articles &amp; perspectives</h3><p>Considered arguments about AI strategy, leadership, adoption, data and the realities of enterprise work.</p></article>
<article><h3>Executive AI Briefings</h3><p>Focused analysis of specific leadership choices, including the trade-offs, evidence and questions worth bringing into a management discussion.</p></article>
<article><h3>Weekly AI</h3><p>A selective reading of relevant AI developments, with context for business leaders rather than a list of headlines.</p></article>
<article><div class="nl-kicker">Subscriber-only</div><h3>Beyond the published work</h3><p>Additional editorial notes, practical decision questions and selected frameworks prepared specifically for subscribers as new editions are released.</p></article>
</div></section>
<section class="newsletter-section"><div class="nl-kicker">The editorial promise</div><h2>Less noise. More context.</h2>
<p>For executives, decision-makers and AI and data professionals who want to understand the implications of AI beyond the announcements. Expect a considered selection, not a daily digest or a sales sequence.</p>
<p>Read the existing work before deciding: <a href="/?page=thinking" target="_self">Explore Thinking</a>. A free subscription includes the Reader account, where you can maintain your preferences and access the library. You can unsubscribe without losing your account.</p></section>"""

def _change_subscription(session: dict, user: dict, enabled: bool) -> None:
    token = str(session["access_token"])
    uid = str(user["id"])
    profile = _register_profile(session, user)
    if bool(profile.get("newsletter_opt_in")) == enabled and (not enabled or profile.get("consent_notice_version") == NEWSLETTER_CONSENT_VERSION):
        return
    _request_json("PATCH", _rest_url("portfolio_reader_profiles?user_id=eq." + uid),
                  token=token, payload={"newsletter_opt_in": enabled,
                  "newsletter_consent_at": _utc_now() if enabled else None,
                  "consent_notice_version": NEWSLETTER_CONSENT_VERSION if enabled else None,
                  "updated_at": _utc_now()})
    _log_consent(token, uid, enabled, "newsletter_preferences", version=NEWSLETTER_CONSENT_VERSION)

def render_newsletter() -> None:
    st.html(native_header("thinking"))
    with st.container(key="newsletter_landing"):
        st.html(HERO)
        session, user = _session()
        if session and user:
            try:
                profile = _register_profile(session, user)
                enabled = bool(profile.get("newsletter_opt_in"))
                st.subheader("Your newsletter subscription")
                st.caption("Signed in as " + str(user.get("email") or ""))
                current = enabled and profile.get("consent_notice_version") == NEWSLETTER_CONSENT_VERSION
                if current:
                    st.success("Your newsletter preference is on.")
                elif enabled:
                    st.info("You already receive editorial emails under an earlier notice. Confirm your choice for the Thinking newsletter, including subscriber-only content.")
                else:
                    st.write("Subscribe to receive Thinking editions and additional subscriber-only editorial material by email.")
                if not current and st.button("Confirm newsletter subscription" if enabled else "Subscribe to the newsletter", type="primary", key="nl_subscribe_verified"):
                    _change_subscription(session, user, True)
                    st.rerun()
                if enabled and st.button("Unsubscribe from editorial emails", key="nl_unsubscribe"):
                    _change_subscription(session, user, False)
                    st.rerun()
                st.markdown("[Open my Reader Library and profile](?page=readers)")
            except (RuntimeError, ValueError, TimeoutError, KeyError):
                st.error("Your subscription could not be loaded or updated. Try again or contact reader support.")
        else:
            st.subheader("Receive the newsletter")
            st.caption("Free subscription · Email confirmation · Unsubscribe whenever you wish")
            with st.form("newsletter_signup"):
                first = st.text_input("First name (optional)", max_chars=80, autocomplete="given-name")
                email = st.text_input("Email address", max_chars=254, placeholder="you@example.com", autocomplete="email")
                submitted = st.form_submit_button("Subscribe and confirm my email", type="primary")
            st.caption("By subscribing, you request editorial emails containing Thinking publications and additional subscriber-only material. We will verify your email and create or reuse your free Reader account. [Privacy notice](?page=privacy).")
            if submitted:
                address = str(email or "").strip().lower()
                if not EMAIL.fullmatch(address) or len(address)>254:
                    st.error("Enter a valid email address.")
                else:
                    try:
                        _request_email(str(first or "").strip(), address, True, False)
                        st.session_state["newsletter_requested_email"] = address
                    except (RuntimeError, ValueError, TimeoutError):
                        st.error("The confirmation email could not be requested. Try again or contact reader support.")
            pending = st.session_state.get("newsletter_requested_email")
            if pending:
                st.success("Check your inbox for the confirmation link. If you already have a Reader account, sign in and confirm your newsletter preference on this page.")
                with st.expander("Use the email verification code instead"):
                    with st.form("newsletter_verify_code"):
                        code = st.text_input("Verification code", max_chars=10)
                        verify = st.form_submit_button("Verify email")
                    if verify:
                        import re
                        if not re.fullmatch(r"\d{6,10}", str(code or "").strip()):
                            st.error("Enter the numeric code from your email.")
                        else:
                            try:
                                _verify({"email":pending,"token":str(code).strip(),"type":"email"})
                                st.session_state.pop("newsletter_requested_email", None)
                                st.rerun()
                            except (RuntimeError, ValueError, TimeoutError, KeyError):
                                st.error("The verification code was invalid or expired.")
            st.markdown("Already registered? [Sign in to your Reader account](?page=readers&signin=1), then return here to manage your subscription.")
        st.html(DETAILS)
        st.caption(f"Reader support: {READERS_EMAIL}")
    st.html(native_footer("thinking"))
    mount_native_masked_mobile_fix()
