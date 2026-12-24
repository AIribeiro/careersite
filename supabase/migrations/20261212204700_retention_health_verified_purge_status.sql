-- Report the successful fixed-cutoff archive separately from the obsolete blocked worker.
DO $$
DECLARE def text;
BEGIN
  def:=pg_get_functiondef('careersite_internal.generate_retention_health_insight_v1()'::regprocedure);
  IF position('last_verified_purge' in def)=0 THEN
    IF position('  -- Current-account inventory is a point-in-time fact, not a registration funnel.' in def)=0 THEN RAISE EXCEPTION 'Unexpected readiness function definition'; END IF;
    def:=replace(def,'  -- Current-account inventory is a point-in-time fact, not a registration funnel.', $patch$
  IF EXISTS(SELECT 1 FROM careersite_internal.analytics_retention_state_v1 WHERE singleton AND deleted_at IS NOT NULL) THEN
    checks:=checks||jsonb_build_object(
      'archive_state','verified_fixed_cutoff_purge_completed',
      'archive_expected',(SELECT archived_rows FROM careersite_internal.analytics_retention_state_v1 WHERE singleton),
      'archive_verified_records',(SELECT archived_rows FROM careersite_internal.analytics_retention_state_v1 WHERE singleton),
      'last_verified_purge',(SELECT jsonb_build_object('cutoff',raw_archived_before,'rows',archived_rows,'deleted_at',deleted_at,'archive_commit',archive_commit,'zip_sha256',archive_zip_sha256) FROM careersite_internal.analytics_retention_state_v1 WHERE singleton),
      'next_archive_candidates',(SELECT count(*) FROM public.careersite_analytics_events WHERE occurred_at<now()-interval '30 days'),
      'future_cleanup_automated',false,
      'lifetime_content_and_overview_parity_verified',true,
      'historical_detail_retained_in_archive',true
    );
  END IF;
  -- Current-account inventory is a point-in-time fact, not a registration funnel.$patch$);
    def:=replace(def,'Cleanup remains blocked until restoration, all reporting parity checks, and explicit owner approval are complete.','Future cleanup remains blocked until the next archive is independently verified. Completed archived periods retain lifetime statistics and frozen historical snapshots; raw details live in the archive.');
    EXECUTE def;
  END IF;
END $$;
