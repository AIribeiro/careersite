-- Non-destructive scheduled evidence analysis and capacity readiness.
-- No data purging, network calls, archive credentials, account changes or public API grants.
CREATE OR REPLACE FUNCTION careersite_internal.generate_retention_health_insight_v1()
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE
  d date := (now() AT TIME ZONE 'Europe/Stockholm')::date-1;
  coverage integer;
  mismatch integer;
  evidence jsonb;
  recent jsonb;
  previous jsonb;
  checks jsonb;
  narrative text;
  db_bytes bigint;
  archive_rows bigint;
  verified_rows bigint;
  archive_state text;
  raw_remaining bigint;
  purge_enabled boolean;
  n integer;
BEGIN
  SELECT count(*) INTO coverage FROM careersite_internal.analytics_lifetime_daily_v1 WHERE day BETWEEN d-13 AND d;
  IF coverage<>14 THEN RAISE EXCEPTION 'Insufficient closed-day evidence coverage'; END IF;
  SELECT count(*) INTO mismatch
  FROM careersite_internal.analytics_lifetime_daily_v1 x
  LEFT JOIN (
    SELECT day,sum(event_count) n FROM public.careersite_analytics_daily_rollup_v1
    WHERE day BETWEEN d-13 AND d GROUP BY day
  ) y USING(day)
  WHERE x.day BETWEEN d-13 AND d AND x.reporting_events<>coalesce(y.n,0);
  IF mismatch<>0 THEN RAISE EXCEPTION 'Daily audience evidence does not reconcile with rollup'; END IF;
  WITH totals AS (
    SELECT CASE WHEN day>=d-6 THEN 'recent' ELSE 'previous' END period,
      min(day) period_start,max(day) period_end,count(*) days,
      sum(raw_events) raw_events,sum(browser_automation_events) browser_automation_events,
      sum(tagged_qa_events) tagged_qa_events,sum(reporting_events) reporting_events,
      sum(reporting_sessions) session_days,sum(page_views) page_views,sum(article_views) article_views,
      sum(cta_clicks) cta_clicks,sum(cv_downloads) cv_downloads,
      sum(audio_starts) audio_starts,sum(audio_completions) audio_completions
    FROM careersite_internal.analytics_lifetime_daily_v1 WHERE day BETWEEN d-13 AND d GROUP BY 1
  ) SELECT jsonb_object_agg(period,to_jsonb(totals)-'period') INTO evidence FROM totals;
  recent:=evidence->'recent'; previous:=evidence->'previous';
  db_bytes:=pg_database_size(current_database());
  SELECT coalesce(expected_count,0),state INTO archive_rows,archive_state
    FROM careersite_internal.analytics_archive_run_v1 ORDER BY created_at DESC LIMIT 1;
  SELECT coalesce(sum(c.event_count),0) INTO verified_rows
    FROM careersite_internal.analytics_archive_chunk_v1 c
    JOIN careersite_internal.analytics_archive_run_v1 r USING(run_id)
    WHERE r.run_id=(SELECT run_id FROM careersite_internal.analytics_archive_run_v1 ORDER BY created_at DESC LIMIT 1);
  SELECT count(*) INTO raw_remaining FROM public.careersite_analytics_events;
  SELECT active INTO purge_enabled FROM cron.job WHERE jobid=5;
  checks:=jsonb_build_object('checked_at',now(),'database_bytes',db_bytes,
    'database_nominal_500mb_utilization_pct',round(db_bytes::numeric/500000000*100,2),
    'raw_events',raw_remaining,'archive_state',coalesce(archive_state,'none'),'archive_expected',coalesce(archive_rows,0),
    'archive_verified_records',verified_rows,'legacy_purge_active',purge_enabled,
    'closed_days_checked',coverage,'rollup_mismatches',mismatch,
    'cleanup_authorized',false,'historical_session_consumer_parity_complete',false);
  -- Current-account inventory is a point-in-time fact, not a registration funnel.
  checks:=checks||jsonb_build_object('account_inventory',(SELECT jsonb_build_object(
    'current_accounts',count(*),'confirmed_current_accounts',count(*) FILTER(WHERE email_confirmed_at IS NOT NULL),
    'current_accounts_created_last_30d',count(*) FILTER(WHERE created_at>=now()-interval '30 days'),
    'current_accounts_confirmed_last_30d',count(*) FILTER(WHERE email_confirmed_at>=now()-interval '30 days'))
    FROM auth.users));
  narrative:=format('Rule-based evidence analysis (not an LLM-generated narrative). Article views: %s vs %s; page views: %s vs %s; CTA clicks: %s vs %s; CV downloads: %s vs %s. Reporting-eligible events: %s vs %s. Daily session totals summed over a period are session-days, not unique visitors. Tagged QA and automation categories may overlap. ',
    recent->>'article_views',previous->>'article_views',recent->>'page_views',previous->>'page_views',
    recent->>'cta_clicks',previous->>'cta_clicks',recent->>'cv_downloads',previous->>'cv_downloads',
    recent->>'reporting_events',previous->>'reporting_events');
  IF (recent->>'article_views')::numeric>(previous->>'article_views')::numeric AND (recent->>'cta_clicks')::numeric<(previous->>'cta_clicks')::numeric THEN
    narrative:=narrative||'Readership rose while CTA counts fell; inspect the content-to-action pathway, but small counts and audience mix do not establish a causal conversion change. ';
  END IF;
  IF (recent->>'raw_events')::numeric>0 AND (recent->>'tagged_qa_events')::numeric/(recent->>'raw_events')::numeric>0.5 THEN
    narrative:=narrative||'Explicit QA accounts for over half of recent raw events; prioritize routine QA telemetry reduction over restricting visitor measurement. ';
  END IF;
  IF db_bytes>=450000000 THEN narrative:=narrative||'Database is above 90% of the nominal 500 MB reference; capacity action is urgent. '; END IF;
  narrative:=narrative||'Cleanup remains blocked until restoration, all reporting parity checks, and explicit owner approval are complete. Current account counts do not measure registration attempts, delivery, or deleted accounts.';
  INSERT INTO careersite_internal.analytics_lifetime_insights_v1(period_start,period_end,methodology_version,factual_evidence,analysis_text)
  VALUES(d-6,d,'stockholm-7d-rule-health-v1',evidence||jsonb_build_object('readiness',checks),narrative)
  ON CONFLICT(period_start,period_end,methodology_version) DO NOTHING;
  GET DIAGNOSTICS n=ROW_COUNT;
  RETURN jsonb_build_object('period_end',d,'inserted',n,'readiness',checks);
END; $$;
REVOKE ALL ON FUNCTION careersite_internal.generate_retention_health_insight_v1() FROM PUBLIC, anon, authenticated, service_role;
SELECT careersite_internal.generate_retention_health_insight_v1();
SELECT cron.schedule('careersite-analytics-insight-readiness-v1','20 03 * * *',
  $job$SELECT careersite_internal.generate_retention_health_insight_v1()$job$)
WHERE NOT EXISTS(SELECT 1 FROM cron.job WHERE jobname='careersite-analytics-insight-readiness-v1');
