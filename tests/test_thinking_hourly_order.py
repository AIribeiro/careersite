"""Regression tests for hourly Thinking collection ranking.

These tests avoid live analytics dependencies: the public aggregate RPC is
verified separately in Supabase. They protect routing, timing, selectors,
fallbacks and preservation of the existing content.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import thinking_dynamic_order
from thinking_landing import landing
from about_next_navigation import portfolio_next_navigation


def test_thinking_sections_have_stable_anchor_ids_and_status():
    page = landing()
    assert page.count('id="thinking-briefings"') == 1
    assert page.count('id="thinking-articles"') == 1
    assert page.count('id="thinking-handbooks"') == 1
    assert 'href="?page=thinking#thinking-handbooks"' in page
    assert 'thinking-order-status' not in page
    assert 'href="?page=thinking#weekly-ai"' in page
    assert 'href="?page=thinking#thinking-briefings"' in page
    assert 'href="?page=thinking#thinking-articles"' in page
    # Editorial collections have individual headings. Do not reintroduce the
    # removed public ranking explanation above the Premium Reader section.
    assert 'id="premium-reader-library"' in page


def test_weekly_ai_injection_has_the_expected_third_section_anchor():
    weekly_source = (ROOT / "src" / "thinking_weekly_brief.py").read_text(encoding="utf-8")
    assert 'id="weekly-ai"' in weekly_source
    assert 'data-analytics-section="weekly-ai-feature"' in weekly_source


def test_thinking_hourly_controller_uses_public_aggregate_only(monkeypatch):
    captured = []

    def collect(html, *, height, width):
        captured.append(html)
        assert height == 0
        assert width == 0

    monkeypatch.setattr(thinking_dynamic_order.components, "html", collect)
    thinking_dynamic_order.mount_thinking_hourly_order()
    assert len(captured) == 1
    script = captured[0]

    assert "/rest/v1/rpc/careersite_thinking_rank_windows_v4" in script
    assert "['weekly_ai', 'briefings', 'articles', 'handbooks', 'advisory']" in script
    assert "'#weekly-ai'" in script
    assert "'#thinking-briefings'" in script
    assert "'#thinking-articles'" in script
    assert "'#thinking-handbooks'" in script
    assert "'#thinking-advisory'" in script
    assert "nav.insertBefore(link, newsletter)" in script
    assert "rows.length !== kinds.length" in script
    assert "counts.get(b)[metric] - counts.get(a)[metric]" in script
    assert "for (const metric of metrics)" in script
    assert "kinds.indexOf(a) - kinds.indexOf(b)" in script
    assert "3600000 - (Date.now() % 3600000)" in script
    assert "visibilitychange" in script
    assert "credential" in script.lower()
    assert "data-analytics-section" not in script  # no tracking-event inflation
    assert "article_slug" not in script
    assert "session_id" not in script


def test_controller_preserves_dom_and_falls_back_on_unavailable_analytics(monkeypatch):
    output = []
    monkeypatch.setattr(
        thinking_dynamic_order.components, "html",
        lambda script, **kwargs: output.append(script),
    )
    thinking_dynamic_order.mount_thinking_hourly_order()
    script = output[0]
    assert "parent.insertBefore(node, marker)" in script
    assert "doc.createComment('thinking-collection-order')" in script
    assert "observed.getBoundingClientRect()" in script
    assert "if (!response.ok)" in script
    assert "waitForDOM(kinds, 24)" in script
    assert "thinking-order-status" not in script
    assert "Ordered by views:" not in script
    assert "request.signal.aborted" in script
    assert "stopped" in script


def test_hourly_order_never_moves_sections_currently_in_view():
    source = (ROOT / "src" / "thinking_dynamic_order.py").read_text(encoding="utf-8")
    assert "const visibleSection = nodes.some" in source
    assert "bounds.bottom > 0 && bounds.top < win.innerHeight" in source
    assert "pendingOrder = ordered.slice()" in source
    assert "win.addEventListener('scroll', retryWhenOffscreen" in source
    assert "win.removeEventListener('scroll', retryWhenOffscreen, true)" in source
    assert "win.addEventListener('pageshow', restore)" in source
    assert "win.addEventListener('popstate', restore)" in source
    assert "observer.disconnect()" in source


def test_controller_is_only_mounted_for_thinking_catalogue():
    main = (ROOT / "main.py").read_text(encoding="utf-8")
    assert 'PAGE == "thinking"' in main
    assert "not ARTICLE_QUERY" in main
    assert 'str(st.query_params.get("weekly_ai", "")).lower() != "archive"' in main
    assert "mount_thinking_hourly_order()" in main
    assert 'id="thinking-continue"' in portfolio_next_navigation("thinking")


def test_rpc_schema_is_committed_and_uses_raw_view_events_not_sessions():
    sql = (ROOT / "docs" / "sql" / "careersite_thinking_recent_views_v1.sql").read_text(
        encoding="utf-8"
    )
    assert "careersite_thinking_recent_views_v1()" in sql
    assert "e.event_name = 'article_view'" in sql
    assert "count(*)::bigint AS views" in sql
    assert "count(DISTINCT" not in sql
    assert "interval '60 minutes'" in sql
    assert "a.status = 'published'" in sql
    assert "SET search_path = ''" in sql
    assert "REVOKE ALL" in sql
    assert "GRANT EXECUTE" in sql


def test_hour_to_year_priority_and_validation_are_explicit():
    source = (ROOT / "src" / "thinking_dynamic_order.py").read_text(encoding="utf-8")
    assert "const metrics = [" in source
    assert (
        "'last_hour', 'today', 'yesterday', 'this_week',"
        in source
    )
    assert (
        "'last_week', 'this_month', 'last_month', 'this_year'"
        in source
    )
    assert "for (const metric of metrics)" in source
    assert "if (difference !== 0) return difference" in source
    assert "return kinds.indexOf(a) - kinds.indexOf(b)" in source
    assert "Number.isSafeInteger(value)" in source
    assert "counts.size !== kinds.length" in source
    # Equal vectors fall through the comparator to the stable kind order;
    # no separate allTied computation is needed.
    assert "return kinds.indexOf(a) - kinds.indexOf(b)" in source
    assert "root.querySelector('#premium-reader-library')" in source


def test_calendar_windows_rpc_is_committed_and_does_not_reveal_raw_data():
    sql = (
        ROOT / "docs" / "sql" / "careersite_thinking_rank_windows_v3.sql"
    ).read_text(encoding="utf-8")
    assert "public.careersite_thinking_rank_windows_v3()" in sql
    for name in (
        "last_hour", "today", "yesterday", "this_week", "last_week",
        "this_month", "last_month", "this_year"
    ):
        assert f"{name} bigint" in sql
    assert "Europe/Stockholm" in sql
    assert "date_trunc('week', c.local_clock)" in sql
    assert "date_trunc('month', c.local_clock)" in sql
    assert "date_trunc('year', c.local_clock)" in sql
    assert "e.event_name = 'article_view'" in sql
    assert "e.event_name = 'page_view' AND e.page = 'handbooks'" in sql
    assert "careersite_internal.content_reporting_source_v1" in sql
    assert "a.status = 'published'" in sql
    assert "count(*) FILTER" in sql
    assert "count(DISTINCT" not in sql
    assert "e.occurred_at >= p.reset_at" in sql
    assert "SET search_path = ''" in sql
    assert "REVOKE ALL" in sql
    assert "GRANT EXECUTE" in sql


def test_hourly_ordering_has_no_visible_ranking_notice():
    page = landing()
    source = (ROOT / "src" / "thinking_dynamic_order.py").read_text(encoding="utf-8")
    assert "thinking-order-note" not in page
    assert "thinking-order-status" not in page
    assert "Ordered by views:" not in page
    assert "Ordered by views:" not in source
    assert "status(" not in source
    assert "counts.get(b)[metric] - counts.get(a)[metric]" in source
    assert "3600000 - (Date.now() % 3600000)" in source


def test_advisory_extends_the_existing_reporting_windows():
    sql = (ROOT / "docs" / "sql" / "careersite_thinking_rank_windows_v4.sql").read_text("utf-8")
    assert "public.careersite_thinking_rank_windows_v4()" in sql
    assert "SELECT * FROM public.careersite_thinking_rank_windows_v3()" in sql
    assert "careersite_internal.overview_reporting_source_v1" in sql
    assert "e.event_name = 'page_view'" in sql
    assert "advisory(-|$)|work-value-(loop|demo)$" in sql
    assert "e.article_slug IS NULL" in sql
    assert "e.attribution_role" in sql
    assert "Europe/Stockholm" in sql
    assert "SECURITY INVOKER SET search_path = ''" in sql
