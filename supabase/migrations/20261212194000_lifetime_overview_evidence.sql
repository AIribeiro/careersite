-- Add only session-scoped, pseudonymous evidence required by the existing
-- portfolio overview. No cross-session visitor identifiers; no raw purge.
ALTER TABLE careersite_internal.analytics_content_evidence_v1
  ADD COLUMN IF NOT EXISTS overview_session_key uuid,
  ADD COLUMN IF NOT EXISTS overview_engaged_10s boolean;
CREATE OR REPLACE FUNCTION careersite_internal.refresh_content_evidence_v1(p_from date,p_to date)
RETURNS integer LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE n integer;
BEGIN
  IF p_from IS NULL OR p_to IS NULL OR p_to<p_from OR p_to-p_from>366 OR p_to>=(now() AT TIME ZONE 'Europe/Stockholm')::date THEN
    RAISE EXCEPTION 'Only bounded closed Stockholm days';
  END IF;
  INSERT INTO careersite_internal.analytics_content_evidence_v1 AS t
    (event_id,occurred_at,event_name,page,article_slug,content_kind,article_session_key,overview_session_key,overview_engaged_10s)
  SELECT id,occurred_at,event_name,page,article_slug,content_kind,
    CASE WHEN session_id IS NOT NULL AND article_slug IS NOT NULL THEN md5(session_id::text||':'||article_slug)::uuid END,
    CASE WHEN session_id IS NOT NULL THEN md5('portfolio-overview-v1:'||session_id::text)::uuid END,
    coalesce(engaged_ms,0)>=10000
  FROM public.careersite_reporting_events_v1
  WHERE event_name IN ('page_view','article_view')
    AND occurred_at >= (p_from::timestamp AT TIME ZONE 'Europe/Stockholm')
    AND occurred_at < ((p_to+1)::timestamp AT TIME ZONE 'Europe/Stockholm')
  ON CONFLICT(event_id) DO UPDATE SET occurred_at=excluded.occurred_at,event_name=excluded.event_name,
    page=excluded.page,article_slug=excluded.article_slug,content_kind=excluded.content_kind,
    article_session_key=excluded.article_session_key,overview_session_key=excluded.overview_session_key,
    overview_engaged_10s=excluded.overview_engaged_10s
  WHERE NOT t.archive_verified
    AND row(t.occurred_at,t.event_name,t.page,t.article_slug,t.content_kind,t.article_session_key,t.overview_session_key,t.overview_engaged_10s)
      IS DISTINCT FROM row(excluded.occurred_at,excluded.event_name,excluded.page,excluded.article_slug,excluded.content_kind,excluded.article_session_key,excluded.overview_session_key,excluded.overview_engaged_10s);
  GET DIAGNOSTICS n=ROW_COUNT;
  RETURN n;
END; $$;
REVOKE ALL ON FUNCTION careersite_internal.refresh_content_evidence_v1(date,date) FROM PUBLIC, anon, authenticated, service_role;
SELECT careersite_internal.refresh_content_evidence_v1(
  (SELECT min(occurred_at AT TIME ZONE 'Europe/Stockholm')::date FROM public.careersite_analytics_events),
  (now() AT TIME ZONE 'Europe/Stockholm')::date-1
);
CREATE OR REPLACE VIEW careersite_internal.overview_reporting_source_v1
WITH (security_invoker=true) AS
SELECT e.id,e.occurred_at,e.event_name,e.page,e.article_slug,e.content_kind,
  CASE WHEN e.session_id IS NOT NULL THEN md5('portfolio-overview-v1:'||e.session_id::text)::uuid END AS session_id,
  CASE WHEN coalesce(e.engaged_ms,0)>=10000 THEN 10000 ELSE 0 END AS engaged_ms,
  e.attribution_source,e.attribution_role
FROM public.careersite_reporting_events_v1 e
WHERE e.event_name IN ('page_view','article_view')
UNION ALL
SELECT h.event_id,h.occurred_at,h.event_name,h.page,h.article_slug,h.content_kind,h.overview_session_key,
  CASE WHEN h.overview_engaged_10s THEN 10000 ELSE 0 END,
  NULL::text,NULL::text
FROM careersite_internal.analytics_content_evidence_v1 h
WHERE h.archive_verified AND h.overview_engaged_10s IS NOT NULL
  AND NOT EXISTS(SELECT 1 FROM public.careersite_analytics_events r WHERE r.id=h.event_id);
REVOKE ALL ON careersite_internal.overview_reporting_source_v1 FROM PUBLIC, anon, authenticated, service_role;
DO $$
DECLARE f regprocedure; def text; w text; before_result jsonb; after_result jsonb;
  windows text[]:=ARRAY['last_hour','today','yesterday','this_week','last_week','this_month','last_month','this_year','all','7d','previous_7d'];
  baseline jsonb:='{}'::jsonb;
BEGIN
  FOREACH w IN ARRAY windows LOOP
    baseline:=baseline||jsonb_build_object('v2:'||w,public.careersite_portfolio_overview_fast_v2('public-readonly-v1',w));
  END LOOP;
  FOREACH w IN ARRAY ARRAY['this_year','all'] LOOP
    baseline:=baseline||jsonb_build_object('v1:'||w,public.careersite_portfolio_overview_fast_v1('public-readonly-v1',w));
  END LOOP;
  FOREACH f IN ARRAY ARRAY['public.careersite_portfolio_overview_fast_v1(text,text)'::regprocedure,'public.careersite_portfolio_overview_fast_v2(text,text)'::regprocedure] LOOP
    def:=pg_get_functiondef(f);
    IF position('public.careersite_reporting_events_v1' in def)>0 THEN
      EXECUTE replace(def,'public.careersite_reporting_events_v1','careersite_internal.overview_reporting_source_v1');
    ELSIF position('careersite_internal.overview_reporting_source_v1' in def)=0 THEN
      RAISE EXCEPTION 'Unexpected overview source';
    END IF;
  END LOOP;
  FOREACH w IN ARRAY windows LOOP
    before_result:=baseline->('v2:'||w);
    after_result:=public.careersite_portfolio_overview_fast_v2('public-readonly-v1',w);
    IF before_result IS DISTINCT FROM after_result THEN RAISE EXCEPTION 'Overview v2 parity failed: %',w; END IF;
  END LOOP;
  FOREACH w IN ARRAY ARRAY['this_year','all'] LOOP
    before_result:=baseline->('v1:'||w);
    after_result:=public.careersite_portfolio_overview_fast_v1('public-readonly-v1',w);
    IF before_result IS DISTINCT FROM after_result THEN RAISE EXCEPTION 'Overview v1 parity failed: %',w; END IF;
  END LOOP;
END; $$;
COMMENT ON VIEW careersite_internal.overview_reporting_source_v1 IS 'Owner-private source for existing aggregate overview endpoints. Retains only threshold and session-scoped pseudonym; archived fallback disabled until verified.';
