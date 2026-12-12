/* Decision results: deterministic Supabase processing, no external model. */
(()=>{
"use strict";
let latest=null, latestKey="", pendingKey="", history=[], historyId="", busy=false, notice="", consent=false;
const bridge=()=>window.wvlDecisionBridge;
const snapshot=()=>bridge().snapshot();
const fingerprint=()=>{const x=snapshot();delete x.tab;delete x.stage;return JSON.stringify(x);};
const fmt=v=>v===null||v===undefined?"Not established":Number(v).toLocaleString("en-SE",{maximumFractionDigits:2});
const currentCode=()=>state.currency||"SEK";
function node(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function add(parent,tag,text,cls){const n=node(tag,text,cls);parent.append(n);return n;}
function button(parent,label,handler,primary=false,disabled=false){const b=add(parent,"button",label,primary?"primary":"");b.type="button";b.disabled=disabled;b.onclick=handler;return b;}
function section(parent,title){const s=add(parent,"div",undefined,"box");add(s,"h3",title);return s;}
function showStatus(){const e=$("decisionStatus");if(e)e.textContent=notice;}
function syncButtons(){const p=$("decisionProcess");if(p)p.disabled=busy||!consent;const b=$("decisionRetain");if(b)b.disabled=busy||!consent||bridge().isExample()||!bridge().current();}
function invalidate(){if(latest&&latestKey!==fingerprint()){notice="Inputs have changed. Process again before using or retaining the result.";showStatus();const e=$("decisionFreshness");if(e)e.textContent="STALE — inputs changed";}}
function request(action,fields){
 if(busy)return;
 if(action!=="result_history"&&!consent){notice="Confirm the processing notice first.";showStatus();return;}
 pendingKey=fingerprint();busy=true;notice="Processing in your verified Supabase session…";showStatus();syncButtons();
 if(!bridge().request(action,fields)){busy=false;notice="Another workspace operation is in progress. Try again when it finishes.";showStatus();syncButtons();}
}
function inputNumber(parent,key,label,min,max,step){
 const wrap=add(parent,"div",undefined,"field"), l=add(wrap,"label",label), inp=add(wrap,"input");
 inp.type="number";inp.min=String(min);inp.max=String(max);inp.step=String(step);inp.id="di_"+key;l.htmlFor=inp.id;
 const d=state.decision_inputs||{};inp.value=d[key]===null||d[key]===undefined?"":d[key];
 inp.oninput=()=>{state.decision_inputs=state.decision_inputs||{};state.decision_inputs[key]=inp.value===""?null:Number(inp.value);save();invalidate();};
 return inp;
}
function flag(parent,key,label){
 const l=add(parent,"label",undefined,"check"),i=add(l,"input");i.type="checkbox";i.checked=state.decision_inputs?.[key]===true;l.append(document.createTextNode(label));
 i.onchange=()=>{state.decision_inputs=state.decision_inputs||{};state.decision_inputs[key]=i.checked;save();invalidate();};
}
function kv(parent,label,value){const d=add(parent,"div",undefined,"kpi");add(d,"span",label);add(d,"strong",value);}
function report(parent,o,historical=false){
 const resultCode=o.currency||"SEK";
 const currency=v=>v===null||v===undefined?"Not established":fmt(v)+" "+resultCode;
 const stale=historical||latestKey!==fingerprint();
 add(parent,"p",historical?"Historical result — not current inputs":stale?"STALE — inputs changed":"Result for current inputs","small").id="decisionFreshness";
 const hero=section(parent,"Executive recommendation");
 add(hero,"div",o.decision,o.decision==="PROCEED TO REVIEW"?"ok":"warn").style.cssText="font-size:30px;font-weight:800";
 add(hero,"p",o.reason);add(hero,"p",o.scope+" · "+resultCode+" · Engine "+o.engine_version+(o.example?" · Synthetic example":"")+" · Advisory recommendation only","small");
 const g=add(hero,"div",undefined,"grid3");kv(g,"Evidence checks",o.checks+"/20");kv(g,"Recorded proceed gates",o.proceed_gates+"/5");
 kv(g,"Incremental AI monthly net",currency(o.finance?.ai_monthly_net));
 const alt=section(parent,"Operating alternatives");for(const [name,value] of [["A · Existing operation",o.alternative_a],["B · Redesigned without AI",o.alternative_b],["C · Redesigned with AI",o.alternative_c]]){add(alt,"h4",name);add(alt,"p",value);}
 const findings=section(parent,"Findings and safeguards");if(!o.findings?.length)add(findings,"p","No rule-triggered findings in the supplied inputs. Independent approval still required.");
 for(const f of o.findings||[]){add(findings,"h4",f.priority+" · "+f.title);add(findings,"p",f.evidence||"Evidence not recorded","small");}
 const gates=section(parent,"Gate evaluation");for(const g of o.gates||[]){add(gates,"h4",g.stage+" · "+(g.ready?"Recorded proceed":"Unresolved"));add(gates,"p",g.checks+"/4 checks · "+g.missing_fields+" empty fields · "+g.safeguard+" · Owner decision: "+g.recorded_decision,"small");if(g.evidence)add(gates,"p",g.evidence);}
 const alloc=section(parent,"Recommended work allocation");for(const a of o.allocation||[]){add(alloc,"h4",a.activity);add(alloc,"p",a.selected+" → "+a.recommendation);add(alloc,"p",a.reason,"small");if(a.evidence)add(alloc,"p","Evidence: "+a.evidence,"small");}
 const f=o.finance||{}, fin=section(parent,"Comparative economics");
 if(!f.model_confirmed)add(fin,"p","The model inputs are not confirmed; numerical outputs are illustrations, not investment evidence.","warn");
 const grid=add(fin,"div",undefined,"grid3");for(const [l,v] of [["Redesign hours/month",fmt(f.redesign_hours)],["AI hours/month",fmt(f.incremental_ai_hours)],["Total hours/month",fmt(f.total_hours)],["Redesign gross/month",currency(f.redesign_gross)],["AI gross/month",currency(f.ai_gross)],["AI net/month",currency(f.ai_monthly_net)],["Redesign net/month",currency(f.redesign_monthly_net)],["AI first-year net",currency(f.ai_first_year_net)],["Redesign first-year net",currency(f.redesign_first_year_net)],["AI break-even capture",f.ai_break_even_capture==null?"Not established":fmt(f.ai_break_even_capture)+"%"]])kv(grid,l,v);
 add(fin,"p",f.note||"Complete the value model and confirm assumptions.","small");
 kv(grid,"Full combined monthly net",currency(f.combined_full_monthly_net));
 kv(grid,"Full combined first-year net",currency(f.combined_full_first_year_net));
 kv(grid,"Full combined payback (months)",fmt(f.combined_full_payback_months));
 if(f.combined_full_monthly_net==null||f.combined_full_first_year_net==null)add(fin,"p","Full combined economics not established. Enter both recurring costs and reconcile both one-time investments. Older retained reports must be reprocessed to obtain the corrected figures.","warn");
 if(o.engine_version==="1.0.0"||o.engine_version==="1.0.1")add(fin,"p","Historical engine version: the former combined illustration omitted separately recorded redesign recurring costs and is intentionally not displayed. Reprocess the current assessment for an updated decision.","warn");
 const act=section(parent,"Prioritized action register");for(const a of o.actions||[]){add(act,"h4",a.priority+" · "+a.title);add(act,"p",a.action);add(act,"p","Suggested / recorded owner: "+a.owner+" · "+a.when,"small");}
 const kb=section(parent,"Relevant methodology guidance");add(kb,"p","Pattern matches are hypotheses to validate. Simple negation and scope filters reduce false matches, but absence of a match is not proof of safety. No generative model was used.","small");for(const a of o.knowledge_matches||[]){add(kb,"h4",a.code+" · "+a.title);add(kb,"p",a.recommendation);add(kb,"p","Evidence to collect: "+a.evidence_needed+" · "+a.owner,"small");add(kb,"p","Matched phrase: "+a.matched_phrase+" · "+a.source_field+" — "+a.evidence_excerpt,"small");}
 add(parent,"p",o.limitations,"small");
 const tools=add(parent,"div",undefined,"toolbar");button(tools,"Download result JSON",()=>{const u=URL.createObjectURL(new Blob([JSON.stringify({result:o,stale,historical},null,2)],{type:"application/json"}));const a=node("a");a.href=u;a.download="AI_Decision_Studio_decision_result.json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);});
 button(tools,"Print executive result",()=>{const pack=node("div");pack.id="printpack";pack.className="printonly";const clone=parent.cloneNode(true);for(const b of clone.querySelectorAll("button,input,textarea,select"))b.remove();pack.append(clone);$("content").classList.add("hide");$("content").after(pack);window.print();pack.remove();$("content").classList.remove("hide");});
}
window.wvlRenderResults=()=>{
 const root=$("content");root.replaceChildren();
 const panel=add(root,"div",undefined,"panel");add(panel,"h2","Results · process assessment");
 add(panel,"p","Generate an evidence-based recommendation, not an automatic release decision. Complete any available structured evidence below; leave unknowns blank. Your saved assessment is unchanged until you choose Save online.");
 const grid=add(panel,"div",undefined,"grid3");
 inputNumber(grid,"quality_required","Required AI accuracy (%)",0,100,0.1);
 inputNumber(grid,"quality_observed","Observed AI accuracy (%)",0,100,0.1);
 inputNumber(grid,"unowned_exceptions","Unresolved exception scenarios",0,1000000000,1);
 inputNumber(grid,"subgroup_required","Required quality for worst relevant cohort (%)",0,100,0.1);
 inputNumber(grid,"subgroup_observed","Observed quality for worst relevant cohort (%)",0,100,0.1);
 inputNumber(grid,"critical_misses","Unresolved critical missed events",0,1000000000,1);
 add(panel,"p","Where subgroup performance is relevant, enter the required and observed result for the worst-performing comparable cohort. Record all cohort details and evidence in the Prove instrument. Unknown values remain blank; zero critical events means explicitly none. These inputs supplement, not replace, accountable assurance.","small");
 inputNumber(grid,"redesign_run","Redesign recurring cost ("+currentCode()+"/month)",0,1e15,1);
 inputNumber(grid,"redesign_investment","Redesign one-time investment ("+currentCode()+")",0,1e15,1);
 inputNumber(grid,"ai_investment","Incremental AI one-time investment ("+currentCode()+")",0,1e15,1);
 flag(panel,"assurance_confirmed","Recorded quality, control and recovery evidence has been verified by the accountable owner.");
 flag(panel,"model_confirmed","The existing Value model inputs are intentional estimates for this assessment, not unchanged illustrative defaults.");
 flag(panel,"ai_run_attributed","The Value model recurring cost refers to incremental AI only.");
 flag(panel,"finance_verified","Finance has verified cost allocation, comparability and value capture.");
 add(panel,"p","The one-time investment in Value model must equal redesign plus incremental AI investment for complete comparative economics. Other benefits are not attributed to AI. A failed gate overrides positive financial results.","small");
 const privacy=add(panel,"details");privacy.open=true;add(privacy,"summary","Processing and privacy");add(privacy,"p","Processing sends your assessment to the existing Supabase backend for deterministic rules and approved text-pattern matching. No external model or provider receives the assessment. Unsaved processing does not create an online assessment or retained result. To retain a result, explicitly save the current assessment online first. Do not enter confidential or personal material without authorization.");
 const l=add(panel,"label",undefined,"check"),i=add(l,"input");i.type="checkbox";i.checked=consent;l.append(document.createTextNode("I understand and authorize processing these inputs."));
 i.onchange=()=>{consent=i.checked;syncButtons();};
 const toolbar=add(panel,"div",undefined,"toolbar");
 const pb=button(toolbar,"Process assessment",()=>{if(!Array.from(grid.querySelectorAll("input")).every(e=>e.checkValidity())){notice="Correct the structured input values before processing.";showStatus();return;}request("process",{state:snapshot(),consent:true});},true);pb.id="decisionProcess";
 const rb=button(toolbar,"Retain result for saved revision",()=>{const c=bridge().current();if(!c||bridge().isExample())return;if(!confirm("Retain a result for this saved assessment revision? Unsaved edits must be saved online first."))return;request("retain_result",{state:snapshot(),id:c.id,revision:c.revision,consent:true});});rb.id="decisionRetain";
 if(bridge().current()&&!bridge().isExample())button(toolbar,"Result history",()=>request("result_history",{id:bridge().current().id}));
 add(panel,"p",notice,"small").id="decisionStatus";syncButtons();
 if(latest){const out=add(root,"div");report(out,latest);}
 if(history.length&&historyId===bridge().current()?.id&&!bridge().isExample()){
  const h=section(root,"Retained results · saved revisions");
  for(const r of history){const box=add(h,"div",undefined,"box");add(box,"p","Revision "+r.input_revision+" · "+r.engine_version+" · "+new Date(r.created_at).toLocaleString());add(box,"p",r.outcome.decision+" · "+r.outcome.reason);button(box,"View historical report",()=>{const target=add(box,"div");report(target,r.outcome,true);});}
 }
};
window.wvlDecisionResult=(action,r)=>{
 busy=false;
 if(!r.ok){notice=r.message||"Processing was not confirmed. Your current assessment remains unchanged.";}
 else if(action==="result_history"){history=r.results||[];historyId=bridge().current()?.id||"";notice="Retained results loaded.";}
 else{latest=r.outcome;latestKey=pendingKey;notice=latest.saved_result_id?"Result retained for revision "+latest.input_revision+".":"Processing completed. Results are not retained until you explicitly save them.";if(latestKey!==fingerprint())notice="Processing completed for earlier inputs. Process again to refresh.";}
 if(state.tab==="Results")window.wvlRenderResults();
};
window.wvlDecisionReset=()=>{latest=null;latestKey="";history=[];historyId="";notice="";consent=false;busy=false;};
if(state.tab==="Results")window.wvlRenderResults();
})();