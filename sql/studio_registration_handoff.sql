-- Short-lived, explicitly requested signup continuity. No direct table API.
create schema studio_handoff_private;
revoke all on schema studio_handoff_private from public,anon,authenticated;
grant usage on schema studio_handoff_private to anon,authenticated;
create table studio_handoff_private.pending (
 email_hash bytea not null,
 journey uuid not null,
 draft jsonb not null check(jsonb_typeof(draft)='object' and octet_length(draft::text)<=20000),
 detailed boolean not null,
 flow text not null check(flow in ('register','signin')),
 created_at timestamptz not null default now(),
 expires_at timestamptz not null default now()+interval '24 hours',
 primary key(email_hash,journey)
);
alter table studio_handoff_private.pending enable row level security;
revoke all on studio_handoff_private.pending from public,anon,authenticated;
create index studio_pending_expiry on studio_handoff_private.pending(expires_at);

create function studio_handoff_private.stage(p_email text,p_journey uuid,p_draft jsonb,p_detailed boolean,p_flow text)
returns boolean language plpgsql security definer set search_path='' as $$
declare h bytea;
begin
 if p_email is null or length(p_email)>254 or p_email !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'
 or p_journey is null or p_detailed is null or p_flow is null or p_flow not in ('register','signin')
 or p_draft is null or jsonb_typeof(p_draft)<>'object' or octet_length(p_draft::text)>20000
 or p_draft->'example' is distinct from 'false'::jsonb
 or jsonb_typeof(p_draft->'project') is distinct from 'string'
 or jsonb_typeof(p_draft->'outcome') is distinct from 'string'
 or length(btrim(p_draft->>'project')) not between 1 and 150
 or length(btrim(p_draft->>'outcome')) not between 1 and 6000 then
    raise exception 'Invalid temporary draft';
 end if;
 h:=sha256(convert_to(lower(btrim(p_email)),'UTF8'));
 -- Serial cap bounds abusive anonymous writes. Retry cannot overwrite another journey.
 perform pg_advisory_xact_lock(48622031);
 delete from studio_handoff_private.pending where expires_at<=now();
 if exists(select 1 from studio_handoff_private.pending where email_hash=h and journey=p_journey) then
    update studio_handoff_private.pending set draft=p_draft,detailed=p_detailed,flow=p_flow
    where email_hash=h and journey=p_journey;
    return true;
 end if;
 if (select count(*) from studio_handoff_private.pending)>=128
 or (select count(*) from studio_handoff_private.pending where email_hash=h)>=3 then
    return false;
 end if;
 insert into studio_handoff_private.pending(email_hash,journey,draft,detailed,flow)
 values(h,p_journey,p_draft,p_detailed,p_flow);
 return true;
end $$;
create function studio_handoff_private.mine(p_action text,p_journey uuid default null)
returns jsonb language plpgsql security definer set search_path='' as $$
declare h bytea; answer jsonb;
begin
 if not portfolio_reader_private.can_read_methodology() then raise exception 'Verified Reader required'; end if;
 select sha256(convert_to(lower(btrim(u.email)),'UTF8')) into h
 from auth.users u where u.id=auth.uid() and u.email_confirmed_at is not null and u.deleted_at is null;
 if h is null then raise exception 'Verified Reader required'; end if;
 if p_action='list' then
   select coalesce(jsonb_agg(jsonb_build_object('journey',journey,'project',draft->>'project','created_at',created_at,'flow',flow) order by created_at desc),'[]'::jsonb)
   into answer from studio_handoff_private.pending where email_hash=h and expires_at>now();
 elsif p_action='load' then
   select jsonb_build_object('journey',journey,'draft',draft,'detailed',detailed,'flow',flow)
   into answer from studio_handoff_private.pending where email_hash=h and journey=p_journey and expires_at>now();
 elsif p_action='discard' then
   delete from studio_handoff_private.pending where email_hash=h and journey=p_journey;
   answer:='true'::jsonb;
 else raise exception 'Unsupported action';
 end if;
 return answer;
end $$;
revoke all on function studio_handoff_private.stage(text,uuid,jsonb,boolean,text) from public,anon,authenticated;
revoke all on function studio_handoff_private.mine(text,uuid) from public,anon,authenticated;
grant execute on function studio_handoff_private.stage(text,uuid,jsonb,boolean,text) to anon,authenticated;
grant execute on function studio_handoff_private.mine(text,uuid) to authenticated;
create function public.studio_stage_draft_v1(p_email text,p_journey uuid,p_draft jsonb,p_detailed boolean,p_flow text)
returns boolean language sql security invoker set search_path='' as $$
 select studio_handoff_private.stage(p_email,p_journey,p_draft,p_detailed,p_flow)
$$;
create function public.studio_my_drafts_v1(p_action text,p_journey uuid default null)
returns jsonb language sql security invoker set search_path='' as $$
 select studio_handoff_private.mine(p_action,p_journey)
$$;
revoke all on function public.studio_stage_draft_v1(text,uuid,jsonb,boolean,text) from public,anon,authenticated;
revoke all on function public.studio_my_drafts_v1(text,uuid) from public,anon,authenticated;
grant execute on function public.studio_stage_draft_v1(text,uuid,jsonb,boolean,text) to anon,authenticated;
grant execute on function public.studio_my_drafts_v1(text,uuid) to authenticated;
select cron.schedule('studio-expire-registration-drafts','15 * * * *',
 'delete from studio_handoff_private.pending where expires_at<=now()');
