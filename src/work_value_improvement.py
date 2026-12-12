"""Bounded working hypotheses and observed value. Never change formal gates."""
from datetime import date, datetime, timezone, timedelta
from math import isfinite
from work_value_guidance import profile
from work_value_progressive import QUICK, ENTERPRISE

STRATEGIES=("Retain","Eliminate if justified","Simplify","Standardize","Use existing rules / automation","AI assistance with human review")
# The rows are prompts to review, not inferred observations of a real operation.
DESIGN_PATTERNS={
 "invoice and transaction flow":[("Invoice intake","Standardize","Required fields and one intake route","Optional extraction suggestions; validate source"),("Validation and matching","Use existing rules / automation","Deterministic matching; flag mismatches","Suggest matches only on exceptions"),("Exception handling","Simplify","Named queue and exception owner","Summarize evidence for reviewer"),("Authorized approval","Retain","Keep segregation of duties and approval","Keep approval with authorized person")],
 "report preparation":[("Source collection","Standardize","Agree source ownership and reusable inputs","Retrieve approved source material if needed"),("Reconciliation","Use existing rules / automation","Reuse BI refresh and deterministic checks","Flag potential anomalies for review"),("Drafting","Simplify","Reusable report template","Draft narrative with source references"),("Review and distribution","Retain","Accountable review and agreed distribution","Human reviewer checks facts before publishing")],
 "case handling":[("Case intake","Standardize","Required information and single intake route","Suggest classification from approved inputs"),("Routing","Use existing rules / automation","Explicit routing rules and named queues","Suggest routing only for ambiguous cases"),("Resolution","Simplify","Standard work and reliable knowledge access","Retrieve source-linked suggestions"),("Escalation","Retain","Named owner and accessible human route","Retain human decision and escalation")],
 "operational workflow":[("Intake and checks","Standardize","Required fields and standard work","Assist with information extraction"),("Work assignment","Use existing rules / automation","Shared queue and assignment rules","Compare bounded prioritization suggestions"),("Execution","Simplify","Remove evidenced duplicate work; keep required checks","Assist only bounded, non-consequential activities"),("Exceptions and release","Retain","Qualified inspection and manual escalation","Keep qualified release authority")],
 "planning and fulfilment":[("Demand intake","Standardize","Shared reliable demand and capacity records","Assist with source review"),("Assignment and planning","Use existing rules / automation","Consistent scheduling and allocation rules","Compare predictions against rules baseline"),("Fulfilment","Simplify","Standard handoffs and status updates","Assist with information; retain human decisions"),("Exceptions","Retain","Named exception owner and recovery","Suggest options; preserve authorized decisions")],
 "controlled case workflow":[("Intake","Standardize","Clear required information and access boundaries","Only authorized de-identified assistance"),("Evidence checks","Use existing rules / automation","Consistent rules and source checks","Suggest missing evidence for qualified review"),("Decision","Retain","Qualified person applies authorized rules","No delegated consequential decision"),("Communication and appeal","Retain","Accessible human review and independent appeal","Assist drafting only if authorized")],
 "information workflow":[("Intake and retrieval","Standardize","Organize approved sources and metadata","Source-linked retrieval suggestions"),("Review and use","Simplify","Templates and existing search","Bounded drafting or classification"),("Correction","Retain","Accountable review and correction path","Human validation and source traceability")],
}
VALUE_FIELDS=("volume","a_minutes","b_minutes","c_minutes","b_capture","b_cost","c_capture","c_cost")
def design_candidates(project,owner):
    from work_value_followthrough import record
    p=profile(project)
    candidates=DESIGN_PATTERNS.get(p[0],[("Intake","Standardize","Agree required information and source","Bounded assistance if justified"),("Work and handoffs","Simplify","Remove evidenced duplicate work and clarify ownership","Compare AI only against simpler redesign"),("Checks and completion","Retain","Keep required checks and recovery","Human review remains accountable")])
    return [record(activity=a,current="",strategy=s,without_ai=b,with_ai=c,owner=owner,control=p[5],evidence="") for a,s,b,c in candidates]

def test_candidates(plan,project,owner,*,include_ai=False,include_existing=False):
    from work_value_followthrough import record
    p=profile(project)
    design=plan.get("design",[])
    b="; ".join(x["activity"]+": "+x["without_ai"] for x in design) if design else p[3]
    c="; ".join(x["activity"]+": "+x["with_ai"] for x in design) if design else p[4]
    criteria=[]
    for m in plan["measures"]:
        if m["target"] is not None:
            op={"Lower is better":"at most","Higher is better":"at least"}.get(m["direction"],"review threshold")
            criteria.append(m["name"]+" "+op+" "+str(m["target"])+" "+m["unit"])
        else:criteria.append("Agree target for "+m["name"]+" ("+m["unit"]+") before testing")
    threshold="; ".join(criteria) or "Agree outcome and quality thresholds before testing"
    sample="Use the same eligible cases or comparable periods; record selection, exclusions, sample size, timing, reviewer effort and exceptions. Agree the sample size before execution."
    safeguard=p[5]+" Obtain authorization; use approved offline samples, preserve fallback and record limitations."
    options=[("Redesign without AI","Compare B against A: "+b)]
    if include_ai:options.append(("AI-assisted redesign","Compare C against B: "+c))
    existing={x["alternative"] for x in plan["tests"]}
    return [record(alternative=a,hypothesis=h[:6000],sample=sample,threshold=threshold[:6000],safeguard=safeguard,owner=owner,result="Not run",evidence="") for a,h in options if include_existing or a not in existing]

def value_comparison(row):
    """Same eligible workload, actual active time, separate incremental monetary capture.
    No extrapolation of released hours into cash. Missing numbers stay unknown.
    """
    def hours(a,b):
        n=row["volume"]
        return None if any(v is None for v in (n,row[a],row[b])) else n*(row[a]-row[b])/60
    def net(g,c):
        return None if row[g] is None or row[c] is None else row[g]-row[c]
    return {"redesign_hours":hours("a_minutes","b_minutes"),
            "incremental_ai_hours":hours("b_minutes","c_minutes"),
            "redesign_monthly":net("b_capture","b_cost"),
            "incremental_ai_monthly":net("c_capture","c_cost")}

def agenda(plan,now=None):
    today=now or date.today()
    out=[]
    def parsed(s):
        try:return date.fromisoformat(s)
        except (ValueError,TypeError):return None
    for t in plan["tasks"]:
        if t["status"]=="Completed":continue
        d=parsed(t["due"])
        if t["status"]=="Blocked" or d:
            out.append({"title":t["title"],"owner":t["owner"],"due":t["due"],"reason":"Blocked" if t["status"]=="Blocked" else "Due / overdue" if d<=today else "Upcoming action"})
    if plan["reviews"]:
        r=plan["reviews"][-1];d=parsed(r["next_review"])
        if d:out.append({"title":"Review recorded decision","owner":r["owner"],"due":d.isoformat(),"reason":"Review due" if d<=today else "Upcoming review"})
    order={"Blocked":0,"Due / overdue":1,"Review due":1,"Upcoming action":2,"Upcoming review":2}
    return sorted(out,key=lambda r:(order[r["reason"]],r["due"]))[:100]

def review_calendar(plan):
    """User-initiated calendar file. No outbound notification or personal content."""
    import uuid
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//AI Decision Studio//Review reminders//EN","CALSCALE:GREGORIAN"]
    for row in agenda(plan):
        try:d=date.fromisoformat(row["due"])
        except (ValueError,TypeError):continue
        if d.year>=9999:continue
        lines+=["BEGIN:VEVENT","UID:"+str(uuid.uuid4())+"@jairribeiro.com","DTSTAMP:"+stamp,"DTSTART;VALUE=DATE:"+d.strftime("%Y%m%d"),"DTEND;VALUE=DATE:"+(d+timedelta(days=1)).strftime("%Y%m%d"),"SUMMARY:Review AI Decision Studio workspace","DESCRIPTION:Open your private workspace to review the recorded activity.","END:VEVENT"]
    return "\r\n".join(lines+["END:VCALENDAR",""])
