"""Browser-only session continuity harness for the reader's navigation bridge.

Runs locally under GitHub Actions; no real user, Supabase key, or credentials.
"""
from pathlib import Path
import sys
from uuid import uuid4

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from site_reader_navigation import mount_reader_navigation

st.set_page_config(page_title="Reader navigation smoke", layout="wide")
st.session_state.setdefault("reader_native_session", {"test": "verified"})
st.session_state.setdefault("reader_marker", str(uuid4()))
mount_reader_navigation()

page = str(st.query_params.get("page", "briefings"))
st.write("MEMBER SESSION: " + st.session_state["reader_marker"])
st.write("READER PAGE: " + page)
st.write("WORKSHEET ROUTE: " + str(st.query_params.get("worksheet", "")))
st.write("STUDIO VIEW: " + str(st.query_params.get("view") or "(none)"))
if page == "work-value-demo" and st.query_params.get("view") == "assess":
    from work_value_progressive import DEFAULT
    st.session_state["wvl_progress_draft"]={**DEFAULT,"project":"Synthetic round-trip","outcome":"Test draft continuity"}
if page == "readers" and st.query_params.get("methodology") == "work-value-loop":
    local = st.session_state.get("wvl_progress_join_local")
    if local: st.write("DRAFT: " + local["draft"]["project"])
    if st.query_params.get("view") == "home":
        with st.container(key="wvl_workbench_active"):
            st.write("Synthetic editor marker")

st.html("""<section class="site">
  <a id="smoke-briefing-a" href="?page=briefing&article=too-many-ai-opportunities-too-little-capacity" target="_self">Briefing A</a>
  <a id="smoke-briefing-b" href="?page=briefing&article=ai-governance-explained-to-executives" target="_self">Briefing B</a>
  <a id="smoke-renewal-record" href="?page=briefing&amp;article=would-you-fund-the-same-ai-initiatives-today&amp;worksheet=1" target="_self">Decision record</a>
  <a id="smoke-catalog" href="?page=briefings" target="_self">All Briefings</a>
  <a id="smoke-library" href="?page=readers" target="_self">My Library</a>
  <a id="smoke-advisory-account" href="?page=advisory-access&amp;view=scorecard" target="_self">Advisory account</a>
  <a id="smoke-branded-advisory" href="https://advisory.jairribeiro.com/?page=advisory-access&amp;view=rollout" target="_self">Branded Advisory</a>
  <a id="smoke-rollout-public" href="?page=advisory-rollout" target="_self">Public Rollout</a>
  <a id="smoke-studio" href="?page=work-value-loop" target="_self">Studio</a>
  <a id="smoke-learn" href="?page=work-value-loop&amp;view=learn" target="_self">Learn</a>
  <a id="smoke-approach" href="?page=work-value-loop&amp;view=approach" target="_self">Approach</a>
  <a id="smoke-assess" href="?page=work-value-demo&amp;view=assess" target="_self">Assessment</a>
  <a id="smoke-handbook" href="?page=work-value-demo&amp;view=guide" target="_self">Handbook</a>
  <a id="smoke-case" href="?page=work-value-demo" target="_self">Case</a>
  <a id="smoke-workspace" href="?page=readers&amp;methodology=work-value-loop" target="_self">Workspace</a>
  <a id="smoke-workspace-home" href="?page=readers&amp;methodology=work-value-loop&amp;view=home" target="_self">Workspace home</a>
  <a id="smoke-newsletter" href="?page=newsletter" target="_self">Newsletter</a>
  <a id="smoke-presence" href="?page=presence" target="_self">Presence</a>
  <a id="smoke-cv" href="?page=cv" target="_self">CV</a>
  <a id="smoke-branded-home" href="https://jairribeiro.com/" target="_self">Branded home</a>
</section>""")
