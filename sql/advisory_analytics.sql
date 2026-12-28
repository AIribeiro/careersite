-- Only event categories and timestamps. No member IDs, URLs or document content.
create schema if not exists portfolio_advisory_analytics;
revoke all on schema portfolio_advisory_analytics from public, anon, authenticated;
grant usage on schema portfolio_advisory_analytics to anon, authenticated;

create table portfolio_advisory_analytics.activity (
  occurred_at timestamptz not null default now(),
  kind text not null check (kind in ('open','preview','full')),
  item text not null
);
alter table portfolio_advisory_analytics.activity enable row level security;
revoke all on portfolio_advisory_analytics.activity from public, anon, authenticated;
create index advisory_activity_time on portfolio_advisory_analytics.activity(occurred_at);

create function portfolio_advisory_analytics.record(p_kind text, p_item text)
returns void language plpgsql security definer set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if p_kind is null or p_item is null then raise exception 'Missing event'; end if;
  if uid is not null and exists (select 1 from auth.users u where u.id=uid
      and lower(u.email)='jair.ribeiro@outlook.it') then return; end if;
  if p_kind='preview' and p_item in ('market-executive','market-jobseeker','market-demo')
     or p_kind='full' and p_item='studio-guide' then
    null; -- Public PDFs
  elsif uid is not null and p_kind='full' and p_item in ('studio-map','studio-report') then
    null; -- Reader account
  elsif uid is not null and exists (select 1 from public.portfolio_advisory_profiles a
      where a.user_id=uid and a.account_status='active') and (
        (p_kind='open' and p_item in ('overview','requests','messages','scorecard','decision',
                                    'rollout','workshop','renewal','market-signals','account'))
        or (p_kind='full' and p_item in ('scorecard','decision','rollout','workshop','market-archive'))
      ) then
    null;
  else
    raise exception 'Unsupported advisory event' using errcode='22023';
  end if;
  insert into portfolio_advisory_analytics.activity(kind,item) values(p_kind,p_item);
end $$;

create function portfolio_advisory_analytics.report(p_token text, p_window text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  v_since timestamptz;
  v_until timestamptz := now();
  v_reset timestamptz;
  v_result jsonb;
begin
  if p_token is distinct from 'public-readonly-v1' then raise exception 'Invalid token'; end if;
  if p_window is null or p_window not in ('last_hour','today','yesterday','this_week','last_week',
      'this_month','last_month','this_year','all') then raise exception 'Unsupported period'; end if;
  SELECT c.reset_at INTO v_reset
    FROM public.careersite_analytics_admin_config c WHERE c.singleton = true;
  CASE p_window
    WHEN 'last_hour' THEN
      v_since := now() - interval '1 hour';
    WHEN 'today' THEN
      v_since := date_trunc('day', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'yesterday' THEN
      v_until := date_trunc('day', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
      v_since := ((v_until AT TIME ZONE 'Europe/Stockholm') - interval '1 day') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'this_week' THEN
      v_since := date_trunc('week', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'last_week' THEN
      v_until := date_trunc('week', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
      v_since := ((v_until AT TIME ZONE 'Europe/Stockholm') - interval '1 week') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'this_month' THEN
      v_since := date_trunc('month', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'last_month' THEN
      v_until := date_trunc('month', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
      v_since := ((v_until AT TIME ZONE 'Europe/Stockholm') - interval '1 month') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'this_year' THEN
      v_since := date_trunc('year', now() AT TIME ZONE 'Europe/Stockholm') AT TIME ZONE 'Europe/Stockholm';
    WHEN 'all' THEN
      v_since := '-infinity'::timestamptz;
  END CASE;
  v_since := greatest(v_since,coalesce(v_reset,v_since));

  -- Reuse existing authenticated download events without writing a second copy.
  with excluded as (
    select id from auth.users where lower(email)='jair.ribeiro@outlook.it'
  ), events as (
    select kind,item from portfolio_advisory_analytics.activity
      where occurred_at>=v_since and occurred_at<v_until
    union all
    select 'full', case when event='pdf_decision' then 'market-brief'
                        when lens='jobseeker' then 'market-jobseeker'
                        when lens in ('executive','all') then 'market-executive'
                        else 'market-other' end
      from public.portfolio_market_signal_member_events e
      where event in ('pdf_review','pdf_decision') and created_at>=v_since and created_at<v_until
        and not exists (select from excluded x where x.id=e.user_id)
    union all
    select 'full','renewal' from public.portfolio_advisory_renewal_events e
      where event='pdf_download' and not synthetic and recorded_at>=v_since and recorded_at<v_until
        and not exists (select from excluded x where x.id=e.user_id)
  ), counts as (
    select kind,item,count(*) as n from events group by kind,item
  )
  select jsonb_build_object('activity',coalesce(jsonb_agg(to_jsonb(counts) order by n desc,item,kind),'[]'::jsonb))
    into v_result from counts;
  return v_result;
end $$;

create function public.careersite_advisory_record_v1(p_kind text,p_item text)
returns void language sql security invoker set search_path = '' as $$
  select portfolio_advisory_analytics.record(p_kind,p_item);
$$;
create function public.careersite_advisory_report_v1(p_token text,p_window text)
returns jsonb language sql stable security invoker set search_path = '' as $$
  select portfolio_advisory_analytics.report(p_token,p_window);
$$;
revoke all on function portfolio_advisory_analytics.record(text,text),portfolio_advisory_analytics.report(text,text),
  public.careersite_advisory_record_v1(text,text),public.careersite_advisory_report_v1(text,text) from public;
grant execute on function portfolio_advisory_analytics.record(text,text),portfolio_advisory_analytics.report(text,text),
  public.careersite_advisory_record_v1(text,text),public.careersite_advisory_report_v1(text,text) to anon,authenticated;
notify pgrst,'reload schema';
