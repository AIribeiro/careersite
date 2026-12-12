"""Evidence-led working assistance. Read-only advice; no formal gate mutations."""
from datetime import date
import re
from work_value_guidance import profile
from work_value_progressive import ENTERPRISE

LOW="Lower is better"
HIGH="Higher is better"
THRESHOLD="Maintain / meet threshold"

# Editable measures, never invented baselines, targets or actuals.
METRIC_PATTERNS=(
    (("waiting","handoff","turnaround","response time","backlog","overdue","on-time"),("Elapsed time from intake to completion","minutes/case",LOW)),
    (("forecast accuracy","planning reliability"),("Forecast error","%",LOW)),
    (("safety","risk","compliance","control effectiveness","exception detection","auditability","resilience","availability"),("Missed required controls","count per review period",LOW)),
    (("customer satisfaction","accessibility","employee experience"),("Affected-user satisfaction","score using agreed scale",HIGH)),
    (("revenue","margin"),("Contribution after relevant costs","SEK/month",HIGH)),
    (("operating costs","hiring","contractor","cost"),("Actual avoidable expenditure","SEK/month",LOW)),
    (("capacity","throughput","resource allocation"),("Completed eligible work","cases/month",HIGH)),
    (("error","quality","accuracy","consistency","decision quality"),("First-time-right rate","%",HIGH)),
    (("knowledge","information"),("Time to find usable information","minutes/case",LOW)),
    (("sustainability","resource consumption"),("Resource consumption per completed case","agreed resource unit/case",LOW)),
    (("effort","manual","administrative","time","preparation","waste"),("Active handling time","minutes/case",LOW)),
)

def measure_specs(project,objective,currency="SEK"):
    o=objective.casefold()
    primary=next((m for words,m in METRIC_PATTERNS if any(w in o for w in words)),
                 ("Intended business outcome","choose unit and direction",THRESHOLD))
    guard=("First-time-right rate","%",HIGH) if primary[0]!="First-time-right rate" else ("Elapsed time from intake to completion","minutes/case",LOW)
    return [(name,unit.replace("SEK/",currency+"/"),direction) for name,unit,direction in (primary,guard)]

def suggested_measures(project,objective,owner,existing=(),*,currency="SEK"):
    from work_value_followthrough import record
    names={m["name"].casefold().strip() for m in existing}
    return [record(name=name,unit=unit,direction=direction,baseline=None,target=None,actual=None,
                   baseline_window="",baseline_source="",period="",source="",owner=owner)
            for name,unit,direction in measure_specs(project,objective,currency) if name.casefold() not in names]

def worksheet(project,objective,currency="SEK"):
    p=profile(project)
    return {"scope":p[1],"sources":p[2],
            "measures":measure_specs(project,objective,currency),
            "without_ai":p[3],"with_ai":p[4],"control":p[5]}

def current_assistance(plan,state,*,stale=False):
    """Derive the next working step from saved records, not an unverified claim."""
    c=plan["context"]
    tasks=plan["tasks"]
    measures=plan["measures"]
    tests=plan["tests"]
    enterprise=c["depth"]==ENTERPRISE
    guard=state["gates"][0]["fields"].get("Target and guardrails","")
    risk_unknown="Initial risk screening: Not established" in guard
    def result(title,body,section):
        return {"title":title,"body":body,"section":section}
    if stale:
        return result("Reconcile your assessment and plan",
                      "The assessment changed after this plan was created. Review the current scope and assumptions with the owner before relying on the original recommendation.","Action plan")
    latest=plan["reviews"][-1] if plan["reviews"] else None
    if latest and latest["decision"]=="Stop the proposed change":
        return result("Review the recorded stop decision","The latest recorded decision is to stop the change. Do not restart testing on the basis of automatic guidance; agree any new commitment with the accountable owner.","Review results")
    if any(t["status"]=="Blocked" for t in tasks):
        t=next(t for t in tasks if t["status"]=="Blocked")
        return result("Resolve the blocked action",t["title"]+": review the recorded blocker, identify the accountable owner and agree the next milestone.","Action plan")
    if any(t["result"]=="Below threshold" for t in tests):
        return result("Resolve the test findings",
                      "A recorded test is below its acceptance threshold. Review the evidence, change the design or stop the proposed change; do not treat the result as release clearance.","Test plan")
    if enterprise or (latest and latest["decision"]=="Escalate to formal review"):
        return result("Confirm accountable scope and controls",
                      "This decision requires formal review. Collect evidence using the working plan and use the Workbench for the current assessment. Recorded progress cannot clear formal safeguards.","Action plan")
    if not measures:
        return result("Prepare your success measures","Start with the suggested primary measure and a quality or service guardrail. Define the unit and intended improvement; leave unknown values blank.","Review results")
    if any(m["baseline"] is None or not m["baseline_source"].strip() or not m["baseline_window"].strip() for m in measures):
        if plan["evidence"]:
            return result("Turn your observations into measures","You have recorded observations. Confirm their coverage, source and comparability and enter the measured baseline and window for each relevant measure. Do not infer values from the existence of an evidence record.","Review results")
        return result("Establish the baseline","Use the suggested evidence sources to record comparable observations and a measurement window. An estimate is not a measured starting point.","Evidence")
    if any(m["target"] is None for m in measures):
        return result("Agree what success looks like","Confirm measurable targets and acceptance criteria with the process owner, including the guardrail. Do not invent a target just to complete the form.","Review results")
    if any(t["result"]=="Inconclusive" for t in tests):
        return result("Resolve inconclusive evidence","Review sample coverage, method and acceptance criteria; repeat an authorized comparison only if justified.","Test plan")
    if any(m["actual"] is None or not m["source"].strip() or not m["period"].strip() for m in measures):
        text="Compare the simplest redesign with the current operation on comparable cases. Establish how the test will measure the agreed outcomes and preserve controls."
        if risk_unknown:text+=" Risk is not established; confirm applicable obligations and obtain authorization before testing."
        if c["depth"]!="Quick assessment" and not plan.get("design"):
            return result("Design the next operating alternative",text+" Prepare an editable workflow before committing to a test.","Improve workflow")
        return result("Prepare the next comparison",text,"Test plan")
    from work_value_followthrough import measurement
    if any(measurement(m)[0]=="Recorded target not met" for m in measures):
        return result("Investigate the gap to target","At least one recorded measure misses its target. Check comparability and quality, then decide which change to revise, repeat or stop.","Review results")
    if any(m["direction"]==THRESHOLD for m in measures):
        return result("Review the recorded threshold","A threshold measure requires accountable interpretation. Confirm the result and supporting evidence before recording the next decision.","Review results")
    if risk_unknown:
        return result("Confirm controls before the next commitment","Recorded outcomes alone cannot establish that the change is acceptable. Resolve the unestablished risk and review the evidence with the accountable owner.","Review results")
    if latest and latest["decision"]=="Maintain and monitor":
        try:due=date.fromisoformat(latest["next_review"])
        except (ValueError,TypeError):due=None
        if due is not None and due>date.today():
            return result("Monitor until the agreed review","The last recorded decision was to maintain and monitor, with a review on "+due.isoformat()+". Keep collecting comparable observations; raise new risks or blockers when they appear.","Review results")
    if c["depth"]!="Quick assessment" and c["estimates"] and any(v is not None for v in c["estimates"].values()) and not plan.get("value_records"):
        return result("Compare observed and estimated value","Record comparable workload, actual active effort and separately evidenced economic capture. Do not treat time released as cash.","Business value")
    return result("Review the observed results","The reported measures have recorded targets and observations. Check comparable scope, quality, actual costs and economic capture with accountable owners; record the next decision. No automatic approval or benefit validation.","Review results")

def portfolio_attention(token):
    from work_value_online import _rows
    return _rows("POST","rpc/studio_portfolio_attention_v1",token,{})

def match_patterns(rows,context,stages):
    """Match the versioned Supabase method library locally; no input text leaves the app."""
    text=" ".join(str(x) for x in context).casefold()
    ranked=[]
    for row in rows:
        if row.get("stage") not in stages:continue
        matched=[term for term in row.get("terms",[]) if term and re.search(r"(?<!\w)"+re.escape(term.casefold())+r"(?!\w)",text)]
        if matched:ranked.append((len(matched),row["code"],row))
    return [r for _,__,r in sorted(ranked,key=lambda a:(-a[0],a[1]))[:2]]

def knowledge_patterns(token,state,objective,stages):
    from work_value_online import _rows
    rows=_rows("GET","portfolio_work_value_knowledge?select=code,title,terms,recommendation,evidence_needed,suggested_owner,stage,version&order=code&limit=100",token)
    fields=state["gates"]
    context=[state["project"],objective,fields[1]["fields"].get("Failure and exception",""),fields[2]["fields"].get("Alternatives","")]
    return match_patterns(rows,context,stages)
