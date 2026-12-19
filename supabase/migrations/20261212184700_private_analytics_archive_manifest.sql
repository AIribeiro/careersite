-- Private manifest only; no raw deletion, no new public grants.
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_archive_run_v1 (
  run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  raw_cutoff timestamptz NOT NULL,
  qa_cutoff timestamptz NOT NULL,
  max_event_id bigint NOT NULL,
  expected_count bigint NOT NULL CHECK(expected_count>=0),
  source_schema jsonb NOT NULL,
  state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','verified','blocked')),
  verified_at timestamptz,
  token_expires_at timestamptz NOT NULL,
  bucket text NOT NULL DEFAULT 'portfolio-analytics-private-archive'
    CHECK(bucket='portfolio-analytics-private-archive')
);
CREATE TABLE IF NOT EXISTS careersite_internal.analytics_archive_chunk_v1 (
  run_id uuid NOT NULL REFERENCES careersite_internal.analytics_archive_run_v1(run_id),
  first_id bigint NOT NULL,
  last_id bigint NOT NULL CHECK(last_id>=first_id),
  event_count integer NOT NULL CHECK(event_count>0),
  object_path text NOT NULL,
  plaintext_sha256 text NOT NULL,
  ciphertext_sha256 text NOT NULL,
  encrypted_bytes bigint NOT NULL,
  verified_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY(run_id,first_id),
  UNIQUE(run_id,last_id),
  UNIQUE(object_path)
);
ALTER TABLE careersite_internal.analytics_archive_run_v1 ENABLE ROW LEVEL SECURITY;
ALTER TABLE careersite_internal.analytics_archive_chunk_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_archive_run_v1,careersite_internal.analytics_archive_chunk_v1 FROM PUBLIC, anon, authenticated, service_role;
DO $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM vault.secrets WHERE name='portfolio_analytics_archive_aes_v1') THEN
   PERFORM vault.create_secret(encode(extensions.gen_random_bytes(32),'hex'),'portfolio_analytics_archive_aes_v1','AES-256-GCM archive recovery key. Do not rotate or remove while archives depend on it.');
 END IF;
 IF NOT EXISTS(SELECT 1 FROM vault.secrets WHERE name='portfolio_analytics_archive_invocation_v1') THEN
   PERFORM vault.create_secret(encode(extensions.gen_random_bytes(32),'hex'),'portfolio_analytics_archive_invocation_v1','Private archive worker invocation credential. Never expose in logs.');
 END IF;
END; $$;
INSERT INTO careersite_internal.analytics_archive_run_v1(raw_cutoff,qa_cutoff,max_event_id,expected_count,source_schema,token_expires_at)
SELECT b.raw_cutoff,b.qa_cutoff,b.max_event_id,
 (SELECT count(*) FROM public.careersite_analytics_events e WHERE e.id<=b.max_event_id AND
  (e.occurred_at<b.raw_cutoff OR (e.occurred_at<b.qa_cutoff AND e.browser_automation IS TRUE
    AND e.attribution_source='internal_qa' AND e.attribution_role IN ('smoke','renewal_smoke')))),
 (SELECT jsonb_agg(jsonb_build_object('name',attname,'type',format_type(atttypid,atttypmod),'position',attnum) ORDER BY attnum)
  FROM pg_attribute WHERE attrelid='public.careersite_analytics_events'::regclass AND attnum>0 AND NOT attisdropped),
 now()+interval '2 hours'
FROM (SELECT ((now() AT TIME ZONE 'Europe/Stockholm')::date-30)::timestamp AT TIME ZONE 'Europe/Stockholm' AS raw_cutoff,
 ((now() AT TIME ZONE 'Europe/Stockholm')::date-7)::timestamp AT TIME ZONE 'Europe/Stockholm' AS qa_cutoff,
 coalesce(max(id),0) AS max_event_id FROM public.careersite_analytics_events) b
WHERE NOT EXISTS (SELECT 1 FROM careersite_internal.analytics_archive_run_v1 WHERE state='pending');
