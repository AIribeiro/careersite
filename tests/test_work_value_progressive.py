import sys
import unittest
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from work_value_progressive import CONSTRAINTS,DEFAULT,EXAMPLES,QUICK,BUSINESS,ENTERPRISE,INTENTS,RISKS,SCOPES,MATERIALITY,recommended_depth,estimate,preliminary,to_enterprise
from work_value_online import validate_assessment
from site_reader_navigation import _parse_portfolio_route
from streamlit.testing.v1 import AppTest

class ProgressiveTests(unittest.TestCase):
    def test_depth_and_escalation(self):
        self.assertEqual(recommended_depth(DEFAULT),QUICK)
        self.assertEqual(recommended_depth(EXAMPLES["report"]),QUICK)
        self.assertEqual(recommended_depth(EXAMPLES["invoice"]),BUSINESS)
        for d in ({**DEFAULT,"risk":RISKS[2]},{**DEFAULT,"scope":SCOPES[2]},{**DEFAULT,"intent":INTENTS[3]},{**DEFAULT,"intent":INTENTS[2]}):
            self.assertEqual(recommended_depth(d),ENTERPRISE)
        self.assertEqual(recommended_depth({**DEFAULT,"intent":INTENTS[2],"risk":RISKS[1],"materiality":MATERIALITY[1]}),BUSINESS)
    def test_economics_no_fabricated_zero(self):
        self.assertTrue(all(v is None for v in estimate(DEFAULT).values()))
        m=estimate(EXAMPLES["invoice"])
        self.assertAlmostEqual(m["redesign_hours"],1000*4/60)
        self.assertAlmostEqual(m["incremental_ai_hours"],1000*2/60)
        self.assertAlmostEqual(m["incremental_ai_monthly"],1000*2/60*350*.4-6000)
        self.assertAlmostEqual(m["redesign_first_year"],(1000*4/60*350*.4-2000)*8-15000)
        self.assertIn("does not cover",preliminary(EXAMPLES["invoice"])["economics"])
        self.assertIn("not established",preliminary(DEFAULT)["economics"])
    def test_contextual_guidance_and_evidence(self):
        d={**DEFAULT,"project":"Accounts payable processing","outcome":"Reduce waiting time and handoffs","scope":SCOPES[1],"constraint":CONSTRAINTS[2],"risk":RISKS[1]}
        r=preliminary(d)
        self.assertIn("invoice and transaction flow",r["title"])
        self.assertIn("invoice receipt",r["actions"][0][1])
        self.assertIn("queue age",r["measure"])
        different=preliminary({**d,"constraint":CONSTRAINTS[3]})
        self.assertIn("Group the errors",different["actions"][0][1])
        self.assertNotEqual(different["actions"][0][1],r["actions"][0][1])
        self.assertTrue(all(v is None for v in preliminary(EXAMPLES["invoice"],include_estimates=False)["estimate"].values()))
        self.assertIn("authorized payment",r["actions"][1][1])
        self.assertTrue(all(v is None for v in r["estimate"].values()))
        e=preliminary({**d,"evidence":"Measured elapsed cycle time","alternatives":"Without AI — improve intake forms or templates\nWith AI — extract information from documents"})
        self.assertIn("Review the selected",e["actions"][0][1])
        self.assertIn("improve intake forms or templates",e["actions"][1][1])
        self.assertIn("extract information from documents",e["actions"][1][1])
        self.assertNotEqual(r["actions"],e["actions"])
        c=preliminary({**d,"project":"Customer support case triage"})
        self.assertNotEqual(c["actions"][0][1],r["actions"][0][1])
        self.assertIn("case intake",c["actions"][0][1])
        self.assertIn("Prioritize the non-AI comparison",preliminary(EXAMPLES["invoice"])["title"])
        self.assertIn("positive",preliminary({**EXAMPLES["invoice"],"run":1000})["decision"])
        self.assertIn("first-year",preliminary({**EXAMPLES["invoice"],"run":1000})["decision"])
        self.assertEqual(preliminary({**d,"risk":RISKS[2]})["title"],"Prepare an accountable review")
        self.assertIn("cannot be waived",preliminary({**d,"risk":RISKS[2]})["decision"])
        self.assertIn("Define the problem",preliminary(DEFAULT)["title"])
        self.assertIn("current workflow",preliminary({**d,"project":"Other unique operation"})["title"])
    def test_transfer_never_approves(self):
        d={**EXAMPLES["invoice"],"example":False}
        s=to_enterprise(d)
        self.assertEqual(validate_assessment(s),s)
        self.assertEqual(s["calc"]["investment"],45000)
        self.assertEqual(s["calc"]["run"],6000)
        self.assertTrue(all(g["hard"]=="Unknown" and g["decision"]=="Undecided" and not any(g["check"]) for g in s["gates"]))
        self.assertFalse(any(s["decision_inputs"][k] for k in ("model_confirmed","finance_verified","assurance_confirmed","ai_run_attributed")))
        self.assertEqual(s["work"],[])
        with self.assertRaises(ValueError):to_enterprise(EXAMPLES["invoice"])
    def test_public_interaction(self):
        self.assertEqual(_parse_portfolio_route("?page=work-value-demo&view=assess"),{"page":"work-value-demo","view":"assess"})
        a=AppTest.from_string("from page_work_value_progressive import render_progressive\nrender_progressive()",default_timeout=30).run()
        self.assertFalse(a.exception,str(a.exception))
        a.button(key="wvl_progress_preset_report").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertIn("Compare simpler automation first",[x.value for x in a.subheader])
        self.assertTrue(a.checkbox(key="wvl_progress_ui_compare").value)
        for k in ("volume","original","redesign","ai","value","capture","red_run","run","red_inv","ai_inv","months"):
            self.assertEqual(a.number_input(key="wvl_progress_field_"+k).value,EXAMPLES["report"][k])
        m=estimate(EXAMPLES["report"])
        self.assertEqual(m,{"redesign_hours":4,"incremental_ai_hours":2,"redesign_monthly":1000,"incremental_ai_monthly":300,"redesign_first_year":11000,"incremental_ai_first_year":1600})
        self.assertEqual(recommended_depth(EXAMPLES["report"]),QUICK)
        a.button(key="wvl_progress_preset_invoice").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.number_input(key="wvl_progress_field_volume").value,1000)
        self.assertIn("Business assessment",[x.value for x in a.subheader])
        a.selectbox(key="wvl_progress_field_risk").select(RISKS[2]).run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertIn("Enterprise assessment",[x.value for x in a.subheader])
        self.assertEqual(a.number_input(key="wvl_progress_field_volume").value,1000)
        a.button(key="wvl_progress_preset_None").click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.selectbox(key="wvl_progress_field_project_choice").value,None)

    def test_choice_catalog_and_legacy_drafts(self):
        from work_value_choices import CATALOG,OTHER,initial_single,initial_multiple,resolve_single,resolve_multiple
        for key,options in CATALOG.items():
            self.assertGreaterEqual(len(options),25)
            self.assertEqual(len(options),len(set(options)))
            self.assertNotIn(OTHER,options)
        for example in EXAMPLES.values():
            for key,options in CATALOG.items():
                self.assertIn(example[key],options)
        self.assertEqual(initial_single("Existing custom process",CATALOG["project"]),(OTHER,"Existing custom process"))
        self.assertEqual(resolve_single(OTHER,"Existing custom process"),"Existing custom process")
        selected,custom=initial_multiple("Process walkthrough / observation\nExisting narrative",CATALOG["evidence"])
        self.assertEqual(selected,["Process walkthrough / observation",OTHER])
        self.assertEqual(resolve_multiple(selected,custom),"Process walkthrough / observation\nExisting narrative")
        self.assertEqual(resolve_multiple([]),"")
    def test_dropdowns_custom_and_multi_preserve_assumptions(self):
        from work_value_choices import OTHER
        a=AppTest.from_string("from page_work_value_progressive import render_progressive\nrender_progressive()",default_timeout=30).run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(len(a.text_area),0)
        a.selectbox(key="wvl_progress_field_project_choice").select("Customer support case triage").run()
        a.selectbox(key="wvl_progress_field_outcome_choice").select("Reduce waiting time and handoffs").run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.session_state["wvl_progress_draft"]["project"],"Customer support case triage")
        a.selectbox(key="wvl_progress_field_scope").select(SCOPES[1]).run()
        a.selectbox(key="wvl_progress_field_owner_choice").select("Operations manager").run()
        a.multiselect(key="wvl_progress_field_evidence_choice").set_value(["Process walkthrough / observation","Measured active handling time"]).run()
        a.multiselect(key="wvl_progress_field_alternatives_choice").set_value(["Without AI — standardize the process","With AI — classify or route incoming work",OTHER]).run()
        a.text_area(key="wvl_progress_field_alternatives_custom").set_value("Compare only authorized offline samples").run()
        self.assertFalse(a.exception,str(a.exception))
        d=a.session_state["wvl_progress_draft"]
        self.assertEqual(d["owner"],"Operations manager")
        self.assertIn("Measured active handling time",d["evidence"])
        self.assertIn("Compare only authorized offline samples",d["alternatives"])
        self.assertIsNone(d["volume"])
        a.number_input(key="wvl_progress_field_volume").set_value(1234.0).run()
        a.selectbox(key="wvl_progress_field_project_choice").select(OTHER).run()
        a.text_area(key="wvl_progress_field_project_custom").set_value("Unlisted business task").run()
        self.assertFalse(a.exception,str(a.exception))
        d=a.session_state["wvl_progress_draft"]
        self.assertEqual(d["project"],"Unlisted business task")
        self.assertEqual(d["volume"],1234.0)
        self.assertEqual(to_enterprise(d)["gates"][0]["fields"]["Process and boundary"],"Unlisted business task")
        self.assertTrue(all(not any(g["check"]) for g in to_enterprise(d)["gates"]))

if __name__=="__main__":unittest.main()
