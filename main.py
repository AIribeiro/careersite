from __future__ import annotations

from pathlib import Path
from time import perf_counter

# Include initial imports in the diagnostic, not just page rendering.
RUN_STARTED = perf_counter()

import logging
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

# Streamlit can remove a watched module from sys.modules while Python is
# importing it during a deployment (Streamlit issue #6404). Retry only the
# matching import-cache race, preserving normal errors and the real CSS.
import importlib as _startup_importlib
from time import sleep as _startup_sleep

for _startup_attempt in range(4):
    try:
        from site_styles import CSS
        break
    except KeyError as _startup_error:
        if _startup_error.args != ("site_styles",) or _startup_attempt == 3:
            raise
        logging.warning("Transient site_styles import race; retry %d", _startup_attempt + 1)
        _startup_importlib.invalidate_caches()
        _startup_sleep(0.15 * (2 ** _startup_attempt))

from site_embedded_mobile import mount_masked_mobile_fix, support_masked_mobile_media
from site_image_styles import IMAGE_CSS
# Social/SEO metadata must not prevent the public portfolio from rendering.
# Streamlit Cloud has occasionally reported a KeyError during this import chain.
# Preserve the full traceback in Cloud logs, retry a potentially transient
# import failure once, and degrade only metadata injection if both attempts fail.
try:
    from site_meta import HOME_TITLE, inject_article_metadata, inject_metadata
except KeyError:
    logging.exception("Portfolio metadata import raised KeyError; retrying")
    try:
        import importlib

        importlib.invalidate_caches()
        from site_meta import HOME_TITLE, inject_article_metadata, inject_metadata
    except KeyError:
        logging.exception("Portfolio metadata retry failed; continuing without optional SEO injection")
        HOME_TITLE = "Jair Ribeiro | Enterprise AI & Data Leadership"

        def inject_metadata(page: str, title: str) -> None:
            return None

        def inject_article_metadata(article: object) -> None:
            return None
from site_analytics import inject_analytics
from site_article_analytics import inject_article_analytics
from site_behavior_telemetry_v2 import mount_behavior_telemetry
from site_weekly_audio_telemetry import inject_weekly_audio_telemetry
from site_share_guard import inject_share_guard
from site_shortlinks import expand_shortlink
from thinking_articles import resolve_article

# Load curated production media and bind the canonical repository-backed CV
# before page modules import shared asset constants. PDF generation itself is a
# CI/build concern and never runs in the deployed Streamlit process.
import site_media  # noqa: F401
import site_cv_runtime  # noqa: F401

from page_home_featured import inject_writing_footer
# Refresh the route registry before any cached page renderer uses its keys.
# On a warm deployment the refresh helper itself may still be cached.
import site_journey_refresh as _journey_refresh
_journey_refresh_stat = Path(_journey_refresh.__file__).stat()
_journey_helper_revision = (_journey_refresh_stat.st_mtime_ns, _journey_refresh_stat.st_size)
if getattr(_journey_refresh, "HELPER_SOURCE_REVISION", None) != _journey_helper_revision:
    _startup_importlib.invalidate_caches()
    _journey_refresh = _startup_importlib.reload(_journey_refresh)
from site_journey_refresh import refresh_journey_modules
refresh_journey_modules()
from site_portfolio_continuation import inject_portfolio_continuation

# Expand registered first-party short links before page selection and analytics.
# The browser's URL becomes the complete native article URL, so both trackers
# read the actual declared social source instead of an untagged alias.
SHORT_CODE = st.query_params.get("go", "")
SHORT_TARGET = expand_shortlink(SHORT_CODE)
if SHORT_TARGET is not None:
    st.query_params.from_dict(SHORT_TARGET)

# The outreach short domain historically supplies only ?source=outreach.
# Route that root URL to its dedicated welcome landing unless a specific
# page was requested. Do not lose the campaign source during the handoff.
PAGE = st.query_params.get("page", "")
if isinstance(PAGE, list):
    PAGE = PAGE[0] if PAGE else ""
if not str(PAGE).strip():
    incoming_channel = str(st.query_params.get("source", "")).lower().strip()
    PAGE = "welcome" if incoming_channel == "outreach" else "home"
PAGE = str(PAGE).lower().strip()
if PAGE != "advisory-access":
    st.session_state.pop("_analytics_advisory_workspace", None)
# Old Advisory product bookmarks now enter the product itself.
if PAGE == "advisory" and st.query_params.get("section") == "work-value-loop":
    from work_value_navigation import legacy_studio_route
    studio_route = legacy_studio_route(dict(st.query_params))
    if studio_route:
        st.query_params.from_dict(studio_route)
        PAGE = "work-value-loop"
# Both public entry URLs now resolve to the same Contact & CV document.
# Retain the requested URL and all campaign query parameters for old bookmarks.
if PAGE == "cv":
    PAGE = "contact"
# Preserve standalone credentials and speaking routes, including CV deep links.
# Only obsolete role-lens bookmarks are remapped to the current experience page.
LEGACY_LENS_LINK = PAGE in {"enterprise", "transformation", "governance", "consulting"}
if LEGACY_LENS_LINK:
    PAGE = "impact"

# Preserve historical ?page=admin bookmarks, but use one canonical Analytics
# page with authenticated private reporting and CMS workspaces.
LEGACY_ADMIN_LINK = PAGE == "admin"
if LEGACY_ADMIN_LINK:
    PAGE = "analytics"

PUBLIC_VALID = {"handbooks", "work-value-loop", "work-value-demo", "cv", "home", "impact", "thinking", "briefings", "briefing", "about", "certifications", "presence", "contact", "welcome", "advisory", "advisory-scorecard", "advisory-rollout", "advisory-decision", "advisory-leadership", "advisory-renewal", "advisory-market-signals", "advisory-market-demo", "advisory-access", "privacy", "enterprise", "transformation", "governance", "consulting", "ai-data-governance", "readers", "newsletter"}
VALID = PUBLIC_VALID | {"analytics", "admin"}
PAGE = PAGE if PAGE in VALID else "home"

ARTICLE_QUERY = st.query_params.get("article", "") if PAGE in {"thinking", "briefing"} else ""
if isinstance(ARTICLE_QUERY, list):
    ARTICLE_QUERY = ARTICLE_QUERY[0] if ARTICLE_QUERY else ""
# Handle email-link tokens before any article HTML, image, or analytics script
# renders. Supabase OTP one-time secrets must never reach external referrers.
if ARTICLE_QUERY and (
    (PAGE == "briefing" and str(st.query_params.get("pdf", "")) == "1")
    or (PAGE in {"thinking", "briefing"} and str(st.query_params.get("access", "")) == "1")
):
    from page_reader_native import _consume_query_verification, _session
    _consume_query_verification()
    if str(st.query_params.get("access", "")) == "1":
        # The full briefing is rendered only after validating an Auth session.
        # Once verified, return immediately to reading without another gate.
        reader_session, verified_identity = _session()
        if reader_session and verified_identity:
            st.query_params.pop("access", None)
            st.query_params.pop("signin", None)

CMS_ARTICLE_META = None
if ARTICLE_QUERY:
    # Only individual content readers need the public CMS lookup.
    from site_cms import fetch_public_article
    try:
        CMS_ARTICLE_META = fetch_public_article(str(ARTICLE_QUERY).strip().lower())
    except RuntimeError:
        CMS_ARTICLE_META = None
ARTICLE_META = None if CMS_ARTICLE_META is not None else (
    resolve_article(str(ARTICLE_QUERY).strip().lower()) if ARTICLE_QUERY else None
)

TITLES = {
    "handbooks": "The State of AI in Sweden | Executive Handbooks | Jair Ribeiro",
    "home": HOME_TITLE,
    "impact": "Selected Experience | Jair Ribeiro",
    "thinking": "Articles & Perspectives | Jair Ribeiro",
    "briefings": "Executive AI Briefings | Jair Ribeiro",
    "briefing": "Executive AI Briefing | Jair Ribeiro",
    "readers": "Premium Reader Library | Jair Ribeiro",
    "newsletter": "Thinking Newsletter | Jair Ribeiro",
    "about": "About | Jair Ribeiro",
    "certifications": "AI, Data & Leadership Certifications | Jair Ribeiro",
    "presence": "Speaking & Publications | Jair Ribeiro",
    "contact": "Contact & CV | Jair Ribeiro",
    "welcome": "Welcome to my portfolio | Jair Ribeiro",
    "cv": "Contact & CV | Jair Ribeiro",
    "advisory": "Executive AI & Data Advisory | Jair Ribeiro",
    "work-value-loop": "AI Decision Studio | Jair Ribeiro",
    "work-value-demo": "AI Decision Studio | Interactive Case Lab | Jair Ribeiro",
    "advisory-access": "Executive Advisory Account | Jair Ribeiro",
    "advisory-scorecard": "AI Portfolio Prioritization Scorecard | Jair Ribeiro",
    "advisory-rollout": "Enterprise AI Rollout Readiness Advisor | Jair Ribeiro",
    "advisory-decision": "AI Investment Decision Advisor | Jair Ribeiro",
    "advisory-leadership": "Executive AI Leadership Workshop | Jair Ribeiro",
    "advisory-renewal": "AI Portfolio Renewal Advisor | Jair Ribeiro",
    "advisory-market-signals": "Swedish AI & Data Market Review | Jobseekers & Business Leaders | Jair Ribeiro",
    "advisory-market-demo": "Historical Market Observatory | Jair Ribeiro",
    "privacy": "Privacy & Data | Jair Ribeiro",
    "ai-data-governance": "AI & Data Governance Leadership | Jair Ribeiro",
    "analytics": "Portfolio & Career Intelligence | Jair Ribeiro",
    "admin": "Content Studio | Jair Ribeiro",
}

PAGE_TITLE = (
    CMS_ARTICLE_META.seo_title
    if CMS_ARTICLE_META is not None and CMS_ARTICLE_META.seo_title
    else ARTICLE_META.seo_title
    if ARTICLE_META is not None
    else TITLES[PAGE]
)
from site_journey import CHAPTERS, LABEL
chapter = st.query_params.get("chapter", "")
if chapter in CHAPTERS.get(PAGE, ()):
    PAGE_TITLE = LABEL[chapter] + " | Jair Ribeiro"

if PAGE == "advisory-market-signals" and st.query_params.get("edition"):
    # A dated release has its own meaningful browser/tab title. Do not
    # advertise drafts, withdrawn records or unsupported perspectives.
    from market_signals_publications import find_publication
    _market_publication = find_publication(str(st.query_params.get("edition") or ""))
    _market_perspective = str(st.query_params.get("perspective") or "executive")
    if _market_publication and _market_perspective in _market_publication["perspectives"]:
        _market_audience = ("Jobseeker" if _market_perspective == "jobseeker"
                            else "Executive")
        _reader_published_on = str(
            _market_publication["perspectives"][_market_perspective].get("published_on")
            or _market_publication["published_on"]
        )
        PAGE_TITLE = (_market_audience + " Edition | Market Signals "
                      + _reader_published_on
                      + " | Jair Ribeiro")
# A real profile-photo favicon is retained through Streamlit's supported
# page_icon API, including when the app is embedded in Spaceship's frame.
PAGE_ICON = ROOT / "images" / "profile_red_bg.jpg.jpg"

# Article/social derivatives are generated by CI or their crawler routes, not
# on every Streamlit navigation and component-triggered rerun.


st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=str(PAGE_ICON),
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Establish or restore a verified member session before building the shared
# menu. The one-time email token must first be consumed by its own private
# callback, so never mount networked components while token_hash is in the URL.
if not st.query_params.get("token_hash"):
    from site_member_persistence import mount_member_persistence
    if mount_member_persistence():
        st.stop()

# Verified readers must keep the same Streamlit WebSocket when navigating
# through the portfolio's HTML cards, header and footer. Ordinary HTML links
# create new sessions and would otherwise require email authentication again.
# Only mount this first-party navigation bridge for an existing Auth session.
# The public Work–Value Loop journey also uses in-session links: the
# branded forwarding frame must not reload the outer website for a demo.
WVL_ARTICLE = PAGE == "thinking" and str(ARTICLE_QUERY) == "redesigning-work-before-investing-in-enterprise-ai"
if not st.query_params.get("token_hash") and (
    isinstance(st.session_state.get("reader_native_session"), dict)
    or "wvl_progress_draft" in st.session_state
    or "wvl_public_case_version" in st.session_state
    or WVL_ARTICLE
    or PAGE in {"work-value-loop", "work-value-demo"}
    or (PAGE == "readers" and st.query_params.get("methodology") == "work-value-loop")
):
    from site_reader_navigation import mount_reader_navigation
    mount_reader_navigation()

# Normalize the address after configuring Streamlit, leaving its public
# render flow untouched. Old Admin bookmarks now open the unified CMS.
if LEGACY_ADMIN_LINK:
    st.query_params["page"] = "analytics"
    st.query_params["workspace"] = "cms"
if LEGACY_LENS_LINK:
    st.query_params["page"] = "impact"

# Basic aggregate server-side page loads do not depend on optional statistics.
# Never count the private owner workspace. Widget reruns are deduplicated.
if PAGE in PUBLIC_VALID:
    from site_aggregate_traffic import record_page_load
    # Explicitly tagged internal test runs must not distort public page loads.
    source_tag = str(st.query_params.get("source", "")).lower().strip()
    role_tag = str(st.query_params.get("role", "")).lower().strip()
    known_test = ((source_tag == "application" and role_tag == "test")
                  or (source_tag == "internal_qa" and role_tag in {"smoke", "test"}))
    # Use transient request metadata only to reject recognisable automated
    # clients; never send or store user-agent strings in the aggregate counter.
    try:
        request_agent = str(st.context.headers.get("user-agent", "")).lower()
    except (AttributeError, KeyError, RuntimeError):
        request_agent = ""
    recognisable_bot = any(token in request_agent for token in (
        "headlesschrome", "playwright", "selenium", "puppeteer",
        "python-requests", "python-urllib", "curl/", "wget/",
    ))
    if not (known_test or recognisable_bot):
        # Only safe source classes and published content slugs reach the
        # daily aggregate. No request header, URL or session identifier does.
        try:
            referrer = str(st.context.headers.get("referer", ""))
        except (AttributeError, KeyError, RuntimeError):
            referrer = ""
        # Count article-level demand only for content that resolved to a
        # public CMS record or an established legacy article. Unresolved
        # query-string slugs must never appear as genuine publication opens.
        public_content_slug = (
            str(CMS_ARTICLE_META.slug)
            if CMS_ARTICLE_META is not None else
            str(ARTICLE_QUERY or "") if ARTICLE_META is not None else ""
        )
        record_page_load(
            PAGE, public_content_slug,
            source=source_tag,
            utm_source=str(st.query_params.get("utm_source", "")),
            referrer=referrer,
        )

if PAGE == "readers":
    # Native forms and downloads travel through Streamlit's supported widget
    # channel. Community Cloud currently returns 500 on the separate Starlette
    # HTML POST routes, so reader signup never invokes those routes.
    # Do not mount page analytics before one-time token hashes are consumed.
    from page_reader_native import render_reader_native
    render_reader_native()
elif PAGE == "newsletter":
    from page_newsletter import render_newsletter
    inject_metadata(PAGE, PAGE_TITLE)
    render_newsletter()
    inject_analytics(PAGE, source="streamlit")
elif PAGE == "work-value-demo":
    from page_work_value_demo import render_work_value_demo
    from site_native_shell import native_header, native_footer
    from site_embedded_mobile import mount_native_masked_mobile_fix
    inject_metadata(PAGE, PAGE_TITLE)
    st.html(native_header(PAGE, service=str(st.query_params.get("view","")) if st.query_params.get("view") in ("guide","assess") else ""))
    render_work_value_demo()
    st.html(native_footer(PAGE))
    mount_native_masked_mobile_fix()
    inject_analytics(PAGE, source="streamlit")
elif PAGE == "advisory-access":
    # Dedicated verified membership. Advisory members inherit Reader access;
    # existing Reader sign-in never grants Advisory membership.
    #
    # Report release v2_20261115: Streamlit reruns main.py in long-lived
    # sessions without necessarily re-importing imported report modules.
    # Refresh an outdated report/UI pair once so an existing session cannot
    # keep exporting the retired plain-text decision memo after deployment.
    import importlib
    import page_advisory_scorecard_report as _scorecard_report
    import page_advisory_scorecard_decision_ui as _scorecard_decision_ui
    import page_advisory_scorecard_workspace as _scorecard_workspace
    import page_advisory_scorecard_experience as _scorecard_experience

    if getattr(_scorecard_workspace, "SCORECARD_UX_RELEASE", None) != "executive_hub_20261115":
        importlib.invalidate_caches()
        importlib.reload(_scorecard_workspace)
    if getattr(_scorecard_experience, "SCORECARD_EXPERIENCE_VERSION", None) != "executive_workspace_v3_20261115":
        importlib.invalidate_caches()
        importlib.reload(_scorecard_experience)

    if (
        getattr(_scorecard_report, "REPORT_VERSION", None) != "v2_20261115"
        or getattr(_scorecard_decision_ui, "REPORT_VERSION", None) != "v2_20261115"
    ):
        importlib.invalidate_caches()
        importlib.reload(_scorecard_report)
        importlib.reload(_scorecard_decision_ui)
    # Existing authenticated browser sessions may keep an imported account
    # module across a deployment. Ensure the redesigned Conversations UI is
    # loaded instead of displaying the retired full-page message feed.
    import page_advisory_member_experience as _member_experience
    if getattr(_member_experience, "MEMBER_EXPERIENCE_VERSION", None) != "rollout_consistent_overview_20261115":
        importlib.invalidate_caches()
        importlib.reload(_member_experience)
    import page_advisory_conversation_workspace as _conversation_workspace
    if getattr(_conversation_workspace, "CONVERSATION_EXPERIENCE_VERSION", None) != "shared_dialogue_20261115":
        importlib.invalidate_caches()
        importlib.reload(_conversation_workspace)
    from page_advisory_portal import render_advisory_portal
    render_advisory_portal()
elif PAGE == "analytics":
    import importlib
    import page_analytics_v2 as _analytics_v2
    if getattr(_analytics_v2, "ADVISORY_OWNER_DIALOGUE_RELEASE", None) != "owner_dialogue_20261115":
        importlib.invalidate_caches()
        importlib.reload(_analytics_v2)
    # Keep public analytics, owner reporting and the CMS native forms inside
    # the same real portfolio navigation/footer as editorial and reader pages.
    from page_analytics_v2 import render_analytics_dashboard
    from site_native_shell import native_header, native_footer
    editing_owner_draft = (
        str(st.query_params.get("workspace", "")).lower() == "cms"
        and bool(st.session_state.get("cms_edit_id"))
    )
    if editing_owner_draft:
        st.html(native_header("analytics", navigation_locked=True))
    else:
        st.html(native_header("analytics"))
    with st.container(key="native_analytics_content"):
        render_analytics_dashboard()
    if editing_owner_draft:
        st.html(native_footer("analytics", navigation_locked=True))
    else:
        st.html(native_footer("analytics"))
    # Native owner workspaces need the same mobile correction as Advisory
    # when the branded domain is presented inside a desktop-width mask.
    from site_embedded_mobile import mount_native_masked_mobile_fix
    mount_native_masked_mobile_fix()
else:
    if CMS_ARTICLE_META is not None:
        from site_cms import inject_cms_article_metadata
        inject_cms_article_metadata(CMS_ARTICLE_META)
    elif ARTICLE_META is not None:
        inject_article_metadata(ARTICLE_META)
    else:
        inject_metadata(PAGE, PAGE_TITLE)

    # Do not import the entire site on every page visit. The governance page
    # especially does not need the Thinking, CMS reader or briefing engines.
    if PAGE == "home":
        # Like Contact & CV, refresh the small page renderer on Streamlit reruns.
        # Its imported dependencies (media, rankings and articles) stay cached.
        import importlib
        import page_home
        render_page = importlib.reload(page_home).home
    elif PAGE == "impact":
        from page_impact import impact
        render_page = impact
    elif PAGE == "handbooks":
        import importlib
        import page_handbooks
        render_page = importlib.reload(page_handbooks).handbooks
    elif PAGE == "thinking":
        # Refresh the lightweight handbook catalogue on landing-page requests.
        # Streamlit can retain imported renderers after a content-only deployment.
        if not ARTICLE_QUERY:
            import importlib
            import thinking_handbooks
            import thinking_landing
            importlib.invalidate_caches()
            catalogue = importlib.reload(thinking_handbooks)
            thinking_landing.handbook_collection = catalogue.handbook_collection
        from page_thinking import thinking
        render_page = thinking
    elif PAGE in {"briefings", "briefing"}:
        from page_executive_briefings import executive_briefings, executive_briefing_page
        render_page = executive_briefing_page if PAGE == "briefing" else executive_briefings
    elif PAGE == "about":
        from page_about import about
        render_page = about
    elif PAGE == "certifications":
        from page_certifications import certifications
        render_page = certifications
    elif PAGE == "presence":
        from page_presence import presence
        render_page = presence
    elif PAGE == "welcome":
        from page_welcome import welcome
        render_page = welcome
    elif PAGE == "contact":
        # One renderer for both Contact and legacy CV bookmarks.
        import importlib
        import page_cv_downloads
        importlib.invalidate_caches()
        render_page = importlib.reload(page_cv_downloads).cv_downloads
    elif PAGE == "advisory":
        from page_public_services import advisory
        render_page = advisory
    elif PAGE == "work-value-loop":
        from page_work_value_loop import work_value_loop
        render_page = work_value_loop
    elif PAGE == "advisory-scorecard":
        from page_advisory_scorecard import advisory_scorecard
        render_page = advisory_scorecard
    elif PAGE == "advisory-rollout":
        from page_advisory_rollout import advisory_rollout
        render_page = advisory_rollout
    elif PAGE == "advisory-decision":
        from page_advisory_investment import advisory_investment
        render_page = advisory_investment
    elif PAGE == "advisory-leadership":
        from page_advisory_leadership_public import advisory_leadership
        render_page = advisory_leadership
    elif PAGE == "advisory-renewal":
        from page_advisory_renewal import advisory_renewal
        render_page = advisory_renewal
    elif PAGE == "advisory-market-signals":
        from page_advisory_market_signals import advisory_market_signals
        render_page = lambda: advisory_market_signals(
            edition=str(st.query_params.get("edition") or ""),
            perspective=str(st.query_params.get("perspective") or "executive"),
        )
    elif PAGE == "advisory-market-demo":
        from page_advisory_market_demo import public_market_demo_html
        render_page = public_market_demo_html
    elif PAGE == "privacy":
        from page_public_services import privacy
        render_page = privacy
    elif PAGE == "ai-data-governance":
        from page_ai_data_governance import ai_data_governance
        render_page = ai_data_governance
    else:
        from page_home import home
        render_page = home

    # Separate Python build, footer selection and Streamlit HTML emission.
    # This helps distinguish cold imports from content or DOM work in Cloud logs.
    build_started = perf_counter()
    if PAGE in {"advisory-decision", "advisory-rollout", "advisory-scorecard", "advisory-leadership", "advisory-renewal", "advisory-market-signals", "advisory-market-demo"}:
        import advisory_service_visibility as advisory_visibility

        # Streamlit Cloud can keep the former service catalogue in sys.modules
        # when main.py reruns after a release. Reload the catalogue once if the
        # newly registered page has not yet appeared in that running process.
        if PAGE in {"advisory-renewal", "advisory-market-signals", "advisory-market-demo"} and advisory_visibility.PAGE_SERVICES.get(PAGE) != ({"advisory-renewal":"renewal","advisory-market-signals":"market-signals","advisory-market-demo":"market-signals"}[PAGE]):
            import importlib
            advisory_visibility = importlib.reload(advisory_visibility)

        service_key = advisory_visibility.PAGE_SERVICES.get(PAGE)
        # Never raise a KeyError for an unknown/paused public Advisory route.
        # Trust the established database visibility check; never infer admin
        # permission from URL fields, email text or local session flags.
        if not service_key or not advisory_visibility.service_enabled(
            service_key, admin=advisory_visibility.viewer_is_admin()
        ):
            st.query_params["page"] = "advisory"
            st.rerun()
    raw_document = render_page()
    # Related editorial reading belongs before the site-wide closing navigator,
    # so the same navigator is the last content section on every public route.
    page_document = inject_writing_footer(raw_document, PAGE, article_slug=str(ARTICLE_QUERY or ""))
    page_document = inject_portfolio_continuation(
        page_document,
        PAGE,
        article_slug=str(ARTICLE_QUERY or ""),
        weekly_archive=(str(st.query_params.get("weekly_ai", "")).lower() == "archive"),
    )
    build_done = perf_counter()
    footer_done = perf_counter()
    page_html_size = len(page_document.encode("utf-8"))
    # The executive Home navigation has a dedicated, scoped visual system.
    # Load it only for Home, after the shared CSS to avoid changing other pages.
    if PAGE == "home":
        from home_pathways_styles import HOME_PATHWAYS_CSS
        pathway_css = HOME_PATHWAYS_CSS
    else:
        pathway_css = ""
    # Page-specific styles (including Advisory) need the same physical-device
    # breakpoints as the shared CSS when Spaceship serves a 980px masked frame.
    responsive_document = support_masked_mobile_media(page_document)
    shared_styles = support_masked_mobile_media(CSS + IMAGE_CSS + pathway_css)
    if PAGE == "advisory-market-demo":
        from page_advisory_market_demo import (
            split_public_market_demo_at_download,
            render_public_market_demo_download,
        )
        # Streamlit download buttons are native widgets. Mount the document
        # in two balanced fragments so the PDF is immediately after the
        # historical findings, BEFORE Where to next and the site-wide footer.
        demo_reading, demo_closing = split_public_market_demo_at_download(
            responsive_document
        )
        st.html(shared_styles + '<div class="site">' + demo_reading + '</div>')
        render_public_market_demo_download()
        st.html('<div class="site">' + demo_closing + '</div>')
    elif PAGE in {"work-value-loop", "advisory"} and "</main>" in responsive_document:
        # Keep the optional native feedback panel before the site footer.
        from studio_feedback import render_feedback
        reading, closing = responsive_document.split("</main>", 1)
        st.html(shared_styles + '<div class="site">' + reading + '</main></div>')
        with st.container(key="studio_public_feedback"):
            st.html('<style>.st-key-studio_public_feedback{width:calc(100% - 48px);max-width:1160px;margin:0 auto 16px}</style>')
            render_feedback("overview" if PAGE=="work-value-loop" else "advisory")
        st.html('<div class="site">' + closing + '</div>')
    elif WVL_ARTICLE and CMS_ARTICLE_META is not None:
        from page_work_value_demo import split_article_at_hero, render_article_demo_action
        article_parts = split_article_at_hero(responsive_document)
        if article_parts:
            opening, remaining = article_parts
            st.html(shared_styles + '<div class="site">' + opening + '</div>')
            render_article_demo_action()
            st.html('<div class="site">' + remaining + '</div>')
        else:
            st.html(shared_styles + '<div class="site">' + responsive_document + '</div>')
            render_article_demo_action()
    else:
        st.html(shared_styles + '<div class="site">' + responsive_document + '</div>')
    # Re-render the public handbook landing page at the release boundary,
    # even if a visitor leaves it open. The server and database still decide access.
    if PAGE == "handbooks":
        from handbook_release import handbooks_available, RELEASE_AT
        if not handbooks_available():
            from datetime import datetime, timezone
            from streamlit.components.v1 import html as mount_html
            delay_ms = max(0, int((RELEASE_AT - datetime.now(timezone.utc)).total_seconds() * 1000))
            mount_html(f"""<script>
            (() => {{
                const deadline = Date.now() + {delay_ms} + 1500;
                const refresh = () => {{
                    if (Date.now() >= deadline) {{
                        try {{
                            if (window.parent.document.querySelector('#hb .hb-release-pending'))
                                window.parent.location.reload();
                        }} catch (_) {{}}
                    }}
                }};
                setTimeout(refresh, {delay_ms} + 1500);
                window.addEventListener('focus', refresh);
                try {{ window.parent.document.addEventListener('visibilitychange', refresh); }} catch (_) {{}}
            }})();
            </script>""", height=0, width=0)
    # Compensate for mobile devices whose masking-provider frame is ~980px wide.
    # The adapter is inert for normal Streamlit visits and desktop iframes.
    mount_masked_mobile_fix()
    html_done = perf_counter()
    # Both the preview's free-access invitation and the infographic CTA
    # open one native sign-in dialog anchored to the current publication.
    if (
        PAGE == "briefing"
        and ARTICLE_QUERY
        and (
            str(st.query_params.get("pdf", "")) == "1"
            or str(st.query_params.get("access", "")) == "1"
        )
    ):
        from page_reader_native import render_briefing_access_dialog
        selected_article = CMS_ARTICLE_META or ARTICLE_META
        if selected_article is not None and str(getattr(selected_article, "kind", "")).strip().casefold() == "executive briefing":
            selected_title = str(getattr(selected_article, "title", "") or "")
            purpose = "pdf" if str(st.query_params.get("pdf", "")) == "1" else "access"
            from briefing_reader_access import briefing_is_locked
            if purpose == "pdf" or briefing_is_locked(selected_article):
                render_briefing_access_dialog(str(ARTICLE_QUERY), selected_title, purpose)
    # This separately authenticated download never exposes the fillable
    # decision-record PDF through a publicly fetchable static URL.
    if (
        PAGE == "briefing"
        and ARTICLE_QUERY
        and str(st.query_params.get("worksheet", "")) == "1"
    ):
        from page_reader_native import render_renewal_worksheet_dialog
        render_renewal_worksheet_dialog(str(ARTICLE_QUERY))
    if (
        PAGE == "thinking"
        and ARTICLE_QUERY
        and str(st.query_params.get("access", "")) == "1"
        and CMS_ARTICLE_META is not None
    ):
        from article_access import article_is_locked
        from weekly_ai_reader_access import weekly_ai_is_premium
        if weekly_ai_is_premium(CMS_ARTICLE_META):
            from page_reader_native import render_weekly_ai_access_dialog
            render_weekly_ai_access_dialog(
                str(ARTICLE_QUERY), str(CMS_ARTICLE_META.title or "")
            )
        elif article_is_locked(CMS_ARTICLE_META):
            from page_reader_native import render_article_access_dialog
            render_article_access_dialog(
                str(ARTICLE_QUERY), str(CMS_ARTICLE_META.title or "")
            )
    if (
        PAGE == "thinking"
        and not ARTICLE_QUERY
        and str(st.query_params.get("weekly_ai", "")).lower() != "archive"
    ):
        from thinking_dynamic_order import mount_thinking_hourly_order
        mount_thinking_hourly_order()
    if PAGE == "home":
        # Live publications load in the browser, so CMS latency never blocks Home.
        from home_whats_new import inject_live_home_update
        from home_spotlight_rotation import mount_home_spotlight
        mount_home_spotlight()
        inject_live_home_update()

    # Full first-party measurement is mounted on public pages. The same shared
    # session tracks page, publication, engagement, audio and UX events.
    if CMS_ARTICLE_META is not None or ARTICLE_META is not None:
        inject_article_analytics(PAGE, CMS_ARTICLE_META or ARTICLE_META, source="streamlit")
        inject_share_guard()
    inject_analytics(PAGE, source="streamlit")
    mount_behavior_telemetry(PAGE, CMS_ARTICLE_META or ARTICLE_META)
    if PAGE == "thinking" and CMS_ARTICLE_META is not None and CMS_ARTICLE_META.slug.startswith("weekly-ai-"):
        inject_weekly_audio_telemetry()


# Native Reader and Advisory workspaces mount the common first-party collector
# after their one-time authentication tokens have been handled.
if PAGE in {"readers", "advisory-access"} and not st.query_params.get("token_hash"):
    inject_analytics(PAGE, source="streamlit")


if PAGE in PUBLIC_VALID and not st.query_params.get("token_hash"):
    from site_journey_runtime import mount_journey
    mount_journey()

# Slow-only, privacy-preserving diagnostics. No article content or visitors.
# Reader Library and Analytics render through native Streamlit widgets, not
# the HTML build pipeline above. Their build timers/page_html_size do not
# exist, so never access those variables outside the public HTML branch.
elapsed_ms = round((perf_counter() - RUN_STARTED) * 1000)
if elapsed_ms >= 750:
    if PAGE in {"readers", "analytics", "advisory-access", "work-value-demo", "newsletter"}:
        timings = (0, 0, 0)
        html_kib = 0
    else:
        timings = (
            round((build_done - build_started) * 1000),
            round((footer_done - build_done) * 1000),
            round((html_done - footer_done) * 1000),
        )
        html_kib = round(page_html_size / 1024)
    logging.getLogger("careersite.performance").warning(
        "slow_page_render page=%s elapsed_ms=%d html_kib=%d "
        "build_ms=%d footer_ms=%d html_emit_ms=%d",
        PAGE, elapsed_ms, html_kib, *timings,
    )

# investment-article-release-20261123: refresh deployed reader code after source-locked media replacement.
