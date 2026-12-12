import unittest
from work_value_progressive import EXAMPLES,to_enterprise,RISKS
from work_value_followthrough import new_plan,validate_plan
from work_value_assistance import suggested_measures,current_assistance,worksheet,match_patterns
class AssistanceTests(unittest.TestCase):
    def setUp(self):
        self.d={**EXAMPLES["report"],"example":False}
        self.s=to_enterprise(self.d)
        self.p=new_plan(self.s,self.d)
    def test_seed_only_suggestions(self):
        self.assertEqual(len(self.p["measures"]),2)
        self.assertTrue(all(m["baseline"] is None and m["target"] is None and m["actual"] is None for m in self.p["measures"]))
        self.assertFalse(suggested_measures(self.s["project"],self.d["outcome"],"Owner",self.p["measures"]))
        self.assertEqual(validate_plan(self.p),self.p)
        self.assertTrue(all(not any(g["check"]) for g in self.s["gates"]))
    def test_reactive_steps(self):
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Establish the baseline")
        for m in self.p["measures"]:m.update(baseline=10,baseline_source="Fictional observation",baseline_window="Sample")
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Agree what success looks like")
        for m in self.p["measures"]:m["target"]=20
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Prepare the next comparison")
        for m in self.p["measures"]:m.update(actual=20,source="Fictional observation",period="Comparable sample")
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Review the observed results")
        self.p["tasks"][0]["status"]="Blocked"
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Resolve the blocked action")
        self.assertEqual(current_assistance(self.p,self.s,stale=True)["title"],"Reconcile your assessment and plan")
    def test_risk_and_test_failure(self):
        d={**EXAMPLES["invoice"],"example":False,"risk":RISKS[2]}
        s=to_enterprise(d);p=new_plan(s,d)
        self.assertEqual(current_assistance(p,s)["title"],"Confirm accountable scope and controls")
        p["tests"][0]["result"]="Below threshold"
        self.assertEqual(current_assistance(p,s)["title"],"Resolve the test findings")
        self.assertTrue(all(not any(g["check"]) for g in s["gates"]))
    def test_contextual_worksheets(self):
        self.assertIn("invoice receipt",worksheet("Supplier invoice reconciliation","Reduce waiting")["scope"])
        self.assertIn("source collection",worksheet("Weekly management reporting","Reduce manual effort")["scope"])
    def test_missing_sources_and_missed_target(self):
        for m in self.p["measures"]:m.update(baseline=10,target=20,actual=20,baseline_source="Source",baseline_window="Window",source="Source",period="Window")
        self.p["measures"][0]["source"]=""
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Prepare the next comparison")
        self.p["measures"][0]["source"]="Source"
        self.p["measures"][0]["actual"]=21 if self.p["measures"][0]["direction"]=="Lower is better" else 19
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Investigate the gap to target")
    def test_evidence_and_recorded_stop(self):
        from work_value_followthrough import record
        self.p["evidence"].append(record(stage="Diagnose",source="Fictional time study",observation="No measured value yet",date="2026-12-12",owner="Owner"))
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Turn your observations into measures")
        self.p["reviews"].append(record(date="2026-12-12",decision="Stop the proposed change",reason="Fictional stop",owner="Owner",next_review="2027-01-15"))
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Review the recorded stop decision")
    def test_curated_patterns_are_bounded(self):
        rows=[{"code":"K03","terms":["queue","handoff"],"stage":"Diagnose"},{"code":"K06","terms":["payment authority"],"stage":"Prove"},{"code":"K12","terms":["supplier invoice"],"stage":"Reconstruct"}]
        self.assertEqual([x["code"] for x in match_patterns(rows,["Supplier invoice queue and handoff"],("Diagnose","Reconstruct"))],["K03","K12"])
        self.assertEqual(match_patterns(rows,["queueing"],("Diagnose",)),[])
    def test_workspace_guidance_navigation_and_evidence_save(self):
        from streamlit.testing.v1 import AppTest
        from unittest.mock import patch
        fixture="""import streamlit as st
from copy import deepcopy
from unittest.mock import patch
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough import new_plan
from page_work_value_followthrough import render_followthrough
d={**EXAMPLES["report"],"example":False}
state=to_enterprise(d)
aid="a1111111-1111-4111-8111-111111111111"
item={"id":aid,"title":d["project"],"revision":1,"updated_at":"2026-12-12T12:00:00Z"}
if "fixture_row" not in st.session_state:
    st.session_state.fixture_row={"assessment_id":aid,"source_revision":1,"revision":1,"plan":new_plan(state,d)}
def perform(token,event):
    if event["action"]=="list":return {"items":[item]}
    if event["action"]=="load":return {"item":item,"state":state}
    raise ValueError("Unexpected action")
def save_plan(token,item,plan,previous):
    row={**previous,"revision":previous["revision"]+1,"plan":deepcopy(plan)}
    st.session_state.fixture_row=row
    return row
with patch("page_work_value_followthrough.perform",perform), patch("page_work_value_followthrough.list_plans",lambda t:[deepcopy(st.session_state.fixture_row)]), patch("page_work_value_followthrough.load_plan",lambda t,a:deepcopy(st.session_state.fixture_row)), patch("page_work_value_followthrough.save_plan",save_plan), patch("page_work_value_followthrough.knowledge_patterns",return_value=[]), patch("work_value_registration.mark"):
    render_followthrough("fixture-token",lambda v:None,lambda a:None)
"""
        a=AppTest.from_string(fixture,default_timeout=30).run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertIn("Establish the baseline",[h.value for h in a.subheader])
        a.button(key="wvl_follow_continue_guidance").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.radio(key="wvl_follow_section").value,"Evidence")
        self.assertIn("Investigate the current work",[h.value for h in a.subheader])
        next(x for x in a.text_input if x.label=="Source / measurement reference").set_value("Synthetic time study")
        next(x for x in a.text_area if x.label=="Observation, coverage and limitations").set_value("Sample collected; baseline not yet calculated.")
        next(x for x in a.button if x.label=="Record evidence").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertIn("Turn your observations into measures",[h.value for h in a.subheader])
        a.button(key="wvl_follow_continue_guidance").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.radio(key="wvl_follow_section").value,"Review results")
        self.assertEqual(len(a.session_state.fixture_row["plan"]["measures"]),2)
        self.assertTrue(all(m["actual"] is None for m in a.session_state.fixture_row["plan"]["measures"]))
if __name__=="__main__":unittest.main()
