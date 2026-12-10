"""Reader-only Work–Value Loop workspace over the authenticated widget channel."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser
import re
import logging

import streamlit as st
import streamlit.components.v1 as components

from methodology_reader_access import ASSETS, load_resource
from work_value_handbook import handbook_html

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
    from work_value_online_component import clear_workspace
    clear_workspace()
    st.query_params.from_dict({"page": page})


def _header(*, show_hero=True):
    st.html("""<style>
    .wvl-member-hero{background:#132d43!important;border:1px solid #132d43;padding:clamp(20px,4vw,36px);border-radius:8px;margin:12px 0;color:#fff!important}
    .wvl-member-hero h2,.wvl-member-hero h3{color:#fff!important;font:500 clamp(26px,4vw,36px)/1.2 Georgia,serif!important;margin:10px 0!important}
    .wvl-member-hero p{color:#e1ebf2!important;font-size:15px!important;line-height:1.6!important;margin:10px 0!important}
    .wvl-member-hero small{color:#efc29c!important;letter-spacing:.1em;font-size:11px;font-weight:800}
    .st-key-wvl_member_controls [data-testid="stButton"] button,.st-key-wvl_member_controls [data-testid="stDownloadButton"] button{min-height:44px;white-space:normal}
    .wvl-guide-page{background:#fffdf9!important;color:#173149!important;border:1px solid #ddd7cb;padding:clamp(16px,3vw,26px);margin:10px 0}
    .wvl-guide-page pre{font:400 14px/1.65 system-ui,sans-serif!important;white-space:pre-wrap!important;overflow-wrap:anywhere!important;color:#173149!important;background:transparent!important;margin:0!important}
    @media(max-width:620px),(max-device-width:620px){.st-key-wvl_member_controls [data-testid="stHorizontalBlock"]{flex-direction:column!important;gap:12px!important}.st-key-wvl_member_controls [data-testid="stColumn"]{flex:0 1 auto!important;width:100%!important;max-width:100%!important;min-width:0!important}}
    </style>""" + ("""<section class="wvl-member-hero"><small>AI DECISION STUDIO / WORK–VALUE LOOP METHOD</small><h2>Your process decision toolkit</h2><p>Compare alternatives, record evidence, assess readiness and estimate the business case. Use the same instruments independently or with a team.</p></section>""" if show_hero else ""))


def render_entry():
    """Methods collection entry; actions use Streamlit, never private HTTP links."""
    _header()
    with st.container(key="wvl_member_controls"):
        st.button("Explore the example assessment", key="wvl_entry_example", type="primary", width="stretch", on_click=_open, args=("Example assessment",))
        st.caption("See a completed fictional industrial warranty assessment before starting your own.")
        st.button("Open the workbench", key="wvl_entry_workbench", type="primary", width="stretch", on_click=_open, args=("Workbench",))
        left, right = st.columns(2)
        with left:
            st.button("Read the user handbook", key="wvl_entry_guide", width="stretch", on_click=_open, args=("Guide",))
            st.button("Run an assessment", key="wvl_entry_assess", width="stretch", on_click=_open, args=("Assessment",))
        with right:
            st.button("Open workshop tools", key="wvl_entry_workshop", width="stretch", on_click=_open, args=("Workshop",))
            st.button("Open PDF downloads", key="wvl_entry_downloads", width="stretch", on_click=_open, args=("Downloads",))
        st.caption("Included with free Reader membership. No separate subscription.")


def _resource(token, name):
    """No global cache, service credential, public URL or unverified fallback."""
    try:
        data = load_resource(token, name)
    except (RuntimeError, ValueError, TimeoutError, OSError, KeyError, TypeError) as exc:
        # Never log assessment content, credentials, or raw HTTP error bodies.
        logging.getLogger(__name__).warning("Work–Value Loop resource %s failed: %s", name, type(exc).__name__)
        st.error(f"Could not load {ASSETS[name][0]}. Your account remains signed in.")
        if st.button("Retry resource", key="wvl_retry_" + name):
            st.rerun()
        return None
    if data is None:
        st.warning(f"Access to {ASSETS[name][0]} could not be verified. Return to your Reader Library and sign in again if required.")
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
    return '<iframe title="AI Decision Studio interactive workbench" sandbox="allow-scripts allow-downloads allow-modals" style="border:0;width:100%;height:100%;min-height:1050px;background:#f0f4f6" srcdoc="' + escape(html, quote=True) + '"></iframe>'


def _download(token, name, label):
    data = _resource(token, name)
    if data:
        filename, mime = ASSETS[name]
        st.download_button(label, data=data, file_name=filename, mime=mime,
                           key="wvl_native_download_" + name, width="stretch", on_click="ignore")


def _branded_offline(data: bytes) -> bytes:
    # Only display branding; keep verified database bytes and example seed unchanged.
    html = data.decode("utf-8")
    html = html.replace("<title>Work–Value Loop |", "<title>AI Decision Studio |", 1)
    html = html.replace("<h1>The Work–Value Loop</h1>", "<h1>AI Decision Studio</h1>", 1)
    html = html.replace("Jair Ribeiro / Enterprise AI methodology / v1.0", "Jair Ribeiro / Work–Value Loop methodology / v1.0", 1)
    return html.encode("utf-8")


def render_workspace(session: dict, user: dict):
    """Only call after existing Reader identity and membership verification."""
    token = str(session.get("access_token") or "")
    if not token or not user.get("id") or not user.get("email_confirmed_at"):
        st.info("Verify your Reader account to open the toolkit.")
        return
    # The canonical Reader shell already supplies the product header and footer.
    _header(show_hero=False)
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
                st.button("Read the user handbook", width="stretch", key="wvl_open_guide", on_click=_open, args=("Guide",))
            with right:
                st.button("Run an assessment", width="stretch", key="wvl_open_assess", on_click=_open, args=("Assessment",))
                st.button("Open workshop tools", width="stretch", key="wvl_open_workshop", on_click=_open, args=("Workshop",))
            st.button("Open PDF downloads", width="stretch", key="wvl_open_downloads", on_click=_open, args=("Downloads",))
            st.caption("The toolkit opens within this Reader session. No additional sign-in or separate subscription is needed.")
        elif view in ("Example assessment", "Workbench", "Assessment", "Workshop"):
            from work_value_online_component import render_online_workspace
            with st.expander("Need help using the workbench?"):
                st.write("Start with one process, record evidence in the five instruments, compare work allocation and costs, then open Results. Save or export before switching views.")
                st.download_button("Download the user handbook for reference while you work (HTML)", handbook_html().encode("utf-8"), file_name="AI_Decision_Studio_User_Handbook.html", mime="text/html", key="wvl_handbook_while_working", on_click="ignore", width="stretch")
            st.caption("Use Example in the workbench toolbar to explore the synthetic case and return to your own work without replacing it. Save online explicitly to resume on another device; Save locally keeps a browser copy where supported or downloads JSON. Save before switching workspace views or leaving the page.")
            data = _resource(token, "workbench")
            example = _resource(token, "example")
            if data:
                try:
                    render_online_workspace(session, user, data, example, view)
                except (ValueError, UnicodeError, OSError):
                    st.error("The interactive workspace could not be prepared. Your saved online assessments have not been changed.")
                if view == "Example assessment":
                    with st.expander("How the example was tested"):
                        st.write("The original synthetic example passed 40/40 browser checks on 10 December 2026: five management instruments, evidence gates, work allocation, eight financial outputs, workshop, import/export, reset, print content and mobile Chromium. This is functional software validation, not real client evidence or empirical methodology validation. The Supabase Decision Engine v1.0.1 also processed this exact synthetic source and passed 13 decision scenarios, including mandatory safeguard precedence, incomplete costs and negative incremental AI economics. Use Example → Results → Process assessment to reproduce the current result.")
                    st.button("Start my own blank assessment", key="wvl_start_own", type="primary", width="stretch", on_click=_open, args=("Assessment",))
                st.download_button("Download offline workbench (HTML)", data=_branded_offline(data), file_name="AI_Decision_Studio_Workbench.html",
                                   mime="text/html", key="wvl_native_workbench_download", on_click="ignore", width="stretch")
                if example:
                    st.download_button("Download offline example (HTML)", data=_branded_offline(example), file_name="AI_Decision_Studio_Warranty_Example.html",
                                       mime="text/html", key="wvl_example_offline", on_click="ignore", width="stretch")
                st.caption("Offline copies do not support online saving. The member workspace uses your current verified session. Do not enter confidential or personal information without authorization.")
        elif view == "Guide":
            from work_value_handbook import render_handbook
            render_handbook(member=True, key_prefix="wvl_member_handbook")
            with st.expander("Original methodology reference"):
                st.caption("Framework version 1.0, before the online decision engine and case lab. Use the updated handbook for current product instructions.")
                _download(token, "guide-pdf", "Download original methodology reference (PDF)")
        elif view == "Downloads":
            st.markdown("### Your printable resources")
            st.download_button("Download the current user handbook (HTML)", handbook_html().encode("utf-8"),
                               file_name="Work_Value_Loop_User_Handbook.html", mime="text/html", key="wvl_handbook_offline",
                               width="stretch", on_click="ignore")
            st.caption("The handbook opens offline in a browser and can be printed or saved as PDF.")
            _download(token, "guide-pdf", "Download original methodology reference (PDF)")
            _download(token, "decision-map-pdf", "Download executive decision map (A4 PDF)")
        st.divider()
        left, middle, right = st.columns(3)
        with left:
            st.button("Product overview", key="wvl_member_product", on_click=_leave, args=("work-value-loop",), width="stretch")
        with middle:
            st.button("Public example", key="wvl_member_example", on_click=_leave, args=("work-value-demo",), width="stretch")
        with right:
            st.button("Advisory options", key="wvl_member_advisory", on_click=_leave, args=("advisory",), width="stretch")
