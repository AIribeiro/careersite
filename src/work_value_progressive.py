"""Proportionate preliminary assessment; never authorizes investment or release.

The existing full engine and version-1.0 assessment schema remain authoritative
for formal review. Unknowns stay unknown; preliminary estimates are not evidence.
"""
from __future__ import annotations
import math
from work_value_currency import DEFAULT_CURRENCY, currency_of
from copy import deepcopy

SCOPES = ("One task", "One business process", "Multiple teams or systems")
INTENTS = ("Understand the problem", "Compare alternatives / offline test", "Commit investment", "Release or expand in production")
RISKS = ("Not established", "No material consequence identified", "Material consequences or sensitive data")
CONSTRAINTS = ("Not yet known", "Repetitive manual work", "Waiting / handoffs", "Errors / rework", "Unclear responsibilities", "Unstructured information")
MATERIALITY = ("Not established", "Within routine delegated budget", "Material or cross-functional commitment")
QUICK = "Quick assessment"
BUSINESS = "Business assessment"
ENTERPRISE = "Enterprise assessment"
DEFAULT = {"currency":DEFAULT_CURRENCY,"project":"","outcome":"","scope":SCOPES[0],"intent":INTENTS[0],"risk":RISKS[0],"constraint":CONSTRAINTS[0],"materiality":MATERIALITY[0],"owner":"","evidence":"","alternatives":"","volume":None,"original":None,"redesign":None,"ai":None,"value":None,"capture":None,"red_run":None,"run":None,"red_inv":None,"ai_inv":None,"months":None,"example":False}
EXAMPLES = {
    "report": {**DEFAULT,"project":"Weekly management reporting","outcome":"Reduce manual preparation while keeping the report accurate and useful.","scope":SCOPES[0],"risk":RISKS[1],"constraint":CONSTRAINTS[1],"owner":"Report owner","evidence":"Fictional example: preparation effort has not yet been measured.","alternatives":"Compare a reusable template and existing BI tools with AI-assisted drafting.","volume":4,"original":180,"redesign":120,"ai":90,"value":500,"capture":50,"red_run":0,"run":200,"red_inv":1000,"ai_inv":2000,"months":12,"example":True},
    "invoice": {**DEFAULT,"project":"Supplier invoice reconciliation","outcome":"Reduce handling effort and exception queues without weakening payment approvals.","scope":SCOPES[1],"intent":INTENTS[1],"risk":RISKS[0],"constraint":CONSTRAINTS[2],"owner":"Accounts payable process owner","evidence":"Fictional estimates only; payment approval stays with authorized people. Use only approved de-identified sample data.","alternatives":"Standardized intake, matching rules, and AI-assisted extraction with human review.","volume":1000,"original":12,"redesign":8,"ai":6,"value":350,"capture":40,"red_run":2000,"run":6000,"red_inv":15000,"ai_inv":30000,"months":8,"example":True}
}

def recommended_depth(d):
    if d["risk"] == RISKS[2] or d["scope"] == SCOPES[2] or d["intent"] == INTENTS[3] or (d["intent"] == INTENTS[2] and (d["materiality"] != MATERIALITY[1] or d["risk"] != RISKS[1])):
        return ENTERPRISE
    if d["scope"] == SCOPES[1] or d["intent"] != INTENTS[0]:
        return BUSINESS
    return QUICK

def _number(d,k):
    v=d.get(k)
    if type(v) not in (int,float) or not math.isfinite(v) or v<0 or v>1e12:
        return None
    if k=="capture" and v>100 or k=="months" and v>12:
        return None
    return v

def estimate(d):
    v={k:_number(d,k) for k in ("volume","original","redesign","ai","value","capture","red_run","run","red_inv","ai_inv","months")}
    def difference(a,b):
        return None if any(v[k] is None for k in ("volume",a,b)) else v["volume"]*(v[a]-v[b])/60
    rh,ah=difference("original","redesign"),difference("redesign","ai")
    def net(h,cost):
        return None if h is None or any(v[k] is None for k in ("value","capture",cost)) else h*v["value"]*v["capture"]/100-v[cost]
    rn,an=net(rh,"red_run"),net(ah,"run")
    def first(n,investment):
        return None if n is None or v["months"] is None or v[investment] is None else n*v["months"]-v[investment]
    return {"redesign_hours":rh,"incremental_ai_hours":ah,"redesign_monthly":rn,"incremental_ai_monthly":an,"redesign_first_year":first(rn,"red_inv"),"incremental_ai_first_year":first(an,"ai_inv")}

def preliminary(d, *, include_estimates=True):
    from work_value_guidance import build_guidance
    depth=recommended_depth(d)
    m=estimate(d) if include_estimates else dict.fromkeys(estimate(d),None)
    advice=build_guidance(d,depth,m)
    if m["incremental_ai_monthly"] is not None and m["incremental_ai_monthly"]<=0:
        economic="The estimated recurring incremental AI benefit does not cover its cost. Challenge scope, costs and capture."
    elif m["incremental_ai_monthly"] is not None:
        economic="The estimate shows positive recurring incremental value. Verify actual capture, initial cost, quality and controls before any commitment."
    else:
        economic="The incremental economic case is not established. Do not equate time released with cash saved."
    return {**advice,"depth":depth,"economics":economic,"estimate":m,"scope":"Preliminary guidance only — no investment, compliance or release authorization."}

def to_enterprise(d):
    """Populate only supplied facts/estimates; never tick checks or approve gates."""
    from work_value_online import GATE_FIELDS, validate_assessment
    if not d.get("project","").strip() or d.get("example"):
        raise ValueError("Start a personal, named assessment first.")
    gates=[{"fields":dict.fromkeys(fields.split("|"),""),"check":[False]*4,"hard":"Unknown","decision":"Undecided","decisionOwner":"","evidence":"","due":"","next":""} for fields in GATE_FIELDS]
    gates[0]["fields"].update({"Process and boundary":d["project"],"Customer and outcome":d.get("outcome",""),"Sponsor / owner":d.get("owner",""),"Baseline window and source":d.get("evidence","")})
    gates[1]["fields"]["Failure and exception"]="User-reported constraint: "+d["constraint"]
    gates[2]["fields"]["Alternatives"]=d.get("alternatives","")
    gates[0]["fields"]["Target and guardrails"]="Initial risk screening: "+d["risk"]+"; verify applicable safeguards. Next intended decision: "+d["intent"]+". Scope: "+d["scope"]+". Materiality: "+d["materiality"]+"."
    calc={k:(_number(d,k) if _number(d,k) is not None else "") for k in ("volume","original","redesign","ai","value","capture","run","months")}
    ri,ai=_number(d,"red_inv"),_number(d,"ai_inv")
    calc.update({"other":"","investment":ri+ai if ri is not None and ai is not None else ""})
    inputs={"model_confirmed":False,"finance_verified":False,"ai_run_attributed":False,"assurance_confirmed":False,"redesign_run":_number(d,"red_run"),"redesign_investment":ri,"ai_investment":ai}
    return validate_assessment({"version":"1.0","currency":currency_of(d),"example":False,"project":d["project"][:150],"stage":0,"tab":"Assessment","gates":gates,"work":[],"calc":calc,"workshop":dict.fromkeys(("participants","decision","action","owner","due"),""),"decision_inputs":inputs})
