-- Currency metadata only; no calculation, authorization or historical record changes.
do $migration$
declare d text; original text;
begin
 original:=pg_get_functiondef('portfolio_reader_private.wvl_compute(jsonb)'::regprocedure);
 d:=replace(original,'declare
','declare
 assessment_currency text:=coalesce(p_state->>''currency'',''SEK'');
');
 if d=original then raise exception 'Unexpected engine declaration';end if;
 d:=replace(d,'begin
 if jsonb_typeof(p_state)', 'begin
 if assessment_currency not in (''SEK'',''EUR'',''USD'',''GBP'',''NOK'',''DKK'',''CHF'',''PLN'',''CAD'',''AUD'',''JPY'',''CNY'',''INR'',''BRL'',''AED'',''SGD'',''NZD'',''ZAR'',''MXN'',''KRW'') or (p_state ? ''currency'' and jsonb_typeof(p_state->''currency'') is distinct from ''string'') then raise exception ''Invalid assessment currency'' using errcode=''22023''; end if;
 if jsonb_typeof(p_state)');
 if position('Invalid assessment currency' in d)=0 then raise exception 'Unexpected engine body';end if;
 d:=replace(d,'''note'',''SEK; modeled','''note'',assessment_currency||''; modeled');
 d:=replace(d,''' SEK modeled',''' ''||assessment_currency||'' modeled');
 d:=replace(d,''' SEK/month before',''' ''||assessment_currency||''/month before');
 d:=replace(d,'''engine_version'',''1.1.1'',''example''','''engine_version'',''1.1.1'',''currency'',assessment_currency,''example''');
 if position('''currency'',assessment_currency' in d)=0 or position(''' SEK modeled' in d)>0 or position(''' SEK/month before' in d)>0 or position('''note'',''SEK; modeled' in d)>0 then raise exception 'Unexpected currency output';end if;
 execute d;
end $migration$;
alter table public.portfolio_work_value_assessments add constraint wvl_assessment_currency_valid
check (not (assessment ? 'currency') or (jsonb_typeof(assessment->'currency')='string' and assessment->>'currency' in ('SEK','EUR','USD','GBP','NOK','DKK','CHF','PLN','CAD','AUD','JPY','CNY','INR','BRL','AED','SGD','NZD','ZAR','MXN','KRW'))) not valid;
alter table public.portfolio_work_value_plans add constraint wvl_plan_currency_valid
check (not (plan ? 'currency') or (jsonb_typeof(plan->'currency')='string' and plan->>'currency' in ('SEK','EUR','USD','GBP','NOK','DKK','CHF','PLN','CAD','AUD','JPY','CNY','INR','BRL','AED','SGD','NZD','ZAR','MXN','KRW'))) not valid;
-- Saved currency is immutable; old missing values mean SEK. No records are rewritten.
create function portfolio_reader_private.wvl_currency_immutable() returns trigger
language plpgsql security invoker set search_path='' as $$
begin
 if tg_table_name='portfolio_work_value_assessments' then
  if coalesce(old.assessment->>'currency','SEK') is distinct from coalesce(new.assessment->>'currency','SEK') then raise exception 'Start a new assessment to change currency' using errcode='22023';end if;
 elsif tg_table_name='portfolio_work_value_plans' then
  if coalesce(old.plan->>'currency','SEK') is distinct from coalesce(new.plan->>'currency','SEK') then raise exception 'Plan currency cannot change' using errcode='22023';end if;
 end if;
 return new;
end $$;
revoke all on function portfolio_reader_private.wvl_currency_immutable() from public,anon,authenticated;
create trigger wvl_assessment_currency_immutable before update on public.portfolio_work_value_assessments for each row execute function portfolio_reader_private.wvl_currency_immutable();
create trigger wvl_plan_currency_immutable before update on public.portfolio_work_value_plans for each row execute function portfolio_reader_private.wvl_currency_immutable();
