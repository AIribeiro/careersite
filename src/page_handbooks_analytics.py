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
    "public-services": "handbooks-public-services",
}


def handbook_visit_rows(pages: list[dict]) -> list[dict]:
    """Only the shared, published Handbook library route counts as a view."""
    return [
        dict(row, Content="Executive Handbook Library")
        for row in pages if row.get("Slug") == "handbooks"
    ]


def handbook_card_spec(pages: list[dict], lifetime: int | None, downloads: dict | None = None) -> dict:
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
        "download_stats": downloads,
    }


def normalize_download_report(data: dict) -> dict:
    """Reconcile the five fixed-volume records; unknown is distinct from zero."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    if not isinstance(data, dict) or not isinstance(data.get("volumes"), list):
        raise ValueError("Invalid handbook download report")
    indexed = {}
    for row in data["volumes"]:
        if not isinstance(row, dict) or row.get("volume") in indexed:
            raise ValueError("Duplicate or invalid handbook download row")
        indexed[row["volume"]] = row
    if set(indexed) != {v[3] for v in VOLUMES}:
        raise ValueError("Missing or unexpected handbook volume")
    rows = []
    for _, title, _, slug, _, _ in VOLUMES:
        row = indexed[slug]
        counts = {key: row.get(key) for key in ("preview", "full", "preview_lifetime", "full_lifetime")}
        for key, value in counts.items():
            if key == "preview" and value is None:
                continue
            if type(value) is not int or value < 0:
                raise ValueError("Invalid download count")
        for key in ("preview", "full"):
            if counts[key] is not None and counts[key] > counts[key + "_lifetime"]:
                raise ValueError("Download totals do not reconcile")
        rows.append(dict(counts, title=title, slug=slug))
    preview_unavailable = [r["preview"] is None for r in rows]
    if any(preview_unavailable) and not all(preview_unavailable):
        raise ValueError("Inconsistent preview tracking coverage")
    started = datetime.fromisoformat(str(data["preview_tracking_since"]).replace("Z", "+00:00"))
    return {
        "preview": None if all(preview_unavailable) else sum(r["preview"] for r in rows),
        "full": sum(r["full"] for r in rows),
        "preview_lifetime": sum(r["preview_lifetime"] for r in rows),
        "full_lifetime": sum(r["full_lifetime"] for r in rows),
        "preview_since": started.astimezone(ZoneInfo("Europe/Stockholm")).strftime("%d %b %Y"),
        "preview_partial_period": data.get("preview_partial_period") is True,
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
                suffix = key[len(prefix):]
                slug = "public-services" if suffix.startswith("public_services_") else suffix.split("_", 1)[0]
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

    st.markdown("#### PDF downloads")
    try:
        from site_handbook_download_analytics import handbook_download_report
        downloads = handbook_download_report(window)
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError, KeyError):
        st.warning("Handbook download reporting is temporarily unavailable.")
    else:
        p, f, pl, fl = st.columns(4, gap="small")
        p.metric("Preview downloads", "—" if downloads["preview"] is None else f'{downloads["preview"]:,}')
        f.metric("Full downloads", f'{downloads["full"]:,}')
        pl.metric("Lifetime previews recorded", f'{downloads["preview_lifetime"]:,}')
        fl.metric("Lifetime full downloads", f'{downloads["full_lifetime"]:,}')
        st.dataframe([
            {"Volume": row["title"], "Preview downloads": row["preview"],
             "Full downloads": row["full"], "Lifetime previews": row["preview_lifetime"],
             "Lifetime full downloads": row["full_lifetime"]}
            for row in downloads["rows"]
        ], hide_index=True, width="stretch")
        st.caption(
            f"Preview delivery tracking began {downloads['preview_since']}; earlier downloads cannot be reconstructed. "
            "Preview counts are successful tracked PDF deliveries (excluding HEAD, prefetch and resumed ranges). "
            "Full counts come from verified-reader download records, including the native download button. "
            "Repeat downloads may count; neither proves a file was saved or read."
        )
        if downloads["preview"] is None:
            st.caption("Preview delivery tracking had not begun in the selected period.")
        elif downloads["preview_partial_period"]:
            st.caption("Preview counts cover only the tracked part of this reporting period.")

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
