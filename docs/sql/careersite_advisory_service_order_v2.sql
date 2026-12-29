-- Include the Studio in the traffic order when a different service is highlighted.
-- Aggregates stay private. The public endpoint returns only the ordered route names.
CREATE OR REPLACE FUNCTION portfolio_advisory_analytics.service_order_v2()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
with bounds as (
  select
    now() as at_time,
    (date_trunc('day', now() at time zone 'Europe/Stockholm') at time zone 'Europe/Stockholm') as today_start,
    ((date_trunc('day', now() at time zone 'Europe/Stockholm') - interval '1 day') at time zone 'Europe/Stockholm') as yesterday_start,
    (date_trunc('week', now() at time zone 'Europe/Stockholm') at time zone 'Europe/Stockholm') as week_start,
    ((date_trunc('week', now() at time zone 'Europe/Stockholm') - interval '1 week') at time zone 'Europe/Stockholm') as last_week_start,
    (date_trunc('month', now() at time zone 'Europe/Stockholm') at time zone 'Europe/Stockholm') as month_start,
    ((date_trunc('month', now() at time zone 'Europe/Stockholm') - interval '1 month') at time zone 'Europe/Stockholm') as last_month_start,
    (date_trunc('year', now() at time zone 'Europe/Stockholm') at time zone 'Europe/Stockholm') as year_start
),
services(page, original_position) as (
  values
    ('advisory-decision', 1),
    ('advisory-rollout', 2),
    ('advisory-scorecard', 3),
    ('advisory-leadership', 4),
    ('advisory-renewal', 5),
    ('advisory-market-signals', 6),
    ('work-value-loop', 7)
),
scoped as (
  select e.page, e.session_id, e.occurred_at
  from careersite_internal.overview_reporting_source_v1 e
  where e.event_name = 'page_view'
    and e.page in (select s.page from services s)
    and e.article_slug is null
    and e.content_kind is distinct from 'article'
    and not (
      lower(coalesce(e.attribution_source, '')) = 'application'
      and lower(coalesce(e.attribution_role, '')) = 'test'
    )
),
scored as (
  select
    s.page, s.original_position,
    count(distinct e.session_id) filter (where e.occurred_at >= b.at_time - interval '1 hour') as last_hour,
    count(distinct e.session_id) filter (where e.occurred_at >= b.today_start) as today,
    count(distinct e.session_id) filter (where e.occurred_at >= b.yesterday_start and e.occurred_at < b.today_start) as yesterday,
    count(distinct e.session_id) filter (where e.occurred_at >= b.week_start) as this_week,
    count(distinct e.session_id) filter (where e.occurred_at >= b.last_week_start and e.occurred_at < b.week_start) as last_week,
    count(distinct e.session_id) filter (where e.occurred_at >= b.month_start) as this_month,
    count(distinct e.session_id) filter (where e.occurred_at >= b.last_month_start and e.occurred_at < b.month_start) as last_month,
    count(distinct e.session_id) filter (where e.occurred_at >= b.year_start) as this_year,
    count(distinct e.session_id) as all_time
  from services s cross join bounds b
  left join scoped e on e.page = s.page
  group by s.page, s.original_position
)
select coalesce(
  jsonb_agg(
    page order by
      last_hour desc, today desc, yesterday desc,
      this_week desc, last_week desc,
      this_month desc, last_month desc,
      this_year desc, all_time desc,
      original_position asc
  ),
  '[]'::jsonb
)
from scored;
$function$;

CREATE OR REPLACE FUNCTION public.careersite_advisory_service_order_v2()
RETURNS jsonb LANGUAGE sql STABLE SECURITY INVOKER SET search_path = ''
AS $function$
  SELECT portfolio_advisory_analytics.service_order_v2();
$function$;
REVOKE ALL ON FUNCTION portfolio_advisory_analytics.service_order_v2() FROM PUBLIC;
REVOKE ALL ON FUNCTION public.careersite_advisory_service_order_v2() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION portfolio_advisory_analytics.service_order_v2() TO anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.careersite_advisory_service_order_v2() TO anon, authenticated, service_role;
NOTIFY pgrst, 'reload schema';
