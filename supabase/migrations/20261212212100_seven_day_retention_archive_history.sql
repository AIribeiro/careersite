CREATE TABLE IF NOT EXISTS careersite_internal.analytics_retention_history_v1 (
 archive_commit text PRIMARY KEY,
 raw_archived_before timestamptz NOT NULL UNIQUE,
 archive_zip_sha256 text NOT NULL CHECK(archive_zip_sha256 ~ '^[0-9a-f]{64}$'),
 archived_rows bigint NOT NULL CHECK(archived_rows>0),
 verified_at timestamptz NOT NULL,
 deleted_at timestamptz NOT NULL
);
ALTER TABLE careersite_internal.analytics_retention_history_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON careersite_internal.analytics_retention_history_v1 FROM PUBLIC,anon,authenticated,service_role;
INSERT INTO careersite_internal.analytics_retention_history_v1(archive_commit,raw_archived_before,archive_zip_sha256,archived_rows,verified_at,deleted_at)
SELECT archive_commit,raw_archived_before,archive_zip_sha256,archived_rows,verified_at,deleted_at
FROM careersite_internal.analytics_retention_state_v1 WHERE singleton AND deleted_at IS NOT NULL
ON CONFLICT(archive_commit) DO NOTHING;
COMMENT ON TABLE careersite_internal.analytics_retention_history_v1 IS 'Owner-private append-only audit of individually verified completed historical raw analytics archive batches; never overwrite a prior archive. Latest boundary is maintained in analytics_retention_state_v1.';
DO $$
DECLARE def text;
BEGIN
  def:=pg_get_functiondef('careersite_internal.generate_retention_health_insight_v1()'::regprocedure);
  IF position('next_archive_candidates' in def)=0 THEN RAISE EXCEPTION 'Missing health report anchor'; END IF;
  def:=replace(def,'''next_archive_candidates'',(SELECT count(*) FROM public.careersite_analytics_events WHERE occurred_at<now()-interval ''30 days'')','''raw_retention_days'',7, ''next_archive_candidates'',(SELECT count(*) FROM public.careersite_analytics_events WHERE occurred_at<now()-interval ''7 days'')');
  IF position('cumulative_archived_records' in def)=0 THEN
    def:=replace(def,'''last_verified_purge'',','''cumulative_archived_records'',(SELECT coalesce(sum(archived_rows),0) FROM careersite_internal.analytics_retention_history_v1), ''verified_archive_batches'',(SELECT count(*) FROM careersite_internal.analytics_retention_history_v1), ''last_verified_purge'',');
  END IF;
  IF position('''raw_retention_days'',7' in def)=0 OR position('cumulative_archived_records' in def)=0 THEN RAISE EXCEPTION 'Seven-day health report patch failed'; END IF;
  EXECUTE def;
END $$;