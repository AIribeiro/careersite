-- Preserve the exact lifetime content metrics without keeping all behavioral telemetry.
-- No purge is authorized. Historical fallback is disabled until individually verified archive IDs exist.
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_content_evidence_v1 (
  event_id bigint PRIMARY KEY,
  occurred_at timestamptz NOT NULL,
  event_name text NOT NULL CHECK (event_name IN ('page_view','article_view')),
  page text,
  article_slug text,
  content_kind text,
  article_session_key uuid,
  archive_verified boolean NOT NULL DEFAULT false
);
ALTER TABLE careersite_internal.analytics_content_evidence_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_content_evidence_v1 FROM PUBLIC, anon, authenticated, service_role;
COMMENT ON TABLE careersite_internal.analytics_content_evidence_v1 IS 'Minimal content measurement evidence; article-scoped pseudonymous session key only. No raw UUID, visitor identity, device, referral or behavior payload. Archive fallback requires separately verified archive authorization.';
CREATE OR REPLACE FUNCTION careersite_internal.refresh_content_evidence_v1(p_from date,p_to date)
RETURNS integer LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE n integer;
BEGIN
  IF p_from IS NULL OR p_to IS NULL OR p_to<p_from OR p_to-p_from>366 OR p_to>=(now() AT TIME ZONE 'Europe/Stockholm')::date THEN
    RAISE EXCEPTION 'Only bounded closed Stockholm days';
  END IF;
  INSERT INTO careersite_internal.analytics_content_evidence_v1 AS t
    (event_id,occurred_at,event_name,page,article_slug,content_kind,article_session_key)
  SELECT id,occurred_at,event_name,page,article_slug,content_kind,
    CASE WHEN session_id IS NOT NULL AND article_slug IS NOT NULL THEN
      md5(session_id::text||':'||article_slug)::uuid END
  FROM public.careersite_reporting_events_v1
  WHERE event_name IN ('page_view','article_view')
    AND occurred_at >= (p_from::timestamp AT TIME ZONE 'Europe/Stockholm')
    AND occurred_at < ((p_to+1)::timestamp AT TIME ZONE 'Europe/Stockholm')
  ON CONFLICT(event_id) DO UPDATE SET occurred_at=excluded.occurred_at,event_name=excluded.event_name,
    page=excluded.page,article_slug=excluded.article_slug,content_kind=excluded.content_kind,
    article_session_key=excluded.article_session_key
  WHERE NOT t.archive_verified;
  GET DIAGNOSTICS n=ROW_COUNT;
  RETURN n;
END; $$;
REVOKE ALL ON FUNCTION careersite_internal.refresh_content_evidence_v1(date,date) FROM PUBLIC, anon, authenticated, service_role;
SELECT careersite_internal.refresh_content_evidence_v1(
  (SELECT min(occurred_at AT TIME ZONE 'Europe/Stockholm')::date FROM public.careersite_analytics_events),
  (now() AT TIME ZONE 'Europe/Stockholm')::date-1
);
CREATE OR REPLACE VIEW careersite_internal.content_reporting_source_v1
WITH (security_invoker=true) AS
SELECT e.id,e.occurred_at,e.event_name,e.page,e.article_slug,e.content_kind,
  CASE WHEN e.session_id IS NOT NULL AND e.article_slug IS NOT NULL THEN md5(e.session_id::text||':'||e.article_slug)::uuid END AS session_id,
  e.attribution_source,e.attribution_role
FROM public.careersite_reporting_events_v1 e
WHERE e.event_name IN ('page_view','article_view')
UNION ALL
SELECT h.event_id,h.occurred_at,h.event_name,h.page,h.article_slug,h.content_kind,h.article_session_key,
  NULL::text,NULL::text
FROM careersite_internal.analytics_content_evidence_v1 h
WHERE h.archive_verified AND NOT EXISTS(SELECT 1 FROM public.careersite_analytics_events r WHERE r.id=h.event_id);
REVOKE ALL ON careersite_internal.content_reporting_source_v1 FROM PUBLIC, anon, authenticated, service_role;
-- Reuse existing endpoint contracts and grants; verify exact aggregate output inside the migration.
DO $$
DECLARE
  f regprocedure;
  def text;
  lifetime_before jsonb;
  reads_before jsonb;
  ranks_before jsonb;
BEGIN
  lifetime_before := public.careersite_lifetime_views_v1('public-readonly-v1');
  SELECT jsonb_agg(to_jsonb(x) ORDER BY slug) INTO reads_before FROM public.careersite_public_article_reads() x;
  SELECT jsonb_agg(to_jsonb(x)-'as_of' ORDER BY section_key) INTO ranks_before FROM public.careersite_thinking_rank_windows_v2() x;
  FOREACH f IN ARRAY ARRAY[
    'public.careersite_lifetime_views_v1(text)'::regprocedure,
    'public.careersite_public_article_reads()'::regprocedure,
    'public.careersite_thinking_rank_windows_v2()'::regprocedure
  ] LOOP
    def:=pg_get_functiondef(f);
    IF position('public.careersite_reporting_events_v1' in def)>0 THEN
      EXECUTE replace(def,'public.careersite_reporting_events_v1','careersite_internal.content_reporting_source_v1');
    ELSIF position('careersite_internal.content_reporting_source_v1' in def)=0 THEN
      RAISE EXCEPTION 'Unexpected reporting function definition: %',f;
    END IF;
  END LOOP;
  IF lifetime_before IS DISTINCT FROM public.careersite_lifetime_views_v1('public-readonly-v1')
     OR reads_before IS DISTINCT FROM (SELECT jsonb_agg(to_jsonb(x) ORDER BY slug) FROM public.careersite_public_article_reads() x)
     OR ranks_before IS DISTINCT FROM (SELECT jsonb_agg(to_jsonb(x)-'as_of' ORDER BY section_key) FROM public.careersite_thinking_rank_windows_v2() x)
  THEN RAISE EXCEPTION 'Lifetime content parity failed; rollback migration'; END IF;
END; $$;
SELECT cron.schedule('careersite-content-evidence-refresh-v1','12 03 * * *',
  $job$SELECT careersite_internal.refresh_content_evidence_v1((now() AT TIME ZONE 'Europe/Stockholm')::date-3,(now() AT TIME ZONE 'Europe/Stockholm')::date-1)$job$)
WHERE NOT EXISTS (SELECT 1 FROM cron.job WHERE jobname='careersite-content-evidence-refresh-v1');
