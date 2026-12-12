"""Evidence-led working assistance. Read-only advice; no formal gate mutations."""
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

def measure_specs(project,objective):
    o=objective.casefold()
    primary=next((m for words,m in METRIC_PATTERNS if any(w in o for w in words)),
                 ("Intended business outcome","choose unit and direction",THRESHOLD))
    guard=("First-time-right rate","%",HIGH) if primary[0]!="First-time-right rate" else ("Elapsed time from intake to completion","minutes/case",LOW)
    return [primary,guard]

def suggested_measures(project,objective,owner,existing=()):
    from work_value_followthrough import record
    names={m["name"].casefold().strip() for m in existing}
    return [record(name=name,unit=unit,direction=direction,baseline=None,target=None,actual=None,
                   baseline_window="",baseline_source="",period="",source="",owner=owner)
            for name,unit,direction in measure_specs(project,objective) if name.casefold() not in names]

def worksheet(project,objective):
    p=profile(project)
    return {"scope":p[1],"sources":p[2],
            "measures":measure_specs(project,objective),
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
    if any(t["status"]=="Blocked" for t in tasks):
        t=next(t for t in tasks if t["status"]=="Blocked")
        return result("Resolve the blocked action",t["title"]+": review the recorded blocker, identify the accountable owner and agree the next milestone.","Action plan")
    if any(t["result"]=="Below threshold" for t in tests):
        return result("Resolve the test findings",
                      "A recorded test is below its acceptance threshold. Review the evidence, change the design or stop the proposed change; do not treat the result as release clearance.","Test plan")
    if enterprise:
        return result("Confirm accountable scope and controls",
                      "This decision requires formal review. Collect evidence using the working plan and use the Workbench for the current assessment. Recorded progress cannot clear formal safeguards.","Action plan")
    if not measures:
        return result("Prepare your success measures","Start with the suggested primary measure and a quality or service guardrail. Define the unit and intended improvement; leave unknown values blank.","Review results")
    if any(m["baseline"] is None or not m["baseline_source"].strip() or not m["baseline_window"].strip() for m in measures):
        return result("Establish the baseline","Use the suggested evidence sources to record comparable observations and a measurement window. An estimate is not a measured starting point.","Evidence")
    if any(m["target"] is None for m in measures):
        return result("Agree what success looks like","Confirm measurable targets and acceptance criteria with the process owner, including the guardrail. Do not invent a target just to complete the form.","Review results")
    if any(t["result"]=="Inconclusive" for t in tests):
        return result("Resolve inconclusive evidence","Review sample coverage, method and acceptance criteria; repeat an authorized comparison only if justified.","Test plan")
    if any(m["actual"] is None or not m["source"].strip() or not m["period"].strip() for m in measures):
        text="Compare the simplest redesign with the current operation on comparable cases. Establish how the test will measure the agreed outcomes and preserve controls."
        if risk_unknown:text+=" Risk is not established; confirm applicable obligations and obtain authorization before testing."
        return result("Prepare the next comparison",text,"Test plan")
    from work_value_followthrough import measurement
    if any(measurement(m)[0]=="Recorded target not met" for m in measures):
        return result("Investigate the gap to target","At least one recorded measure misses its target. Check comparability and quality, then decide which change to revise, repeat or stop.","Review results")
    if any(m["direction"]==THRESHOLD for m in measures):
        return result("Review the recorded threshold","A threshold measure requires accountable interpretation. Confirm the result and supporting evidence before recording the next decision.","Review results")
    if risk_unknown:
        return result("Confirm controls before the next commitment","Recorded outcomes alone cannot establish that the change is acceptable. Resolve the unestablished risk and review the evidence with the accountable owner.","Review results")
    return result("Review the observed results","The reported measures have recorded targets and observations. Check comparable scope, quality, actual costs and economic capture with accountable owners; record the next decision. No automatic approval or benefit validation.","Review results")

def portfolio_attention(token):
    from work_value_online import _rows
    return _rows("POST","rpc/studio_portfolio_attention_v1",token,{})
