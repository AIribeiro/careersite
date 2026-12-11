import sys
from pathlib import Path
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from page_work_value_demo import render_work_value_demo
from site_native_shell import native_header, native_footer
st.set_page_config(page_title="AI Decision Studio",layout="wide",initial_sidebar_state="collapsed")
st.html(native_header("work-value-demo",service=st.query_params.get("view","")))
render_work_value_demo()
st.html(native_footer("work-value-demo"))
