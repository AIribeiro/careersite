"""Reader-only Work–Value Loop workspace over the authenticated widget channel."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser
import re
import logging

import streamlit as st
import streamlit.components.v1 as components

from methodology_reader_access import ASSETS, load_resource
from work_value_handbook import download_handbook_pdf

VIEW_KEY = "wvl_member_view"
VIEWS = ("Overview", "Guided assessment", "My improvements", "Workbench", "Guide", "Downloads")
WORKBENCH_ENTRIES = {"Example assessment", "Assessment", "Workshop", "Workbench"}
METHOD = "work-value-loop"


def _open(view="Overview"):
    if view in WORKBENCH_ENTRIES:
        st.session_state["wvl_member_workbench_entry"] = view
        view = "Workbench"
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
        st.button("Start guided assessment", key="wvl_entry_guided", type="primary", width="stretch", on_click=_open, args=("Guided assessment",))
        st.button("Explore the example assessment", key="wvl_entry_example", type="secondary", width="stretch", on_click=_open, args=("Example assessment",))
        st.caption("See a completed fictional multi-brand rental vehicle turnaround assessment before starting your own.")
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
    from work_value_online_document import offline_currency_document
    html = offline_currency_document(data.decode("utf-8"))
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
    # Never carry a previous member’s guided draft into another account.
    previous=st.session_state.get("wvl_progress_member_identity")
    if previous and previous!=str(user["id"]):
        for key in list(st.session_state):
            if str(key).startswith(("wvl_progress_","wvl_follow_","wvl_member_","wvl_online_")):
                del st.session_state[key]
    st.session_state["wvl_progress_member_identity"]=str(user["id"])
    # The canonical Reader shell already supplies the product header and footer.
    _header(show_hero=False)
    with st.container(key="wvl_member_controls"):
        if user.get("email") and st.session_state.get(VIEW_KEY) not in WORKBENCH_ENTRIES:
            from work_value_registration import resume_panel
            resume_panel(token,user)
        # Migrate old outer editor tabs to one Workbench. All editor tabs live inside it.
        old = st.session_state.get(VIEW_KEY)
        if old in WORKBENCH_ENTRIES and old != "Workbench":
            st.session_state["wvl_member_workbench_entry"] = old
            st.session_state[VIEW_KEY] = "Workbench"
        if st.query_params.get("view") == "home":
            st.session_state[VIEW_KEY] = "Overview"
            st.query_params.pop("view", None)
        if st.session_state.get(VIEW_KEY) not in VIEWS:
            st.session_state[VIEW_KEY] = "Overview"
        view = st.session_state[VIEW_KEY]
        if view != "Workbench":
            st.button("Workspace overview", key="wvl_workspace_home", on_click=_open, args=("Overview",))
            # Buttons avoid widget-key cleanup when the embedded editor is mounted.
            with st.container(border=True):
                st.caption("Workspace navigation · " + view)
                for targets in (VIEWS[:3], VIEWS[3:]):
                    for col, target in zip(st.columns(3), targets):
                        with col:
                            st.button("User handbook" if target=="Guide" else target, key="wvl_member_nav_"+target.replace(" ","_"), disabled=target==view, width="stretch", on_click=_open, args=(target,))
        if view == "Overview":
            st.markdown("### Start with your decision")
            st.button("My assessments, plans and results",key="wvl_open_improvements",type="primary",width="stretch",on_click=_open,args=("My improvements",))
            st.caption("Reopen saved work, track actions, record evidence, compare actual outcomes and download decision documents.")
            st.button("Start guided assessment", key="wvl_open_guided", type="primary", width="stretch", on_click=_open, args=("Guided assessment",))
            st.caption("Start simply. Save your plan in My improvements; use the full Workbench only when formal review is needed.")
            st.info("Choose Guided assessment for a new problem (use the ? beside each field for help). My improvements holds saved plans, suggested next steps, workflow design, tests, observed value and reviews. The Workbench includes a fictional example, formal assessment, workshop and results tools.")
            st.button("Explore the example assessment", type="secondary", width="stretch", key="wvl_open_example", on_click=_open, args=("Example assessment",))
            left, right = st.columns(2)
            with left:
                st.button("Open the workbench", type="secondary", width="stretch", key="wvl_open_workbench", on_click=_open, args=("Workbench",))
                st.button("Read the user handbook", width="stretch", key="wvl_open_guide", on_click=_open, args=("Guide",))
            with right:
                st.button("Open formal assessment", width="stretch", key="wvl_open_assess", on_click=_open, args=("Assessment",))
                st.button("Open workshop tools", width="stretch", key="wvl_open_workshop", on_click=_open, args=("Workshop",))
            st.button("Open PDF downloads", width="stretch", key="wvl_open_downloads", on_click=_open, args=("Downloads",))
            st.caption("The toolkit opens within this verified Reader session. No additional sign-in, Advisory approval or subscription is needed. A resumed draft is temporary until you explicitly save it; export unsaved work before leaving.")
        elif view == "Guided assessment":
            from page_work_value_progressive import render_progressive
            def handoff(seed):
                # Explicit personal draft transfer, never an approved or saved revision.
                st.session_state["wvl_progress_enterprise_seed"] = {"user":str(user["id"]),"state":seed}
                st.session_state.pop("wvl_member_return_plan", None)
                _open("Assessment")
            from page_work_value_followthrough import save_guided_plan
            render_progressive(member=True,on_enterprise=handoff,on_plan=lambda d,detailed:save_guided_plan(token,d,detailed,_open))
        elif view == "My improvements":
            from page_work_value_followthrough import render_followthrough
            def open_saved(aid):
                st.session_state["wvl_follow_formal_id"]={"user":str(user["id"]),"id":aid}
                st.session_state["wvl_member_return_plan"]={"user":str(user["id"]),"id":aid}
                _open("Assessment")
            render_followthrough(token,_open,open_saved)
        elif view == "Workbench":
            from work_value_online_component import render_online_workspace
            with st.expander("Need help using the workbench?"):
                st.write("Use this full Workbench for formal investment or release review. If you are still exploring, start with Guided assessment. Record evidence in the five instruments, compare work allocation and costs, then open Results. Save or export before switching views.")
                download_handbook_pdf("wvl_handbook_while_working")
            st.caption("Use Example in the workbench toolbar to explore the synthetic case and return to your own work without replacing it. Save online explicitly to resume on another device; Save locally keeps a browser copy where supported or downloads JSON. Save before switching workspace views or leaving the page.")
            data = _resource(token, "workbench")
            example = _resource(token, "example")
            if data:
                try:
                    with st.container(key="wvl_workbench_active"):
                        render_online_workspace(session, user, data, example, "Workbench")
                except (ValueError, UnicodeError, OSError):
                    st.error("The interactive workspace could not be prepared. Your saved online assessments have not been changed.")
                if example:
                    with st.expander("How the example was tested"):
                        st.write("The fictional vehicle turnaround case was processed against the live Decision Engine v1.1.1. It checks aggregate and cohort quality, urgent escalation, unresolved exceptions and separate investment economics. Use Example → Results → Process assessment to reproduce the baseline. Synthetic software validation does not establish real client outcomes.")
                    st.caption("Use Back to my assessment in the editor toolbar, then Reset only if you intend to start a new blank assessment.")
                st.download_button("Download offline workbench (HTML)", data=_branded_offline(data), file_name="AI_Decision_Studio_Workbench.html",
                                   mime="text/html", key="wvl_native_workbench_download", on_click="ignore", width="stretch")
                if example:
                    st.download_button("Download offline example (HTML)", data=_branded_offline(example), file_name="AI_Decision_Studio_Vehicle_Turnaround_Example.html",
                                       mime="text/html", key="wvl_example_offline", on_click="ignore", width="stretch")
                st.caption("Offline copies do not support online saving. The member workspace uses your current verified session. Do not enter confidential or personal information without authorization.")
        elif view == "Guide":
            from work_value_handbook import render_handbook
            render_handbook(member=True, key_prefix="wvl_member_handbook")

        elif view == "Downloads":
            st.markdown("### Your printable resources")
            download_handbook_pdf("wvl_handbook_offline")
            _download(token, "decision-map-pdf", "Download executive decision map (A4 PDF)")
        if view in ("Overview","Workbench","Downloads"):
            from studio_feedback import render_feedback
            render_feedback({"Overview":"workspace","Example assessment":"case","Downloads":"documents"}.get(view,"workbench"),member=True,key="member")
        st.divider()
        st.caption("Save online or export your assessment before leaving. You can reopen saved assessments in this workspace.")
        if view == "Workbench":
            st.subheader("Continue outside the Workbench")
            st.write("Use Save online or Export in the editor above. Leaving closes this temporary editor; saved online assessments are not deleted.")
            confirmed = st.checkbox("I have saved or exported my work, or I choose to leave without keeping unsaved changes.", key="wvl_member_leave_confirm")
            def leave_editor(target):
                from work_value_online_component import clear_workspace
                clear_workspace()
                origin = st.session_state.get("wvl_member_return_plan")
                if target == "My improvements" and isinstance(origin,dict) and origin.get("user")==str(user["id"]):
                    st.session_state["wvl_follow_open_id"] = origin["id"]
                st.session_state.pop("wvl_member_return_plan", None)
                st.session_state.pop("wvl_member_workbench_entry", None)
                _open(target)
            for col, target in zip(st.columns(3), ("Overview", "My improvements", "Guided assessment")):
                with col:
                    st.button("Return to my improvement plan" if target=="My improvements" and st.session_state.get("wvl_member_return_plan") else target,
                              key="wvl_leave_"+target.replace(" ","_"), disabled=not confirmed,
                              width="stretch", on_click=leave_editor, args=(target,))
            for col, target in zip(st.columns(2), ("Guide", "Downloads")):
                with col:
                    st.button(target, key="wvl_leave_"+target, disabled=not confirmed, width="stretch", on_click=leave_editor, args=(target,))
        else:
            st.button("Workspace overview", key="wvl_workspace_overview_end", on_click=_open, args=("Overview",), width="stretch")
            st.html('<p><a href="?page=readers" target="_self">Reader Library and profile</a> · <a href="?page=work-value-loop" target="_self">AI Decision Studio overview</a></p>')
