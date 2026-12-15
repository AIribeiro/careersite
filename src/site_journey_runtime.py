"""Enhance server-rendered links. No account data, URLs or form values are persisted."""
from pathlib import Path
from hashlib import sha256


def mount_journey():
    import streamlit as st
    script = Path(__file__).with_name("site_journey.js").read_text(encoding="utf-8")
    # Streamlit reuses identical HTML elements across in-session route changes.
    identity = tuple(st.query_params.get(k, "") for k in ("page", "view", "chapter", "article", "weekly_ai", "edition", "perspective", "methodology"))
    revision = sha256(repr(identity).encode()).hexdigest()[:16]
    st.html("<script>/*" + revision + "*/" + script + "</script>", unsafe_allow_javascript=True)
