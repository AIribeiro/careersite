-- Separate, anonymous product feedback. No user/account/assessment linkage.
create table public.portfolio_studio_feedback (
 id uuid primary key,
 touchpoint text not null check (touchpoint in ('advisory','overview','assessment','case','handbook','access','workspace','guidance','evidence','design','tests','results','value','documents','workbench')),
 audience text not null check (audience in ('public','member')),
 rating text not null check (rating in ('Yes','Partly','No')),
 topic text not null default '' check (topic in ('','Clarity of guidance','Navigation / finding my way','Registration / access','Relevance to my business','Process redesign','Testing / evidence','Value measurement','Missing capability','Technical issue','Other')),
 comment text not null default '' check (char_length(comment)<=500),
 owner_status text not null default 'new' check(owner_status in ('new','reviewed','planned','resolved','not pursuing')),
 owner_note text not null default '' check(char_length(owner_note)<=500),
 created_at timestamptz not null default now(),
 reviewed_at timestamptz
);
create index portfolio_studio_feedback_created_idx on public.portfolio_studio_feedback(created_at desc);
alter table public.portfolio_studio_feedback enable row level security;
revoke all on public.portfolio_studio_feedback from public,anon,authenticated;
grant insert(id,touchpoint,audience,rating,topic,comment) on public.portfolio_studio_feedback to anon,authenticated;
grant select on public.portfolio_studio_feedback to authenticated;
grant update(owner_status,owner_note) on public.portfolio_studio_feedback to authenticated;
create policy studio_feedback_submit on public.portfolio_studio_feedback for insert to anon,authenticated
with check (owner_status='new' and owner_note='' and reviewed_at is null);
create policy studio_feedback_owner_read on public.portfolio_studio_feedback for select to authenticated
using ((select auth.uid()) is not null and lower(coalesce((select auth.jwt()->>'email'),''))='jair.ribeiro@outlook.it');
create policy studio_feedback_owner_review on public.portfolio_studio_feedback for update to authenticated
using ((select auth.uid()) is not null and lower(coalesce((select auth.jwt()->>'email'),''))='jair.ribeiro@outlook.it')
with check ((select auth.uid()) is not null and lower(coalesce((select auth.jwt()->>'email'),''))='jair.ribeiro@outlook.it');

-- Bounded anonymous writes; a private trigger cannot be called via REST.
create schema studio_feedback_private;
revoke all on schema studio_feedback_private from public,anon,authenticated;
create function studio_feedback_private.guard_insert() returns trigger
language plpgsql security definer set search_path='' as $$
begin
 perform pg_catalog.pg_advisory_xact_lock(827341290);
 if (select count(*) from public.portfolio_studio_feedback where created_at>now()-interval '1 hour')>=300
 or (select count(*) from public.portfolio_studio_feedback)>=10000 then
   raise exception 'Feedback capacity temporarily reached' using errcode='P0001';
 end if;
 return new;
end $$;
revoke all on function studio_feedback_private.guard_insert() from public,anon,authenticated;
create trigger studio_feedback_insert_guard before insert on public.portfolio_studio_feedback for each row execute function studio_feedback_private.guard_insert();
create function studio_feedback_private.review_stamp() returns trigger language plpgsql set search_path='' as $$
begin new.reviewed_at=clock_timestamp(); return new; end $$;
revoke all on function studio_feedback_private.review_stamp() from public,anon,authenticated;
create trigger studio_feedback_review_stamp before update on public.portfolio_studio_feedback for each row execute function studio_feedback_private.review_stamp();
-- Retain feedback for 180 days; the existing pg_cron extension is already enabled.
select cron.schedule('studio-feedback-retention','25 3 * * *',$job$delete from public.portfolio_studio_feedback where created_at<now()-interval '180 days'$job$);
