-- Lifetime daily evidence, without retaining new visitor identifiers.
-- This job never deletes raw records or modifies the existing public rollup.
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_lifetime_daily_v1 (
  day date PRIMARY KEY,
  raw_events bigint NOT NULL CHECK(raw_events>=0),
  browser_automation_events bigint NOT NULL CHECK(browser_automation_events>=0),
  tagged_qa_events bigint NOT NULL CHECK(tagged_qa_events>=0),
  reporting_events bigint NOT NULL CHECK(reporting_events>=0),
  reporting_sessions bigint NOT NULL CHECK(reporting_sessions>=0),
  page_views bigint NOT NULL CHECK(page_views>=0),
  article_views bigint NOT NULL CHECK(article_views>=0),
  cta_clicks bigint NOT NULL CHECK(cta_clicks>=0),
  cv_downloads bigint NOT NULL CHECK(cv_downloads>=0),
  audio_starts bigint NOT NULL CHECK(audio_starts>=0),
  audio_completions bigint NOT NULL CHECK(audio_completions>=0),
  observed_session_engagement_max_ms bigint NOT NULL CHECK(observed_session_engagement_max_ms>=0),
  raw_max_event_id bigint,
  refreshed_at timestamptz NOT NULL DEFAULT now(),
  CHECK(reporting_events<=raw_events)
);
ALTER TABLE careersite_internal.analytics_lifetime_daily_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_lifetime_daily_v1 FROM PUBLIC, anon, authenticated, service_role;
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_lifetime_insights_v1 (
  period_start date NOT NULL,
  period_end date NOT NULL CHECK(period_end>=period_start),
  methodology_version text NOT NULL,
  factual_evidence jsonb NOT NULL,
  analysis_text text NOT NULL CHECK(length(analysis_text)<=16000),
  generated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY(period_start,period_end,methodology_version)
);
ALTER TABLE careersite_internal.analytics_lifetime_insights_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_lifetime_insights_v1 FROM PUBLIC, anon, authenticated, service_role;
CREATE OR REPLACE FUNCTION careersite_internal.refresh_lifetime_daily_v1(p_from date,p_to date)
RETURNS integer LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE v_count integer;
BEGIN
  IF p_from IS NULL OR p_to IS NULL OR p_to<p_from OR p_to-p_from>366 OR p_to >= (now() AT TIME ZONE 'Europe/Stockholm')::date THEN
    RAISE EXCEPTION 'Only bounded, closed Stockholm reporting days may be refreshed';
  END IF;
  -- A later archive or unexpected data loss must not silently erase a retained daily fact.
  IF EXISTS (
    SELECT 1 FROM careersite_internal.analytics_lifetime_daily_v1 d
    LEFT JOIN (
      SELECT (occurred_at AT TIME ZONE 'Europe/Stockholm')::date AS day,count(*) AS n
      FROM public.careersite_analytics_events
      WHERE occurred_at >= (p_from::timestamp AT TIME ZONE 'Europe/Stockholm')
        AND occurred_at < ((p_to+1)::timestamp AT TIME ZONE 'Europe/Stockholm')
      GROUP BY 1
    ) r USING(day)
    WHERE d.day BETWEEN p_from AND p_to AND coalesce(r.n,0)<d.raw_events
  ) THEN RAISE EXCEPTION 'Raw history is smaller than retained evidence; refresh blocked'; END IF;
  WITH days AS (SELECT generate_series(p_from::timestamp,p_to::timestamp,interval '1 day')::date AS day),
  raw AS (
    SELECT (occurred_at AT TIME ZONE 'Europe/Stockholm')::date AS day,count(*) AS raw_events,
      count(*) FILTER(WHERE browser_automation IS TRUE) AS browser_automation_events,
      count(*) FILTER(WHERE lower(coalesce(attribution_source,''))='internal_qa'
        OR (lower(coalesce(attribution_source,''))='application' AND lower(coalesce(attribution_role,''))='test')) AS tagged_qa_events,
      max(id) AS raw_max_event_id
    FROM public.careersite_analytics_events
    WHERE occurred_at >= (p_from::timestamp AT TIME ZONE 'Europe/Stockholm')
      AND occurred_at < ((p_to+1)::timestamp AT TIME ZONE 'Europe/Stockholm')
    GROUP BY 1
  ), per_session AS (
    SELECT (occurred_at AT TIME ZONE 'Europe/Stockholm')::date AS day,session_id,
      count(*) AS events,count(*) FILTER(WHERE event_name='page_view' AND coalesce(article_slug,'')='') AS page_views,
      count(*) FILTER(WHERE event_name='article_view') AS article_views,
      count(*) FILTER(WHERE event_name='cta_click') AS cta_clicks,
      count(*) FILTER(WHERE event_name='cv_download') AS cv_downloads,
      count(*) FILTER(WHERE event_name='audio_start') AS audio_starts,
      count(*) FILTER(WHERE event_name='audio_complete') AS audio_completions,
      max(greatest(0,coalesce(engaged_ms,0))) AS engagement_max
    FROM public.careersite_reporting_events_v1
    WHERE occurred_at >= (p_from::timestamp AT TIME ZONE 'Europe/Stockholm')
      AND occurred_at < ((p_to+1)::timestamp AT TIME ZONE 'Europe/Stockholm')
    GROUP BY 1,2
  ), report AS (
    SELECT day,sum(events)::bigint AS events,count(session_id)::bigint AS sessions,
      sum(page_views)::bigint AS page_views,sum(article_views)::bigint AS article_views,
      sum(cta_clicks)::bigint AS cta_clicks,sum(cv_downloads)::bigint AS cv_downloads,
      sum(audio_starts)::bigint AS audio_starts,sum(audio_completions)::bigint AS audio_completions,
      sum(engagement_max)::bigint AS engagement_max
    FROM per_session GROUP BY day
  )
  INSERT INTO careersite_internal.analytics_lifetime_daily_v1 AS d
    (day,raw_events,browser_automation_events,tagged_qa_events,reporting_events,reporting_sessions,
     page_views,article_views,cta_clicks,cv_downloads,audio_starts,audio_completions,observed_session_engagement_max_ms,raw_max_event_id,refreshed_at)
  SELECT days.day,coalesce(raw.raw_events,0),coalesce(raw.browser_automation_events,0),coalesce(raw.tagged_qa_events,0),
    coalesce(report.events,0),coalesce(report.sessions,0),coalesce(report.page_views,0),coalesce(report.article_views,0),
    coalesce(report.cta_clicks,0),coalesce(report.cv_downloads,0),coalesce(report.audio_starts,0),coalesce(report.audio_completions,0),
    coalesce(report.engagement_max,0),raw.raw_max_event_id,now()
  FROM days LEFT JOIN raw USING(day) LEFT JOIN report USING(day)
  ON CONFLICT(day) DO UPDATE SET raw_events=excluded.raw_events,browser_automation_events=excluded.browser_automation_events,
    tagged_qa_events=excluded.tagged_qa_events,reporting_events=excluded.reporting_events,reporting_sessions=excluded.reporting_sessions,
    page_views=excluded.page_views,article_views=excluded.article_views,cta_clicks=excluded.cta_clicks,cv_downloads=excluded.cv_downloads,
    audio_starts=excluded.audio_starts,audio_completions=excluded.audio_completions,
    observed_session_engagement_max_ms=excluded.observed_session_engagement_max_ms,raw_max_event_id=excluded.raw_max_event_id,refreshed_at=excluded.refreshed_at
  WHERE excluded.raw_events>=d.raw_events;
  GET DIAGNOSTICS v_count=ROW_COUNT;
  RETURN v_count;
END; $$;
REVOKE ALL ON FUNCTION careersite_internal.refresh_lifetime_daily_v1(date,date) FROM PUBLIC, anon, authenticated, service_role;
COMMENT ON TABLE careersite_internal.analytics_lifetime_daily_v1 IS 'Owner-only retained facts. Daily session counts are session-days when summed, not unique people. QA and automation flags may overlap. Engagement is sum of observed session maxima, not elapsed time.';
COMMENT ON TABLE careersite_internal.analytics_lifetime_insights_v1 IS 'Owner-only narrative analysis with explicit period and factual evidence; never a substitute for source facts.';
-- Historical backfill; oldest recorded day is partial coverage.
SELECT careersite_internal.refresh_lifetime_daily_v1(
  (SELECT min(occurred_at AT TIME ZONE 'Europe/Stockholm')::date FROM public.careersite_analytics_events),
  (now() AT TIME ZONE 'Europe/Stockholm')::date-1
);
SELECT cron.schedule('careersite-lifetime-evidence-refresh-v1','10 03 * * *',
  $job$SELECT careersite_internal.refresh_lifetime_daily_v1((now() AT TIME ZONE 'Europe/Stockholm')::date-3,(now() AT TIME ZONE 'Europe/Stockholm')::date-1)$job$)
WHERE NOT EXISTS (SELECT 1 FROM cron.job WHERE jobname='careersite-lifetime-evidence-refresh-v1');
