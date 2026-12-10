CREATE OR REPLACE FUNCTION portfolio_reader_private.wvl_compute(p_state jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE
 SET search_path TO ''
AS $function$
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
 text_source text; term text; source_label text; narrative text; phrase_pair text[]; subgroup_required numeric; subgroup_observed numeric; critical_misses numeric; protected_activity boolean; declared_threshold numeric; target_clause text; combined_full numeric; combined_first numeric; investment_reconciled boolean; gate_evidence_ready boolean; matched_term text; result_decision text; result_reason text; example boolean;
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
  if jsonb_array_length(g->'check')<>4 or exists(select 1 from jsonb_array_elements(g->'check') x where jsonb_typeof(x)<>'boolean') then raise exception 'Invalid checks' using errcode='22023'; end if;
  if not (g->'fields' ?& (case i
   when 1 then array['Process and boundary','Customer and outcome','Sponsor / owner','Baseline window and source','Target and guardrails','Benefit mechanism','Investment limit']
   when 2 then array['Step','Input and output','Actor','Touch / wait time','Failure and exception','Control purpose','Evidence / confidence','Proposed disposition']
   when 3 then array['Task','Necessity','Alternatives','Selected mode','Data owner','Action authority','Human review','Exception route','Cost / rationale']
   when 4 then array['Test and cohort','Baseline','Threshold','Result / evidence','Risk owner','Exception / recovery','Release decision','Review date']
   else array['Benefit ID','Mechanism','Baseline / actual','Attribution','Realization owner','Cash vs capacity','Full cost','Finance evidence','Decision / next review'] end))
   or exists(select 1 from jsonb_each(g->'fields') x where jsonb_typeof(x.value)<>'string')
  then raise exception 'Invalid management instrument fields' using errcode='22023'; end if;
  if coalesce(g->>'hard','') not in ('Unknown','Failed','Clear') or coalesce(g->>'decision','') not in ('Undecided','Proceed','Redesign','Hold','Stop') then raise exception 'Invalid gate status' using errcode='22023'; end if;
  select count(*) into n from jsonb_array_elements(g->'check') x where x='true'::jsonb;
  select count(*) into missing from jsonb_each_text(g->'fields') x where btrim(coalesce(x.value,''))='';
  checked:=checked+n;
  owner:=coalesce(nullif(btrim(g->>'decisionOwner'),''),stage_owners[i]);
  gate_evidence_ready:=coalesce(g->>'hard'='Clear' and n=4 and missing=0 and btrim(coalesce(g->>'decisionOwner',''))<>'' and btrim(coalesce(g->>'evidence',''))<>'',false);
  gate_ready:=gate_evidence_ready and g->>'decision'='Proceed';
  if gate_ready then complete_count:=complete_count+1;
  elsif not (gate_evidence_ready and g->>'decision'='Redesign') then blocked:=true; end if;
  if g->>'decision'='Stop' then stop_requested:=true; end if;
  if g->>'decision'='Redesign' then redesign_requested:=true; end if;
  gates:=gates||jsonb_build_array(jsonb_build_object('stage',stage_names[i],'checks',n,'missing_fields',missing,'safeguard',g->>'hard','recorded_decision',g->>'decision','ready',gate_ready,'evidence',left(coalesce(g->>'evidence',''),500)));
  if not gate_ready then
   reason:=case when g->>'hard'='Failed' then 'Mandatory safeguard is recorded as failed.' when coalesce(g->>'hard','Unknown')<>'Clear' then 'Mandatory safeguard is unresolved.' when gate_evidence_ready and g->>'decision'='Redesign' then 'Accountable owner requests redesign.' else 'Evidence, decision or ownership is incomplete or not approved.' end;
   priority:=case when i=4 or g->>'hard'='Failed' then 'P0' else 'P1' end;
   findings:=findings||jsonb_build_array(jsonb_build_object('code','G'||i,'priority',priority,'title',stage_names[i]||': '||reason,'evidence',left(coalesce(g->>'evidence',''),500),'basis','Recorded inputs; not independently verified'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority',priority,'title','Resolve '||stage_names[i]||' gate','owner',owner,'action',coalesce(nullif(btrim(g->>'next'),''),'Complete missing instrument fields, evidence checks, accountable decision and mandatory safeguards.'),'when','Before the next commitment'));
  end if;
 end loop;
 i:=0;
 for w in select value from jsonb_array_elements(p_state->'work') loop
  i:=i+1; task:=btrim(coalesce(w->>'task','')); if task='' then continue; end if;
  mode:=coalesce(w->>'mode','Undecided'); recommendation:=mode; reason:='Candidate only; validate selected mode against a simpler alternative and recorded evidence.';
  protected_activity:=lower(task) ~ '(adjudicat|approve claim|authorize payment|approve payment|deny claim|final approval|(^|[[:space:]])(decid[a-z]*|determin[a-z]*|approv[a-z]*|deny|reject|assess)[[:space:]].{0,85}(eligibility|accommodation|employment|dismissal|disciplin|benefit entitlement|support entitlement)|(^|[[:space:]])(conduct|hold|perform|lead)[[:space:]].{0,70}(confidential.{0,30}(conversation|dialogue|interview)|employee.{0,30}(conversation|dialogue|consultation))|(^|[[:space:]])(handle|hear|resolve|adjudicat[a-z]*|review|decid[a-z]*)[[:space:]].{0,65}(grievance|appeal|disciplinary hearing))';
  if protected_activity and (mode<>'Human-led' or coalesce(w->>'necessary','Unknown')<>'Required' or btrim(coalesce(w->>'authority',''))='') then
   recommendation:='Retain authorized human activity';
   reason:='Potentially consequential human decision, confidential dialogue or appeal. Confirm necessity and authority; do not remove or delegate based on a label.';
   work_block:=true;
   findings:=findings||jsonb_build_array(jsonb_build_object('code','H01-'||i,'priority','P0','title','Human decision or interaction boundary unresolved: '||left(task,200),'evidence',left(coalesce(w->>'authority',''),300),'basis','Conservative activity-text rule; accountable review required'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Protect human authority: '||left(task,160),'owner','Process / control owner','action','Keep the activity human-led and necessary until the accountable owner confirms the authority, participation and control dependency.','when','Before redesign or release'));
  elsif mode='Human-led' and btrim(coalesce(w->>'authority',''))='' then recommendation:='Human ownership unresolved'; reason:='Document who is authorized and accountable.'; work_block:=true;
  elsif coalesce(w->>'necessary','Unknown')='Unknown' then recommendation:='Investigate necessity'; reason:='Necessity not verified; do not remove or automate yet.'; work_block:=true;
  elsif mode='Eliminate' and w->>'necessary'<>'Unnecessary – validated' then recommendation:='Retain pending control review'; reason:='Elimination is not supported by validated necessity.'; work_block:=true;
  elsif w->>'necessary'='Unnecessary – validated' then
   if btrim(coalesce(w->>'evidence',''))='' or btrim(coalesce(w->>'authority',''))='' then recommendation:='Retain pending control review'; reason:='Control dependency and removal authority must be recorded.'; work_block:=true;
   else recommendation:='Eliminate candidate'; reason:='Recorded unnecessary work and evidence/authority; verify dependencies before removal.'; end if;
  elsif mode in ('Supervised agent','Bounded autonomous execution') then recommendation:='Human-led or supervised assistance pending proof'; reason:='Delegation requires explicit permissions, representative recovery and release evidence; narrative presence does not prove readiness.'; work_block:=true;
  elsif protected_activity then
   recommendation:='Retain human decision'; reason:='Consequential approval remains with an authorized human. Test assistance separately without delegated approval.';
   if mode<>'Human-led' then work_block:=true; end if;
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
 if qtarget=0 then
  quality_block:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','Q03','priority','P0','title','Zero quality threshold cannot justify review','evidence','Enter a meaningful, accountable acceptance threshold.'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Set a meaningful quality threshold','owner','Quality / control owner','action','Reconcile the entered threshold with the recorded business guardrails and test criteria.','when','Before release'));
 end if;
 if jsonb_typeof(d->'subgroup_required')='number' then subgroup_required:=(d->>'subgroup_required')::numeric; end if;
 if jsonb_typeof(d->'subgroup_observed')='number' then subgroup_observed:=(d->>'subgroup_observed')::numeric; end if;
 if jsonb_typeof(d->'critical_misses')='number' then critical_misses:=(d->>'critical_misses')::numeric; end if;
 if subgroup_required not between 0 and 100 or subgroup_observed not between 0 and 100 or critical_misses<0 or critical_misses<>trunc(critical_misses) then raise exception 'Invalid subgroup or critical-event inputs' using errcode='22023'; end if;
 if (subgroup_required is not null or subgroup_observed is not null) and (subgroup_required is null or subgroup_observed is null or subgroup_required=0 or subgroup_observed<subgroup_required) then
  quality_block:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','Q04','priority','P0','title','Subgroup quality is below threshold or unresolved','evidence',coalesce(subgroup_observed::text,'unknown')||'% observed vs '||coalesce(subgroup_required::text,'unknown')||'% required'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Validate subgroup performance','owner','Quality / affected stakeholder representative','action','Resolve the worst-performing relevant cohort; test comparable samples and accessible alternatives.','when','Before release'));
 end if;
 if critical_misses>0 then
  quality_block:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','Q05','priority','P0','title','Critical missed events recorded','evidence',critical_misses||' unresolved critical events'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Resolve critical missed events','owner','Release authority / control owner','action','Investigate each event, verify corrective controls and retest before release.','when','Before release'));
 end if;
 narrative:=lower(concat_ws(' ',p_state#>>'{gates,3,fields,Result / evidence}',p_state#>>'{gates,3,fields,Exception / recovery}',p_state#>>'{gates,3,fields,Release decision}'));
 if narrative ~ '(release[[:space:]]+(is[[:space:]]+)?unsafe|(^|[[:space:]])hold[[:space:]]+(ai[[:space:]]+)?(production[[:space:]]+)?release|could not be routed|fallback owner[s]?[[:space:]]+(is[[:space:]]+|are[[:space:]]+)?missing|(^|[[:space:]])([1-9][0-9]*|one|two|three|four|five|six|seven|eight|nine|ten)[[:space:]]+(serious|critical)[[:space:]]+missed[[:space:]]+(escalation|event|case))' then
  quality_block:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','Q06','priority','P0','title','Adverse release evidence in narrative requires reconciliation','evidence',left(narrative,500),'basis','Conservative phrase detection; not semantic verification'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Reconcile adverse release evidence','owner','Release authority / control owner','action','Resolve the adverse findings, obtain comparable subgroup and exception evidence and reconcile the release decision with the actual test record.','when','Before release'));
 end if;
 for phrase_pair in select regexp_matches(narrative,'(?:cohort|subgroup|group)[^.;%]{0,80}?([0-9]+(?:[.][0-9]+)?)[[:space:]]*%[[:space:]]*(?:vs[.]?|versus|against)[[:space:]]*([0-9]+(?:[.][0-9]+)?)[[:space:]]*%','g') loop
  if phrase_pair[1]::numeric<phrase_pair[2]::numeric then
   quality_block:=true;
   findings:=findings||jsonb_build_array(jsonb_build_object('code','Q07','priority','P0','title','Narrative subgroup comparison indicates a shortfall','evidence',phrase_pair[1]||'% vs '||phrase_pair[2]||'%','basis','Extracted comparison; confirm cohort, direction and threshold'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Confirm and remediate subgroup shortfall','owner','Quality / affected stakeholder representative','action','Confirm the metric and threshold with the accountable owner; investigate disparity and retest.','when','Before release'));
  end if;
 end loop;
 -- Reconcile explicit aggregate thresholds only; do not infer unspecified or cohort-specific targets.
 for target_clause in select regexp_split_to_table(lower(concat_ws('; ',p_state#>>'{gates,0,fields,Target and guardrails}',p_state#>>'{gates,3,fields,Threshold}')),'[;\n]+') loop
  for phrase_pair in select regexp_matches(target_clause,'overall[[:space:]]*(?:accuracy|quality|correct routing|correctness)?[[:space:]]*(?:>=|≥|at least|minimum|of|:)[[:space:]]*([0-9]+(?:[.][0-9]+)?)[[:space:]]*%','g') loop
   if phrase_pair[1]::numeric between 0 and 100 then declared_threshold:=greatest(declared_threshold,phrase_pair[1]::numeric); end if;
  end loop;
  for phrase_pair in select regexp_matches(target_clause,'(?:minimum|at least|>=|≥)[[:space:]]*([0-9]+(?:[.][0-9]+)?)[[:space:]]*%[[:space:]]*overall','g') loop
   if phrase_pair[1]::numeric between 0 and 100 then declared_threshold:=greatest(declared_threshold,phrase_pair[1]::numeric); end if;
  end loop;
  if target_clause !~ '(cohort|subgroup|group|segment)' then
   for phrase_pair in select regexp_matches(target_clause,'^[[:space:]]*(?:minimum|at least|>=|≥)[[:space:]]*([0-9]+(?:[.][0-9]+)?)[[:space:]]*%[[:space:]]*(?:correct|accuracy|quality)','g') loop
    if phrase_pair[1]::numeric between 0 and 100 then declared_threshold:=greatest(declared_threshold,phrase_pair[1]::numeric); end if;
   end loop;
  end if;
 end loop;
 if qtarget is not null and declared_threshold is not null and qtarget<declared_threshold then
  quality_block:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','Q08','priority','P0','title','Entered quality threshold is weaker than a recorded overall requirement','evidence',qtarget||'% entered vs '||declared_threshold||'% recorded','basis','Explicit numeric threshold pattern; confirm metric and scope'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Reconcile acceptance criteria','owner','Quality / control owner','action','Confirm the approved overall threshold and comparable observed measure. Retest against the agreed requirement.','when','Before release'));
 end if;
 if qtarget is not null and qactual is not null and qactual<qtarget then
  quality_block:=true; findings:=findings||jsonb_build_array(jsonb_build_object('code','Q01','priority','P0','title','AI quality below threshold','evidence',qactual||'% observed vs '||qtarget||'% required'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Retest AI quality','owner','Quality / solution owner','action','Investigate errors and repeat representative matched evaluation against the required threshold.','when','Before release'));
 end if;
 if exceptions>0 then
  quality_block:=true; findings:=findings||jsonb_build_array(jsonb_build_object('code','Q02','priority','P0','title','Unowned exception scenarios','evidence',exceptions||' unresolved'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P0','title','Resolve exception ownership','owner','Release authority / operations owner','action','Assign fallback owners and retest recovery for every unresolved scenario.','when','Before release'));
 end if;
 assurance_complete:=coalesce(qtarget>0 and qactual is not null and exceptions=0 and d->'assurance_confirmed'='true'::jsonb,false);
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
  investment_reconciled:=coalesce(red_inv is not null and ai_inv is not null and inv=red_inv+ai_inv,false);
  if red_run is not null and ai_net is not null then combined_full:=redh*val*cap/100-red_run+ai_net+other; end if;
  if combined_full is not null and investment_reconciled then combined_first:=months*combined_full-red_inv-ai_inv; end if;
  f:=jsonb_build_object('model_confirmed',coalesce(d->'model_confirmed'='true'::jsonb,false),'redesign_hours',round(redh,2),'incremental_ai_hours',round(aih,2),'total_hours',round(redh+aih,2),'redesign_gross',round(redh*val*cap/100,2),'ai_gross',round(aih*val*cap/100,2),'combined_gross',round(gross,2),'legacy_combined_net',round(combined_net,2),'legacy_first_year',round(months*combined_net-inv,2),'legacy_payback_months',case when combined_net>0 then round(inv/combined_net,2) end,'ai_monthly_net',round(ai_net,2),'ai_break_even_capture',case when aih*val>0 and ai_net is not null then round(run/(aih*val)*100,2) end,'redesign_monthly_net',case when red_run is not null then round(redh*val*cap/100-red_run,2) end,'ai_first_year_net',case when ai_inv is not null then round(months*ai_net-ai_inv,2) end,'redesign_first_year_net',case when red_run is not null and red_inv is not null then round(months*(redh*val*cap/100-red_run)-red_inv,2) end,'complete_costs_and_evidence',finance_complete,'combined_full_monthly_net',round(combined_full,2),'combined_full_first_year_net',round(combined_first,2),'combined_full_payback_months',case when combined_full>0 and investment_reconciled then round((red_inv+ai_inv)/combined_full,2) end,'investment_reconciled',investment_reconciled,'note','SEK; modeled, not realized. Full combined net includes both recurring costs when known; first-year net requires reconciled one-time costs. Other benefits remain unallocated to either alternative. Historical legacy fields are incomplete and must not be used for investment comparison.');
  if d->'model_confirmed'='true'::jsonb and ai_inv is not null and ai_net is not null and months*ai_net-ai_inv<=0 and ai_net>0 then
   findings:=findings||jsonb_build_array(jsonb_build_object('code','F02','priority','P1','title','Positive recurring AI net does not recover initial investment in the modeled first year','evidence',round(months*ai_net-ai_inv,2)||' SEK modeled first-year incremental net'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Review investment horizon','owner','Finance / sponsor','action','Check the approved investment horizon, ramp costs and discounted cash flow before commitment.','when','Before investment review'));
  end if;
  if combined_first<0 then
   findings:=findings||jsonb_build_array(jsonb_build_object('code','F03','priority','P1','title','Combined first-year net is negative after both recurring costs','evidence',round(combined_first,2)||' SEK modeled full combined first-year net'));
  end if;
  if economics_redesign then findings:=findings||jsonb_build_array(jsonb_build_object('code','F01','priority','P1','title','Incremental AI recurring benefit does not cover cost','evidence',round(ai_net,2)||' SEK/month before one-time costs'));
   actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Rework incremental AI business case','owner','Finance / solution owner','action','Challenge AI cost, scope and evidenced capture separately from redesign benefits.','when','Before investment review')); end if;
 end if;
 if not finance_complete then blocked:=true; actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Complete comparative economics','owner','Finance / benefits owner','action','Confirm actual inputs, separate redesign recurring and one-time costs, incremental AI cost and investment, reconcile combined investment and verify value capture.','when','Before investment approval')); end if;
 -- Authored pattern retrieval; matches are hypotheses and never gate evidence.
 for k in select * from public.portfolio_work_value_knowledge order by code loop
  matched_term:=null; source_label:=null; text_source:=null;
  select x.key, sentence, t into source_label,text_source,matched_term
  from jsonb_array_elements(p_state->'gates') with ordinality as a(g,j)
  cross join lateral jsonb_each_text(a.g->'fields') x
  cross join lateral regexp_split_to_table(x.value,'[.;\n]+') sentence
  cross join lateral unnest(k.terms) t
  where strpos(lower(sentence),lower(t))>0
    and not (left(lower(sentence),strpos(lower(sentence),lower(t))-1) ~ '(^|[^[:alnum:]])(no|not|never|without|exclude|excludes|excluded|excluding|outside scope|out of scope|absence of)[[:space:]][^.;]{0,100}$')
    and not (lower(sentence) ~ '(^|[^[:alnum:]])(no evidence of|not applicable|out of scope|outside scope|excluded from scope)([^[:alnum:]]|$)')
  order by a.j,x.key,t,sentence limit 1;
  if matched_term is not null then
   matches:=matches||jsonb_build_array(jsonb_build_object('code',k.code,'title',k.title,'stage',k.stage,'matched_phrase',matched_term,'source_field',source_label,'evidence_excerpt',left(text_source,300),'recommendation',k.recommendation,'evidence_needed',k.evidence_needed,'owner',k.suggested_owner,'basis','Text pattern hypothesis; confirm applicability'));
  end if;
 end loop;
 if coalesce(p_state#>>'{workshop,decision}','') not in ('Proceed','Hold','Redesign','Stop') or
    btrim(coalesce(p_state#>>'{workshop,owner}',''))='' or btrim(coalesce(p_state#>>'{workshop,action}',''))='' or btrim(coalesce(p_state#>>'{workshop,due}',''))='' then
  blocked:=true;
  findings:=findings||jsonb_build_array(jsonb_build_object('code','A01','priority','P1','title','Workshop accountability or next commitment missing','evidence','Record a decision, accountable owner, action and review date.'));
  actions:=actions||jsonb_build_array(jsonb_build_object('priority','P1','title','Complete accountable workshop decision','owner','Business sponsor / process owner','action','Record the decision, named owner, next action and review date.','when','Before investment review'));
 end if;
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
 return jsonb_build_object('engine_version','1.1.1','example',example,'project',coalesce(nullif(btrim(p_state->>'project'),''),'Unnamed assessment'),'decision',result_decision,'scope','Production release / investment review','reason',result_reason,'checks',checked,'proceed_gates',complete_count,'gates',gates,'findings',findings,'allocation',allocations,'finance',f,'knowledge_matches',matches,'actions',actions,'alternative_a','Retain as comparison baseline','alternative_b',case when d->'model_confirmed'='true'::jsonb and redh>0 then 'Candidate for separate redesign evaluation; confirm quality, controls and full costs' else 'Collect comparable redesign evidence' end,'alternative_c',case when result_decision='PROCEED TO REVIEW' then 'Candidate for accountable review only' else 'Do not authorize AI production release' end,'limitations','User-reported evidence and estimates only. No external AI or independent verification. Text matches and narrative warnings are conservative hypotheses, not semantic comprehension or proof of safety. No actual release authorization.');
end $function$;
