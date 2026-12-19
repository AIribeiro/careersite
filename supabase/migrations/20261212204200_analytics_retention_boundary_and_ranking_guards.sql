-- Preserve lifetime evidence and identify the boundary of retained detailed records.
-- This migration does NOT delete any source data.
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_retention_state_v1(
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 raw_archived_before timestamptz NOT NULL,
 archive_commit text NOT NULL,
 archive_zip_sha256 text NOT NULL,
 archived_rows bigint NOT NULL CHECK(archived_rows>0),
 verified_at timestamptz NOT NULL,
 deleted_at timestamptz
);
ALTER TABLE careersite_internal.analytics_retention_state_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_retention_state_v1 FROM PUBLIC,anon,authenticated,service_role;
DO $$
DECLARE f regprocedure; def text; anchor text;
BEGIN
  FOREACH f IN ARRAY ARRAY[
    'careersite_internal.refresh_analytics_rollup_v1(date,date)'::regprocedure,
    'careersite_internal.refresh_lifetime_daily_v1(date,date)'::regprocedure,
    'careersite_internal.refresh_content_evidence_v1(date,date)'::regprocedure
  ] LOOP
    def:=pg_get_functiondef(f);
    IF position('Retention boundary: archived days cannot be rebuilt from raw' in def)=0 THEN
      anchor:=E'BEGIN\n';
      IF position(anchor in def)=0 THEN RAISE EXCEPTION 'Missing function anchor: %',f; END IF;
      EXECUTE regexp_replace(def,anchor,E'BEGIN\n  IF EXISTS(SELECT 1 FROM careersite_internal.analytics_retention_state_v1 s WHERE s.deleted_at IS NOT NULL AND (p_from::timestamp AT TIME ZONE ''Europe/Stockholm'') < s.raw_archived_before) THEN\n    RAISE EXCEPTION ''Retention boundary: archived days cannot be rebuilt from raw'';\n  END IF;\n');
    END IF;
  END LOOP;
END $$;
-- These rankings use only page/article view facts and the existing per-session deduplication.
DO $$
DECLARE f regprocedure; def text; source text;
  b_advisory jsonb; b_home jsonb; b_article text;
BEGIN
  b_advisory:=public.careersite_advisory_service_order_v1();
  b_home:=public.careersite_home_pathway_order_v1();
  b_article:=public.careersite_featured_article_candidate(now())::text;
  FOREACH f IN ARRAY ARRAY[
    'public.careersite_advisory_service_order_v1()'::regprocedure,
    'public.careersite_home_pathway_order_v1()'::regprocedure,
    'public.careersite_featured_article_candidate(timestamp with time zone)'::regprocedure
  ] LOOP
    def:=pg_get_functiondef(f);
    source:=CASE WHEN f::oid='public.careersite_featured_article_candidate(timestamp with time zone)'::regprocedure::oid THEN 'careersite_internal.content_reporting_source_v1' ELSE 'careersite_internal.overview_reporting_source_v1' END;
    IF position('public.careersite_reporting_events_v1' in def)>0 THEN
      EXECUTE replace(def,'public.careersite_reporting_events_v1',source);
    END IF;
  END LOOP;
  IF b_advisory IS DISTINCT FROM public.careersite_advisory_service_order_v1()
    OR b_home IS DISTINCT FROM public.careersite_home_pathway_order_v1()
    OR b_article IS DISTINCT FROM public.careersite_featured_article_candidate(now())::text
  THEN RAISE EXCEPTION 'Navigation ranking parity failed'; END IF;
END $$;
-- Detailed raw dashboards show their real coverage rather than silently presenting partial lifetime data.
DO $$
DECLARE def text; before_result jsonb; after_result jsonb; w text; baseline jsonb:='{}';
BEGIN
  FOREACH w IN ARRAY ARRAY['today','last_week','last_month','this_year','all'] LOOP
    baseline:=baseline||jsonb_build_object(w,public.careersite_analytics_dashboard('public-readonly-v1',30,w));
  END LOOP;
  def:=pg_get_functiondef('public.careersite_analytics_dashboard(text,integer,text)'::regprocedure);
  IF position('v_retention_cutoff' in def)=0 THEN
    IF position('  v_result jsonb;' in def)=0 OR position('  v_since := greatest(v_requested_since, coalesce(v_reset_at, v_requested_since));' in def)=0 OR position('  return v_result;' in def)=0 THEN RAISE EXCEPTION 'Unexpected dashboard definition'; END IF;
    def:=replace(def,'  v_result jsonb;',E'  v_result jsonb;\n  v_retention_cutoff timestamptz;\n  v_historical_detail_partial boolean := false;');
    def:=replace(def,'  v_since := greatest(v_requested_since, coalesce(v_reset_at, v_requested_since));',E'  v_since := greatest(v_requested_since, coalesce(v_reset_at, v_requested_since));\n  SELECT raw_archived_before INTO v_retention_cutoff FROM careersite_internal.analytics_retention_state_v1 WHERE singleton AND deleted_at IS NOT NULL;\n  IF v_retention_cutoff IS NOT NULL AND (v_window = ''all'' OR v_since < v_retention_cutoff) THEN\n    v_historical_detail_partial := true;\n    v_since := greatest(v_since, v_retention_cutoff);\n    v_period_label := v_period_label || '' — retained raw details from '' || to_char(v_retention_cutoff AT TIME ZONE ''Europe/Stockholm'', ''YYYY-MM-DD HH24:MI'');\n  END IF;');
    def:=replace(def,'  return v_result;',E'  IF v_retention_cutoff IS NOT NULL THEN\n    v_result := v_result || jsonb_build_object(''raw_detail_since'',v_retention_cutoff,''historical_detail_partial'',v_historical_detail_partial,''history_note'',''Lifetime facts and content statistics are retained separately; historical raw detail is archived.'');\n  END IF;\n  return v_result;');
    EXECUTE def;
  END IF;
  FOREACH w IN ARRAY ARRAY['today','last_week','last_month','this_year','all'] LOOP
    after_result:=public.careersite_analytics_dashboard('public-readonly-v1',30,w);
    IF baseline->w IS DISTINCT FROM after_result THEN RAISE EXCEPTION 'Pre-retention dashboard parity failed: %',w; END IF;
  END LOOP;
END $$;
COMMENT ON TABLE careersite_internal.analytics_retention_state_v1 IS 'Owner-private ledger of independently decrypted, checksum-verified raw analytics archives. Daily evidence is immutable across archived dates. Only verified exact archived rows may be removed.';
