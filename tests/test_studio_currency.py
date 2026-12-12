import unittest
from copy import deepcopy
from unittest.mock import patch
from work_value_progressive import DEFAULT,EXAMPLES,to_enterprise,estimate
from work_value_followthrough import validate_guided,new_plan,validate_plan
from work_value_registration import validate_transfer
from work_value_online import validate_assessment,perform
from work_value_currency import currency_of,CURRENCIES
from work_value_assistance import suggested_measures
from work_value_online_document import currency_document
class CurrencyTests(unittest.TestCase):
    def draft(self,code="EUR"):
        return {**EXAMPLES["report"],"currency":code,"example":False}
    def test_roundtrip(self):
        d=self.draft()
        self.assertEqual(validate_transfer(d,True)["draft"],d)
        s=to_enterprise(d)
        self.assertEqual(s["currency"],"EUR")
        self.assertEqual(estimate(d),estimate(self.draft("SEK")))
        self.assertEqual(validate_assessment(s),s)
        plan=new_plan(s,d)
        self.assertEqual(validate_plan(plan)["currency"],"EUR")
        with patch("work_value_online._request_json",return_value=[{"id":"fixture"}]) as req:
            perform("test-token",{"action":"save","state":s,"consent":True})
            self.assertEqual(req.call_args.kwargs["payload"]["assessment"]["currency"],"EUR")
    def test_legacy_and_invalid(self):
        d=self.draft("SEK");d.pop("currency")
        self.assertEqual(validate_guided(d)["currency"],"SEK")
        self.assertEqual(currency_of({}),"SEK")
        for bad in ("ABC",None,"<script>",123):
            with self.assertRaises(ValueError):validate_guided({**d,"currency":bad})
            with self.assertRaises(ValueError):validate_assessment({**to_enterprise(d),"currency":bad})
    def test_labels(self):
        self.assertIn("EUR",CURRENCIES)
        m=suggested_measures("Invoice","Reduce operating costs","Owner",currency="EUR")
        self.assertEqual(m[0]["unit"],"EUR/month")
        h=currency_document("const money=v=>fmt(v)+' SEK'; ['value','SEK per captured hour'],['run','Cost (SEK)']")
        self.assertIn("state.currency",h)
        self.assertNotIn("Cost (SEK)",h)
    def test_widget_currency_and_amounts(self):
        from streamlit.testing.v1 import AppTest
        from unittest.mock import patch
        import os
        with patch.dict(os.environ,{"CAREERSITE_STUDIO_FUNNEL_DISABLED":"1"}):
            a=AppTest.from_string("from page_work_value_progressive import render_progressive\nrender_progressive()",default_timeout=30).run()
            a.checkbox(key="wvl_progress_ui_compare").check().run()
            a.selectbox(key="wvl_progress_field_currency").select("EUR").run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertEqual(a.session_state["wvl_progress_draft"]["currency"],"EUR")
            a.number_input(key="wvl_progress_field_value").set_value(85).run()
            self.assertIn("EUR",a.number_input(key="wvl_progress_field_value").label)
            self.assertEqual(a.session_state["wvl_progress_draft"]["value"],85)
            a.button(key="wvl_progress_clear_money").click().run()
            self.assertIsNone(a.session_state["wvl_progress_draft"]["value"])
            a.selectbox(key="wvl_progress_field_currency").select("GBP").run()
            self.assertFalse(a.exception,str(a.exception))
            self.assertEqual(a.session_state["wvl_progress_draft"]["currency"],"GBP")
if __name__=="__main__":unittest.main()
