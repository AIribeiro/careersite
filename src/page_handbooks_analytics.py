"""Executive Handbook analytics, kept separate from CMS article views.

Each volume lives on one library page. A library page view is a canonical
portfolio view; preview-section reach and access-link actions are separate
observations, never inferred individual PDF reads or additional site views.
"""
from __future__ import annotations

from thinking_handbooks import VOLUMES

_SAMPLE_SECTIONS = {
    "manufacturing": "handbooks-samples",
    "retail": "handbooks-retail",
    "finance": "handbooks-finance",
    "services": "handbooks-services",
}


def handbook_visit_rows(pages: list[dict]) -> list[dict]:
    """Only the shared, published Handbook library route counts as a view."""
    return [
        dict(row, Content="Executive Handbook Library")
        for row in pages if row.get("Slug") == "handbooks"
    ]


def handbook_card_spec(pages: list[dict], lifetime: int | None) -> dict:
    rows = handbook_visit_rows(pages)
    return {
        "title": "Executive Handbooks",
        "category": "Research",
        "measure": "Handbook library views",
        "views": sum(row["Views"] for row in rows),
        "lifetime": lifetime,
        "sessions": sum(row["Sessions"] for row in rows),
        "sessions_label": "handbook library browser sessions",
        "items": len(VOLUMES),
        "item_unit": "published volumes",
        "rank_title": "Handbook library traffic",
        "rows": rows,
    }


def handbook_section_rows(data: dict) -> list[dict]:
    """Use one consistent sample section per volume; never sum overlapping reach."""
    sections = {
        str(row.get("section_key")): row
        for row in data.get("section_reach", [])
        if isinstance(row, dict) and row.get("page") == "handbooks"
    }
    rows = []
    for _, title, _, slug, _, _ in VOLUMES:
        key = _SAMPLE_SECTIONS.get(slug)
        row = sections.get(key)
        if row is not None:
            rows.append({
                "Volume": title,
                "Sample section reached · sessions": max(0, int(row.get("reached_sessions") or 0)),
            })
    return sorted(rows, key=lambda row: (-row["Sample section reached · sessions"], row["Volume"]))


def handbook_cta_rows(data: dict) -> list[dict]:
    """Per placement counts from the established exposure/click aggregate."""
    titles = {slug: title for _, title, _, slug, _, _ in VOLUMES}
    results = []
    for row in data.get("cta_placements", []):
        if not isinstance(row, dict):
            continue
        key = str(row.get("element_key") or "")
        for prefix, action in (
            ("handbooks_preview_", "Preview PDF link"),
            ("handbooks_full_access_", "Full-edition access link"),
        ):
            if key.startswith(prefix):
                slug = key[len(prefix):].split("_", 1)[0]
                if slug in titles:
                    results.append({
                        "Volume": titles[slug],
                        "Action": action,
                        "Placement": str(row.get("placement") or ""),
                        "Exposed sessions": max(0, int(row.get("exposed_sessions") or 0)),
                        "Click sessions": max(0, int(row.get("click_sessions") or 0)),
                    })
                break
    return results


def render_handbooks_analytics(window: str) -> None:
    """Public-safe volume discovery, alongside comparable library view counts."""
    import streamlit as st
    from page_analytics import REPORTING_WINDOW_LABELS, _dashboard_payload
    from page_public_portfolio_overview import _fast_portfolio_overview, portfolio_visit_rows
    from page_content_intelligence import _fetch_rpc

    st.subheader("Executive Handbooks · Content performance")
    st.caption(
        f"Reporting period: {REPORTING_WINDOW_LABELS.get(window, window)}. "
        "All volumes share the same library page. Library views count once within the portfolio total; "
        "individual volume reach and access-link actions do not establish PDF reads."
    )
    try:
        report = _fast_portfolio_overview(window)
        pages = portfolio_visit_rows(report, "page")
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError):
        st.warning("Handbook library reporting is temporarily unavailable.")
        return
    lifetime = None
    try:
        historical = report if window == "all" else _fast_portfolio_overview("all")
        if isinstance(historical.get("performance"), list):
            lifetime = sum(row["Views"] for row in handbook_visit_rows(
                portfolio_visit_rows(historical, "page")))
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError):
        pass
    card = handbook_card_spec(pages, lifetime)
    a, b, c, d = st.columns(4, gap="small")
    a.metric("Library views", f"{card['views']:,}")
    b.metric("Library browser sessions", f"{card['sessions']:,}")
    c.metric("Lifetime library views", f"{lifetime:,}" if lifetime is not None else "—")
    d.metric("Published volumes", card["items"])

    # This heavier section/CTA aggregate is optional and confined to the detail tab.
    # No article metadata is needed for the page-section or CTA measurements.
    try:
        payload = _dashboard_payload(window)
        payload["p_article_metadata"] = []
        detail = _fetch_rpc("careersite_content_intelligence_v2", payload)
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError):
        st.info("Volume-level section and link activity is temporarily unavailable.")
        return
    st.markdown("#### Interest by volume")
    rows = handbook_section_rows(detail)
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch")
    else:
        st.info("No measured handbook sample-section reach was returned for this period.")
    st.caption("A sample section is reached when it enters the viewport. One browser session can reach several volumes. This is not a PDF view or completed download.")

    st.markdown("#### Preview and full-edition access links")
    actions = handbook_cta_rows(detail)
    if actions:
        st.dataframe(actions, hide_index=True, width="stretch")
    else:
        st.info("No measured handbook preview or full-access link activity was returned for this period.")
    st.caption("Link activity is measured by placement. It reflects intent, not completed downloads; placements and sessions may overlap. Earlier link activity without handbook-specific instrumentation cannot be reconstructed.")
