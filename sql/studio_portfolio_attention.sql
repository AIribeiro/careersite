-- Bounded, read-only portfolio attention. Existing RLS is authoritative.
create function public.studio_portfolio_attention_v1()
returns table(assessment_id uuid,attention text,blocked_actions bigint,overdue_actions bigint,review_due boolean)
language sql stable security invoker set search_path=''
as $$
with recent as (
 select a.id,a.revision,a.updated_at
 from public.portfolio_work_value_assessments a
 where a.user_id=(select auth.uid())
 order by a.updated_at desc limit 100
), summary as (
 select a.id,a.revision,p.source_revision,p.assessment_id as plan_id,
 coalesce(t.blocked,0) as blocked,coalesce(t.overdue,0) as overdue,
 coalesce(m.missing,0) as missing,coalesce(m.total,0) as measure_count,
 coalesce(x.failed,0) as failed,
 case when pg_input_is_valid(p.plan->'reviews'->-1->>'next_review','date')
 and (p.plan->'reviews'->-1->>'next_review') ~ '^\d{4}-\d{2}-\d{2}$'
 then (p.plan->'reviews'->-1->>'next_review')::date<=current_date else false end as due,
 a.updated_at
 from recent a
 left join public.portfolio_work_value_plans p on p.assessment_id=a.id and p.user_id=(select auth.uid())
 left join lateral (
  select count(*) filter(where j->>'status'='Blocked') as blocked,
  count(*) filter(where j->>'status'<>'Completed' and case when pg_input_is_valid(j->>'due','date') and (j->>'due') ~ '^\d{4}-\d{2}-\d{2}$' then (j->>'due')::date<current_date else false end) as overdue
  from jsonb_array_elements(case when jsonb_typeof(p.plan->'tasks')='array' then p.plan->'tasks' else '[]'::jsonb end) j
 ) t on true
 left join lateral (
  select count(*) as total,count(*) filter(where j->>'baseline' is null or coalesce(j->>'baseline_source','')='' or coalesce(j->>'baseline_window','')='') as missing
  from jsonb_array_elements(case when jsonb_typeof(p.plan->'measures')='array' then p.plan->'measures' else '[]'::jsonb end) j
 ) m on true
 left join lateral (
  select count(*) filter(where j->>'result'='Below threshold') as failed
  from jsonb_array_elements(case when jsonb_typeof(p.plan->'tests')='array' then p.plan->'tests' else '[]'::jsonb end) j
 ) x on true
)
select s.id,
 case when s.plan_id is null then 'Create improvement plan'
 when s.source_revision<>s.revision then 'Reconcile assessment revision'
 when s.blocked>0 then 'Resolve blocked action'
 when s.failed>0 then 'Review below-threshold test'
 when s.overdue>0 then 'Review overdue action'
 when s.due then 'Review due'
 when s.measure_count=0 or s.missing>0 then 'Establish baseline'
 else 'Review next activity' end,
 s.blocked,s.overdue,s.due
from summary s order by s.updated_at desc
$$;
revoke all on function public.studio_portfolio_attention_v1() from public,anon,authenticated;
grant execute on function public.studio_portfolio_attention_v1() to authenticated;
