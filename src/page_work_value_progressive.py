"""Shared public and member guided entry, with optional detailed economics."""
import json
from copy import deepcopy
from work_value_field_help import field_help
from work_value_currency import CURRENCIES,GUIDED_MONEY,currency_of,currency_label,estimate_label
import streamlit as st
from work_value_choices import CATALOG, OTHER, initial_single, initial_multiple, resolve_single, resolve_multiple
from work_value_progressive import DEFAULT, EXAMPLES, SCOPES, INTENTS, RISKS, CONSTRAINTS, MATERIALITY, QUICK, BUSINESS, ENTERPRISE, preliminary, recommended_depth, to_enterprise

DRAFT="wvl_progress_draft"
KEY="wvl_progress_"
def has_personal_draft(d):
    return isinstance(d, dict) and d.get("example") is False and any(d.get(k)!=v for k,v in DEFAULT.items() if k!="example")


def reset_progress(example=None):
    st.session_state[DRAFT]=deepcopy(EXAMPLES[example] if example else DEFAULT)
    st.session_state.pop(KEY+"detailed",None)
    for k in list(st.session_state):
        if str(k).startswith(KEY+"field_") or str(k).startswith(KEY+"ui_"):
            del st.session_state[k]
    if example=="report":
        st.session_state[KEY+"ui_compare"]=True

def open_progress(example=None):
    reset_progress(example)
    st.query_params.from_dict({"page":"work-value-demo","view":"assess"})

def render_progressive(*, member=False, on_enterprise=None, on_plan=None):
    st.html("""<style>
/* The native portfolio shell intentionally removes global page padding.
   Restore a responsive reading measure and gutters only in the Studio. */
.st-key-wvl_progress_panel {
  box-sizing:border-box!important;width:calc(100% - 48px)!important;
  max-width:980px!important;margin:24px auto 36px!important;min-width:0!important;
  color:#182c41;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;
}
.st-key-wvl_progress_panel :is(.st-key-wvl_progress_decision,.st-key-wvl_progress_comparison,.st-key-wvl_progress_result,.st-key-wvl_progress_join_card,.st-key-wvl_progress_example_join_card,.st-key-wvl_progress_member_next) {
  box-sizing:border-box;min-width:0;padding:clamp(16px,2.4vw,28px)!important;
}
.st-key-wvl_progress_panel :is(h1,h2,h3,h4,h5,h6) {
  font-family:Georgia,serif!important;font-weight:500!important;
  color:#182c41!important;line-height:1.24!important;letter-spacing:-.015em;
  overflow-wrap:break-word;
}
.st-key-wvl_progress_panel h2 {font-size:clamp(26px,3vw,34px)!important}
.st-key-wvl_progress_panel h3 {font-size:clamp(22px,2.5vw,28px)!important}
.st-key-wvl_progress_panel :is(p,label,button,input,textarea,[role="combobox"],[data-baseweb="select"],[data-baseweb="tag"]) {
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif!important;
}
.st-key-wvl_progress_panel :is(p,label) {line-height:1.55!important;overflow-wrap:anywhere}
.st-key-wvl_progress_panel [data-testid="stMarkdownContainer"] {min-width:0;overflow-wrap:anywhere}
.st-key-wvl_progress_panel [data-testid="stCaptionContainer"] p {color:#536779!important;font-size:13px!important}
.st-key-wvl_progress_panel button {min-height:44px;white-space:normal}
.st-key-wvl_progress_panel :is(input,textarea,[role="combobox"]) {font-size:16px!important;min-width:0}
.st-key-wvl_progress_panel [data-testid="stVerticalBlock"] {min-width:0}
.st-key-wvl_progress_panel .wvl-progress-head {background:#132d43;color:#fff;padding:clamp(20px,3vw,32px);border-bottom:3px solid #b17b58}
.st-key-wvl_progress_panel .wvl-progress-head h2 {color:#fff!important;margin:0 0 10px}
.st-key-wvl_progress_panel .wvl-progress-head p {color:#e1ebf2!important;margin:0}
@media(max-width:768px) {
  .st-key-wvl_progress_panel {width:calc(100% - 36px)!important;margin:18px auto 28px!important}
}
@media(max-width:480px) {
  .st-key-wvl_progress_panel {width:calc(100% - 32px)!important}
  .st-key-wvl_progress_panel :is(.st-key-wvl_progress_decision,.st-key-wvl_progress_comparison,.st-key-wvl_progress_result,.st-key-wvl_progress_join_card,.st-key-wvl_progress_example_join_card,.st-key-wvl_progress_member_next) {padding:16px!important}
}
</style>""")
    from work_value_registration import ready,preview,begin_join,mark,PREFIX as JOIN_PREFIX
    if not member: mark("visit")
    with st.container(key="wvl_progress_panel"):
        st.html('<section class="wvl-progress-head"><h2>Start with your business problem</h2><p>Tell us about the process you want to improve. Use the ? beside each question for guidance and an example, and leave unknown values blank. Your answers help the Studio suggest next actions and the assessment depth that fits your decision.</p></section>')
        st.caption("Use fictional information or authorized information with identifying details removed. Your assessment stays in this session unless you choose to transfer a temporary draft during registration or save it in your verified workspace.")
        st.caption("Loading a learning example or starting over replaces this temporary guided draft. Export your work first if you need it.")
        replacing = has_personal_draft(st.session_state.get(DRAFT))
        replace_ok = not replacing or st.checkbox("Replace my current temporary assessment (export it first if you need it).", key=KEY+"ui_replace_confirm")
        cols=st.columns(3)
        for col,label,example in zip(cols,("Try weekly reporting","Try invoice reconciliation","Start my own assessment"),("report","invoice",None)):
            with col:
                st.button(label,key=KEY+"preset_"+str(example),on_click=reset_progress,args=(example,),width="stretch",disabled=not replace_ok)
        with st.expander("Resume a portable guided draft"):
            incoming=st.file_uploader("Guided draft JSON (replaces this temporary draft)",type=["json"],key=KEY+"import_guided",help=field_help("import"))
            if incoming is not None and st.button("Import guided draft",key=KEY+"confirm_import",disabled=not replace_ok):
                from work_value_followthrough import validate_guided
                try:
                    if incoming.size>120000:raise ValueError("File too large")
                    loaded=validate_guided(json.loads(incoming.getvalue()))
                    reset_progress();st.session_state[DRAFT]=loaded;st.rerun()
                except (ValueError,TypeError,KeyError):st.warning("This is not a valid personal guided draft.")
        d=deepcopy(st.session_state.get(DRAFT,DEFAULT))
        d["currency"]=currency_of(d)
        if d["example"]:
            st.info("Fictional learning example. All numeric values are illustrative assumptions, not measured performance. Select Start my own assessment to create a personal draft.")
        def field(k,label,choices=None,help=None):
            help=field_help(k)
            key=KEY+"field_"+k
            if choices:
                if key not in st.session_state:
                    st.session_state[key]=d[k]
                d[k]=st.selectbox(label,choices,key=key,help=help)
                return
            # Catalog widgets have separate keys to safely migrate earlier
            # free-text drafts, and preserve the original string data contract.
            options=CATALOG[k]
            choice_key=key+"_choice"
            custom_key=key+"_custom"
            multi=k in ("evidence","alternatives")
            initial, custom=initial_multiple(d[k],options) if multi else initial_single(d[k],options)
            if choice_key not in st.session_state:
                st.session_state[choice_key]=initial
            if multi:
                selected=st.multiselect(label,options+[OTHER],key=choice_key,placeholder="Select one or more options",help=help)
                use_custom=OTHER in selected
            else:
                selected=st.selectbox(label,options+[OTHER],index=None,key=choice_key,placeholder="Search or choose an option",help=help)
                use_custom=selected==OTHER
            extra=""
            if use_custom:
                if custom_key not in st.session_state:
                    st.session_state[custom_key]=custom
                extra=st.text_area("Specify "+{"project":"your task or process","outcome":"your intended outcome","owner":"the accountable role","evidence":"other evidence or context","alternatives":"other alternatives"}[k],
                                   key=custom_key,max_chars=150 if k=="project" else 2000,height=80,help=field_help("other"))
            d[k]=resolve_multiple(selected,extra) if multi else resolve_single(selected,extra)
        with st.container(border=True,key="wvl_progress_decision"):
            st.subheader("1. Describe the decision")
            st.caption("Search the dropdowns by keyword. Choose Other — specify if your situation is not listed. Select the ? beside each field for help and an example.")
            field("project","What task or process would you like to improve?")
            field("outcome","What should improve?")
            field("constraint","What is the main difficulty?",CONSTRAINTS)
            field("scope","How much of the operation is affected?",SCOPES)
            field("intent","What decision comes next?",INTENTS)
            field("risk","Could the change materially affect safety, rights, privacy, financial decisions or critical operations?",RISKS,help="If you are unsure, choose Not established. This is not a compliance classification.")
            if d["intent"] in INTENTS[2:]: field("materiality","What investment or commitment is involved?",MATERIALITY)
        depth=recommended_depth(d)
        st.subheader(depth)
        st.caption("The suggested assessment level reflects the scope, commitment and possible consequences of your decision. Even a simple task needs review by the responsible people if it involves significant risk.")
        detailed=depth!=QUICK
        if not detailed:
            if KEY+"ui_compare" not in st.session_state:
                st.session_state[KEY+"ui_compare"] = bool(st.session_state.get(KEY+"detailed",False))
            detailed=st.checkbox("Compare estimated time and costs (optional)",key=KEY+"ui_compare",help=field_help("compare"))
        if detailed:
            with st.container(border=True,key="wvl_progress_comparison"):
                st.subheader("2. Compare the alternatives")
                st.caption("Choose relevant evidence and alternatives from the lists. Your selections describe what you know; the Studio does not verify them. Use the ? beside any field for guidance.")
                field("owner","Who owns the process or decision?")
                field("evidence","What evidence do you have? (optional)")
                field("alternatives","What could change without AI, and what could AI add? (optional)")
                st.caption("Enter estimates only where meaningful. Leave unknown values blank; zero means an actual zero. Time is active handling, not elapsed waiting. Use one currency for all monetary inputs.")
                for k,label,maxval in [("volume","Cases per month",1e9),("original","Current minutes per case",1e6),("redesign","Redesigned without AI: minutes per case",1e6),("ai","Redesigned with AI: minutes per case",1e6)]:
                    key=KEY+"field_"+k
                    if key not in st.session_state: st.session_state[key]=float(d[k]) if d[k] is not None else None
                    d[k]=st.number_input(label,min_value=0.,max_value=float(maxval),step=1.,key=key,value=None,help=field_help(k))
                is_report=d["example"] and d["project"]==EXAMPLES["report"]["project"]
                finance=st.container(key="wvl_progress_reporting_finance",border=True) if is_report else st.expander("Add financial assumptions",expanded=False)
                with finance:
                    if is_report: st.markdown("**Financial assumptions — fictional example**")
                    locked=d["example"] or any(st.session_state.get(KEY+"field_"+k,d.get(k)) is not None for k in GUIDED_MONEY)
                    if KEY+"field_currency" not in st.session_state:st.session_state[KEY+"field_currency"]=d["currency"]
                    d["currency"]=st.selectbox("Assessment currency",CURRENCIES,key=KEY+"field_currency",format_func=currency_label,disabled=locked,help=field_help("currency"))
                    if d["example"]:
                        st.caption("Fictional example uses SEK. Start your own assessment to choose another currency.")
                    elif locked:
                        def clear_money():
                            for k in GUIDED_MONEY:
                                st.session_state[DRAFT][k]=None
                                st.session_state[KEY+"field_"+k]=None
                        st.caption("Currency is locked while amounts exist. Changing currency requires re-entering amounts; no exchange-rate conversion is performed.")
                        st.button("Clear monetary amounts to change currency",key=KEY+"clear_money",on_click=clear_money)
                    else:st.caption("All monetary amounts and results use this currency. It is saved with your assessment.")
                    for k,label,maxval in [("value","Value per released hour (SEK)",1e9),("capture","Estimated economic capture (%)",100),("red_run","Redesign recurring cost per month (SEK)",1e12),("run","Incremental AI recurring cost per month (SEK)",1e12),("red_inv","Redesign one-time investment (SEK)",1e12),("ai_inv","Incremental AI one-time investment (SEK)",1e12),("months","Steady-state months in first year",12)]:
                        key=KEY+"field_"+k
                        if key not in st.session_state: st.session_state[key]=float(d[k]) if d[k] is not None else None
                        d[k]=st.number_input(label.replace("SEK",d["currency"]),min_value=0.,max_value=float(maxval),step=1.,key=key,value=None,help=field_help(k))
        st.session_state[DRAFT]=deepcopy(d)
        st.session_state[KEY+"detailed"]=bool(detailed)
        r=preliminary(d,include_estimates=detailed)
        if not member and not d["example"] and d["project"].strip():mark("assessment_started")
        if not member and ready(d):mark("assessment_completed")
        if not member and d["example"]:mark("example_explored")
        with st.container(key="wvl_progress_result",border=True):
            st.caption(r["depth"].upper()+" · PRELIMINARY GUIDANCE · NOT AN APPROVAL")
            st.caption("Updated as you change your answers.")
            if d["project"].strip():
                st.write(d["project"])
            st.subheader(r["title"])
            if d["outcome"].strip(): st.write("**Your objective:** "+d["outcome"])
            st.write(r["basis"])
            st.write("**Measure success:** "+r["measure"])
            st.markdown("**Your next three actions**")
            labels=("Establish the baseline","Compare operating alternatives","Decide the next commitment")
            if not d["project"].strip() or not d["outcome"].strip(): labels=("Define the decision","Identify a measure","Confirm applicable controls")
            for i,(owner,action) in enumerate(r["actions"],1):
                st.markdown(f"**{i}. {labels[i-1]}**")
                st.write(action)
                st.caption("Suggested owner: "+owner)
            if detailed:
                st.write(r["economics"])
                if any(v is not None for v in r["estimate"].values()):
                    st.caption("Estimates in "+d["currency"]+". For quality, service or risk outcomes, record the measures and evidence separately rather than force a financial value.")
                for label,k in (("Monthly hours from redesign","redesign_hours"),("Additional monthly hours from AI","incremental_ai_hours"),("Monthly redesign net (SEK)","redesign_monthly"),("Monthly incremental AI net (SEK)","incremental_ai_monthly"),("First-year redesign net (SEK)","redesign_first_year"),("First-year incremental AI net (SEK)","incremental_ai_first_year")):
                    v=r["estimate"][k]
                    if v is not None: st.write(label.replace("SEK",d["currency"])+": "+f"{v:,.1f}")
                missing=sum(v is None for v in r["estimate"].values())
                if missing: st.caption("Missing estimates: "+str(missing)+" of 6 measures. Add the relevant time, cost and capture inputs above if you need an economic comparison; otherwise keep the decision focused on operational outcomes.")
            st.caption(r["scope"])
        # Lead with the next useful activity, not file formats or advanced tools.
        if not member and ready(d):
            with st.container(border=True,key="wvl_progress_join_card"):
                st.caption("YOUR NEXT STEP · FREE PRIVATE WORKSPACE")
                st.subheader("Turn your assessment into a working improvement plan")
                try: plan=preview(d,detailed)
                except (ValueError,KeyError,TypeError):
                    plan=None
                if plan:
                    st.write("**Your plan preview**")
                    for task in plan["tasks"]:
                        st.write("**"+task["title"]+"** — "+task["owner"])
                    st.write("**Start here:** "+plan["tasks"][0]["action"])
                    st.caption("Success measure: "+plan["context"]["measure"])
                    st.caption("Your plan keeps your objective, suggested actions, success measures and unresolved questions together. After saving, you can assign owners and set milestones.")
                st.write("Save your work, follow the suggested next activity, develop an editable workflow, prepare comparison tests and record actual outcomes. Keep your selected currency and download decision documents. Use formal review only when needed.")
                st.button("Create my free workspace and continue",type="primary",width="stretch",key=KEY+"join",on_click=begin_join,args=(d,detailed))
                st.button("I already have an account — continue",width="stretch",key=KEY+"join_existing",on_click=begin_join,args=(d,detailed),kwargs={"returning":True})
                st.caption("Free Reader account · Email verification · No payment details. You can choose to transfer your temporary draft; saving it permanently requires a separate confirmation.")
        elif not member and d["example"]:
            with st.container(border=True,key="wvl_progress_example_join_card"):
                st.subheader("Apply this approach to your own work")
                st.write("The example is fictional. Start your own assessment, or open a free workspace to create an improvement plan, collect evidence and track outcomes.")
                st.button("Start my own business assessment",key=KEY+"example_own",type="primary",on_click=reset_progress)
                st.button("Create my free workspace",key=KEY+"example_join",on_click=begin_join)
        if member and ready(d) and on_plan:
            with st.container(border=True,key="wvl_progress_member_next"):
                st.subheader("Create your improvement plan")
                if st.session_state.get(JOIN_PREFIX+"resumed"):
                    st.success("Your assessment has been restored. Confirm the inputs above, then save your plan to begin the first action.")
                st.write("Save your assessment, organize actions, record evidence and test results, and review actual outcomes in your private workspace.")
                consent=st.checkbox("I understand my assessment and plan will be stored in my Reader account and I am authorized to save this information.",key=KEY+"plan_consent",help=field_help("consent"))
                if st.button("Save assessment and create improvement plan",type="primary",width="stretch",disabled=not consent,key=KEY+"create_plan"):
                    on_plan(d,detailed)
        if has_personal_draft(d):
            with st.expander("Download or export your assessment"):
                lines=["AI Decision Studio — Preliminary decision",d["project"],d["outcome"],"Assessment currency: "+d["currency"],"Assessment depth: "+r["depth"],"Recommendation: "+r["title"],"Basis: "+r["basis"],"Measure success: "+r["measure"],"Next decision: "+r["decision"],"",*(f"{i}. {action} (Suggested owner: {owner})" for i,(owner,action) in enumerate(r["actions"],1)),"",r["economics"],r["scope"]]
                for k,v in r["estimate"].items():
                    if not detailed: break
                    lines.append(estimate_label(k,d["currency"])+": "+("Not established" if v is None else f"{v:,.1f}"))
                st.download_button("Download decision and next actions", "\n".join(lines),file_name="AI_Decision_Studio_preliminary.txt",mime="text/plain",key=KEY+"report",on_click="ignore")
                st.download_button("Export guided draft (JSON)",json.dumps(d,ensure_ascii=False,indent=2),file_name="AI_Decision_Studio_Guided_Draft.json",mime="application/json",key=KEY+"guided_export",on_click="ignore")
                if ready(d):
                    seed=to_enterprise(d)
                    st.download_button("Export draft for the full Workbench (JSON)",json.dumps(seed,ensure_ascii=False,indent=2),file_name="AI_Decision_Studio_assessment.json",mime="application/json",key=KEY+"export_draft",on_click="ignore")
            if member and on_enterprise and ready(d):
                st.caption("This starts a new unsaved full Workbench draft. Save or export any previous unsaved Workbench first.")
                if st.button("Continue this draft in the full Workbench",type="primary",key=KEY+"handoff"):
                    on_enterprise(seed)
                    st.rerun()
        if ready(d) or d["example"]:
            from studio_feedback import render_feedback
            render_feedback("assessment" if not d["example"] else "case",member=member,key="guided")
        if not member:
            if not ready(d) and not d["example"]:
                st.button("Create or open my free workspace",key=KEY+"footer_join",on_click=begin_join)
            st.markdown("[Explore the enterprise rental case](?page=work-value-demo) · [Read the handbook](?page=work-value-demo&view=guide)")
        elif depth==ENTERPRISE:
            st.caption("Formal review uses the existing five instruments, evidence gates and decision engine. This screen never clears them.")
