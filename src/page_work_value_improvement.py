"""Progressive customer tools, sharing the existing save and revision workflow."""
import streamlit as st
from work_value_currency import currency_of
from work_value_improvement import design_candidates,test_candidates,value_comparison,agenda,review_calendar,STRATEGIES,VALUE_FIELDS
from work_value_followthrough import record

def render_design(plan,state,item,key,save,*,stale=False):
    owner=state["gates"][0]["fields"]["Sponsor / owner"] or "Confirm a process owner"
    st.subheader("Design a better way of working")
    st.caption("Start from actual observations, not the suggested map. A is today; B improves the work without AI; C adds AI only where justified.")
    if stale:
        st.warning("Your assessment has changed. Reconcile its scope before using these hypotheses for a new commitment.")
    if not plan.get("design"):
        suggestions=design_candidates(item["title"],owner)
        st.write("Suggested activities to investigate:")
        st.write(" → ".join(x["activity"] for x in suggestions))
        if st.button("Prepare my editable workflow",key=key+"design_seed"):
            plan["design"]=suggestions;save()
    for i,r in enumerate(plan.get("design",[])):
        with st.expander(str(i+1)+". "+r["activity"]+" · "+r["strategy"],expanded=i==0):
            with st.form(key+"design_"+r["id"]):
                activity=st.text_input("Activity",r["activity"],max_chars=200)
                current=st.text_area("A · What happens today? (observed)",r["current"],max_chars=1000)
                strategy=st.selectbox("Candidate change",STRATEGIES,index=STRATEGIES.index(r["strategy"]))
                b=st.text_area("B · Redesign without AI",r["without_ai"],max_chars=1500)
                c=st.text_area("C · Additional AI contribution (optional)",r["with_ai"],max_chars=1500)
                who=st.text_input("Activity owner",r["owner"],max_chars=200)
                control=st.text_area("Controls, exceptions and recovery",r["control"],max_chars=1500)
                evidence=st.text_area("Observation source / evidence",r["evidence"],max_chars=1500)
                if st.form_submit_button("Save workflow activity"):
                    if not activity.strip() or not b.strip() or not who.strip() or not control.strip() or (current.strip() and not evidence.strip()):st.warning("Record the owner, non-AI design, controls and source of any observed current state.")
                    else:r.update(activity=activity,current=current,strategy=strategy,without_ai=b,with_ai=c,owner=who,control=control,evidence=evidence);save()
            if st.button("Remove activity",key=key+"remove_design_"+r["id"]):
                plan["design"]=[x for x in plan["design"] if x["id"]!=r["id"]];save()
    if plan.get("design") and len(plan["design"])<20:
        if st.button("Add another activity",key=key+"design_add"):
            plan["design"].append(record(activity="New activity",current="",strategy="Retain",without_ai="",with_ai="",owner=owner,control="",evidence=""));save()
    if plan.get("design"):
        st.caption("Draft workflow: "+" → ".join(x["activity"] for x in plan["design"]))
        st.caption("Next: use the comparison tools to prepare a test. No workflow edit authorizes an operational change.")

def render_test_preparation(plan,state,item,key,save,*,stale=False):
    owner=state["gates"][0]["fields"]["Sponsor / owner"] or "Confirm a process owner"
    with st.expander("Prepare tests from my workflow",expanded=not plan["tests"]):
        st.caption("Reuse your saved workflow and measure targets. Review the sample, thresholds and controls before testing. AI is optional.")
        ai=st.checkbox("Include an incremental AI comparison",key=key+"include_ai",value=False)
        candidates=test_candidates(plan,item["title"],owner,include_ai=ai)
        if candidates:
            for t in candidates:st.write("**"+t["alternative"]+"** — "+t["hypothesis"])
            if st.button("Add suggested test drafts",key=key+"test_seed",disabled=stale):
                plan["tests"].extend(candidates);save()
        else:st.caption("The selected alternatives already have test records. Edit them below; earlier outcomes are not overwritten.")
        # Explicit refresh only for unexecuted drafts. Never rewrite a reported result.
        refreshed={t["alternative"]:t for t in test_candidates(plan,item["title"],owner,include_ai=ai,include_existing=True)}
        eligible=[t for t in plan["tests"] if t["result"]=="Not run" and not t["evidence"].strip() and t["alternative"] in refreshed]
        if eligible and plan.get("design"):
            st.caption("Refresh unrun hypotheses and acceptance criteria from the current workflow and targets. Your test owner, sample and safeguards are preserved.")
            if st.button("Refresh unrun test drafts",key=key+"test_refresh",disabled=stale):
                for t in eligible:
                    d=refreshed[t["alternative"]]
                    t.update(hypothesis=d["hypothesis"],threshold=d["threshold"])
                save()

def render_value(plan,item,key,save,*,stale=False):
    code=currency_of(plan)
    st.subheader("Estimated versus observed value")
    st.caption("Assessment currency: "+code+" · Enter all captured benefits and costs in this currency.")
    st.caption("Use comparable monthly eligible workload and active handling time, not elapsed waiting. Record actual captured benefit separately from hours. All values are self-reported, not Finance-verified.")
    if stale:st.warning("The estimate is based on an older assessment revision. Do not rely on its comparison until reconciled.")
    labels={"redesign_hours":"Capacity from redesign (h/month)","incremental_ai_hours":"Additional AI capacity (h/month)","redesign_monthly":"Redesign net ("+code+"/month)","incremental_ai_monthly":"Incremental AI net ("+code+"/month)"}
    def fmt(x):return "Not established" if x is None else f"{x:,.2f}"
    for v in reversed(plan.get("value_records",[])):
        with st.expander(v["period"]+" · "+v["scope"],expanded=v is plan["value_records"][-1]):
            actual=value_comparison(v);est=plan["context"]["estimates"]
            st.dataframe([{"Measure":label,"Original estimate":fmt(est.get(k)),"Recorded observation":fmt(actual[k])} for k,label in labels.items()],hide_index=True,width="stretch")
            st.caption("Before interpreting differences, confirm the original estimate uses the same workload, scope, cost boundaries and benefit-capture definition. Side-by-side figures alone do not prove a variance.")
            st.caption("Source and comparability: "+v["source"]+" · Owner: "+v["owner"])
            st.caption("Recorded net = captured benefit minus actual additional recurring cost. One-time investment is excluded from monthly net; do not treat it as payback.")
            st.caption("Raw observations: "+", ".join(k+"="+fmt(v[k]) for k in VALUE_FIELDS))
    if len(plan.get("value_records",[]))>=24:
        st.warning("Observation limit reached. Export the record before starting another assessment cycle.");return
    with st.expander("Record a comparable monthly observation",expanded=not plan.get("value_records")):
        with st.form(key+"value"):
            period=st.text_input("Month / measurement window",max_chars=100)
            scope=st.text_input("Comparable eligible workload and exclusions",max_chars=500)
            source=st.text_area("Evidence references, comparison basis and limitations",max_chars=1500)
            owner=st.text_input("Accountable benefits owner",max_chars=200)
            volume=st.number_input("Comparable cases per month",min_value=0.0,value=None)
            a=st.number_input("A · Current active minutes per case",min_value=0.0,value=None)
            b=st.number_input("B · Redesign active minutes per case",min_value=0.0,value=None)
            c=st.number_input("C · AI-assisted active minutes per case",min_value=0.0,value=None)
            bc=st.number_input("B · Captured monthly benefit ("+code+")",min_value=0.0,value=None)
            br=st.number_input("B · Additional monthly recurring cost ("+code+")",min_value=0.0,value=None)
            cc=st.number_input("C · Additional captured monthly benefit versus B ("+code+")",min_value=0.0,value=None)
            cr=st.number_input("C · Additional monthly recurring cost versus B ("+code+")",min_value=0.0,value=None)
            confirmed=st.checkbox("I have checked the comparison uses the same workload and measurement basis; any monetary capture is separately evidenced, not assumed from released hours.")
            if st.form_submit_button("Save observed value"):
                vals=dict(zip(VALUE_FIELDS,(volume,a,b,c,bc,br,cc,cr)))
                if not confirmed or not all(x.strip() for x in (period,scope,source,owner)) or not any(x is not None for x in vals.values()) or volume==0:
                    st.warning("Confirm comparability, evidence and owner; leave unknowns blank. Use positive workload if entered.")
                else:plan.setdefault("value_records",[]).append(record(period=period,scope=scope,source=source,owner=owner,**vals));save()

def render_agenda(plan,key):
    entries=agenda(plan)
    if entries:
        with st.expander("My review agenda · "+str(len(entries))+" items",expanded=False):
            st.dataframe(entries,hide_index=True,width="stretch")
            st.download_button("Add review reminders to my calendar (.ics)",review_calendar(plan),"studio-reviews.ics","text/calendar",key=key+"calendar",on_click="ignore")
            st.caption("Import the calendar file yourself. No email or external notification is sent; only generic review titles and dates are included.")
