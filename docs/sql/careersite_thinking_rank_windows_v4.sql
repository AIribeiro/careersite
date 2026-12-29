-- Preserve the existing four-row endpoint for clients running the previous controller.
-- Match the public overview's page-view filters and advisory_visit_rows normalization.
CREATE OR REPLACE FUNCTION portfolio_advisory_analytics.thinking_windows_v1()
 RETURNS TABLE(section_key text, last_hour bigint, today bigint, yesterday bigint, this_week bigint, last_week bigint, this_month bigint, last_month bigint, this_year bigint, as_of timestamp with time zone)
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  WITH clock AS (
    SELECT
      now() AS checked_at,
      timezone('Europe/Stockholm', now()) AS local_clock,
      coalesce(
        (SELECT c.reset_at FROM public.careersite_analytics_admin_config AS c LIMIT 1),
        '-infinity'::timestamptz
      ) AS reset_at
  ),
  periods AS (
    SELECT
      c.checked_at,
      c.reset_at,
      c.checked_at - interval '60 minutes' AS hour_start,
      date_trunc('day', c.local_clock) AT TIME ZONE 'Europe/Stockholm' AS today_start,
      (date_trunc('day', c.local_clock) - interval '1 day') AT TIME ZONE 'Europe/Stockholm' AS yesterday_start,
      date_trunc('week', c.local_clock) AT TIME ZONE 'Europe/Stockholm' AS week_start,
      (date_trunc('week', c.local_clock) - interval '1 week') AT TIME ZONE 'Europe/Stockholm' AS last_week_start,
      date_trunc('month', c.local_clock) AT TIME ZONE 'Europe/Stockholm' AS month_start,
      (date_trunc('month', c.local_clock) - interval '1 month') AT TIME ZONE 'Europe/Stockholm' AS last_month_start,
      date_trunc('year', c.local_clock) AT TIME ZONE 'Europe/Stockholm' AS year_start
    FROM clock AS c
  )
  SELECT 'advisory'::text,
      count(*) FILTER (WHERE e.occurred_at >= p.hour_start)::bigint AS last_hour,
      count(*) FILTER (WHERE e.occurred_at >= p.today_start)::bigint AS today,
      count(*) FILTER (
        WHERE e.occurred_at >= p.yesterday_start AND e.occurred_at < p.today_start
      )::bigint AS yesterday,
      count(*) FILTER (WHERE e.occurred_at >= p.week_start)::bigint AS this_week,
      count(*) FILTER (
        WHERE e.occurred_at >= p.last_week_start AND e.occurred_at < p.week_start
      )::bigint AS last_week,
      count(*) FILTER (WHERE e.occurred_at >= p.month_start)::bigint AS this_month,
      count(*) FILTER (
        WHERE e.occurred_at >= p.last_month_start AND e.occurred_at < p.month_start
      )::bigint AS last_month,
      count(*) FILTER (WHERE e.occurred_at >= p.year_start)::bigint AS this_year,
      p.checked_at AS as_of
    FROM periods p
    LEFT JOIN careersite_internal.overview_reporting_source_v1 e
      ON e.occurred_at >= greatest(p.reset_at, least(p.hour_start, p.yesterday_start,
                                                    p.last_week_start, p.last_month_start, p.year_start))
     AND e.occurred_at < p.checked_at
     AND e.event_name = 'page_view'
     AND e.content_kind IS DISTINCT FROM 'article' AND e.article_slug IS NULL
     AND NOT (lower(coalesce(e.attribution_source,'')) = 'application'
              AND lower(coalesce(e.attribution_role,'')) = 'test')
     AND translate(lower(btrim(e.page)), '_/', '--') ~ '^(advisory(-|$)|work-value-(loop|demo)$)'
    GROUP BY p.checked_at;
$function$;

CREATE OR REPLACE FUNCTION public.careersite_thinking_rank_windows_v4()
 RETURNS TABLE(section_key text, last_hour bigint, today bigint, yesterday bigint, this_week bigint, last_week bigint, this_month bigint, last_month bigint, this_year bigint, as_of timestamp with time zone)
 LANGUAGE sql STABLE SECURITY INVOKER SET search_path = ''
AS $function$
  SELECT * FROM public.careersite_thinking_rank_windows_v3()
  UNION ALL
  SELECT * FROM portfolio_advisory_analytics.thinking_windows_v1();
$function$;

REVOKE ALL ON FUNCTION portfolio_advisory_analytics.thinking_windows_v1() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.careersite_thinking_rank_windows_v4() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION portfolio_advisory_analytics.thinking_windows_v1() TO anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.careersite_thinking_rank_windows_v4() TO anon, authenticated, service_role;
NOTIFY pgrst, 'reload schema';
