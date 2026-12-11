import sys
from pathlib import Path
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from page_work_value_demo import render_work_value_demo
from page_work_value_member import render_workspace
from site_native_shell import native_header,native_footer
from work_value_navigation import studio_navigation
st.set_page_config(page_title="AI Decision Studio",layout="wide",initial_sidebar_state="collapsed")
if st.query_params.get("review")=="ap" and "wvl_progress_draft" not in st.session_state:
    from work_value_progressive import DEFAULT, SCOPES, CONSTRAINTS
    st.session_state["wvl_progress_draft"]={**DEFAULT,"project":"Accounts payable processing","outcome":"Reduce waiting time and handoffs","scope":SCOPES[1],"constraint":CONSTRAINTS[2]}
if st.query_params.get("review")=="member":
    st.html(studio_navigation("workspace"))
    render_workspace({"access_token":"synthetic-review-only"},{"id":"synthetic-review-only","email_confirmed_at":"test-fixture"})
else:
    st.html(native_header("work-value-demo",service=st.query_params.get("view","")))
    render_work_value_demo()
    st.html(native_footer("work-value-demo"))
