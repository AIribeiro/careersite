"""Reader-only Work–Value Loop workspace over the authenticated widget channel."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser
import re

import streamlit as st
import streamlit.components.v1 as components

from methodology_reader_access import ASSETS, load_resource

VIEW_KEY = "wvl_member_view"
VIEWS = ("Overview", "Example assessment", "Workbench", "Assessment", "Workshop", "Guide", "Downloads")
METHOD = "work-value-loop"


def _open(view="Overview"):
    if view not in VIEWS:
        return
    st.session_state[VIEW_KEY] = view
    st.query_params.from_dict({"page": "readers", "methodology": METHOD})


def _leave(page="readers"):
    if page not in {"readers", "work-value-loop", "work-value-demo", "advisory"}:
        return
    st.session_state.pop(VIEW_KEY, None)
    st.query_params.from_dict({"page": page})


def _header():
    st.html("""<style>
    .wvl-member-hero{background:#132d43!important;border:1px solid #132d43;padding:clamp(20px,4vw,36px);border-radius:8px;margin:12px 0;color:#fff!important}
    .wvl-member-hero h2,.wvl-member-hero h3{color:#fff!important;font:500 clamp(26px,4vw,36px)/1.2 Georgia,serif!important;margin:10px 0!important}
    .wvl-member-hero p{color:#e1ebf2!important;font-size:15px!important;line-height:1.6!important;margin:10px 0!important}
    .wvl-member-hero small{color:#efc29c!important;letter-spacing:.1em;font-size:11px;font-weight:800}
    .st-key-wvl_member_controls [data-testid="stButton"] button,.st-key-wvl_member_controls [data-testid="stDownloadButton"] button{min-height:44px;white-space:normal}
    .wvl-guide-page{background:#fffdf9!important;color:#173149!important;border:1px solid #ddd7cb;padding:clamp(16px,3vw,26px);margin:10px 0}
    .wvl-guide-page pre{font:400 14px/1.65 system-ui,sans-serif!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important;color:#173149!important;background:transparent!important;margin:0!important}
    @media(max-width:620px),(max-device-width:620px){.st-key-wvl_member_controls [data-testid="stHorizontalBlock"]{flex-direction:column!important;gap:12px!important}.st-key-wvl_member_controls [data-testid="stColumn"]{flex:0 1 auto!important;width:100%!important;max-width:100%!important;min-width:0!important}}
    </style><section class="wvl-member-hero"><small>WORK–VALUE LOOP / VERSION 1.0</small><h2>Your process decision toolkit</h2><p>Compare alternatives, record evidence, assess readiness and estimate the business case. Use the same instruments independently or with a team.</p></section>""")


def render_entry():
    """Methods collection entry; actions use Streamlit, never private HTTP links."""
    _header()
    with st.container(key="wvl_member_controls"):
        st.button("Explore the example assessment", key="wvl_entry_example", type="primary", width="stretch", on_click=_open, args=("Example assessment",))
        st.caption("See a completed fictional industrial warranty assessment before starting your own.")
        st.button("Open the workbench", key="wvl_entry_workbench", type="primary", width="stretch", on_click=_open, args=("Workbench",))
        left, right = st.columns(2)
        with left:
            st.button("Read the guide", key="wvl_entry_guide", width="stretch", on_click=_open, args=("Guide",))
            st.button("Run an assessment", key="wvl_entry_assess", width="stretch", on_click=_open, args=("Assessment",))
        with right:
            st.button("Open workshop tools", key="wvl_entry_workshop", width="stretch", on_click=_open, args=("Workshop",))
            st.button("Open PDF downloads", key="wvl_entry_downloads", width="stretch", on_click=_open, args=("Downloads",))
        st.caption("Included with free Reader membership. No separate subscription.")


def _resource(token, name):
    """No global cache, service credential, public URL or unverified fallback."""
    try:
        data = load_resource(token, name)
    except (RuntimeError, ValueError, TimeoutError, OSError, KeyError, TypeError):
        st.error("This resource could not be loaded. Your account is still signed in; retry the resource or contact Reader support.")
        return None
    if data is None:
        st.warning("Access to this resource could not be verified. Return to your Reader Library and sign in again if required.")
    return data


class _GuidePages(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pages = []
        self._active = False
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self._active = True
            self._parts = []

    def handle_endtag(self, tag):
        if tag == "pre" and self._active:
            self.pages.append("".join(self._parts).strip())
            self._active = False

    def handle_data(self, data):
        if self._active:
            self._parts.append(data)


def guide_pages(data: bytes):
    parser = _GuidePages()
    parser.feed(data.decode("utf-8"))
    if not parser.pages:
        raise ValueError("No guide sections found.")
    return parser.pages


def workbench_document(data: bytes, view: str) -> str:
    """Render the stored, integrity-checked HTML with an explicit initial tab.

    The inner iframe has an opaque origin, no network access and no access to
    parent cookies, DOM or shared browser storage. Export/import remains local.
    """
    html = data.decode("utf-8")
    initial = {"Workbench": "Overview", "Assessment": "Assessment", "Workshop": "Workshop", "Example assessment": "Overview"}.get(view)
    if initial is None or "<head>" not in html or "render();\n</script>" not in html:
        raise ValueError("Unexpected workbench format.")
    if not html.lstrip().lower().startswith("<!doctype html>"):
        raise ValueError("Invalid workbench document.")
    csp = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
           "img-src data: blob:; connect-src 'none'; object-src 'none'; "
           "base-uri 'none'; form-action 'none'")
    html = html.replace("<head>", '<head><meta http-equiv="Content-Security-Policy" content="' + csp + '">', 1)
    before, marker, after = html.rpartition("render();\n</script>")
    if not marker:
        raise ValueError("Workbench entry point not found.")
    html = before + "state.tab=" + repr(initial) + ";render();\n</script>" + after
    return '<iframe title="Work–Value Loop interactive workbench" sandbox="allow-scripts allow-downloads allow-modals" style="border:0;width:100%;height:100%;min-height:1050px;background:#f0f4f6" srcdoc="' + escape(html, quote=True) + '"></iframe>'


def _download(token, name, label):
    data = _resource(token, name)
    if data:
        filename, mime = ASSETS[name]
        st.download_button(label, data=data, file_name=filename, mime=mime,
                           key="wvl_native_download_" + name, width="stretch", on_click="ignore")


def render_workspace(session: dict, user: dict):
    """Only call after existing Reader identity and membership verification."""
    token = str(session.get("access_token") or "")
    if not token or not user.get("id") or not user.get("email_confirmed_at"):
        st.info("Verify your Reader account to open the toolkit.")
        return
    _header()
    with st.container(key="wvl_member_controls"):
        st.button("← Back to Reader Library", key="wvl_back_library", on_click=_leave)
        if st.session_state.get(VIEW_KEY) not in VIEWS:
            st.session_state[VIEW_KEY] = "Overview"
        view = st.radio("Choose your workspace", VIEWS, horizontal=True, key=VIEW_KEY)
        if view == "Overview":
            st.markdown("### Choose a starting point")
            st.info("New to the toolkit? Explore the completed synthetic industrial warranty case first. It demonstrates every tool, including why an AI release can be held.")
            st.button("Explore the example assessment", type="primary", width="stretch", key="wvl_open_example", on_click=_open, args=("Example assessment",))
            left, right = st.columns(2)
            with left:
                st.button("Open the workbench", type="primary", width="stretch", key="wvl_open_workbench", on_click=_open, args=("Workbench",))
                st.button("Read the guide", width="stretch", key="wvl_open_guide", on_click=_open, args=("Guide",))
            with right:
                st.button("Run an assessment", width="stretch", key="wvl_open_assess", on_click=_open, args=("Assessment",))
                st.button("Open workshop tools", width="stretch", key="wvl_open_workshop", on_click=_open, args=("Workshop",))
            st.button("Open PDF downloads", width="stretch", key="wvl_open_downloads", on_click=_open, args=("Downloads",))
            st.caption("The toolkit opens within this Reader session. No additional sign-in or separate subscription is needed.")
        elif view == "Example assessment":
            st.html("""<section class="wvl-member-hero"><small>GUIDED EXAMPLE · SYNTHETIC DATA</small><h3>Industrial equipment warranty claims</h3><p>2,400 eligible cases per month. Compare three ways of doing the work, examine the recorded evidence and see why the simulated AI release remains on hold.</p></section>""")
            st.caption("This is an isolated, editable learning copy, not a real client or an empirical validation study. All evidence, roles, dates and numbers are fictional.")
            left, right = st.columns(2)
            with left:
                st.metric("Estimated released capacity", "560 h/month")
            with right:
                st.metric("Recorded simulated proceed gates", "3/5")
            st.markdown("**Decision:** Hold AI release. The simulated AI cohort falls below the 97% accuracy threshold, two exception scenarios have no confirmed fallback owner, and incremental AI economics are negative before one-time costs. Combined financial results are not incremental AI ROI.")
            data = _resource(token, "example")
            if data:
                try:
                    document = workbench_document(data, view)
                except (ValueError, UnicodeError):
                    st.error("The example assessment could not be prepared.")
                else:
                    components.html(document, height=1120, scrolling=True)
                    st.download_button("Download offline example (HTML)", data=data, file_name="synthetic-warranty-example.html", mime="text/html", key="wvl_example_offline", on_click="ignore", width="stretch")
            with st.expander("How this example was tested"):
                st.markdown("**Functional validation — 10 December 2026: 40/40 browser checks passed.**")
                st.write("The five instruments were tested with all 41 management fields, 20 evidence checks and 30 decision attributes. The allocation matrix was tested with seven activities, 63 populated fields, add/remove operations and unsafe-elimination/agent-authority warnings. All eight financial outputs were compared with independent calculations, including zero and full capture, invalid inputs, zero incremental gain and adverse AI effort. The workshop agenda and decision fields, JSON export/import, reset, print content and independent blank workspace were tested. Desktop and mobile Chromium tests recorded no uncaught JavaScript errors.")
                st.caption("Scope: exact stored workbench and synthetic example HTML, tested in a nested sandboxed iframe. This is a software functionality test, not a live client assessment or empirical validation. Physical printing, iPad Safari/Firefox and live signed-in deployment were not part of this test.")
                st.caption("The financial illustration excludes separately quantified redesign costs. The modeled combined net must not be interpreted as a complete investment return. The incremental AI case remains negative at the stated capture assumption.")
            st.button("Start my own blank assessment", key="wvl_start_own", type="primary", width="stretch", on_click=_open, args=("Assessment",))
            st.caption("The example never writes to the regular assessment storage. Export a JSON copy within the example if you want to retain your changes.")
        elif view in ("Workbench", "Assessment", "Workshop"):
            data = _resource(token, "workbench")
            if data:
                try:
                    document = workbench_document(data, view)
                except (ValueError, UnicodeError):
                    st.error("The interactive workbench could not be prepared.")
                else:
                    st.caption("Export your assessment as JSON before leaving or changing this workspace. The embedded workbench keeps edits only in its current view; it does not save to your account. Import the JSON to resume.")
                    components.html(document, height=1120, scrolling=True)
                    st.download_button("Download offline workbench (HTML)", data=data, file_name="workbench.html",
                                       mime="text/html", key="wvl_native_workbench_download", on_click="ignore", width="stretch")
                    st.caption("The offline copy can use browser-local storage where supported. Do not enter confidential or personal information without authorization.")
        elif view == "Guide":
            data = _resource(token, "guide")
            if data:
                try:
                    pages = guide_pages(data)
                except (ValueError, UnicodeError):
                    st.error("The guide could not be displayed.")
                else:
                    index = st.selectbox("Guide section", range(len(pages)), format_func=lambda i: f"Section {i+1} of {len(pages)}", key="wvl_guide_page")
                    st.html('<article class="wvl-guide-page"><pre>' + escape(pages[index]) + '</pre></article>')
                    st.caption("Proposed methodology; empirical validation pending. Foundations: Lean, DMAIC and NIST AI RMF.")
            _download(token, "guide-pdf", "Download complete methodology guide (PDF)")
        elif view == "Downloads":
            st.markdown("### Your printable resources")
            _download(token, "guide-pdf", "Download methodology guide (PDF)")
            _download(token, "decision-map-pdf", "Download executive decision map (A4 PDF)")
        st.divider()
        left, middle, right = st.columns(3)
        with left:
            st.button("Product overview", key="wvl_member_product", on_click=_leave, args=("work-value-loop",), width="stretch")
        with middle:
            st.button("Public example", key="wvl_member_example", on_click=_leave, args=("work-value-demo",), width="stretch")
        with right:
            st.button("Advisory options", key="wvl_member_advisory", on_click=_leave, args=("advisory",), width="stretch")
