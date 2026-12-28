"""Public portfolio-only analytics landing; no recruiting/market/forecast reads."""
from __future__ import annotations

import altair as alt
import streamlit as st

from analytics_reporting_period import DEFAULT_WINDOWS, initialize_reporting_period, remember_reporting_period
from page_analytics import (
    REPORTING_WINDOWS, REPORTING_WINDOW_LABELS, _fetch_dashboard,
    _dashboard_payload,
)
from page_article_analytics import _article_title
from page_content_intelligence import (
    _article_metadata, _fetch_rpc, content_label, fetch_intelligence,
)
from portfolio_signal_brief import ranked_portfolio_signals
from portfolio_metric_cards import portfolio_metric_grid
from advisory_analytics import activity_rows, advisory_visit_rows
from page_executive_briefings_analytics import published_briefings
from page_handbooks_analytics import handbook_visit_rows, handbook_card_spec
from page_home_journey import render_home_journey

# Routes retired in the October 2026 six-page navigation redesign.
RETIRED_ROUTES = {"presence", "certifications", "enterprise", "transformation", "governance", "consulting"}
from site_cms import fetch_published_articles
from thinking_weekly_brief import edition_label, is_weekly_brief


@st.cache_data(ttl=300, show_spinner=False)
def _lifetime_content_report() -> dict:
    """Keep lifetime cards from shrinking when 90-day raw events are deleted.

    Retained month-level aggregates are refreshed daily and contain no
    visitor/session identifiers. Live raw totals remain a floor for today.
    These are count estimates until the next archive refresh, not exact
    intraday lifetime measurements.
    """
    payload = {"p_token": _dashboard_payload("all")["p_token"]}
    result = _fetch_rpc("careersite_lifetime_views_v1", payload)
    try:
        from site_aggregate_traffic import monthly_content_rollup
        months, archived_content = monthly_content_rollup()
        if not months:
            return result
        archived_pages = sum(max(0, int(x.get("page_views") or 0)) for x in months)
        archived_articles = sum(max(0, int(x.get("article_views") or 0)) for x in months)
        quality = dict(result.get("quality") or {})
        quality["site_views"] = max(
            int(quality.get("site_views") or 0), archived_pages + archived_articles
        )
        quality["article_views"] = max(
            int(quality.get("article_views") or 0), archived_articles
        )
        current = {
            str(row.get("content")): dict(row)
            for row in result.get("performance", [])
            if isinstance(row, dict) and row.get("kind") == "article" and row.get("content")
        }
        for row in archived_content:
            if row.get("content_kind") != "article":
                continue
            slug = str(row.get("content") or "")
            if not slug:
                continue
            views = max(0, int(row.get("views") or 0))
            if slug in current:
                current[slug]["views"] = max(int(current[slug].get("views") or 0), views)
            else:
                current[slug] = {
                    "kind": "article", "content": slug, "views": views, "sessions": 0
                }
        return {
            **result, "quality": quality,
            "performance": sorted(
                current.values(),
                key=lambda row: (-int(row.get("views") or 0), str(row.get("content") or "")),
            ),
        }
    except (RuntimeError, ValueError, TypeError, OverflowError):
        return result


def lifetime_caption(total: int | None, measure: str) -> str:
    if total is None:
        return "Lifetime total temporarily unavailable"
    return f"Lifetime total: {total:,} {measure}"


def portfolio_visit_rows(report: dict, kind: str) -> list[dict]:
    """Classified page/article views; repeat views are not unique visitors."""
    if kind not in ("page", "article"):
        raise ValueError("Unsupported portfolio content kind")
    values = []
    for row in report.get("performance", []):
        if not isinstance(row, dict) or row.get("kind") != kind:
            continue
        views = max(0, int(row.get("views") or 0))
        if views < 1:
            continue
        content = str(row.get("content") or "")
        label = _article_title(content) if kind == "article" else content_label(content)
        if kind == "page" and content in RETIRED_ROUTES:
            label += " · retired route"
        values.append({
            "Content": label,
            "Slug": content,
            "Views": views,
            "Sessions": max(0, int(row.get("sessions") or 0)),
        })
    return sorted(values, key=lambda row: (-row["Views"], row["Content"]))


@st.cache_data(ttl=45, max_entries=12, show_spinner=False)
def _advisory_activity(window: str) -> dict:
    return activity_rows(_fetch_rpc("careersite_advisory_report_v1", {
        "p_token": _dashboard_payload(window)["p_token"], "p_window": window,
    }))


def split_editorial_rows(
    articles: list[dict], published_catalogue: list[object],
) -> tuple[list[dict], list[dict], list[dict]]:
    """Mutually exclusive CMS-backed article, Weekly AI and briefing subsets.

    The briefing *library* is a page, never an article. Only published CMS
    kind='Executive Briefing' rows qualify; item-session reads may overlap.
    """
    from page_executive_briefings_analytics import published_briefings

    weekly = {
        article.slug: article for article in published_catalogue
        if getattr(article, "status", "") == "published" and is_weekly_brief(article)
    }
    briefings = {article.slug: article for article in published_briefings(published_catalogue)}
    essays: list[dict] = []
    editions: list[dict] = []
    briefing_rows: list[dict] = []
    for row in articles:
        slug = str(row.get("Slug") or "")
        if slug in weekly:
            item = dict(row)
            item["Title"] = item["Content"]
            item["Content"] = edition_label(weekly[slug])
            editions.append(item)
        elif slug in briefings:
            briefing_rows.append(row)
        else:
            essays.append(row)
    sort = lambda r: (-r["Views"], r["Content"])
    return sorted(essays, key=sort), sorted(editions, key=sort), sorted(briefing_rows, key=sort)


def split_reader_rows(
    articles: list[dict], published_editions: list[object],
) -> tuple[list[dict], list[dict]]:
    """Backward-compatible split for callers expecting only a weekly subset."""
    essays, weekly, briefings = split_editorial_rows(articles, published_editions)
    return sorted(essays + briefings, key=lambda r: (-r["Views"], r["Content"])), weekly


def _ranking_chart(rows: list[dict], *, compact: bool = False) -> None:
    """Equal chart heights keep all three content cards aligned on desktop."""
    if not rows:
        st.caption("No recorded views for this content in the selected period.")
        return
    top = rows[:5] if compact else rows[:7]
    tooltips = ["Content:N", alt.Tooltip("Views:Q", format=","),
                alt.Tooltip("Sessions:Q", format=",")]
    if any(r.get("Title") for r in top):
        tooltips.insert(1, "Title:N")
    chart = (
        alt.Chart(alt.Data(values=top))
        .mark_bar(cornerRadiusEnd=5, size=20 if compact else 22)
        .encode(
            x=alt.X("Views:Q", title="Recorded views",
                    axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("Content:N", sort=[r["Content"] for r in top],
                    title=None, axis=alt.Axis(labelLimit=145 if compact else 250)),
            tooltip=tooltips,
        ).properties(height=220 if compact else max(180, 38 * len(top)))
    )
    st.altair_chart(chart, width="stretch")


@st.cache_data(ttl=120, max_entries=24, show_spinner=False)
def _fast_portfolio_overview(window: str) -> dict:
    """Lightweight canonical content views for every calendar reporting period.

    The advanced content-intelligence RPC can exceed the database statement
    timeout. Headline metrics and editorial period selection must never depend
    on that expensive service. The detailed analytics pages retain their RPCs.
    """
    if window not in REPORTING_WINDOW_LABELS and window not in ("7d", "previous_7d"):
        raise ValueError("Unsupported portfolio reporting window.")
    return _fetch_rpc(
        "careersite_portfolio_overview_fast_v2",
        {"p_token": "public-readonly-v1", "p_window": window},
    )


def _selected_portfolio_report(window: str) -> dict:
    """Load the reliable canonical aggregate for all overview windows."""
    return _fast_portfolio_overview(window)


# Select the shortest window with an actual recorded page or article view.
# An empty editorial day must not force a historical reporting period.
# Explicit manual selections, including All, still take precedence.
EDITORIAL_AUTO_WINDOWS = DEFAULT_WINDOWS[:DEFAULT_WINDOWS.index("this_year") + 1]


def editorial_read_count(report: dict) -> int | None:
    """Exact reads in the three editorial cards, or unknown on broken data.

    Articles, Weekly AI and Briefings partition canonical article-view rows.
    An unavailable/mismatched report must not be mistaken for zero activity.
    """
    if not isinstance(report, dict):
        return None
    quality = report.get("quality")
    performance = report.get("performance")
    if not isinstance(quality, dict) or not isinstance(performance, list):
        return None
    raw = quality.get("article_views")
    if isinstance(raw, bool) or raw is None:
        return None
    try:
        expected = int(raw)
    except (TypeError, ValueError, OverflowError):
        return None
    if expected < 0:
        return None
    try:
        recorded = sum(row["Views"] for row in portfolio_visit_rows(report, "article"))
    except (TypeError, ValueError, OverflowError, AttributeError):
        return None
    return recorded if recorded == expected else None


@st.cache_data(ttl=120, max_entries=12, show_spinner=False)
def _editorial_reporting_activity(window: str) -> dict:
    """Read page and editorial activity without scanning background telemetry."""
    report = _fast_portfolio_overview(window)
    editorial = editorial_read_count(report)
    quality = report.get("quality") if isinstance(report, dict) else None
    try:
        site_views = int(quality.get("site_views")) if isinstance(quality, dict) else None
        if site_views is not None and site_views < 0:
            site_views = None
    except (TypeError, ValueError, OverflowError):
        site_views = None
    if site_views is None:
        count = editorial
    elif editorial is None:
        count = site_views
    else:
        count = max(site_views, editorial)
    return {"totals": {"recorded_views": count}}


def initialize_editorial_reporting_period(state) -> None:
    """Auto-pick the shortest period with page or editorial views."""
    initialize_reporting_period(
        state, _editorial_reporting_activity, windows=EDITORIAL_AUTO_WINDOWS,
    )


@st.cache_data(ttl=300, show_spinner=False)
def _recent_content_report() -> dict:
    """Trailing seven days versus the preceding seven, without telemetry scans."""
    current = _fast_portfolio_overview("7d")
    previous = _fast_portfolio_overview("previous_7d")
    def index(report):
        return {
            (str(row.get("kind")), str(row.get("content"))): int(row.get("views") or 0)
            for row in report.get("performance", []) if isinstance(row, dict)
        }
    now = index(current)
    before = index(previous)
    comparisons = [
        {"kind": kind, "content": slug,
         "current_views": now.get((kind, slug), 0),
         "previous_views": before.get((kind, slug), 0)}
        for kind, slug in sorted(now.keys() | before.keys())
    ]
    return {**current, "period_comparison": comparisons}


def render_public_portfolio_overview() -> None:
    """Visits and article reading are the first public evidence, never hiring."""
    st.title("Portfolio visits & reads")
    st.caption(
        "What visitors explore across the portfolio and which articles receive "
        "attention. Site sessions are deduplicated browser sessions, not unique "
        "people; repeat content views count."
    )
    st.caption("Site and article views, reading behaviour, navigation, referrals and performance from first-party event tracking. Full event collection resumed on 26 November 2026; the 20–26 November interval has incomplete browser-event coverage.")
    # Dynamic period selection uses observed page or editorial views, not
    # recurring behaviour telemetry or historic publication reads alone.
    # Explicit manual selections remain persistent, and can be cleared here.
    from analytics_reporting_period import MANUAL_KEY, PREFERENCE_KEY
    if st.session_state.get(MANUAL_KEY):
        if st.button("Return to automatic reporting period", key="portfolio_auto_reporting_period"):
            st.session_state[MANUAL_KEY] = False
            st.session_state.pop(PREFERENCE_KEY, None)
    initialize_editorial_reporting_period(st.session_state)
    window = st.selectbox(
        "Reporting period",
        [name for name, _ in REPORTING_WINDOWS],
        format_func=lambda key: REPORTING_WINDOW_LABELS[key],
        key="careersite_analytics_reporting_window",
        on_change=remember_reporting_period,
        args=(st.session_state,),
        help="Automatically selects the shortest period with recorded portfolio or publication views, from Last hour through This year. Background telemetry is not a view. Manual selections, including All, stay selected. Stockholm calendar time; weeks start Monday.",
    )
    # Keep the manual refresh immediately beside the reporting controls,
    # before any potentially expensive report or visual is rendered.
    if st.button("Refresh insights", key="portfolio_refresh_insights"):
        _lifetime_content_report.clear()
        _recent_content_report.clear()
        _fast_portfolio_overview.clear()
        _editorial_reporting_activity.clear()
        from page_analytics import _fetch_traffic_quality
        _fetch_traffic_quality.clear()
        from site_aggregate_traffic import basic_page_load_report, monthly_content_rollup
        basic_page_load_report.clear()
        monthly_content_rollup.clear()
        from site_content_demand import content_load_report
        content_load_report.clear()
        fetch_intelligence.clear()
        from portfolio_reader_kpi import reader_registration_totals
        reader_registration_totals.clear()
        from site_handbook_download_analytics import handbook_download_report
        handbook_download_report.clear()
        _advisory_activity.clear()
        st.rerun()


    try:
        # Broad windows use the fast canonical reader/page counter. Detailed
        # engagement and campaign reports remain in Explore content.
        report = _selected_portfolio_report(str(window))
    except (RuntimeError, ValueError, TimeoutError) as exc:
        st.warning("Portfolio reporting is temporarily unavailable.")
        st.caption(str(exc))
        return

    # Reconcile the raw collection with test/automation cohorts *before* the
    # classified audience cards. No category is silently discarded.
    from page_analytics import _fetch_traffic_quality
    traffic_audit = _fetch_traffic_quality(str(window))
    if traffic_audit:
        raw_views = max(0, int(traffic_audit.get("raw_content_views") or 0))
        raw_events = max(0, int(traffic_audit.get("raw_events") or 0))
        raw_sessions = max(0, int(traffic_audit.get("raw_sessions") or 0))
        qa_views = max(0, int(traffic_audit.get("internal_qa_views") or 0))
        bot_views = max(0, int(traffic_audit.get("suspected_automation_views") or 0))
        unclassified_views = max(0, int(traffic_audit.get("unclassified_views") or 0))
        st.subheader("What the counters actually recorded")
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("All browser view events", f"{raw_views:,}")
        r2.metric("Tagged test / QA views", f"{qa_views:,}")
        r3.metric("Suspected automation views", f"{bot_views:,}")
        r4.metric("Other observed views", f"{unclassified_views:,}")
        if raw_views == qa_views + bot_views + unclassified_views:
            st.caption(
                f"**View reconciliation:** {raw_views:,} recorded = "
                f"{qa_views:,} tagged tests + {bot_views:,} suspected automation "
                f"+ {unclassified_views:,} other observed views. "
                "Other does not mean a verified person."
            )
        else:
            st.warning("The recorded views and traffic classifications do not reconcile.")
        background_events = max(0, int(traffic_audit.get("raw_behavior_summaries") or 0))
        st.caption(
            f"Across {raw_sessions:,} temporary browser sessions the collector stored "
            f"{raw_events:,} raw events, including {background_events:,} behaviour "
            "summaries. Background diagnostics are not visits; browser sessions "
            "may repeat for a returning person."
        )
        last_event = traffic_audit.get("latest_event_at")
        if last_event:
            try:
                from datetime import datetime
                from zoneinfo import ZoneInfo
                local_last = datetime.fromisoformat(str(last_event).replace("Z", "+00:00"))
                local_last = local_last.astimezone(ZoneInfo("Europe/Stockholm"))
                st.caption(
                    f"Last recorded browser event: {local_last.strftime('%d %B %Y at %H:%M')} "
                    "(Stockholm). No new events does not prove that the website was unreachable."
                )
            except (ValueError, TypeError):
                pass
        st.divider()

    pages = portfolio_visit_rows(report, "page")
    historical_routes = [row for row in pages if row["Slug"] in RETIRED_ROUTES]
    current_routes = [row for row in pages if row["Slug"] not in RETIRED_ROUTES]
    advisory_pages = advisory_visit_rows(current_routes)
    try:
        advisory_activity = _advisory_activity(str(window))
    except (RuntimeError, ValueError, TimeoutError, KeyError, TypeError, OSError):
        advisory_activity = None
    advisory_views = sum(row["Views"] for row in advisory_pages)
    advisory_page_sessions = sum(row["Sessions"] for row in advisory_pages)
    articles = portfolio_visit_rows(report, "article")
    quality = report.get("quality") or {}
    page_views = max(0, int(quality.get("page_views") or 0))
    article_views = max(0, int(quality.get("article_views") or 0))
    legacy_views = max(0, int(quality.get("legacy_thinking_views") or 0))
    # One anonymous session is counted once across ordinary pages and editorial
    # readers, including direct entry to an article/briefing.
    site_sessions = (max(0, int(quality["site_sessions"]))
                     if quality.get("site_sessions") is not None else None)
    site_views = (max(0, int(quality["site_views"]))
                  if quality.get("site_views") is not None else None)
    # The content RPC reports WEEKLY AI as ordinary article-view rows.
    # Use published format metadata to make mutually exclusive visual groups.
    catalogue_available = True
    try:
        published_editions = list(fetch_published_articles())
    except RuntimeError:
        published_editions = []
        catalogue_available = False
    regular_articles, weekly_editions, briefing_rows = split_editorial_rows(
        articles, published_editions)
    regular_views = sum(row["Views"] for row in regular_articles)
    regular_item_sessions = sum(row["Sessions"] for row in regular_articles)
    weekly_views = sum(row["Views"] for row in weekly_editions)
    weekly_item_sessions = sum(row["Sessions"] for row in weekly_editions)
    briefing_views = sum(row["Views"] for row in briefing_rows)
    briefing_item_sessions = sum(row["Sessions"] for row in briefing_rows)
    published_briefing_count = (
        len(published_briefings(published_editions)) if catalogue_available else None
    )
    rows_reconcile = regular_views + weekly_views + briefing_views == article_views
    lifetime_views = lifetime_articles = lifetime_weekly = lifetime_briefings = None
    try:
        lifetime_report = _lifetime_content_report()
        lifetime_quality = lifetime_report.get("quality") or {}
        if lifetime_quality.get("site_views") is not None:
            lifetime_views = max(0, int(lifetime_quality["site_views"]))
        if catalogue_available and "performance" in lifetime_report:
            lifetime_essays, lifetime_editions, lifetime_briefing_rows = split_editorial_rows(
                portfolio_visit_rows(lifetime_report, "article"), published_editions)
            lifetime_articles = sum(row["Views"] for row in lifetime_essays)
            lifetime_weekly = sum(row["Views"] for row in lifetime_editions)
            lifetime_briefings = sum(row["Views"] for row in lifetime_briefing_rows)
    except (RuntimeError, ValueError, TimeoutError, PermissionError):
        # Preserve selected-period views if the independent lifetime service fails.
        # The public dashboard never substitutes selected-period totals as lifetime.
        pass
    # Advisory is a subset of page traffic. The lightweight lifetime RPC only
    # returns publication rows, so use the cached all-period canonical page RPC.
    lifetime_advisory = lifetime_handbooks = None
    try:
        all_report = report if str(window) == "all" else _fast_portfolio_overview("all")
        if not isinstance(all_report.get("performance"), list):
            raise ValueError("Lifetime page performance unavailable")
        all_pages = portfolio_visit_rows(all_report, "page")
        lifetime_advisory = sum(row["Views"] for row in advisory_visit_rows(all_pages))
        lifetime_handbooks = sum(row["Views"] for row in handbook_visit_rows(all_pages))
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError):
        pass

    with st.expander("Reporting context · October navigation change", expanded=False):
        st.caption(
            "The portfolio changed to six public destinations on 23 October 2026. "
            "Windows spanning that date contain two navigation structures. "
            "Compare complete days within each structure, not raw historical page rankings."
        )
        if historical_routes:
            st.markdown("**Earlier portfolio destinations**")
            st.caption(
                "Retired destination observations are preserved as their own historical "
                "cohorts. Views are not reassigned to About or Experience."
            )
            _ranking_chart(historical_routes, compact=True)
    # All six headlines use canonical views, so selected-period values
    # can be compared with the corresponding lifetime view totals.
    # Site-wide sessions remain a separate supporting reach metric.
    from site_handbook_download_analytics import handbook_download_report
    try:
        handbook_downloads = handbook_download_report(str(window))
    except (RuntimeError, ValueError, TimeoutError, PermissionError, TypeError, KeyError):
        handbook_downloads = None
    cards = [
        {
            "title": "Portfolio visits",
            "category": "Reach",
            "measure": "Site-wide views",
            "views": site_views,
            "lifetime": lifetime_views,
            "lifetime_unit": "views",
            "sessions": site_sessions,
            "sessions_label": "site-wide browser sessions",
            "items": len(current_routes),
            "item_unit": "active destinations",
            "rank_title": "Top portfolio pages",
            "rows": current_routes,
        },
        {
            "title": "Articles",
            "category": "Thinking",
            "measure": "Article views",
            "views": regular_views,
            "lifetime": lifetime_articles,
            "sessions": regular_item_sessions,
            "sessions_label": "article-item sessions",
            "items": len(regular_articles),
            "item_unit": "articles viewed",
            "rank_title": "Most-viewed articles",
            "rows": regular_articles,
            "available": catalogue_available,
        },
        {
            "title": "Weekly AI",
            "category": "Editorial",
            "measure": "Edition views",
            "views": weekly_views,
            "lifetime": lifetime_weekly,
            "sessions": weekly_item_sessions,
            "sessions_label": "edition-item sessions",
            "items": len(weekly_editions),
            "item_unit": "editions viewed",
            "rank_title": "Most-viewed editions",
            "rows": weekly_editions,
            "available": catalogue_available,
        },
        {
            "title": "Executive Briefings",
            "category": "Executive",
            "measure": "Briefing views",
            "views": briefing_views,
            "lifetime": lifetime_briefings,
            "sessions": briefing_item_sessions,
            "sessions_label": "briefing-item sessions",
            "items": len(briefing_rows),
            "total_items": published_briefing_count,
            "item_unit": "published briefings viewed",
            "rank_title": "Most-viewed briefings",
            "rows": briefing_rows,
            "available": catalogue_available,
        },
        {
            "title": "Advisory",
            "category": "Services",
            "measure": "Advisory page views",
            "views": advisory_views,
            "lifetime": lifetime_advisory,
            "sessions": advisory_page_sessions,
            "sessions_label": "sessions across pages",
            "items": len(advisory_pages),
            "item_unit": "destinations viewed",
            "rank_title": "Page views by service and destination",
            "advisory_activity": advisory_activity,
            "rows": advisory_pages,
        },
        handbook_card_spec(current_routes, lifetime_handbooks, handbook_downloads),
    ]
    for card in cards:
        card["period_label"] = REPORTING_WINDOW_LABELS.get(str(window), "Selected period")
    st.html(portfolio_metric_grid(cards))

    # Operational reader memberships complement the behavioural reach figures.
    from portfolio_reader_kpi import reader_registration_totals, reader_registration_kpi
    try:
        reader_counts = reader_registration_totals(str(window))
    except (RuntimeError, ValueError, TimeoutError, TypeError):
        reader_counts = None
    st.html(reader_registration_kpi(str(window), reader_counts))

    # Preserve a separate request-level cross-check, but never use this
    # coarse aggregate as a replacement for visitor engagement or sessions.
    with st.expander("Server page-load cross-check · separate from analytics", expanded=False):
        from site_aggregate_traffic import render_basic_page_loads
        from site_content_demand import render_content_demand
        render_basic_page_loads(str(window))
        render_content_demand(str(window))
        st.caption("These independent request counts include repeated page loads and may "
                   "include automated clients; they are not browser sessions or readers.")

    # Retained historic content trend stays below the six detailed metric cards.
    from site_aggregate_traffic import render_monthly_optin_trend
    render_monthly_optin_trend()

    # Report the address used to enter the portfolio independently of
    # tagged marketing channels. Keep missing pre-release data unknown.
    from page_entry_domain_analytics import render_entry_domain_report
    render_entry_domain_report(str(window), expected_site_views=site_views)


    if site_views is not None:
        # Place the accounting directly under the six cards. Ordinary page
        # views exclude historical Thinking events; both belong to the site
        # total, while editorial views are already included and are not additive
        # on top of that site-wide total.
        page_parts = f"{page_views:,} portfolio-page views"
        if legacy_views:
            page_parts += f" + {legacy_views:,} historical Thinking page views"
        article_parts = f"{article_views:,} editorial views"
        if catalogue_available and rows_reconcile:
            article_parts += (
                f" ({regular_views:,} Articles + {weekly_views:,} Weekly AI"
                f" + {briefing_views:,} Executive Briefings)"
            )
        if site_views == page_views + legacy_views + article_views:
            st.caption(
                f"**View reconciliation:** {site_views:,} site-wide views = "
                f"{page_parts} + {article_parts}. "
                "Editorial opens are counted once, not again as article-page views."
            )
        else:
            st.warning(
                "Site-wide views do not reconcile with their page and editorial "
                "subtotals; check the underlying tracking data."
            )
        st.caption(
            f"Site-wide reach: {site_sessions:,} browser sessions generated "
            f"{site_views:,} content views. "
            "A session can open multiple pages or publications."
            if site_sessions is not None else
            f"Site-wide content views: {site_views:,}. "
            "Site-session reporting is temporarily unavailable."
        )
    if catalogue_available and not rows_reconcile:
        st.caption(
            "The per-content view breakdown does not reconcile with the overall "
            "article-view total for this window; investigate reporting coverage "
            "before comparing the three reading categories."
        )
    st.caption(
        "All six card headlines are view counts compared with lifetime views "
        "of the same content category. The first card counts canonical site-wide "
        "views without duplicate article-page events; its supporting metric "
        "counts distinct browser sessions. Its ranking covers ordinary portfolio "
        "pages only. Articles, Weekly AI and Executive Briefings partition "
        "editorial views already included in site-wide views. The Briefings "
        "library is an ordinary page. Executive Handbooks measures the shared library page, "
        "already included in portfolio visits; published volumes are a catalogue count, "
        "not individual views. Preview and full PDF downloads are separate from views and link clicks; "
        "repeat deliveries can count, and downloads do not prove reading. Item-session observations can overlap "
        "across publications and do not identify individual people."
    )

    # Advanced Insights appears after the reconciled headline figures.
    from page_public_legacy_insights import render_public_legacy_insights
    render_public_legacy_insights(str(window))
    st.divider()

    recent_report = None
    if str(window) in ("14d", "30d", "60d", "90d", "365d", "this_month", "this_year", "all"):
        try:
            recent_report = _recent_content_report()
        except (RuntimeError, ValueError, TimeoutError, PermissionError):
            # A failed background comparator does not make the selected-period
            # visits/read charts unavailable, nor imply missing activity.
            recent_report = None

    latest_articles = (portfolio_visit_rows(recent_report, "article")
                       if recent_report else None)
    latest_pages = (portfolio_visit_rows(recent_report, "page")
                    if recent_report else None)
    top_insights, deeper_insights, limitations = ranked_portfolio_signals(
        report, pages, articles, window=str(window),
        recent_report=recent_report, recent_articles=latest_articles,
        recent_pages=latest_pages,
    )
    st.subheader("What changed and why it matters")
    st.caption(
        "Highest-signal evidence first. Recent seven-day movements inform the "
        "interpretation of broad historical reporting windows."
        if recent_report else
        "Selected-period findings, ranked by evidence and relevance."
    )
    summaries = st.columns(len(top_insights), gap="large")
    for column, insight in zip(summaries, top_insights):
        with column:
            st.markdown(f"**{insight.title}**")
            st.write(insight.message)
            st.markdown(f"*Next to examine:* {insight.next_check}")
            st.caption(insight.evidence)

    st.divider()
    render_home_journey(str(window))

    st.divider()
    st.subheader("Other relevant portfolio signals")
    st.caption(
        "Further evidence appears only when its sample and relevance justify "
        "a finding. Lower-confidence notes are kept in the evidence drilldown."
    )
    if deeper_insights:
        details = st.columns(min(2, len(deeper_insights)), gap="large")
        for index, insight in enumerate(deeper_insights):
            with details[index % len(details)]:
                st.markdown(f"**{insight.title}**")
                st.write(insight.message)
                st.markdown(f"*Next to examine:* {insight.next_check}")
                st.caption(insight.evidence)
    else:
        st.caption("No further high-confidence changes in this period.")

    with st.expander("Evidence, measurement limits and comparison rules", expanded=False):
        st.caption(
            "Signals use classified views, article-session observations and "
            "source/campaign cohorts. These are not unique people or evidence "
            "of particular readers' intentions."
        )
        for limitation in limitations:
            st.write(limitation)
        if not limitations:
            st.write("No additional evidence limitations were flagged for these signals.")
        if recent_report:
            st.caption(
                "Recent comparison refreshes within five minutes. Use Refresh insights "
                "to request a fresh report."
            )

    st.caption(
        "Page and article sessions are measured independently and must not be "
        "summed as unique visitors. These are content observations, not evidence "
        "that any particular employer or recruiter visited."
    )
    st.caption(
        "For individual Executive Briefings, reading depth, source attribution, "
        "WEEKLY AI audio, Handbook volume-section reach and measurement diagnostics, open Explore content."
    )
