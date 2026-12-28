"""Member-only improvement workflow backed by the existing Reader token."""
from copy import deepcopy
import json
import streamlit as st
from advisory_analytics import record_pdf
from work_value_currency import currency_of
from work_value_online import perform
from work_value_followthrough import *
from work_value_followthrough_pdf import decision_pdf
from page_work_value_improvement import render_design,render_test_preparation,render_value,render_agenda
from work_value_assistance import current_assistance, suggested_measures, worksheet, portfolio_attention, knowledge_patterns

PREFIX="wvl_follow_"
def _attempt(fn):
    try:return fn()
    except (ValueError,RuntimeError,TimeoutError,OSError,KeyError,TypeError):
        st.error("The action could not be confirmed. Reopen your saved record before retrying. No unconfirmed change is shown as saved.")
        return None

def _save(token,item,p,row):
    saved=_attempt(lambda:save_plan(token,item,p,row))
    if saved:
        from work_value_registration import mark
        if row is None:
            mark("plan_saved")
            st.session_state.setdefault(PREFIX+"created_ids",set()).add(item["id"])
        else:
            mark("progress_saved")
            if any(t["status"]!="Not started" for t in p["tasks"]):mark("first_action_saved")
        st.session_state[PREFIX+"notice"]="Improvement record saved."
        st.rerun()

def _text(label,value="",key=None):return st.text_input(label,value=value,max_chars=1000,key=key)
def _area(label,value="",key=None):return st.text_area(label,value=value,max_chars=6000,key=key)
def _select(label,options,value=None,key=None):return st.selectbox(label,options,index=options.index(value) if value in options else 0,key=key)
def _date(label,value="",key=None):return st.text_input(label,value=value,placeholder="YYYY-MM-DD or agreed milestone",max_chars=100,key=key)

def _pattern_help(token,state,objective,stages):
    try:patterns=knowledge_patterns(token,state,objective,stages)
    except (ValueError,RuntimeError,TimeoutError,OSError,KeyError,TypeError):return
    if patterns:
        with st.expander("Relevant improvement patterns",expanded=False):
            for pattern in patterns:
                st.write("**"+pattern["title"]+"**")
                st.write(pattern["recommendation"])
                st.caption("Evidence to collect: "+pattern["evidence_needed"]+" · Suggested owner: "+pattern["suggested_owner"])
                st.caption("Method library "+pattern["code"]+" · v"+pattern["version"]+" · Candidate guidance, not a confirmed finding")

def render_followthrough(token,open_view,open_saved):
    st.header("My improvement workspace")
    st.caption("Assess · Plan · Execute · Review · Decide. Your own records, not an automated approval workflow.")
    notice=st.session_state.pop(PREFIX+"notice",None)
    if notice:st.success(notice)
    result=_attempt(lambda:perform(token,{"action":"list"}))
    if result is None:return
    items=result["items"]
    plans=_attempt(lambda:list_plans(token))
    if plans is None:return
    if not items:
        st.info("Start a guided assessment, then save it and create your plan. Existing formal assessments also appear here.")
        st.button("Assess my problem",type="primary",on_click=open_view,args=("Guided assessment",))
        return
    by_id={x["assessment_id"]:x for x in plans}
    if st.toggle("Review my portfolio",key=PREFIX+"portfolio"):
        st.caption("Up to 100 most recently updated assessments. Progress is self-reported; modeled financial benefits are not aggregated as cash.")
        rows=[]
        for x in items:
            r=by_id.get(x["id"]);p=r["plan"] if r else None
            tasks=p["tasks"] if p else []
            reviews=p["reviews"] if p else []
            rows.append({"Assessment":x["title"],"Priority":p["priority"] if p else "Not assigned","Actions":f'{sum(t["status"]=="Completed" for t in tasks)}/{len(tasks)}' if p else "No plan","Next review":reviews[-1]["next_review"] if reviews else "Not set","Plan basis":"Current" if r and r["source_revision"]==x["revision"] else "Older revision" if r else "No plan"})
        try:
            attention={x["assessment_id"]:x for x in portfolio_attention(token)}
        except (ValueError,RuntimeError,TimeoutError,OSError,KeyError,TypeError):
            attention={}
        for report,item0 in zip(rows,items):
            a=attention.get(item0["id"])
            if a:
                report.update({"Needs attention":a["attention"],"Blocked":a["blocked_actions"],"Overdue":a["overdue_actions"],"Review due":"Yes" if a["review_due"] else "—"})
        st.dataframe(rows,hide_index=True,width="stretch")
        st.download_button("Download portfolio (JSON)",json.dumps(rows,ensure_ascii=False,indent=2),"studio-portfolio.json","application/json",on_click="ignore")
    labels={x["id"]:x["title"]+" · "+x["updated_at"][:10]+" · "+x["id"][:8] for x in items}
    selected=st.session_state.pop(PREFIX+"open_id",None)
    if selected in labels:st.session_state[PREFIX+"selection"]=selected
    aid=st.selectbox("Choose a saved assessment",list(labels),format_func=labels.get,key=PREFIX+"selection")
    data=_attempt(lambda:perform(token,{"action":"load","id":aid}))
    if data is None:return
    item,state=data["item"],data["state"]
    try:row=load_plan(token,aid)
    except (ValueError,RuntimeError,TimeoutError,OSError,KeyError,TypeError):
        st.error("Could not confirm whether a plan exists. Reopen this record before retrying.");return
    # A missing read must not be interpreted as permission to overwrite.
    if row is None:
        if aid in by_id:
            st.warning("The existing plan could not be reopened.")
            return
        st.write("Create a plan from this saved assessment. Formal evidence and decisions remain unchanged.")
        consent=st.checkbox("I am authorized to save this improvement plan in my private Reader account.",key=PREFIX+"create_consent")
        if st.button("Create improvement plan",type="primary",key=PREFIX+"create",disabled=not consent):
            _save(token,item,new_plan(state),None)
        st.button("Open this saved assessment in the Workbench",on_click=open_saved,args=(aid,),key=PREFIX+"formal_empty")
        return
    p=validate_plan(row["plan"]);c=p["context"];code=currency_of(p)
    from work_value_registration import mark
    if aid not in st.session_state.get(PREFIX+"created_ids",set()):mark("return_to_plan")
    st.subheader(item["title"])
    st.write(c["objective"] or "Objective not established")
    st.caption(c["depth"]+" · Plan revision "+str(row["revision"])+" · Assessment revision "+str(row["source_revision"]))
    st.caption("Assessment currency: "+code+" · All monetary records use this currency.")
    stale=row["source_revision"]!=item["revision"] or code!=currency_of(state)
    if stale:
        st.warning("The saved assessment has changed since this plan was created. Review and reconcile the plan before relying on its recommendations. The source revision remains recorded.")
        st.caption("Export the old plan and review its evidence against the current formal assessment; record the next decision explicitly. No old result is treated as current.")
    st.write(c["recommendation"])
    st.caption("Edits are stored only when you select a Save or Add action. Use authorized de-identified information. Deleting the parent assessment deletes its plan.")
    done=sum(t["status"]=="Completed" for t in p["tasks"])
    st.progress(done/max(len(p["tasks"]),1),text=f"{done}/{len(p['tasks'])} actions completed (self-reported)")
    pending=next((t for t in p["tasks"] if t["status"]!="Completed"),None)
    guidance=current_assistance(p,state,stale=stale)
    def focus_guidance():
        if guidance["section"] in ("Test plan","Improve workflow","Business value"):
            st.session_state[PREFIX+"advanced"]=True
        st.session_state[PREFIX+"section"]=guidance["section"]
    with st.container(border=True,key="wvl_follow_first_action"):
        st.caption("YOUR NEXT STEP · BASED ON YOUR SAVED RECORDS")
        st.subheader(guidance["title"])
        st.write(guidance["body"])
        st.button("Continue this step",type="primary",key=PREFIX+"continue_guidance",on_click=focus_guidance)
        if pending:
            st.caption("Next recorded action: "+pending["title"]+" · "+pending["owner"])
            if guidance["section"]!="Action plan":
                st.button("Open my action plan",key=PREFIX+"focus_action",on_click=lambda:st.session_state.update({PREFIX+"section":"Action plan"}))
        st.caption("Working guidance updates when you save new records. It does not change the original assessment or authorize a decision.")
        if c["depth"]!="Quick assessment":
            st.button("Improve my workflow",key=PREFIX+"design_focus",on_click=lambda:st.session_state.update({PREFIX+"section":"Improve workflow",PREFIX+"advanced":True}))
    advanced=c["depth"]!="Quick assessment" or st.toggle("Show workflow, comparison and value tools",key=PREFIX+"advanced")
    render_agenda(p,PREFIX+aid+"_"+str(row["revision"])+"_")
    sections=["Action plan","Evidence"]+(["Improve workflow","Test plan","Business value"] if advanced else [])+["Review results","Decision documents"]
    if st.session_state.get(PREFIX+"section") not in sections:st.session_state[PREFIX+"section"]="Action plan"
    section=st.radio("Continue your work",sections,horizontal=True,key=PREFIX+"section")
    key=PREFIX+aid+"_"+str(row["revision"])+"_"
    if section=="Action plan":
        for task in p["tasks"]:
            with st.expander(task["title"]+" · "+task["status"],expanded=task is pending):
                st.caption(task["stage"]+" · Work–Value Loop")
                st.write(task["action"])
                with st.form(key+task["id"]):
                    owner=_text("Accountable owner",task["owner"]);due=_date("Target date / milestone",task["due"])
                    status=_select("Progress",STATUSES,task["status"]);evidence=_area("Completion evidence / blocker",task["evidence"])
                    if st.form_submit_button("Save action"):
                        if status=="Completed" and not evidence.strip():st.warning("Record completion evidence first.")
                        else:
                            task.update(owner=owner,due=due,status=status,evidence=evidence);_save(token,item,p,row)
        with st.expander("Add a practical action"):
            with st.form(key+"add_action"):
                stage=_select("Methodological stage",STAGES);title=_text("Action title");action=_area("What will be done?");owner=_text("Accountable owner");due=_date("Target date / milestone")
                if st.form_submit_button("Add action"):
                    if not title.strip() or not action.strip():st.warning("Enter a title and activity.")
                    else:
                        p["tasks"].append(record(stage=stage,title=title,action=action,owner=owner,due=due,status=STATUSES[0],evidence=""));_save(token,item,p,row)
        priority=_select("Portfolio priority",PRIORITIES,p["priority"],key+"priority")
        if st.button("Save priority",key=key+"save_priority"):p["priority"]=priority;_save(token,item,p,row)
    elif section=="Evidence":
        st.caption("Record source references and observations, not confidential raw documents. A record is not verified evidence by itself.")
        ws=worksheet(item["title"],c["objective"])
        with st.container(border=True):
            st.subheader("Investigate the current work")
            st.write("**Start by walking through:** "+ws["scope"]+".")
            st.write("**Look for evidence in:** "+ws["sources"]+".")
            st.write("Observe representative eligible cases over an agreed window. Record start and finish, active work separately from waiting, corrections and exceptions; check the people and controls involved.")
            st.write("**Keep this safeguard:** "+ws["control"])
            st.caption("Suggested investigation, not a finding about your operation.")
            st.button("Open my success measures",key=key+"measure_focus",on_click=lambda:st.session_state.update({PREFIX+"section":"Review results"}))
        _pattern_help(token,state,c["objective"],("Diagnose","Reconstruct"))
        for e in p["evidence"]:
            with st.container(border=True):
                st.write(e["stage"]+" · "+e["source"]);st.write(e["observation"]);st.caption(e["date"]+" · "+e["owner"])
        with st.form(key+"evidence"):
            stage=_select("Methodological stage",STAGES);source=_text("Source / measurement reference");observation=_area("Observation, coverage and limitations");when=_date("Observation date",today());owner=_text("Evidence owner")
            if st.form_submit_button("Record evidence"):
                if not source.strip() or not observation.strip():st.warning("Record a source and observation.")
                else:p["evidence"].append(record(stage=stage,source=source,observation=observation,date=when,owner=owner));_save(token,item,p,row)
    elif section=="Improve workflow":
        render_design(p,state,item,key,lambda:_save(token,item,p,row),stale=stale)
        _pattern_help(token,state,c["objective"],("Reconstruct","Prove"))
    elif section=="Business value":
        render_value(p,item,key,lambda:_save(token,item,p,row),stale=stale)
    elif section=="Test plan":
        render_test_preparation(p,state,item,key,lambda:_save(token,item,p,row),stale=stale)
        st.caption("Plan a bounded comparison. Never execute without required authorization. A reported test result cannot clear a formal safeguard.")
        ws=worksheet(item["title"],c["objective"])
        with st.container(border=True):
            st.subheader("Design the comparison")
            st.write("**A · Current operation:** "+ws["scope"]+".")
            st.write("**B · Candidate redesign without AI:** "+ws["without_ai"]+".")
            st.write("**C · Candidate additional AI assistance:** "+ws["with_ai"]+".")
            st.write(ws["control"])
            st.caption("These are starting hypotheses. Adapt them to your measured constraint, actual process and authorization. A vs B isolates redesign; B vs C isolates added AI.")
        _pattern_help(token,state,c["objective"],("Reconstruct","Prove"))
        if not p["tests"]:
            st.caption("Start with the non-AI comparison and add AI only when there is a specific incremental hypothesis.")
        for t in p["tests"]:
            with st.expander(t["alternative"]+" · "+t["result"]):
                with st.form(key+t["id"]):
                    hypothesis=_area("Hypothesis / proposed change",t["hypothesis"]);sample=_area("Comparable sample and method",t["sample"]);threshold=_area("Acceptance criteria",t["threshold"]);safeguard=_area("Authorization, safeguards and recovery",t["safeguard"]);owner=_text("Test owner",t["owner"])
                    result=_select("Recorded test outcome",TEST_RESULTS,t["result"]);evidence=_area("Observed result and evidence",t["evidence"])
                    if st.form_submit_button("Save test design and result"):
                        if not all(v.strip() for v in (hypothesis,sample,threshold,safeguard,owner)) or (result!="Not run" and not evidence.strip()):st.warning("Complete the design; record evidence and limitations for a reported result.")
                        else:t.update(hypothesis=hypothesis,sample=sample,threshold=threshold,safeguard=safeguard,owner=owner,result=result,evidence=evidence);_save(token,item,p,row)
        with st.form(key+"test"):
            alt=_select("Alternative",("Current baseline","Redesign without AI","Conventional automation","AI-assisted redesign"))
            hypothesis=_area("Proposed change / hypothesis");sample=_area("Representative sample and comparison method");threshold=_area("Acceptance criteria and quality thresholds");safeguard=_area("Required authorization, human controls, exceptions and recovery");owner=_text("Test owner")
            if st.form_submit_button("Add test plan"):
                if not all(v.strip() for v in (hypothesis,sample,threshold,safeguard,owner)):st.warning("Complete the test design and safeguards.")
                else:p["tests"].append(record(alternative=alt,hypothesis=hypothesis,sample=sample,threshold=threshold,safeguard=safeguard,owner=owner,result=TEST_RESULTS[0],evidence=""));_save(token,item,p,row)
    elif section=="Review results":
        st.write("Suggested success measure: "+c["measure"])
        if not p["measures"]:
            new_measures=suggested_measures(item["title"],c["objective"],state["gates"][0]["fields"]["Sponsor / owner"] or "Confirm a process owner",currency=code)
            st.caption("Suggested editable measures are starting points, not observed performance.")
            if st.button("Add suggested measures",key=key+"seed_measures"):
                p["measures"].extend(new_measures);_save(token,item,p,row)
        st.caption("Compare actual observations using the same scope, unit and time basis. Capacity is not cash; record actual financial evidence separately.")
        _pattern_help(token,state,c["objective"],("Realize",))
        for m in p["measures"]:
            result,delta=measurement(m)
            with st.expander(m["name"]+" · "+result,expanded=True):
                st.write("Baseline / target / actual: "+" / ".join("Unknown" if m[k] is None else str(m[k]) for k in ("baseline","target","actual"))+" "+m["unit"])
                st.caption("Baseline: "+m["baseline_window"]+" · "+m["baseline_source"])
                if delta is not None:st.write(("Signed improvement" if m["direction"]!=DIRECTIONS[2] else "Change")+": "+f"{delta:,.2f} "+m["unit"])
                with st.form(key+m["id"]):
                    locked=any(m[k] is not None for k in ("baseline","target","actual"))
                    name=st.text_input("Measure name",value=m["name"],max_chars=1000,disabled=locked)
                    unit=st.text_input("Unit",value=m["unit"],max_chars=1000,disabled=locked)
                    direction=st.selectbox("Improvement direction",DIRECTIONS,index=DIRECTIONS.index(m["direction"]),disabled=locked)
                    owner=_text("Measure owner",m["owner"])
                    if locked:st.caption("To change a recorded measure's definition, add a separate measure; preserve its original meaning and evidence.")
                    baseline=st.number_input("Measured baseline",value=float(m["baseline"]) if m["baseline"] is not None else None);target=st.number_input("Target",value=float(m["target"]) if m["target"] is not None else None);bw=_text("Baseline window",m["baseline_window"]);bs=_area("Baseline source",m["baseline_source"]);actual=st.number_input("Actual observation",value=float(m["actual"]) if m["actual"] is not None else None);period=_text("Comparable measurement window",m["period"]);source=_area("Source and comparability notes",m["source"])
                    if st.form_submit_button("Save measurements"):
                        if not name.strip() or not unit.strip() or unit=="choose unit and direction":st.warning("Confirm the name, unit and direction of this measure.")
                        elif (actual is not None and (not period.strip() or not source.strip())) or (baseline is not None and (not bw.strip() or not bs.strip())):st.warning("Record the applicable measurement windows and sources.")
                        else:
                            before={k:m[k] for k in ("name","unit","direction","owner","baseline","target","actual","baseline_window","baseline_source","period","source")}
                            updated=dict(name=name,unit=unit,direction=direction,owner=owner,baseline=baseline,target=target,actual=actual,baseline_window=bw,baseline_source=bs,period=period,source=source)
                            if before!=updated and any(before[k] is not None for k in ("baseline","target","actual")):
                                p["evidence"].append(record(stage="Realize",source="Previous measurement — "+m["name"],observation=json.dumps(before,ensure_ascii=False),date=today(),owner=m["owner"]))
                            m.update(updated);_save(token,item,p,row)
                if not any(m[k] is not None for k in ("baseline","target","actual")):
                    if st.button("Remove unused measure",key=key+"remove_"+m["id"]):
                        p["measures"]=[x for x in p["measures"] if x["id"]!=m["id"]];_save(token,item,p,row)
        with st.form(key+"measure"):
            name=_text("Measure name");unit=_text("Unit (for example minutes, cases, "+code+")");direction=_select("Improvement direction",DIRECTIONS);baseline=st.number_input("Measured baseline",value=None);target=st.number_input("Proposed target",value=None);owner=_text("Measure owner");period=_text("Baseline window");source=_area("Source and limitations")
            if st.form_submit_button("Add success measure"):
                if not name.strip() or not unit.strip() or (baseline is not None and (not period.strip() or not source.strip())):st.warning("Specify the measure and unit; a measured baseline requires a window and source.")
                else:p["measures"].append(record(name=name,unit=unit,direction=direction,baseline=baseline,target=target,actual=None,baseline_window=period,baseline_source=source,period="",source="",owner=owner));_save(token,item,p,row)
        st.button("Compare estimated and observed value",key=key+"value_focus",on_click=lambda:st.session_state.update({PREFIX+"section":"Business value",PREFIX+"advanced":True}))
        st.subheader("Record the next decision")
        for r in p["reviews"]:st.write(r["date"]+" · "+r["decision"]+" — "+r["reason"]);st.caption("Owner: "+r["owner"]+" · Next review: "+r["next_review"])
        with st.form(key+"review"):
            decision=_select("Next step",DECISIONS);reason=_area("Evidence, rationale and unresolved conditions");owner=_text("Accountable decision owner");due=_date("Next review")
            if st.form_submit_button("Save review"):
                if not all(v.strip() for v in (reason,owner,due)):st.warning("Record rationale, owner and review point.")
                else:p["reviews"].append(record(date=today(),decision=decision,reason=reason,owner=owner,next_review=due));_save(token,item,p,row)
    else:
        history=_attempt(lambda:perform(token,{"action":"result_history","id":aid}))
        formal=next((x for x in (history or {}).get("results",[]) if x["input_revision"]==item["revision"]),None)
        st.caption("Documents use the saved plan. A formal result is included only if retained for the current assessment revision.")
        kinds=["Decision summary","Action and evidence plan"]+(["Business case","Test and review pack"] if advanced else [])+["Full improvement record","Advisory discussion brief"]
        with st.container(key="wvl_follow_documents",border=True):
            for kind in kinds:
                try:pdf=decision_pdf(kind,item,row,formal,state=state)
                except Exception:
                    st.error("PDF could not be prepared. Export the structured record instead.");break
                st.download_button("Download "+kind+" (PDF)",pdf,"studio-"+kind.lower().replace(" ","-")+".pdf","application/pdf",key=key+kind,on_click=record_pdf,args=("studio-report",))
            st.download_button("Export improvement record (JSON)",json.dumps({"assessment":state,"plan":row},ensure_ascii=False,indent=2),"studio-improvement.json","application/json",key=key+"json",on_click="ignore")
        st.markdown("[Explore Executive Advisory](?page=advisory). Share a downloaded decision document only if you choose and are authorized. Requests are separate and subject to availability.")
    from studio_feedback import render_feedback
    render_feedback({"Action plan":"guidance","Evidence":"evidence","Improve workflow":"design","Test plan":"tests","Business value":"value","Review results":"results","Decision documents":"documents"}[section],member=True,key="improvement")
    st.divider()
    st.button("Open this saved assessment for formal review",on_click=open_saved,args=(aid,),key=key+"formal")
    st.caption("The Workbench opens this exact saved assessment. Plan changes never change formal evidence or decision gates.")

def save_guided_plan(token,d,detailed,open_view):
    if not d.get("outcome","").strip():
        st.warning("Choose your intended outcome first.");return
    state=to_enterprise(d)
    pending=st.session_state.get(PREFIX+"pending")
    # Recover the exact saved assessment if creating its plan failed.
    if pending and pending.get("state")==state:
        item=pending["item"]
    else:
        saved=_attempt(lambda:perform(token,{"action":"save","state":state,"consent":True}))
        if not saved:return
        item=saved["item"]
        st.session_state[PREFIX+"pending"]={"state":state,"item":item}
    def finish():
        return load_plan(token,item["id"]) or save_plan(token,item,new_plan(state,d,include_estimates=detailed))
    row=_attempt(finish)
    if row:
        st.session_state.pop(PREFIX+"pending",None)
        st.session_state[PREFIX+"open_id"]=item["id"]
        from work_value_registration import finish_transfer
        finish_transfer(token)
        st.session_state.setdefault(PREFIX+"created_ids",set()).add(item["id"])
        st.session_state[PREFIX+"section"]="Action plan"
        st.session_state[PREFIX+"notice"]="Your improvement plan is saved. Start with the first recommended action below."
        open_view("My improvements");st.rerun()
