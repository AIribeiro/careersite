import sys
import unittest
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from work_value_progressive import DEFAULT,EXAMPLES,QUICK,BUSINESS,ENTERPRISE,INTENTS,RISKS,SCOPES,MATERIALITY,recommended_depth,estimate,preliminary,to_enterprise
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
        self.assertEqual(a.text_area(key="wvl_progress_field_project").value,"")
if __name__=="__main__":unittest.main()
