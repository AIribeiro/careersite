"""Personal follow-through records. No plan completion authorizes a formal gate."""
from __future__ import annotations
from copy import deepcopy
from datetime import date
import json
import math
import uuid
from work_value_currency import currency_of, DEFAULT_CURRENCY
from work_value_online import perform, _rows, _id, _revision, validate_assessment
from work_value_progressive import preliminary, to_enterprise, ENTERPRISE, QUICK, DEFAULT, SCOPES, INTENTS, RISKS, CONSTRAINTS, MATERIALITY

TABLE="portfolio_work_value_plans"
META="assessment_id,source_revision,revision,plan,updated_at"
STAGES=("Frame","Diagnose","Reconstruct","Prove","Realize")
STATUSES=("Not started","In progress","Blocked","Completed")
DECISIONS=("Collect more evidence","Improve the existing process","Compare an offline alternative","Reassess the business case","Escalate to formal review","Maintain and monitor","Stop the proposed change")
DIRECTIONS=("Lower is better","Higher is better","Maintain / meet threshold")
TEST_RESULTS=("Not run","Inconclusive","Below threshold","Meets recorded threshold")
PRIORITIES=("Not assigned","High","Medium","Low")
NOTICE="Private, self-reported improvement record. No automatic authorization, validated benefits, or formal gate clearance."

def validate_guided(d):
    if isinstance(d,dict) and "currency" not in d:d={**d,"currency":DEFAULT_CURRENCY}
    if not isinstance(d,dict) or set(d)!=set(DEFAULT) or d.get("example") is not False:
        raise ValueError("Use a personal guided draft.")
    currency_of(d)
    for key,choices in (("scope",SCOPES),("intent",INTENTS),("risk",RISKS),("constraint",CONSTRAINTS),("materiality",MATERIALITY)):
        if d[key] not in choices:raise ValueError("Invalid guided selection.")
    for k in ("project","outcome","owner","evidence","alternatives"):
        if not isinstance(d[k],str) or len(d[k])>(150 if k=="project" else 6000):raise ValueError("Invalid guided text.")
    from work_value_progressive import _number
    for k,v in DEFAULT.items():
        if v is None and d[k] is not None and _number(d,k) is None:raise ValueError("Invalid guided assumption.")
    return deepcopy(d)

def _task(stage, title, action, owner):
    return {"id":str(uuid.uuid4()),"stage":stage,"title":title,"action":action,"owner":owner,"due":"","status":STATUSES[0],"evidence":""}

def new_plan(state, guided=None, *, include_estimates=True):
    state=validate_assessment(state)
    fields=state["gates"][0]["fields"]
    owner=fields["Sponsor / owner"] or "Confirm a process owner"
    if guided is not None:
        if guided.get("example") or not guided.get("outcome","").strip():
            raise ValueError("Choose a personal process and objective first.")
        if to_enterprise(guided)!=state:
            raise ValueError("The guided draft does not match the saved assessment.")
        r=preliminary(guided,include_estimates=include_estimates)
        depth=r["depth"]
        tasks=[_task("Diagnose","Establish the baseline",r["actions"][0][1],r["actions"][0][0]),
               _task("Reconstruct","Compare alternatives",r["actions"][1][1],r["actions"][1][0]),
               _task("Realize","Review findings and decide",r["actions"][2][1],r["actions"][2][0])]
        if depth!=QUICK:
            tasks.insert(2,_task("Prove","Prepare an authorized test","Define comparable samples, acceptance thresholds, human authority, exception handling and recovery. Obtain authorization before execution.",owner))
        if depth==ENTERPRISE:
            tasks.insert(0,_task("Frame","Confirm authority and scope","Open the formal Workbench; document applicable obligations and accountable approval before investment or production change.",owner))
        context={"objective":guided["outcome"],"recommendation":r["title"],"basis":r["basis"],"measure":r["measure"],"decision":r["decision"],"estimates":r["estimate"],"depth":depth}
    else:
        context={"objective":fields["Customer and outcome"],"recommendation":"Review the saved assessment and unresolved evidence","basis":"Saved formal assessment; action plan is not a processed decision.","measure":fields["Target and guardrails"],"decision":"Use the formal Results view for any investment or release recommendation.","estimates":{},"depth":ENTERPRISE}
        tasks=[_task(stage,"Review "+stage,gate["next"] or "Review this instrument, collect missing evidence and confirm accountable ownership.",gate["decisionOwner"] or owner) for stage,gate in zip(STAGES,state["gates"])]
    tests=[]
    if guided is not None and depth!=QUICK:
        tests.append(record(alternative="Redesign without AI",hypothesis="Test the simpler operating alternative against the current baseline. "+r["actions"][1][1],sample="Define a representative comparable sample and measurement window before testing.",threshold="Set a measurable acceptance threshold for: "+r["measure"],safeguard="Obtain required authorization; preserve existing human decisions and recovery. "+r["decision"],owner=owner,result=TEST_RESULTS[0],evidence=""))
        if depth!=ENTERPRISE:
            tests.append(record(alternative="AI-assisted redesign",hypothesis="Compare incremental AI contribution against redesign without AI, not just the current operation.",sample="Use comparable authorized offline cases; record case coverage.",threshold="Agree quality, review effort and exception criteria; "+r["measure"],safeguard="No production release or consequential decisions. Confirm applicable obligations and retain authorized human review.",owner=owner,result=TEST_RESULTS[0],evidence=""))
    context["currency"]=currency_of(state)
    from work_value_assistance import suggested_measures
    measures=suggested_measures(state["project"],context["objective"],owner,currency=context["currency"]) if guided is not None else []
    return validate_plan({"version":"1.0","context":context,"tasks":tasks,"evidence":[],"tests":tests,"measures":measures,"reviews":[],"priority":PRIORITIES[0]})

def validate_plan(p):
    if not isinstance(p,dict) or not {"version","context","tasks","evidence","tests","measures","reviews","priority"} <= set(p) or set(p)-{"version","context","tasks","evidence","tests","measures","reviews","priority","design","value_records"} or p["version"]!="1.0" or p["priority"] not in PRIORITIES:
        raise ValueError("Invalid improvement plan.")
    c=p["context"]
    if not isinstance(c,dict) or set(c)-{"currency"}!={"objective","recommendation","basis","measure","decision","estimates","depth"} or c["depth"] not in (QUICK,"Business assessment",ENTERPRISE):
        raise ValueError("Invalid plan context.")
    currency_of(c)
    def string(v): return isinstance(v,str) and len(v)<=12000
    def number(v): return v is None or (type(v) in (float,int) and math.isfinite(v) and abs(v)<=1e15)
    if not all(string(c[k]) for k in ("objective","recommendation","basis","measure","decision")) or not isinstance(c["estimates"],dict) or not all(string(k) and number(v) for k,v in c["estimates"].items()):
        raise ValueError("Invalid context values.")
    specs={
      "tasks":("id stage title action owner due status evidence",{"stage":STAGES,"status":STATUSES},()),
      "evidence":("id stage source observation date owner",{"stage":STAGES},()),
      "tests":("id alternative hypothesis sample threshold safeguard owner result evidence",{"result":TEST_RESULTS},()),
      "measures":("id name unit direction baseline target actual baseline_window baseline_source period source owner",{"direction":DIRECTIONS},("baseline","target","actual")),
      "reviews":("id date decision reason owner next_review",{"decision":DECISIONS},())}
    from work_value_improvement import STRATEGIES, VALUE_FIELDS
    if "design" in p:specs["design"]=("id activity current strategy without_ai with_ai owner control evidence",{"strategy":STRATEGIES},())
    if "value_records" in p:specs["value_records"]=("id period scope source owner "+ " ".join(VALUE_FIELDS),{},VALUE_FIELDS)
    for key,(fields,enums,numbers) in specs.items():
        rows=p[key]
        if not isinstance(rows,list) or len(rows)>100: raise ValueError("Maximum 100 entries per register.")
        seen=set()
        for row in rows:
            if not isinstance(row,dict) or set(row)!=set(fields.split()) or not all(number(v) if k in numbers else string(v) for k,v in row.items()): raise ValueError("Invalid "+key+" entry.")
            ident=_id(row["id"])
            if ident in seen: raise ValueError("Duplicate record.")
            seen.add(ident)
            if any(row[k] not in choices for k,choices in enums.items()): raise ValueError("Invalid selection.")
    if len(p.get("design",[]))>20 or len(p.get("value_records",[]))>24:raise ValueError("Working record limit reached; export a copy.")
    for v in p.get("value_records",[]):
        if not all(v[k].strip() for k in ("period","scope","source","owner")):raise ValueError("Record scope, period, owner and evidence source.")
        if any(v[k] is not None and (v[k]<0 or v[k]>1e12) for k in VALUE_FIELDS):raise ValueError("Use nonnegative observed values.")
        if not any(v[k] is not None for k in VALUE_FIELDS):raise ValueError("Enter at least one observation.")
        if v["volume"] is not None and v["volume"]<=0:raise ValueError("Use a positive comparable workload.")
    if len(json.dumps(p,ensure_ascii=False,allow_nan=False).encode())>120000: raise ValueError("Plan storage limit reached; export a copy.")
    return deepcopy(p)

def list_plans(token):
    return _rows("GET",TABLE+"?select="+META+"&order=updated_at.desc&limit=100",token)
def load_plan(token, assessment_id):
    rows=_rows("GET",TABLE+"?assessment_id=eq."+_id(assessment_id)+"&select="+META,token)
    if not rows:return None
    if len(rows)!=1: raise RuntimeError("Unexpected plan response.")
    rows[0]["plan"]=validate_plan(rows[0]["plan"])
    return rows[0]
def save_plan(token,item,plan,previous=None):
    aid=_id(item["id"]); source=_revision(item["revision"]); plan=validate_plan(plan)
    if previous:
        if _id(previous["assessment_id"])!=aid: raise ValueError("Wrong assessment.")
        # Keep the originating revision; never silently refresh an older plan.
        payload={"plan":plan}
        rows=_rows("PATCH",TABLE+"?assessment_id=eq."+aid+"&revision=eq."+str(_revision(previous["revision"]))+"&select="+META,token,payload)
    else:
        rows=_rows("POST",TABLE+"?select="+META,token,{"assessment_id":aid,"source_revision":source,"plan":plan})
    if len(rows)!=1: raise ValueError("Plan was not saved. Reopen it to check for changes on another device.")
    return rows[0]

def measurement(row):
    b,t,a=(row[k] for k in ("baseline","target","actual"))
    if b is None or a is None:return "Not measured",None
    delta=a-b
    if row["direction"]==DIRECTIONS[0]: delta=-delta
    if row["direction"]==DIRECTIONS[2]: return "Compare with stated threshold and review evidence",a-b
    if t is None:return "Target not established",delta
    met=a<=t if row["direction"]==DIRECTIONS[0] else a>=t
    return ("Recorded target met" if met else "Recorded target not met"),delta

def record(**fields): return {"id":str(uuid.uuid4()),**fields}
def today(): return date.today().isoformat()
