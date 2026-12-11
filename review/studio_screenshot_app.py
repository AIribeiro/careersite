"""Render the existing public Case Lab without production telemetry or account access."""
import sys
from pathlib import Path
import streamlit as st
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_work_value_demo import render_work_value_demo, DEFAULTS, preview_result, EXAMPLE
from site_native_shell import native_header, native_footer
st.set_page_config(page_title="AI Decision Studio · Interactive Case Lab", layout="wide", initial_sidebar_state="collapsed")
st.html(native_header("work-value-demo"))
render_work_value_demo()
st.html(native_footer("work-value-demo"))
