create table public.portfolio_work_value_plans (
 assessment_id uuid primary key references public.portfolio_work_value_assessments(id) on delete cascade,
 user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
 source_revision bigint not null check(source_revision>0),
 revision bigint not null default 1 check(revision>0),
 plan jsonb not null check(jsonb_typeof(plan)='object' and (plan->>'version') is not distinct from '1.0' and octet_length(plan::text)<=131072),
 created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create index wvl_plans_owner on public.portfolio_work_value_plans(user_id);
alter table public.portfolio_work_value_plans enable row level security;
revoke all on public.portfolio_work_value_plans from public,anon,authenticated;
grant select,delete on public.portfolio_work_value_plans to authenticated;
grant insert(assessment_id,source_revision,plan) on public.portfolio_work_value_plans to authenticated;
grant update(plan) on public.portfolio_work_value_plans to authenticated;
create policy wvl_plan_own on public.portfolio_work_value_plans for all to authenticated
using (user_id=(select auth.uid()) and (select portfolio_reader_private.can_read_methodology()) and exists(select 1 from public.portfolio_work_value_assessments a where a.id=assessment_id and a.user_id=(select auth.uid())))
with check (user_id=(select auth.uid()) and (select portfolio_reader_private.can_read_methodology()) and exists(select 1 from public.portfolio_work_value_assessments a where a.id=assessment_id and a.user_id=(select auth.uid()) and a.revision>=source_revision));
create function portfolio_reader_private.wvl_plan_revision() returns trigger language plpgsql set search_path='' as $$
begin
 if tg_op='INSERT' then
   new.revision:=1; new.created_at:=now();
 else
   if new.assessment_id<>old.assessment_id or new.user_id<>old.user_id then raise exception 'Plan identity cannot change'; end if;
   new.revision:=old.revision+1; new.created_at:=old.created_at;
 end if;
 new.updated_at:=now();
 return new;
end $$;
revoke all on function portfolio_reader_private.wvl_plan_revision() from public,anon,authenticated;
create trigger wvl_plan_revision before insert or update on public.portfolio_work_value_plans for each row execute function portfolio_reader_private.wvl_plan_revision();