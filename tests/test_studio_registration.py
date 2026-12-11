import os,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from streamlit.testing.v1 import AppTest
from work_value_progressive import DEFAULT,EXAMPLES
from work_value_registration import ready,validate_transfer,preview
class RegistrationTests(unittest.TestCase):
    def test_personal_preview(self):
        d={**EXAMPLES["report"],"example":False}
        p=preview(d,True)
        self.assertEqual(len(p["tasks"]),3)
        self.assertEqual(p["context"]["estimates"]["incremental_ai_monthly"],300)
        self.assertTrue(all(t["status"]=="Not started" for t in p["tasks"]))
        self.assertFalse(ready(EXAMPLES["report"]))
        with self.assertRaises(ValueError):validate_transfer(EXAMPLES["report"],True)
        with self.assertRaises(ValueError):validate_transfer(DEFAULT,True)
        self.assertFalse(validate_transfer(d,False)["detailed"])
    def test_join_preview_and_route(self):
        with patch.dict(os.environ,{"CAREERSITE_STUDIO_FUNNEL_DISABLED":"1"}):
            a=AppTest.from_string("from page_work_value_progressive import render_progressive\nrender_progressive()",default_timeout=30).run()
            a.button(key="wvl_progress_preset_report").click().run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertTrue(a.button(key="wvl_progress_example_join"))
            a.button(key="wvl_progress_example_own").click().run()
            a.selectbox(key="wvl_progress_field_project_choice").select("Customer support case triage").run()
            a.selectbox(key="wvl_progress_field_outcome_choice").select("Reduce waiting time and handoffs").run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertTrue(a.button(key="wvl_progress_join"))
            a.button(key="wvl_progress_join").click().run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertEqual(a.query_params.get("methodology"),["work-value-loop"])
            p=a.session_state["wvl_progress_join_local"]
            self.assertEqual(p["draft"]["project"],"Customer support case triage")
            self.assertFalse(p["draft"]["example"])
    def test_restore_exact_draft(self):
        with patch.dict(os.environ,{"CAREERSITE_STUDIO_FUNNEL_DISABLED":"1"}):
            a=AppTest.from_string("import streamlit as st\nfrom work_value_registration import restore\nfrom work_value_progressive import EXAMPLES\nrestore({'draft':{**EXAMPLES['report'],'example':False},'detailed':True,'journey':'a1111111-1111-4111-8111-111111111111'},temporary=True)").run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertEqual(a.session_state["wvl_member_view"],"Guided assessment")
            self.assertEqual(a.session_state["wvl_progress_draft"]["volume"],4)
            self.assertTrue(a.session_state["wvl_progress_ui_compare"])
            self.assertEqual(a.session_state["wvl_progress_join_staged_id"],"a1111111-1111-4111-8111-111111111111")
if __name__=="__main__":unittest.main()
