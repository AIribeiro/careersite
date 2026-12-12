import unittest,uuid
from unittest.mock import patch
from studio_feedback import payload,send_feedback,summarize,QUESTIONS
from page_owner_studio_feedback import csv_export,save_review
class FeedbackTests(unittest.TestCase):
    def test_payload_and_privacy(self):
        r=payload("assessment","public","Partly","Clarity of guidance","Need clearer next action",uuid.uuid4())
        self.assertEqual(set(r),{"id","touchpoint","audience","rating","topic","comment"})
        with patch("studio_feedback._request_json") as req:
            send_feedback(r)
            self.assertNotIn("token",req.call_args.kwargs)
            self.assertEqual(req.call_args.kwargs["prefer"],"return=minimal")
        with self.assertRaises(ValueError):payload("assessment","public","Maybe","","",uuid.uuid4())
        with self.assertRaises(ValueError):payload("assessment","public","Yes","","x"*501,uuid.uuid4())
    def test_analysis(self):
        rows=[{"touchpoint":"assessment","rating":"Yes","topic":"","owner_status":"new"},{"touchpoint":"assessment","rating":"No","topic":"Navigation / finding my way","owner_status":"reviewed"}]
        s=summarize(rows)
        self.assertEqual(s["by_touchpoint"]["assessment"]["useful_pct"],50)
        self.assertEqual(s["topics"],{"Navigation / finding my way":1})
        self.assertEqual(summarize([])["total"],0)
        self.assertIn(b"'=1+1",csv_export([{"comment":"=1+1"}]))
    def test_optional_form(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_string('''from studio_feedback import render_feedback
from unittest.mock import patch
import streamlit as st
def send(row):st.session_state.sent=row
with patch("studio_feedback.send_feedback",send):render_feedback("assessment")
''').run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertNotIn("sent",a.session_state)
        a.radio[0].set_value("Partly")
        a.text_area[0].set_value("More specific action")
        a.button[0].click().run()
        self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.session_state.sent["rating"],"Partly")
        a.run()
        self.assertEqual(len(a.radio),0)
    def test_review_uses_owner_token(self):
        row={"id":str(uuid.uuid4()),"owner_status":"new","reviewed_at":None}
        with patch("page_owner_studio_feedback._request_json",return_value=[row]) as req:
            save_review("owner-token",row,"planned","Improve navigation")
            self.assertEqual(req.call_args.kwargs["token"],"owner-token")
        with patch("page_owner_studio_feedback._request_json",return_value=[]):
            with self.assertRaises(RuntimeError):save_review("owner-token",row,"planned","")
    def test_owner_route(self):
        from page_analytics_v2 import _resolve_workspace
        self.assertEqual(_resolve_workspace("studio-feedback",False),"public")
        self.assertEqual(_resolve_workspace("studio-feedback",True),"studio-feedback")
if __name__=="__main__":unittest.main()
