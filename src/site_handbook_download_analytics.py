"""Cached aggregate-only public report; no reader identity is requested."""
import streamlit as st

from page_handbooks_analytics import normalize_download_report


@st.cache_data(ttl=45, max_entries=12, show_spinner=False)
def handbook_download_report(window: str) -> dict:
    from page_analytics import REPORTING_WINDOW_LABELS, _dashboard_payload
    from page_content_intelligence import _fetch_rpc
    if window not in REPORTING_WINDOW_LABELS:
        raise ValueError("Unsupported handbook reporting period")
    data = _fetch_rpc("careersite_handbook_download_report_v1", {
        "p_token": _dashboard_payload(window)["p_token"], "p_window": window,
    })
    return normalize_download_report(data)
