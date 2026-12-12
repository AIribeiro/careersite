"""All guided inputs expose contextual help and the same reference is searchable."""
import unittest
from streamlit.testing.v1 import AppTest
from work_value_field_help import FIELD_HELP, field_help
from work_value_handbook import CHAPTERS, search_chapters
from work_value_progressive import DEFAULT
class FieldHelpTests(unittest.TestCase):
    def test_reference_parity(self):
        required=set(DEFAULT)-{"example"}
        self.assertTrue(required<=set(FIELD_HELP))
        all_text="\n".join(c["body"] for c in CHAPTERS)
        for k, (title,guidance,example) in FIELD_HELP.items():
            self.assertIn(title,all_text,k)
            self.assertIn(guidance,all_text,k)
            self.assertIn(example,all_text,k)
            self.assertIn("Example:",field_help(k))
        self.assertIn("finance",[c["id"] for c in search_chapters("economic capture")])
    def test_all_widget_help(self):
        a=AppTest.from_string("from page_work_value_progressive import render_progressive\nrender_progressive()",default_timeout=30).run()
        a.button(key="wvl_progress_preset_report").click().run()
        a.selectbox(key="wvl_progress_field_intent").select("Commit investment").run()
        self.assertFalse(a.exception,str(a.exception))
        for widget_type in (a.selectbox,a.multiselect,a.number_input):
            for widget in widget_type:
                if str(widget.key).startswith("wvl_progress_field_"):
                    self.assertTrue(widget.proto.help,str(widget.key))
                    self.assertIn("Example:",widget.proto.help,str(widget.key))
        for key in ("currency","value","capture","red_run","run","red_inv","ai_inv","months","volume","original","redesign","ai"):
            self.assertIn("Example:", next(w for w in [*a.selectbox,*a.number_input] if w.key=="wvl_progress_field_"+key).proto.help)
        a.button(key="wvl_progress_preset_None").click().run()
        a.selectbox(key="wvl_progress_field_project_choice").select("Other — specify").run()
        self.assertTrue(a.text_area(key="wvl_progress_field_project_custom").proto.help)
if __name__=="__main__":unittest.main()
