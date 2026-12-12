/* Executed only in the opaque workbench iframe. No tokens or HTTP calls. */
(()=>{
"use strict";
const clone=x=>JSON.parse(JSON.stringify(x));
let personal=null,exampleMode=false,current=null,pending=null,seq=0;
const panel=$("onlinePanel"),notice=$("onlineStatus"),banner=$("exampleBanner");
const stateSnapshot=()=>({version:"1.0",...clone(state),tab:state.tab==="Results"?"Overview":state.tab,example:exampleMode});
const code=()=>state.currency||"SEK";
const currencyControl=document.createElement("div");
currencyControl.className="field";
const currencyTitle=document.createElement("label");currencyTitle.textContent="Assessment currency";currencyTitle.htmlFor="wvlCurrency";
const currencySelect=document.createElement("select");currencySelect.id="wvlCurrency";
for(const [id,name] of onlineConfig.currencies){const option=document.createElement("option");option.value=id;option.textContent=id+" — "+name;currencySelect.append(option);}
const currencyHelp=document.createElement("p");currencyHelp.className="small";
currencyControl.append(currencyTitle,currencySelect,currencyHelp);$("tabs").before(currencyControl);
function syncCurrency(){
 currencySelect.value=code();
 currencySelect.disabled=exampleMode||!!current||!!pending;
 currencyHelp.textContent=exampleMode?"Fictional example uses SEK.":current?"Saved assessment currency is fixed. Start a new assessment to use a different currency.":"Choose one currency for this assessment. Changing it clears monetary assumptions; no exchange-rate conversion.";
}
const originalRender=render;render=function(){originalRender();syncCurrency();};
currencySelect.onchange=()=>{
 const next=currencySelect.value;
 if(exampleMode||current||pending||next===code()){syncCurrency();return;}
 if(!confirm("Change assessment currency to "+next+"? Existing monetary assumptions will be cleared. Time, volume and percentage inputs will be retained.")){syncCurrency();return;}
 state.currency=next;
 for(const k of ["value","other","run","investment"])state.calc[k]="";
 if(state.decision_inputs){for(const k of ["redesign_run","redesign_investment","ai_investment"])state.decision_inputs[k]=null;for(const k of ["model_confirmed","finance_verified","ai_run_attributed"])state.decision_inputs[k]=false;}
 if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();
 save();render();
};
function updateCurrent(){
 syncCurrency();
 $("onlineCurrent").textContent=current?"Current saved version: "+current.title+" (revision "+current.revision+")":"This is a new, unsaved online assessment.";
 $("onlineSave").disabled=!!pending||exampleMode;
 $("onlineNew").disabled=!!pending||exampleMode;
 $("onlineRefresh").disabled=!!pending||exampleMode;
}
function status(s){notice.textContent=s}
function request(action,fields={}){
 if((exampleMode&&action!=="process")||pending)return false;
 const request_id=onlineConfig.channel+"-"+(++seq)+"-"+Date.now();
 pending={request_id,action};
 updateCurrent();status("Contacting your private online storage…");
 parent.postMessage({type:"wvl-request",channel:onlineConfig.channel,request:{request_id,action,...fields}},"*");
 return true;
}
function list(){request("list")}
function displayList(items){
 const el=$("onlineList");el.replaceChildren();
 const h=document.createElement("h3");h.textContent="Your saved assessments";el.append(h);
 if(!items.length){const p=document.createElement("p");p.textContent="No saved assessments yet.";el.append(p);return;}
 for(const item of items){
  const row=document.createElement("div");row.className="box";
  const title=document.createElement("b");title.textContent=item.title;row.append(title);
  const info=document.createElement("p");info.className="small";info.textContent="Revision "+item.revision+" · "+new Date(item.updated_at).toLocaleString();row.append(info);
  const open=document.createElement("button");open.textContent="Reopen";open.onclick=()=>{if(confirm("Replace the current workspace with this saved assessment? Export unsaved changes first if needed."))request("load",{id:item.id})};row.append(open);
  const del=document.createElement("button");del.textContent="Delete saved copy";del.onclick=()=>{if(confirm("Delete this saved online assessment and its attached improvement plan and retained results? This does not delete exported files."))request("delete",{id:item.id,revision:item.revision,confirmed:true})};row.append(del);el.append(row);
 }
}
window.addEventListener("message",e=>{
 if(e.source!==parent||!e.data||e.data.type!=="wvl-reply"||e.data.channel!==onlineConfig.channel)return;
 const r=e.data.reply;if(!pending||r.request_id!==pending.request_id)return;
 const action=pending.action;pending=null;updateCurrent();
 if(["process","retain_result","result_history"].includes(action)){if(typeof window.wvlDecisionResult==="function")window.wvlDecisionResult(action,r);return;}
 if(!r.ok){status(r.message||"Online action failed. Your current work has been retained.");return;}
 if(action==="list"){displayList(r.items||[]);status("Saved assessments refreshed.");return;}
 if(action==="load"){
  if(!valid(r.state)||r.state.example===true){status("Saved data could not be opened safely.");return;}
  state=clone(r.state);current=r.item;if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();render();updateCurrent();status("Assessment reopened.");return;
 }
 if(action==="save"){current=r.item;updateCurrent();if(state.tab==="Results"&&typeof window.wvlRenderResults==="function")window.wvlRenderResults();status("Saved online successfully. Revision "+current.revision+".");list();return;}
 if(action==="delete"){if(current&&current.id===r.deleted){current=null;updateCurrent();if(state.tab==="Results"&&typeof window.wvlRenderResults==="function")window.wvlRenderResults();}status("Saved copy deleted.");list();}
});
function showExample(){
 if(!onlineConfig.seed){$("status").textContent="Example temporarily unavailable. Your personal assessment is unaffected.";return;}
 if(pending){$("status").textContent="Finish the current online operation before opening the example.";return;}
 if(!exampleMode){
  personal=clone(state);state=clone(onlineConfig.seed);exampleMode=true;
  panel.hidden=true;banner.hidden=false;$("exampleToggle").textContent="Back to my assessment";
 }else{
  state=personal||defaults();personal=null;exampleMode=false;banner.hidden=true;$("exampleToggle").textContent="Example";
 }
 if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();
 $("onlineOpen").disabled=exampleMode;$("save").disabled=exampleMode;$("import").disabled=exampleMode;
 $("reset").textContent=exampleMode?"Restore example":"Reset";
 render();updateCurrent();
 $("status").textContent=exampleMode?"Synthetic example only. Your own assessment is kept separately in this workspace.":"Your own assessment is restored. Save online or export before leaving.";
}
$("exampleToggle").onclick=showExample;
$("exampleRestore").onclick=()=>{if(exampleMode&&confirm("Restore the original synthetic example?")){state=clone(onlineConfig.seed);if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();render();}};
$("onlineOpen").onclick=()=>{if(exampleMode)return;panel.hidden=!panel.hidden;if(!panel.hidden){updateCurrent();list();}};
$("onlineClose").onclick=()=>{panel.hidden=true;};
$("onlineRefresh").onclick=list;
function saveOnline(newCopy){
 if(!$("onlineConsent").checked){status("Confirm the privacy and authorization notice first.");return;}
 if(!state.project.trim()){status("Enter a process or project name before saving.");return;}
 request("save",{state:stateSnapshot(),consent:true,...(!newCopy&&current?{id:current.id,revision:current.revision}:{})});
}
$("onlineSave").onclick=()=>saveOnline(false);
$("onlineNew").onclick=()=>saveOnline(true);
function download(){
 const data=stateSnapshot(),url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
 const a=document.createElement("a");a.href=url;a.download=exampleMode?"AI_Decision_Studio_SYNTHETIC_example.json":"AI_Decision_Studio_assessment.json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
}
$("export").onclick=download;
$("save").onclick=()=>{
 if(exampleMode)return;
 try{localStorage.setItem(KEY,JSON.stringify(stateSnapshot()));$("status").textContent="Saved in this browser. Export a copy for portability.";}
 catch(_){download();$("status").textContent="Browser storage unavailable. A local JSON copy was requested instead; check your downloads.";}
};
$("reset").onclick=()=>{
 if(pending)return;
 if(exampleMode){$("exampleRestore").click();return;}
 if(confirm("Reset this workspace? Saved online copies are not deleted.")){state=defaults();current=null;if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();render();updateCurrent();$("status").textContent="Blank assessment ready.";}
};
$("file").onchange=async e=>{
 try{
  if(exampleMode||pending)throw Error("Return to your own assessment first.");
  const file=e.target.files[0];if(!file)return;
  if(file.size>250000)throw Error("Assessment file is too large.");
  const x=JSON.parse(await file.text());
  if(!valid(x)||x.example===true)throw Error("Use a personal assessment JSON, not the synthetic example.");
  if(confirm("Replace the current workspace with this imported file?")){state=x;current=null;if(typeof window.wvlDecisionReset==="function")window.wvlDecisionReset();render();updateCurrent();$("status").textContent="Imported a local copy. Save online to create a new record.";}
 }catch(err){$("status").textContent="Import failed: "+err.message;}finally{e.target.value="";}
};
window.wvlDecisionBridge={snapshot:stateSnapshot,request,current:()=>current,isExample:()=>exampleMode};
// Prevent the original in-memory save handler from claiming a cloud save.
if(onlineConfig.draft&&valid(onlineConfig.draft)&&onlineConfig.draft.example!==true){state=clone(onlineConfig.draft);current=onlineConfig.savedItem||null;$("status").textContent=current?"Saved assessment reopened.":"Preliminary draft imported. Verify evidence and safeguards before formal review.";}
state.tab=onlineConfig.initial;render();updateCurrent();
if(!onlineConfig.seed){$("exampleToggle").disabled=true;$("exampleToggle").title="Example temporarily unavailable";}
if(onlineConfig.startExample)showExample();
// Match the portfolio's outer document scroll rather than a fixed inner pane.
let lastHeight=0,resizeQueued=false,printing=false;
function reportHeight(){
 if(resizeQueued||printing)return;
 resizeQueued=true;
 requestAnimationFrame(()=>{
  resizeQueued=false;if(printing)return;
  const main=document.querySelector("main"),note=document.querySelector(".wvl-method-note");
  if(!main)return;
  const bottom=Math.max(main.getBoundingClientRect().bottom,note?note.getBoundingClientRect().bottom:0);
  const height=Math.ceil(bottom+window.scrollY+12);
  if(Number.isFinite(height)&&Math.abs(height-lastHeight)>2){
   lastHeight=height;parent.postMessage({type:"wvl-height",channel:onlineConfig.channel,height},"*");
  }
 });
}
if(typeof ResizeObserver!=="undefined"){
 const observer=new ResizeObserver(reportHeight);
 for(const node of document.querySelectorAll("main,.wvl-method-note"))observer.observe(node);
}
window.addEventListener("resize",reportHeight);
window.addEventListener("beforeprint",()=>{printing=true;});
window.addEventListener("afterprint",()=>{printing=false;reportHeight();});
reportHeight();
})();
