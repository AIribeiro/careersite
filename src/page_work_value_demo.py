"""Public, native Streamlit capacity demonstration; no member resources."""
from __future__ import annotations

import math
import re
import streamlit as st

DEFAULTS = {"wvl_volume": 1000, "wvl_baseline": 30.0, "wvl_redesign": 20.0, "wvl_ai": 12.0}


ARTICLE_SLUG = "redesigning-work-before-investing-in-enterprise-ai"


def split_article_at_hero(document: str) -> tuple[str, str] | None:
    """Place a native action immediately after the article hero, in both editions."""
    main = re.search(r"<main(?:\s[^>]*)?>", document, re.I)
    if main is None:
        return None
    section_end = document.find("</section>", main.end())
    if section_end < 0:
        return None
    cut = section_end + len("</section>")
    if document.find("</main>", main.end()) < cut:
        return None
    return document[:cut] + "</main>", main.group(0) + document[cut:]


def open_public_demo() -> None:
    # Native widget callback runs before the next script execution.
    # No external navigation, frame reload or authentication required.
    st.query_params.from_dict({"page": "work-value-demo"})


def render_article_demo_action() -> None:
    st.html("""<style>
    .st-key-wvl_article_action{width:min(1050px,calc(100% - 44px));margin:16px auto 8px;padding:8px 0}
    .st-key-wvl_article_action button{min-height:48px;background:#17354d!important;color:#fff!important;border:1px solid #17354d!important;font-weight:700}
    .st-key-wvl_article_action button:hover{background:#254c61!important}
    </style>""")
    with st.container(key="wvl_article_action"):
        st.button("Try the public demonstration", key="wvl_article_demo_open",
                  on_click=open_public_demo, use_container_width=True)
        st.caption("Interactive capacity calculator · Public access · No registration required")


def capacity_result(volume: int, baseline: float, redesign: float, ai: float) -> dict:
    """Signed changes, including cases where redesign or AI increases effort."""
    values = (volume, baseline, redesign, ai)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("Enter finite values.")
    if not 1 <= volume <= 1_000_000 or int(volume) != volume:
        raise ValueError("Monthly cases must be a whole number between 1 and 1,000,000.")
    if not 0 < baseline <= 1440 or not 0 <= redesign <= 1440 or not 0 <= ai <= 1440:
        raise ValueError("Enter valid handling times. Original time must be greater than zero.")
    return {
        "original": volume * baseline / 60,
        "redesigned": volume * redesign / 60,
        "ai_enabled": volume * ai / 60,
        "redesign_gain": volume * (baseline - redesign) / 60,
        "ai_gain": volume * (redesign - ai) / 60,
        "total_gain": volume * (baseline - ai) / 60,
        "percent": (baseline - ai) / baseline * 100,
    }


def _reset():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def render_work_value_demo():
    st.html("""<style>
    .st-key-wvl_demo_content {width:min(980px,calc(100% - 36px));margin:0 auto;padding:24px 0 42px;color:#173149}
    .st-key-wvl_demo_content [data-testid="stNumberInput"] input{font-size:16px!important}
    .st-key-wvl_demo_content [data-testid="stMetricValue"]{font-size:clamp(22px,3vw,34px)!important}
    .st-key-wvl_demo_content [data-testid="stButton"] button{min-height:44px}
    .st-key-wvl_demo_content .wvl-next{background:#fffdf8;border:1px solid #ded7cb;border-left:4px solid #b17b58;padding:22px;margin-top:12px}
    .st-key-wvl_demo_content .wvl-next a{display:inline-block;background:#17354d;color:white!important;padding:13px 18px;font-weight:700;text-decoration:none}
    @media(max-width:620px), (max-device-width:620px){
      .st-key-wvl_demo_content [data-testid="stHorizontalBlock"]{flex-direction:column!important;gap:12px!important}
      .st-key-wvl_demo_content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]{width:100%!important;max-width:100%!important;min-width:0!important;flex:0 1 auto!important}
    }</style>""")
    with st.container(key="wvl_demo_content"):
        st.markdown("### Try the Work–Value Loop with a process example")
        st.markdown("Start with the prefilled warranty example, or change the numbers to explore a hypothetical recurring process. Compare what redesign can achieve by itself with the additional effect of AI.")
        st.caption("Use hypothetical figures only. The inputs are processed in the current app session; this demo does not save scenarios to your account or database.")
        with st.container(border=True):
            volume = st.number_input("Monthly transactions", min_value=1, max_value=1_000_000, value=1000, step=100, key="wvl_volume")
            cols = st.columns(3)
            with cols[0]:
                baseline = st.number_input("A · Original (minutes)", min_value=0.1, max_value=1440.0, value=30.0, step=1.0, key="wvl_baseline", format="%.1f")
            with cols[1]:
                redesign = st.number_input("B · Redesigned without AI (minutes)", min_value=0.0, max_value=1440.0, value=20.0, step=1.0, key="wvl_redesign", format="%.1f")
            with cols[2]:
                ai = st.number_input("C · Redesigned with AI (minutes)", min_value=0.0, max_value=1440.0, value=12.0, step=1.0, key="wvl_ai", format="%.1f")
            st.button("Reset example", key="wvl_reset", on_click=_reset)
        result = capacity_result(volume, baseline, redesign, ai)
        st.markdown("### Your comparison")
        left, right = st.columns(2)
        with left:
            st.metric("Net hours released", f"{result['total_gain']:,.1f} h")
        with right:
            st.metric("Handling time reduction", f"{result['percent']:.1f}%")
        with st.container(border=True):
            st.markdown("**Where the change comes from**")
            for label, key in (("Process redesign (A → B)", "redesign_gain"), ("Incremental AI contribution (B → C)", "ai_gain")):
                st.markdown(f"{label}: **{result[key]:+,.1f} h/month**")
            st.markdown("**Total monthly handling hours by alternative**")
            max_hours = max(result["original"], result["redesigned"], result["ai_enabled"], 1)
            for label, key in (("A · Original", "original"), ("B · Redesigned without AI", "redesigned"), ("C · Redesigned with AI", "ai_enabled")):
                st.progress(result[key] / max_hours, text=f"{label} · {result[key]:,.1f} h")
        if result["ai_gain"] < 0:
            st.warning("The AI-enabled alternative requires more handling effort than redesign alone. Investigate review, exceptions and rework before funding AI.")
        elif result["ai_gain"] == 0:
            st.info("AI releases no additional handling capacity in this scenario.")
        if result["redesign_gain"] < 0:
            st.warning("Redesign alone increases handling effort in this scenario.")
        st.caption("Illustrative comparison, not observed performance or financial savings. Compare equivalent cases, including review and rework; quality, risk, demand and waiting time require separate evidence.")
        st.html("""<section class="wvl-next"><small>CONTINUE WITH YOUR OWN PROCESS</small><h3>Turn this comparison into an investment decision.</h3><p>The example isolates handling effort. The complete Work–Value Loop toolkit helps you examine quality, controls, costs, capture of value and operational readiness before making a decision.</p><a href="?page=readers&amp;methodology=work-value-loop" target="_self">Get the complete toolkit</a><p style="font-size:12px">Included with free Reader membership. No separate subscription.</p><p><a style="background:transparent;color:#17354d!important;padding:0" href="?page=work-value-loop" target="_self">← Product overview</a></p></section>""")
