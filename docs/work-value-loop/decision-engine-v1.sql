create table public.portfolio_work_value_knowledge (
 code text primary key, title text not null, terms text[] not null,
 recommendation text not null, evidence_needed text not null, suggested_owner text not null,
 stage text not null, version text not null default '1.0'
);
alter table public.portfolio_work_value_knowledge enable row level security;
revoke all on public.portfolio_work_value_knowledge from public, anon, authenticated;
grant select on public.portfolio_work_value_knowledge to authenticated;
create policy wvl_knowledge_reader on public.portfolio_work_value_knowledge for select to authenticated using ((select portfolio_reader_private.can_read_methodology()));
insert into public.portfolio_work_value_knowledge(code,title,terms,recommendation,evidence_needed,suggested_owner,stage) values
('K01','Duplicate transcription',array['duplicate entry','duplicate transcription','duplicate spreadsheet','rekey','manual copying','repeated entry','double entry'],'Evaluate a single authoritative record and deterministic transfer before AI. Preserve required controls.','Frequency, handling time, errors, reporting dependency and control-owner approval.','Process owner / data steward','Diagnose'),
('K02','Incomplete incoming evidence',array['incomplete uploads','missing evidence','incomplete submissions','missing documents','required documents','incomplete records'],'Standardize required fields and evidence; test validation rules and an exception route.','Return reasons, first-pass completeness, false rejection and exception samples.','Process owner / data steward','Diagnose'),
('K03','Queues and waiting',array['waiting time','approval delay','queue','backlog','handoff','lead time'],'Measure touch time separately from waiting; review queue capacity and handoffs before automating.','Time-stamped cases, queue age, arrival and completion rates.','Process owner','Diagnose'),
('K04','Deterministic eligibility',array['eligibility','contract check','serial number','coverage','policy lookup','deterministic lookup'],'Compare a governed rules-based alternative before probabilistic AI; preserve authorized exception decisions.','Rule coverage, source freshness and exception tests.','Control owner / data steward','Reconstruct'),
('K05','AI-assisted drafting and classification',array['classification','draft summary','summary drafting','draft text','draft evidence','claim summary','summarization'],'Test AI suggestions against a simpler alternative; keep human verification and source traceability.','Matched test cohort, accuracy threshold, review effort and source fidelity.','Solution owner / quality lead','Reconstruct'),
('K06','Delegated authority',array['payment authority','approval authority','autonomous','agentic','automate approvals','segregation of duties','adjudicator'],'Keep consequential approvals with authorized people unless explicit delegation, tests and controls justify a change.','Authority limits, segregation of duties, escalation and rollback proof.','Control owner / release authority','Prove'),
('K07','Exception recovery',array['fallback','exception scenarios','unowned escalation','recovery','manual queue','failover'],'Test exception routing, named ownership and manual recovery before release.','Representative stress cases, named fallback owners and recovery results.','Quality / operations owner','Prove'),
('K08','Value capture',array['released capacity','contractor hours','economic capture','cash vs capacity','benefit capture','redeploy'],'Separate time released from captured value; verify actual avoidable cost or productive redeployment with Finance.','Approved capture mechanism, baseline, actual costs and realized benefits.','Finance / benefits owner','Realize'),
('K09','Data fragmentation',array['fragmented systems','multiple systems','data quality','stale data','product master','source missing'],'Confirm authoritative sources, stewardship, quality and permissions before adding AI.','Data inventory, freshness, defect sample, owner and access approval.','Data steward','Reconstruct'),
('K10','Workforce readiness',array['training','adoption','frontline','skills gap','workforce','employee participation'],'Involve people doing the work and validate skills, workload and support arrangements.','Frontline feedback, training evidence, adoption and quality measures.','Process owner / change lead','Prove'),
('K11','Manufacturing quality and inspection',array['inspection','scrap','defect','rework','quality control'],'Measure defect modes and test whether standard work or deterministic detection resolves the constraint first.','Representative defects, false accept/reject, traceability and quality owner.','Quality lead','Diagnose'),
('K12','Supply-chain and procurement',array['purchase order','supplier invoice','stockout','inventory','procurement','forecast'],'Separate rule-based validation from prediction and review exception costs before choosing AI.','Matched demand/order cases, error cost, service levels and ownership.','Supply chain / procurement owner','Reconstruct');
create table public.portfolio_work_value_results (
 id uuid primary key default gen_random_uuid(),
 assessment_id uuid not null references public.portfolio_work_value_assessments(id) on delete cascade,
 user_id uuid not null references auth.users(id) on delete cascade,
 input_revision bigint not null, input_hash text not null, engine_version text not null,
 outcome jsonb not null, created_at timestamptz not null default now(),
 unique(assessment_id,input_revision,engine_version,input_hash)
);
alter table public.portfolio_work_value_results enable row level security;
create index wvl_results_owner_idx on public.portfolio_work_value_results(user_id,assessment_id,created_at desc);
revoke all on public.portfolio_work_value_results from public,anon,authenticated;
grant select,delete on public.portfolio_work_value_results to authenticated;
create policy wvl_results_read on public.portfolio_work_value_results for select to authenticated using ((select auth.uid())=user_id and (select portfolio_reader_private.can_read_methodology()));
create policy wvl_results_delete on public.portfolio_work_value_results for delete to authenticated using ((select auth.uid())=user_id and (select portfolio_reader_private.can_read_methodology()));
comment on table public.portfolio_work_value_results is 'Explicitly retained deterministic outcomes for a saved assessment revision. No example, no external model data, deleted with assessment or reader account.';

create function portfolio_reader_private.wvl_compute(p_state jsonb) returns jsonb
language plpgsql stable security invoker set search_path='' as $$
declare
 g jsonb; w jsonb; k record; i integer:=0; stage_names text[]:=array['Frame','Diagnose','Reconstruct','Prove','Realize'];
 stage_owners text[]:=array['Business sponsor','Process owner','Process / control owner','Release authority','Finance / benefits owner'];
 findings jsonb:='[]'; actions jsonb:='[]'; gates jsonb:='[]'; allocations jsonb:='[]'; matches jsonb:='[]';
 d jsonb:=coalesce(p_state->'decision_inputs','{}'); c jsonb:=p_state->'calc'; f jsonb:='{}';
 checked int:=0; complete_count int:=0; n int; missing int; gate_ready bool; blocked bool:=false; stop_requested bool:=false; redesign_requested bool:=false;
 work_block bool:=false; mode text; recommendation text; reason text; task text; owner text; priority text;
 volume numeric; orig numeric; red numeric; ai numeric; val numeric; cap numeric; run numeric; inv numeric; months numeric; other numeric;
 redh numeric; aih numeric; gross numeric; ai_net numeric; combined_net numeric; red_run numeric; red_inv numeric; ai_inv numeric;
 qtarget numeric; qactual numeric; exceptions numeric; quality_block bool:=false; assurance_complete bool:=false; finance_complete bool:=false; economics_redesign bool:=false;
 text_source text; term text; source_label text; matched_term text; result_decision text; result_reason text; example boolean;
begin
 if jsonb_typeof(p_state) is distinct from 'object' or octet_length(p_state::text)>262144
 or p_state->>'version' is distinct from '1.0' or jsonb_typeof(p_state->'gates') is distinct from 'array'
 or jsonb_typeof(p_state->'work') is distinct from 'array' or jsonb_typeof(c) is distinct from 'object'
 or jsonb_typeof(d) is distinct from 'object' then raise exception 'Invalid assessment' using errcode='22023'; end if;
 if jsonb_array_length(p_state->'gates')<>5 or jsonb_array_length(p_state->'work')>100 then raise exception 'Invalid assessment shape' using errcode='22023'; end if;
 example:=coalesce(p_state->'example'='true'::jsonb,false);
 for g in select value from jsonb_array_elements(p_state->'gates') loop
  i:=i+1;
  if jsonb_typeof(g->'check') is distinct from 'array' or jsonb_typeof(g->'fields') is distinct from 'object' then raise exception 'Invalid gate' using errcode='22023'; end if;
  if jsonb_array_length(g->'check')<>4 then raise exception 'Invalid checks' using errcode='22023'; end if;
  select count(*) into n from jsonb_array_elements(g->'check') x where x='true'::jsonb;
  select count(*) into missing from jsonb_each_text(g->'fields') x where btrim(coalesce(x.value,''))='';
  checked:=checked+n;
  owner:=coalesce(nullif(btrim(g->>'decisionOwner'),''),stage_owners[i]);
  gate_ready:=coalesce(g->>'hard'='Clear' and n=4 and missing=0 and btrim(coalesce(g->>'decisionOwner',''))<>'' and btrim(coalesce(g->>'evidence',''))<>'' and g->>'decision'='Proceed',false);
  if gate_ready then complete_count:=complete_count+1; else blocked:=true; end if;
  if g->>'decision'='Stop' then stop_requested:=true; end if;
  if g->>'decision'='Redesign' then redesign_requested:=true; end if;
  gates:=gates||jsonb_build_array(jsonb_build_object('stage',stage_names[i],'checks',n,'missing_fields',missing,'safeguard',g->>'hard','recorded_decision',g->>'decision','ready',gate_ready,'evidence',left(coalesce(g->>'evidence',''),500)));
  if not gate_ready then
   reason:=case when g->>'hard'='Failed' then 'Mandatory safeguard is recorded as failed.' when coalesce(g->>'hard','Unknown')<>'Clear' then 'Mandatory safeguard is unresolved.' else 'Evidence, decision or ownership is incomplete or not approved.' end;
   priority:=case when i=4 or g->>'hard'='Failed' then 'P0' else 'P1' end;
   findings:=findings||jsonb_build_array(jsonb_build_object('code','G'||i,'priority',priority,'title',stage_names[i]||': '||reason,'evidence',left(coalesce(g->>'evidence',''),500),'basis','Recorded inputs; not independently verified'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority',priority,'title','Resolve '||stage_names[i]||' gate','owner',owner,'action',coalesce(nullif(btrim(g->>'next'),''),'Complete missing instrument fields, evidence checks, accountable decision and mandatory safeguards.'),'when','Before the next commitment'));
  end if;
 end loop;
 i:=0;
 for w in select value from jsonb_array_elements(p_state->'work') loop
  i:=i+1; task:=btrim(coalesce(w->>'task','')); if task='' then continue; end if;
  mode:=coalesce(w->>'mode','Undecided'); recommendation:=mode; reason:='Candidate only; validate selected mode against a simpler alternative and recorded evidence.';
  if coalesce(w->>'necessary','Unknown')='Unknown' then recommendation:='Investigate necessity'; reason:='Necessity not verified; do not remove or automate yet.'; work_block:=true;
  elsif mode='Eliminate' and w->>'necessary'<>'Unnecessary – validated' then recommendation:='Retain pending control review'; reason:='Elimination is not supported by validated necessity.'; work_block:=true;
  elsif w->>'necessary'='Unnecessary – validated' then
   if btrim(coalesce(w->>'evidence',''))='' or btrim(coalesce(w->>'authority',''))='' then recommendation:='Retain pending control review'; reason:='Control dependency and removal authority must be recorded.'; work_block:=true;
   else recommendation:='Eliminate candidate'; reason:='Recorded unnecessary work and evidence/authority; verify dependencies before removal.'; end if;
  elsif mode in ('Supervised agent','Bounded autonomous execution') then recommendation:='Human-led or supervised assistance pending proof'; reason:='Delegation requires explicit permissions, representative recovery and release evidence; narrative presence does not prove readiness.'; work_block:=true;
  elsif mode='Undecided' then recommendation:='Evaluate human-led and rules-based first'; reason:='Execution mode not selected.'; work_block:=true;
  elsif mode in ('AI-assisted','Predictive AI') then recommendation:=mode||' candidate (human review)'; reason:='Test against rules-only alternative; verify data, review effort and recovery before release.';
   if btrim(coalesce(w->>'data',''))='' or btrim(coalesce(w->>'authority',''))='' or btrim(coalesce(w->>'recovery',''))='' or btrim(coalesce(w->>'evidence',''))='' then work_block:=true; reason:=reason||' Missing data, authority, recovery or evidence.'; end if;
  elsif mode='Rules-based workflow' then recommendation:='Rules-based workflow candidate'; reason:='Test rule coverage, data fitness, exceptions and control obligations.';
  elsif mode='Human-led' then recommendation:='Retain human decision'; reason:='Document accountable authority and measure work before changing it.';
  else recommendation:='Investigate execution mode'; reason:='Unrecognized execution mode.'; work_block:=true;
  end if;
  allocations:=allocations||jsonb_build_array(jsonb_build_object('activity',left(task,200),'selected',mode,'recommendation',recommendation,'reason',reason,'evidence',left(coalesce(w->>'evidence',''),500)));
 end loop;
 if jsonb_array_length(allocations)=0 or work_block then
  blocked:=true; findings:=findings||jsonb_build_array(jsonb_build_object('code','W01','priority','P1','title','Work allocation requires validation','evidence','Activity necessity, permissions or evidence incomplete.'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Review activity allocation','owner','Process / control owner','action','Validate necessity, least complex mode, decision authority and recovery for each activity.','when','Before design approval'));
 end if;
 -- Typed optional inputs; null means unknown, never zero.
 if jsonb_typeof(d->'quality_required')='number' then qtarget:=(d->>'quality_required')::numeric; end if;
 if jsonb_typeof(d->'quality_observed')='number' then qactual:=(d->>'quality_observed')::numeric; end if;
 if jsonb_typeof(d->'unowned_exceptions')='number' then exceptions:=(d->>'unowned_exceptions')::numeric; end if;
 if qtarget not between 0 and 100 or qactual not between 0 and 100 or exceptions<0 or exceptions<>trunc(exceptions) then raise exception 'Invalid assurance inputs' using errcode='22023'; end if;
 if qtarget is not null and qactual is not null and qactual<qtarget then
  quality_block:=true; findings:=findings||jsonb_build_array(jsonb_build_object('code','Q01','priority','P0','title','AI quality below threshold','evidence',qactual||'% observed vs '||qtarget||'% required'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Retest AI quality','owner','Quality / solution owner','action','Investigate errors and repeat representative matched evaluation against the required threshold.','when','Before release'));
 end if;
 if exceptions>0 then
  quality_block:=true; findings:=findings||jsonb_build_array(jsonb_build_object('code','Q02','priority','P0','title','Unowned exception scenarios','evidence',exceptions||' unresolved'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Resolve exception ownership','owner','Release authority / operations owner','action','Assign fallback owners and retest recovery for every unresolved scenario.','when','Before release'));
 end if;
 assurance_complete:=coalesce(qtarget is not null and qactual is not null and exceptions=0 and d->'assurance_confirmed'='true'::jsonb,false);
 if quality_block or not assurance_complete then blocked:=true; end if;
 if not assurance_complete and not quality_block then actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Record comparable assurance evidence','owner','Release authority','action','Enter observed and required quality, unresolved exceptions and confirm required control/recovery evidence.','when','Before release')); end if;
 if jsonb_typeof(d->'redesign_run')='number' then red_run:=(d->>'redesign_run')::numeric; end if;
 if jsonb_typeof(d->'redesign_investment')='number' then red_inv:=(d->>'redesign_investment')::numeric; end if;
 if jsonb_typeof(d->'ai_investment')='number' then ai_inv:=(d->>'ai_investment')::numeric; end if;
 if red_run<0 or red_inv<0 or ai_inv<0 or red_run>1e15 or red_inv>1e15 or ai_inv>1e15 then raise exception 'Invalid cost inputs' using errcode='22023'; end if;
 if (select count(*) from jsonb_each(c) x where x.key in ('volume','original','redesign','ai','value','capture','other','run','investment','months') and jsonb_typeof(x.value)='number')=10 then
  volume:=(c->>'volume')::numeric; orig:=(c->>'original')::numeric; red:=(c->>'redesign')::numeric; ai:=(c->>'ai')::numeric; val:=(c->>'value')::numeric; cap:=(c->>'capture')::numeric; run:=(c->>'run')::numeric; inv:=(c->>'investment')::numeric; months:=(c->>'months')::numeric; other:=(c->>'other')::numeric;
  if least(volume,orig,red,ai,val,cap,run,inv,months,other)<0 or greatest(volume,orig,red,ai,val,cap,run,inv,months,other)>1e15 or cap>100 or months>12 then raise exception 'Invalid financial inputs' using errcode='22023'; end if;
  redh:=volume*(orig-red)/60; aih:=volume*(red-ai)/60; gross:=(redh+aih)*val*cap/100+other; combined_net:=gross-run;
  if d->'ai_run_attributed'='true'::jsonb then ai_net:=aih*val*cap/100-run; end if;
  finance_complete:=coalesce(d->'model_confirmed'='true'::jsonb and d->'finance_verified'='true'::jsonb and volume>0 and orig>0 and red_run is not null and red_inv is not null and ai_inv is not null and ai_net is not null and inv=red_inv+ai_inv,false);
  economics_redesign:=coalesce(d->'model_confirmed'='true'::jsonb and ai_net<=0,false);
  f:=jsonb_build_object('model_confirmed',coalesce(d->'model_confirmed'='true'::jsonb,false),'redesign_hours',round(redh,2),'incremental_ai_hours',round(aih,2),'total_hours',round(redh+aih,2),'redesign_gross',round(redh*val*cap/100,2),'ai_gross',round(aih*val*cap/100,2),'combined_gross',round(gross,2),'legacy_combined_net',round(combined_net,2),'legacy_first_year',round(months*combined_net-inv,2),'legacy_payback_months',case when combined_net>0 then round(inv/combined_net,2) end,'ai_monthly_net',round(ai_net,2),'ai_break_even_capture',case when aih*val>0 and ai_net is not null then round(run/(aih*val)*100,2) end,'redesign_monthly_net',case when red_run is not null then round(redh*val*cap/100-red_run,2) end,'ai_first_year_net',case when ai_inv is not null then round(months*ai_net-ai_inv,2) end,'redesign_first_year_net',case when red_run is not null and red_inv is not null then round(months*(redh*val*cap/100-red_run)-red_inv,2) end,'complete_costs_and_evidence',finance_complete,'note','SEK; modeled, not realized. Legacy combined output excludes separately unentered redesign costs; other benefits not attributed to AI. Unconfirmed defaults are illustrative.');
  if economics_redesign then findings:=findings||jsonb_build_array(jsonb_build_object('code','F01','priority','P1','title','Incremental AI recurring benefit does not cover cost','evidence',round(ai_net,2)||' SEK/month before one-time costs'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Rework incremental AI business case','owner','Finance / solution owner','action','Challenge AI cost, scope and evidenced capture separately from redesign benefits.','when','Before investment review')); end if;
 end if;
 if not finance_complete then blocked:=true; actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Complete comparative economics','owner','Finance / benefits owner','action','Confirm actual inputs, separate redesign recurring and one-time costs, incremental AI cost and investment, reconcile combined investment and verify value capture.','when','Before investment approval')); end if;
 -- Authored pattern retrieval; matches are hypotheses and never gate evidence.
 for k in select * from public.portfolio_work_value_knowledge order by code loop
  matched_term:=null; source_label:=null; text_source:=null;
  select x.key, x.value, t into source_label,text_source,matched_term
  from jsonb_array_elements(p_state->'gates') with ordinality as a(g,j)
  cross join lateral jsonb_each_text(a.g->'fields') x
  cross join lateral unnest(k.terms) t
  where strpos(lower(x.value),lower(t))>0 order by a.j,x.key,t limit 1;
  if matched_term is not null then
   matches:=matches||jsonb_build_array(jsonb_build_object('code',k.code,'title',k.title,'stage',k.stage,'matched_phrase',matched_term,'source_field',source_label,'evidence_excerpt',left(text_source,300),'recommendation',k.recommendation,'evidence_needed',k.evidence_needed,'owner',k.suggested_owner,'basis','Text pattern hypothesis; confirm applicability'));
  end if;
 end loop;
 if p_state#>>'{workshop,decision}'='Stop' then stop_requested:=true; end if;
 if p_state#>>'{workshop,decision}'='Hold' then blocked:=true; end if;
 if p_state#>>'{workshop,decision}'='Redesign' then redesign_requested:=true; end if;
 if stop_requested then result_decision:='STOP'; result_reason:='An accountable decision record requests stop. No deployment or investment is recommended.';
 elsif blocked or quality_block then result_decision:='HOLD'; result_reason:='Resolve mandatory safeguards, evidence and comparative economics before production release or investment.';
 elsif economics_redesign or redesign_requested then result_decision:='REDESIGN'; result_reason:='Reconsider the operating or economic alternative before investment.';
 else result_decision:='PROCEED TO REVIEW'; result_reason:='Recorded conditions support accountable review of the next commitment, not automatic production authorization.'; end if;
 if btrim(coalesce(p_state#>>'{workshop,action}',''))<>'' then
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Recorded workshop commitment','owner',coalesce(nullif(p_state#>>'{workshop,owner}',''),'Confirm accountable owner'),'action',left(p_state#>>'{workshop,action}',1000),'when',coalesce(nullif(p_state#>>'{workshop,due}',''),'Confirm review date')));
 end if;
 select coalesce(jsonb_agg(x order by x->>'priority',x->>'title'),'[]'::jsonb) into actions from jsonb_array_elements(actions) x;
 return jsonb_build_object('engine_version','1.0.0','example',example,'project',coalesce(nullif(btrim(p_state->>'project'),''),'Unnamed assessment'),'decision',result_decision,'scope','Production release / investment review','reason',result_reason,'checks',checked,'proceed_gates',complete_count,'gates',gates,'findings',findings,'allocation',allocations,'finance',f,'knowledge_matches',matches,'actions',actions,'alternative_a','Retain as comparison baseline','alternative_b',case when d->'model_confirmed'='true'::jsonb and redh>0 then 'Candidate for separate redesign evaluation; confirm quality, controls and full costs' else 'Collect comparable redesign evidence' end,'alternative_c',case when result_decision='PROCEED TO REVIEW' then 'Candidate for accountable review only' else 'Do not authorize AI production release' end,'limitations','User-reported evidence and estimates only. No external AI or independent verification. Text matches are hypotheses. No actual release authorization.');
end $$;
revoke all on function portfolio_reader_private.wvl_compute(jsonb) from public,anon,authenticated;
grant execute on function portfolio_reader_private.wvl_compute(jsonb) to authenticated;

create function public.wvl_process_assessment(p_state jsonb) returns jsonb
language plpgsql stable security invoker set search_path='' as $$
begin
 if not portfolio_reader_private.can_read_methodology() then raise exception 'Verified reader required' using errcode='42501'; end if;
 return portfolio_reader_private.wvl_compute(p_state);
end $$;
revoke all on function public.wvl_process_assessment(jsonb) from public,anon,authenticated;
grant execute on function public.wvl_process_assessment(jsonb) to authenticated;

create function portfolio_reader_private.wvl_retain_result(p_id uuid,p_revision bigint,p_state jsonb) returns jsonb
language plpgsql security definer set search_path='' as $$
declare a public.portfolio_work_value_assessments%rowtype; o jsonb; h text; rid uuid;
begin
 if auth.uid() is null or not portfolio_reader_private.can_read_methodology() then raise exception 'Verified reader required' using errcode='42501'; end if;
 select * into a from public.portfolio_work_value_assessments where id=p_id and user_id=auth.uid() and revision=p_revision for share;
 if not found or a.assessment->'example'='true'::jsonb or (a.assessment-'tab'-'stage') is distinct from (p_state-'tab'-'stage') then raise exception 'Save the current assessment revision first' using errcode='22023'; end if;
 o:=portfolio_reader_private.wvl_compute(a.assessment); h:=encode(sha256(convert_to((a.assessment-'tab'-'stage')::text,'UTF8')),'hex');
 insert into public.portfolio_work_value_results(assessment_id,user_id,input_revision,input_hash,engine_version,outcome)
 values(a.id,a.user_id,a.revision,h,o->>'engine_version',o) on conflict(assessment_id,input_revision,engine_version,input_hash) do nothing returning id into rid;
 if rid is null then select id into rid from public.portfolio_work_value_results where assessment_id=a.id and input_revision=a.revision and engine_version=o->>'engine_version' and input_hash=h; end if;
 return o||jsonb_build_object('saved_result_id',rid,'input_revision',a.revision);
end $$;
revoke all on function portfolio_reader_private.wvl_retain_result(uuid,bigint,jsonb) from public,anon,authenticated;
grant execute on function portfolio_reader_private.wvl_retain_result(uuid,bigint,jsonb) to authenticated;
create function public.wvl_save_result(p_id uuid,p_revision bigint,p_state jsonb) returns jsonb
language sql security invoker set search_path='' as $$ select portfolio_reader_private.wvl_retain_result(p_id,p_revision,p_state) $$;
revoke all on function public.wvl_save_result(uuid,bigint,jsonb) from public,anon,authenticated;
grant execute on function public.wvl_save_result(uuid,bigint,jsonb) to authenticated;
