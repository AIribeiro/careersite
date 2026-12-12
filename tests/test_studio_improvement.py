import unittest
from datetime import date
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough import new_plan,validate_plan,record
from work_value_improvement import design_candidates,test_candidates,value_comparison,agenda,review_calendar
from work_value_followthrough_pdf import decision_pdf
class ImprovementTests(unittest.TestCase):
    def setUp(self):
        d={**EXAMPLES["report"],"example":False}
        self.s=to_enterprise(d);self.p=new_plan(self.s,d)
    def test_design_and_tests(self):
        self.p["design"]=design_candidates(self.s["project"],"Owner")
        self.assertIn("Source collection",[x["activity"] for x in self.p["design"]])
        self.assertTrue(all(not x["current"] and not x["evidence"] for x in self.p["design"]))
        self.p["measures"][0]["target"]=90
        tests=test_candidates(self.p,self.s["project"],"Owner",include_ai=True)
        self.assertEqual(len(tests),2)
        self.assertIn("90",tests[0]["threshold"])
        self.assertTrue(all(t["result"]=="Not run" for t in tests))
        self.p["tests"].extend(tests)
        self.assertEqual(test_candidates(self.p,self.s["project"],"Owner",include_ai=True),[])
        validate_plan(self.p)
        self.assertTrue(all(not any(g["check"]) for g in self.s["gates"]))
    def test_value_unknown_and_incremental(self):
        v=record(period="Fictional month",scope="Comparable 1000 cases",source="Test only",owner="Owner",volume=1000,a_minutes=12,b_minutes=8,c_minutes=6,b_capture=9000,b_cost=2000,c_capture=3000,c_cost=6000)
        self.p["value_records"]=[v]
        validate_plan(self.p)
        r=value_comparison(v)
        self.assertAlmostEqual(r["redesign_hours"],66.6666667)
        self.assertAlmostEqual(r["incremental_ai_hours"],33.3333333)
        self.assertEqual(r["redesign_monthly"],7000)
        self.assertEqual(r["incremental_ai_monthly"],-3000)
        self.assertIsNone(value_comparison({**v,"c_capture":None})["incremental_ai_monthly"])
        self.assertIsNone(value_comparison({**v,"b_minutes":None})["incremental_ai_hours"])
        self.assertTrue(decision_pdf("Full improvement record",{"title":"Test","revision":1},{"plan":self.p,"revision":1,"source_revision":1}).startswith(b"%PDF-"))
        with self.assertRaises(ValueError):validate_plan({**self.p,"value_records":[{**v,"volume":0}]})
    def test_agenda(self):
        self.p["tasks"][0].update(due="2026-01-01",status="Blocked")
        self.p["reviews"].append(record(date="2026-01-01",decision="Maintain and monitor",reason="Test",owner="Owner",next_review="2026-12-30"))
        self.assertEqual(len(agenda(self.p,date(2026,12,12))),2)
        cal=review_calendar(self.p)
        self.assertIn("BEGIN:VEVENT",cal)
        self.assertNotIn(self.s["project"],cal)
    def test_interactive_design_test_and_value_journey(self):
        from streamlit.testing.v1 import AppTest
        fixture="""import streamlit as st
from copy import deepcopy
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough import new_plan,validate_plan
from page_work_value_improvement import render_design,render_test_preparation,render_value,render_agenda
d={**EXAMPLES["report"],"example":False}
state=to_enterprise(d)
item={"title":d["project"],"revision":1}
if "plan" not in st.session_state:st.session_state.plan=new_plan(state,d)
p=deepcopy(st.session_state.plan)
def save():
    st.session_state.plan=validate_plan(p)
    st.rerun()
section=st.radio("Working section",["Design","Test","Value","Agenda"],key="section")
if section=="Design":render_design(p,state,item,"fixture_",save)
elif section=="Test":render_test_preparation(p,state,item,"fixture_",save)
elif section=="Value":render_value(p,item,"fixture_",save)
else:render_agenda(p,"fixture_")
"""
        a=AppTest.from_string(fixture,default_timeout=30).run()
        self.assertFalse(a.exception,str(a.exception))
        a.button(key="fixture_design_seed").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(len(a.session_state.plan["design"]),4)
        next(x for x in a.text_area if x.label.startswith("A ·")).set_value("Manual source collection")
        next(x for x in a.text_area if x.label=="Observation source / evidence").set_value("Fictional walkthrough")
        next(x for x in a.button if x.label=="Save workflow activity").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.session_state.plan["design"][0]["current"],"Manual source collection")
        a.radio(key="section").set_value("Test").run()
        self.assertFalse(a.exception,str(a.exception))
        a.checkbox(key="fixture_include_ai").check().run()
        a.button(key="fixture_test_seed").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(len(a.session_state.plan["tests"]),2)
        self.assertTrue(all(x["result"]=="Not run" for x in a.session_state.plan["tests"]))
        a.radio(key="section").set_value("Value").run()
        self.assertFalse(a.exception,str(a.exception))
        for label,value in [("Month / measurement window","Fictional month"),("Comparable eligible workload and exclusions","Comparable monthly reports"),("Accountable benefits owner","Owner")]:
            next(x for x in a.text_input if x.label==label).set_value(value)
        next(x for x in a.text_area if x.label.startswith("Evidence references")).set_value("Fictional time study and cost ledger")
        for label,value in [("Comparable cases per month",4),("A · Current active minutes per case",180),("B · Redesign active minutes per case",120),("C · AI-assisted active minutes per case",90),("B · Captured monthly benefit (SEK)",100),("B · Additional monthly recurring cost (SEK)",0),("C · Additional captured monthly benefit versus B (SEK)",0),("C · Additional monthly recurring cost versus B (SEK)",200)]:
            next(x for x in a.number_input if x.label==label).set_value(float(value))
        next(x for x in a.checkbox if x.label.startswith("I have checked")).check()
        next(x for x in a.button if x.label=="Save observed value").click().run()
        self.assertFalse(a.exception,str(a.exception))
        actual=value_comparison(a.session_state.plan["value_records"][0])
        self.assertEqual(actual["redesign_hours"],4)
        self.assertEqual(actual["incremental_ai_monthly"],-200)
        self.assertEqual(a.session_state.plan["context"]["estimates"],self.p["context"]["estimates"])
if __name__=="__main__":unittest.main()
