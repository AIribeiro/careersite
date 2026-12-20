
CREATE SCHEMA portfolio_handbook_analytics;
REVOKE ALL ON SCHEMA portfolio_handbook_analytics FROM PUBLIC;
GRANT USAGE ON SCHEMA portfolio_handbook_analytics TO anon, authenticated;
CREATE TABLE portfolio_handbook_analytics.preview_deliveries (
    volume text NOT NULL CHECK (volume IN ('manufacturing','retail','finance','services','public-services')),
    delivered_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX handbook_preview_deliveries_at_idx ON portfolio_handbook_analytics.preview_deliveries(delivered_at,volume);
ALTER TABLE portfolio_handbook_analytics.preview_deliveries ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON portfolio_handbook_analytics.preview_deliveries FROM PUBLIC, anon, authenticated;
GRANT INSERT(volume) ON portfolio_handbook_analytics.preview_deliveries TO anon,authenticated;
CREATE POLICY preview_delivery_insert ON portfolio_handbook_analytics.preview_deliveries FOR INSERT TO anon,authenticated
  WITH CHECK (volume IN ('manufacturing','retail','finance','services','public-services'));
CREATE TABLE portfolio_handbook_analytics.coverage (
    started_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
ALTER TABLE portfolio_handbook_analytics.coverage ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON portfolio_handbook_analytics.coverage FROM PUBLIC, anon, authenticated;
INSERT INTO portfolio_handbook_analytics.coverage DEFAULT VALUES;

-- Only fixed public volume names are accepted; timestamps are server-generated.
CREATE FUNCTION public.careersite_handbook_preview_record_v1(p_volume text)
RETURNS void LANGUAGE sql SECURITY INVOKER SET search_path = '' AS $$
  INSERT INTO portfolio_handbook_analytics.preview_deliveries(volume) VALUES (p_volume);
$$;
REVOKE ALL ON FUNCTION public.careersite_handbook_preview_record_v1(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.careersite_handbook_preview_record_v1(text) TO anon,authenticated;

-- The private routine returns aggregate counts only. No reader identifiers,
-- individual timestamps, raw download records or PDF contents are returned.
CREATE FUNCTION portfolio_handbook_analytics.report(p_token text, p_window text)
RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = '' AS $$
DECLARE
  v_today date := (now() AT TIME ZONE 'Europe/Stockholm')::date;
  v_since timestamptz;
  v_until timestamptz;
  v_start date;
  v_end date;
  v_coverage timestamptz;
  v_volumes jsonb;
BEGIN
  IF p_token IS DISTINCT FROM 'public-readonly-v1' THEN
    RAISE EXCEPTION 'invalid analytics access code' USING ERRCODE='28000';
  END IF;
  IF p_window IS NULL OR p_window NOT IN ('last_hour','today','yesterday','this_week','last_week','this_month','last_month','this_year','all') THEN
    RAISE EXCEPTION 'unsupported period' USING ERRCODE='22023';
  END IF;
  IF p_window = 'last_hour' THEN
    v_since := now()-interval '1 hour'; v_until := now();
  ELSIF p_window = 'all' THEN
    v_since := '-infinity'::timestamptz; v_until := now();
  ELSE
    v_start := CASE p_window
      WHEN 'today' THEN v_today
      WHEN 'yesterday' THEN v_today-1
      WHEN 'this_week' THEN date_trunc('week',v_today::timestamp)::date
      WHEN 'last_week' THEN (date_trunc('week',v_today::timestamp)-interval '1 week')::date
      WHEN 'this_month' THEN date_trunc('month',v_today::timestamp)::date
      WHEN 'last_month' THEN (date_trunc('month',v_today::timestamp)-interval '1 month')::date
      WHEN 'this_year' THEN date_trunc('year',v_today::timestamp)::date END;
    v_end := CASE p_window
      WHEN 'yesterday' THEN v_today
      WHEN 'last_week' THEN date_trunc('week',v_today::timestamp)::date
      WHEN 'last_month' THEN date_trunc('month',v_today::timestamp)::date
      ELSE v_today+1 END;
    v_since := v_start::timestamp AT TIME ZONE 'Europe/Stockholm';
    v_until := least(now(),v_end::timestamp AT TIME ZONE 'Europe/Stockholm');
  END IF;
  SELECT min(started_at) INTO v_coverage FROM portfolio_handbook_analytics.coverage;
  WITH volumes(volume,ord) AS (
    VALUES ('manufacturing',1),('retail',2),('finance',3),('services',4),('public-services',5)
  ), previews AS (
    SELECT volume,count(*) FILTER (WHERE delivered_at>=v_since AND delivered_at<v_until) AS period_count,
           count(*) AS lifetime_count
    FROM portfolio_handbook_analytics.preview_deliveries
    GROUP BY volume
  ), fulls AS (
    SELECT substring(article_slug FROM 10) AS volume,
      count(*) FILTER (WHERE downloaded_at>=v_since AND downloaded_at<v_until) AS period_count,
      count(*) AS lifetime_count
    FROM public.portfolio_reader_downloads
    WHERE source='handbook_download'
      AND article_slug IN ('handbook-manufacturing','handbook-retail','handbook-finance','handbook-services','handbook-public-services')
    GROUP BY 1
  )
  SELECT jsonb_agg(jsonb_build_object('volume',v.volume,
      'preview',CASE WHEN v_until>v_coverage THEN coalesce(p.period_count,0) ELSE NULL END,
      'preview_lifetime',coalesce(p.lifetime_count,0),
      'full',coalesce(f.period_count,0),'full_lifetime',coalesce(f.lifetime_count,0)) ORDER BY v.ord)
    INTO v_volumes FROM volumes v
    LEFT JOIN previews p USING(volume) LEFT JOIN fulls f USING(volume);
  RETURN jsonb_build_object('volumes',v_volumes,'preview_tracking_since',v_coverage,
                            'preview_partial_period',v_since<v_coverage AND v_until>v_coverage);
END;
$$;
REVOKE ALL ON FUNCTION portfolio_handbook_analytics.report(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION portfolio_handbook_analytics.report(text,text) TO anon,authenticated;
CREATE FUNCTION public.careersite_handbook_download_report_v1(p_token text,p_window text DEFAULT 'today')
RETURNS jsonb LANGUAGE sql STABLE SECURITY INVOKER SET search_path = '' AS $$
  SELECT portfolio_handbook_analytics.report(p_token,p_window);
$$;
REVOKE ALL ON FUNCTION public.careersite_handbook_download_report_v1(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.careersite_handbook_download_report_v1(text,text) TO anon,authenticated;

-- Preserve aggregate full-download history independently of reader accounts.
CREATE TABLE portfolio_handbook_analytics.full_deliveries (
  volume text NOT NULL CHECK (volume IN ('manufacturing','retail','finance','services','public-services')),
  delivered_at timestamptz NOT NULL
);
ALTER TABLE portfolio_handbook_analytics.full_deliveries ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON portfolio_handbook_analytics.full_deliveries FROM PUBLIC, anon, authenticated;
CREATE INDEX handbook_full_deliveries_at_idx ON portfolio_handbook_analytics.full_deliveries(delivered_at,volume);
LOCK TABLE public.portfolio_reader_downloads IN SHARE ROW EXCLUSIVE MODE;
INSERT INTO portfolio_handbook_analytics.full_deliveries(volume,delivered_at)
SELECT substring(article_slug FROM 10),downloaded_at
FROM public.portfolio_reader_downloads
WHERE source='handbook_download' AND downloaded_at IS NOT NULL
AND article_slug IN ('handbook-manufacturing','handbook-retail','handbook-finance','handbook-services','handbook-public-services');

CREATE FUNCTION portfolio_handbook_analytics.capture_full_delivery()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
BEGIN
  IF NEW.source='handbook_download' AND NEW.article_slug IN
    ('handbook-manufacturing','handbook-retail','handbook-finance','handbook-services','handbook-public-services')
    AND NEW.downloaded_at IS NOT NULL THEN
    INSERT INTO portfolio_handbook_analytics.full_deliveries(volume,delivered_at)
    VALUES(substring(NEW.article_slug FROM 10),NEW.downloaded_at);
  END IF;
  RETURN NEW;
END;
$$;
REVOKE ALL ON FUNCTION portfolio_handbook_analytics.capture_full_delivery() FROM PUBLIC,anon,authenticated;
CREATE TRIGGER capture_executive_handbook_delivery
AFTER INSERT ON public.portfolio_reader_downloads
FOR EACH ROW WHEN (NEW.source='handbook_download')
EXECUTE FUNCTION portfolio_handbook_analytics.capture_full_delivery();

CREATE OR REPLACE FUNCTION portfolio_handbook_analytics.report(p_token text, p_window text)
RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = '' AS $$
DECLARE
  v_today date := (now() AT TIME ZONE 'Europe/Stockholm')::date;
  v_since timestamptz;
  v_until timestamptz;
  v_start date;
  v_end date;
  v_coverage timestamptz;
  v_volumes jsonb;
BEGIN
  IF p_token IS DISTINCT FROM 'public-readonly-v1' THEN
    RAISE EXCEPTION 'invalid analytics access code' USING ERRCODE='28000';
  END IF;
  IF p_window IS NULL OR p_window NOT IN ('last_hour','today','yesterday','this_week','last_week','this_month','last_month','this_year','all') THEN
    RAISE EXCEPTION 'unsupported period' USING ERRCODE='22023';
  END IF;
  IF p_window = 'last_hour' THEN
    v_since := now()-interval '1 hour'; v_until := now();
  ELSIF p_window = 'all' THEN
    v_since := '-infinity'::timestamptz; v_until := now();
  ELSE
    v_start := CASE p_window
      WHEN 'today' THEN v_today
      WHEN 'yesterday' THEN v_today-1
      WHEN 'this_week' THEN date_trunc('week',v_today::timestamp)::date
      WHEN 'last_week' THEN (date_trunc('week',v_today::timestamp)-interval '1 week')::date
      WHEN 'this_month' THEN date_trunc('month',v_today::timestamp)::date
      WHEN 'last_month' THEN (date_trunc('month',v_today::timestamp)-interval '1 month')::date
      WHEN 'this_year' THEN date_trunc('year',v_today::timestamp)::date END;
    v_end := CASE p_window
      WHEN 'yesterday' THEN v_today
      WHEN 'last_week' THEN date_trunc('week',v_today::timestamp)::date
      WHEN 'last_month' THEN date_trunc('month',v_today::timestamp)::date
      ELSE v_today+1 END;
    v_since := v_start::timestamp AT TIME ZONE 'Europe/Stockholm';
    v_until := least(now(),v_end::timestamp AT TIME ZONE 'Europe/Stockholm');
  END IF;
  SELECT min(started_at) INTO v_coverage FROM portfolio_handbook_analytics.coverage;
  WITH volumes(volume,ord) AS (
    VALUES ('manufacturing',1),('retail',2),('finance',3),('services',4),('public-services',5)
  ), previews AS (
    SELECT volume,count(*) FILTER (WHERE delivered_at>=v_since AND delivered_at<v_until) AS period_count,
           count(*) AS lifetime_count
    FROM portfolio_handbook_analytics.preview_deliveries
    GROUP BY volume
  ), fulls AS (
    SELECT volume,
      count(*) FILTER (WHERE delivered_at>=v_since AND delivered_at<v_until) AS period_count,
      count(*) AS lifetime_count
    FROM portfolio_handbook_analytics.full_deliveries
    GROUP BY volume
  )
  SELECT jsonb_agg(jsonb_build_object('volume',v.volume,
      'preview',CASE WHEN v_until>v_coverage THEN coalesce(p.period_count,0) ELSE NULL END,
      'preview_lifetime',coalesce(p.lifetime_count,0),
      'full',coalesce(f.period_count,0),'full_lifetime',coalesce(f.lifetime_count,0)) ORDER BY v.ord)
    INTO v_volumes FROM volumes v
    LEFT JOIN previews p USING(volume) LEFT JOIN fulls f USING(volume);
  RETURN jsonb_build_object('volumes',v_volumes,'preview_tracking_since',v_coverage,
                            'preview_partial_period',v_since<v_coverage AND v_until>v_coverage);
END;
$$;
