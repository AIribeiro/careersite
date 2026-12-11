"""Deterministic, evidence-aware preliminary advice. No inferred findings or approvals."""
from __future__ import annotations

# These are suggested measurement and test patterns, not claims about a business.
# A generic fallback works for other tasks without inventing domain facts.
PROFILES = (
    (("invoice","accounts payable","financial close","purchase order","expense claim"),
     "invoice and transaction flow", "invoice receipt, validation, matching, exceptions and authorized approval",
     "invoice records, mismatch reasons, queue age and approval timestamps",
     "standardized intake and deterministic matching against the current workflow",
     "AI-assisted extraction or matching suggestions on authorized offline samples, with human review",
     "Preserve authorized payment and financial approval decisions; do not bypass segregation of duties."),
    (("reporting","business performance review","business intelligence","meeting preparation"),
     "report preparation", "source collection, reconciliation, drafting, review and distribution",
     "preparation time, corrections, source completeness and delivery time",
     "a reusable template, agreed data sources and existing reporting or BI tools",
     "AI-assisted drafting on approved source material, checking factual accuracy and review effort",
     "Retain source traceability and accountable review of the final report."),
    (("customer support","customer enquiry","complaint","contact centre","helpdesk","service desk","incident triage"),
     "case handling", "case intake, classification, routing, resolution and escalation",
     "queue age, routing errors, resolution time and repeat contacts",
     "standardized intake, routing rules and existing knowledge access",
     "AI-assisted classification or retrieval on representative cases with human escalation",
     "Retain accountable handling of complaints, sensitive cases and consequential decisions."),
    (("vehicle","fleet","inspection","manufacturing","equipment","maintenance","warranty","production"),
     "operational workflow", "intake, required checks, work assignment, execution and exception escalation",
     "handling and waiting time, defects, missed checks and exception recovery",
     "standard work, required-field rules and clearer assignment or scheduling",
     "AI assistance on approved offline cases, compared with standard work and rules",
     "Retain required inspections, qualified safety decisions and manual escalation."),
    (("inventory","warehouse","shipment","transport","delivery","supply chain","demand forecasting","order fulfilment","scheduling"),
     "planning and fulfilment", "demand, assignment, capacity, fulfilment and exceptions",
     "demand variability, queue age, on-time completion and exception rates",
     "standardized planning, scheduling rules and reliable shared records",
     "AI-assisted prediction or prioritization against a rules-based baseline",
     "Retain authorized operational decisions and an exception route."),
    (("recruitment","employee","payroll","workforce","performance review","eligibility","healthcare","claims","legal","privacy","compliance","risk and control"),
     "controlled case workflow", "intake, evidence checks, decision, communication and appeal or escalation",
     "case completion time, errors, affected-group outcomes and exception records",
     "clear intake requirements, consistent work instructions and authorized decision rules",
     "bounded assistance on authorized de-identified samples, not delegated consequential decisions",
     "Retain qualified human decisions, access controls and applicable rights or obligations."),
    (("document","knowledge","email","research","content","information","meeting notes"),
     "information workflow", "intake, source retrieval, review, use and correction",
     "search or handling effort, source accuracy, omissions and review time",
     "better source organization, templates, search and metadata",
     "AI-assisted retrieval, classification or drafting with source and quality checks",
     "Retain appropriate access restrictions and accountable review."),
)
FALLBACK=("current workflow","intake, active work, waiting, handoffs, checks and completion",
          "representative case records, active handling time, waiting and errors",
          "removing unnecessary work, standardizing inputs and reusing existing rules or systems",
          "a bounded AI-assisted comparison using authorized offline samples and human review",
          "Retain all required controls, approvals and recovery routes.")

# Match the selected outcome to a measurement the customer can collect.
OUTCOME_MEASURES = (
    (("waiting","handoff","turnaround","response time","backlog","overdue","on-time"),"elapsed time from intake to completion, queue age and on-time completion; track active handling separately"),
    (("forecast accuracy","planning reliability"),"forecast error or plan-versus-actual performance over comparable periods"),
    (("safety","risk","compliance","control effectiveness","exception detection","auditability","resilience","availability"),"missed controls or critical events, exception recovery, and applicable acceptance thresholds"),
    (("customer satisfaction","accessibility","employee experience"),"affected-user feedback, completion or access rates and comparable group outcomes"),
    (("revenue","margin"),"incremental contribution after all relevant costs and any changes in demand or price"),
    (("operating costs","hiring","contractor"),"verified avoidable expenditure or hiring need, not a nominal value for hours saved"),
    (("capacity","throughput","resource allocation"),"completed work per period, released hours and the intended use of that capacity"),
    (("error","quality","accuracy","consistency","decision quality"),"first-time-right rate, corrections, error severity and agreed quality thresholds"),
    (("knowledge","information"),"time to find usable information, source correctness and task completion"),
    (("sustainability","resource consumption"),"resource use per comparable completed case and total consumption"),
)
def profile(project):
    p=project.casefold()
    return next((row[1:] for row in PROFILES if any(word in p for word in row[0])),FALLBACK)

def outcome_measure(outcome):
    o=outcome.casefold()
    return next((measure for words,measure in OUTCOME_MEASURES if any(word in o for word in words)),
                "active handling minutes per case, completed volume and output quality" if any(word in o for word in ("effort","manual","administrative","time","preparation","waste")) else
                "a measurable baseline and target for the selected outcome, with a quality or control threshold")

def lines(value):
    return [v.strip() for v in (value or "").splitlines() if v.strip()]

def evidence_step(d, profile_data, measure):
    # Only explicit measured/recorded evidence categories influence the next step.
    # User selection is self-reported, so never declare the baseline verified.
    from work_value_progressive import CONSTRAINTS
    c=d["constraint"]
    relevant={
        CONSTRAINTS[1]:("Measured active handling time","Demand or transaction volume records"),
        CONSTRAINTS[2]:("Measured elapsed cycle time","Work queue / backlog records","System event logs or workflow timestamps"),
        CONSTRAINTS[3]:("Error, defect or rework records","Quality assurance sample results"),
        CONSTRAINTS[4]:("Process map or standard operating procedure","Exception and escalation logs"),
        CONSTRAINTS[5]:("Representative case sample","Quality assurance sample results"),
    }.get(c,("Representative case sample","Process walkthrough / observation"))
    focus={
        CONSTRAINTS[1]:"Separate repeatable work from exceptions and estimate avoidable handling effort.",
        CONSTRAINTS[2]:"Find the longest queue or handoff using timestamps; distinguish waiting from active work.",
        CONSTRAINTS[3]:"Group the errors by type and origin; find where correction work enters the flow.",
        CONSTRAINTS[4]:"Trace who owns each handoff, approval and exception; check gaps and duplicated decisions.",
        CONSTRAINTS[5]:"Group the information by source and format; check which cases need interpretation or review.",
    }.get(c,"Observe actual work before choosing a suspected cause.")
    selected=lines(d.get("evidence"))
    present=[x for x in relevant if x in selected]
    # Contradictory 'no evidence' is treated as unknown, not as verified.
    if "No evidence collected yet" in selected:
        present=[]
    if present:
        return ("Review the selected "+", ".join(present).lower()+" against representative cases. "
                "Check coverage and reliability; establish "+measure+". "+focus+" Record a baseline and a target.")
    return ("Sample representative cases across "+profile_data[1]+". Collect "+profile_data[2]+
            "; establish "+measure+". "+focus+" Record the observed baseline and a target.")

def comparison(d, p):
    selections=lines(d.get("alternatives"))
    without=[x.partition(" — ")[2] for x in selections if x.startswith("Without AI — ")]
    with_ai=[x.partition(" — ")[2] for x in selections if x.startswith("With AI — ")]
    explicit_no="; ".join(without) if without else p[3]
    explicit_ai="; ".join(with_ai) if with_ai else p[4]
    # Keep the no-change alternative as a valid comparator. A selected option is not a recommendation.
    return ("A: keep current work as the baseline. B: compare "+explicit_no+
            ". C: compare "+explicit_ai+". Use comparable cases and acceptance criteria. "+p[5])

def build_guidance(d, depth, m):
    from work_value_progressive import CONSTRAINTS, RISKS, INTENTS, ENTERPRISE
    name=d.get("project","").strip()
    outcome=d.get("outcome","").strip()
    owner=d.get("owner","").strip()
    if not owner or owner.startswith("Not yet assigned"):
        owner="Confirm a process owner"
    p=profile(name)
    measure=outcome_measure(outcome)
    missing=not name or not outcome
    constraint=d["constraint"]
    if missing:
        return {"title":"Define the problem and intended outcome",
                "basis":"A process and an intended outcome are needed before comparing solutions.",
                "measure":"Record the current result and the target you want to achieve.",
                "decision":"Complete the missing selections; no solution recommendation is made.",
                "actions":[(owner,"Name the task or process and the outcome you want to improve."),
                           (owner,"Identify a measurable starting point and the people affected."),
                           ("Relevant control / process owner","Identify applicable controls before comparing changes.")]}
    basis="You selected "+constraint.lower()+" as the main difficulty. This is a reported symptom or hypothesis, not a confirmed root cause."
    if depth==ENTERPRISE:
        title="Prepare an accountable review"
        decision="Use the full Workbench for accountable review before the intended commitment; unresolved safeguards cannot be waived."
    elif constraint==CONSTRAINTS[0]:
        title="Measure the problem first"
        decision="Establish the baseline and identify the constraint before choosing a solution."
    elif constraint==CONSTRAINTS[1]:
        title="Compare simpler automation first"
        decision="Test the least complex candidate against the current workflow; add AI only if it provides an additional measured benefit."
    elif constraint==CONSTRAINTS[5]:
        title="Test bounded information assistance"
        decision="Compare a simpler information workflow with bounded AI assistance; validate quality, review effort and exceptions."
    elif p is FALLBACK:
        title="Test process changes against the current workflow"
        decision="Select the smallest reversible change that addresses the measured constraint; compare AI only for incremental benefit."
    else:
        title="Test "+p[0]+" improvements before adding AI"
        decision="Compare the simplest change that addresses the measured constraint; test AI only for added value."
    if depth!=ENTERPRISE and constraint!=CONSTRAINTS[0]:
        ai=m["incremental_ai_monthly"]
        red=m["redesign_monthly"]
        first=m["incremental_ai_first_year"]
        if ai is not None and ai<=0:
            title="Prioritize the non-AI comparison"
            decision=("The modeled recurring AI contribution is not positive. Evaluate the redesign separately"
                      + ("; its estimated monthly net is positive" if red is not None and red>0 else "")
                      + ". Rework AI scope, cost or capture before an investment review.")
        elif ai is not None and ai>0:
            decision=("The modeled recurring AI contribution is positive"
                      + (" but the first-year estimate is not positive" if first is not None and first<=0 else
                         "; first-year economics are not yet established" if first is None else "")
                      + ". Verify assumptions, quality and controls before any commitment.")
    # Unknown risk is never clearance; even low-risk choices retain mandatory controls.
    safeguards=("Risk is not established; use only authorized offline or de-identified cases and confirm applicable obligations. "
                if d["risk"]==RISKS[0] else
                "Material consequences or sensitive data require qualified review before testing. " if d["risk"]==RISKS[2] else "")
    step1=evidence_step(d,p,measure)
    step2=comparison(d,p)
    if depth==ENTERPRISE or d["risk"]!=RISKS[1]:
        step2="Plan the comparison; do not execute tests before required authorization. "+step2
    step3=safeguards+decision+" Record the comparison, evidence gaps, accountable owner and review point."
    return {"title":title,"basis":basis,"measure":measure,"decision":decision,
            "actions":[(owner,step1),(owner,step2),("Relevant control / process owner",step3)]}
