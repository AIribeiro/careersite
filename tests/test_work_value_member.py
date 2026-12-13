"""Native protected resource entry, workspace actions, download preparation."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from html.parser import HTMLParser
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_work_value_member import guide_pages, workbench_document

WORKBENCH = b"<!doctype html><html><head></head><body><script>let state={};function render(){};render();\n</script></body></html>"
GUIDE = b"<!doctype html><html><head></head><body><pre>First &amp; second</pre><pre>Third</pre></body></html>"
PDF = b"%PDF-1.4 fixture"
SOURCE = (
    "import sys\n"
    f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
    "import streamlit as st\n"
    "from page_work_value_member import render_entry, render_workspace\n"
    "if st.query_params.get('methodology') == 'work-value-loop':\n"
    "    render_workspace({'access_token':'member-token'}, {'id':'test','email_confirmed_at':'verified'})\n"
    "else:\n"
    "    render_entry()\n"
)


class FrameParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "iframe":
            self.frame = dict(attrs)


class WorkValueMemberTests(unittest.TestCase):
    def test_workspace_uses_verified_session_without_cookie_route(self):
        def read(token, name):
            self.assertEqual(token, "member-token")
            return {"workbench": WORKBENCH, "example": WORKBENCH, "guide": GUIDE, "guide-pdf": PDF, "decision-map-pdf": PDF}[name]
        with patch("page_work_value_member.load_resource", side_effect=read) as resource, patch("work_value_online_component.render_online_workspace") as online, patch("work_value_handbook.illustrated_pdf", return_value=PDF):
            at = AppTest.from_string(SOURCE, default_timeout=20).run()
            self.assertFalse(at.exception, str(at.exception))
            resource.assert_not_called()
            at.button(key="wvl_entry_workbench").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.session_state["wvl_member_view"], "Workbench")
            resource.assert_any_call("member-token", "workbench")
            self.assertTrue(at.button(key="wvl_leave_Guide").disabled)
            at.checkbox(key="wvl_member_leave_confirm").check().run()
            self.assertFalse(at.button(key="wvl_leave_Guide").disabled)
            at.button(key="wvl_leave_Guide").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.selectbox(key="wvl_member_handbook_chapter").value, "introduction")
            at.button(key="wvl_member_handbook_intro_next").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.selectbox(key="wvl_member_handbook_chapter").value, "start")
            at.text_input(key="wvl_member_handbook_search").set_value("payback").run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertIn(at.selectbox(key="wvl_member_handbook_chapter").value, {"finance","troubleshoot"})
            self.assertFalse(any(call.args[-1] == "guide-pdf" for call in resource.call_args_list))
            at.button(key="wvl_member_nav_Downloads").click().run()
            self.assertFalse(at.exception, str(at.exception))
            resource.assert_called_with("member-token", "decision-map-pdf")
            at.button(key="wvl_workspace_home").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.query_params.get("methodology"), ["work-value-loop"])
            self.assertEqual(at.session_state["wvl_member_view"], "Overview")

    def test_example_entry_and_blank_assessment_are_separate(self):
        def read(token, name):
            self.assertEqual(token, "member-token")
            return WORKBENCH if name in ("workbench", "example") else None
        with patch("page_work_value_member.load_resource", side_effect=read) as resource, patch("work_value_online_component.render_online_workspace") as online:
            at = AppTest.from_string(SOURCE, default_timeout=20).run()
            self.assertFalse(at.exception, str(at.exception))
            at.button(key="wvl_entry_example").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.session_state["wvl_member_view"], "Workbench")
            self.assertEqual(at.session_state["wvl_member_workbench_entry"], "Example assessment")
            resource.assert_called_with("member-token", "example")
            self.assertEqual(online.call_args.args[-1], "Workbench")
            self.assertTrue(at.button(key="wvl_leave_Overview").disabled)
            at.checkbox(key="wvl_member_leave_confirm").check().run()
            at.button(key="wvl_leave_Overview").click().run()
            at.button(key="wvl_open_assess").click().run()
            self.assertFalse(at.exception, str(at.exception))
            self.assertEqual(at.session_state["wvl_member_view"], "Workbench")
            self.assertEqual(at.session_state["wvl_member_workbench_entry"], "Assessment")
            resource.assert_any_call("member-token", "workbench")

    def test_missing_identity_never_loads_payload(self):
        source = (
            "import sys\n"
            f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
            "from page_work_value_member import render_workspace\n"
            "render_workspace({'access_token':'test'}, {'id':'test'})\n"
        )
        with patch("page_work_value_member.load_resource") as load:
            at = AppTest.from_string(source).run()
            self.assertFalse(at.exception, str(at.exception))
            load.assert_not_called()

    def test_workbench_isolation_and_initial_views(self):
        for view, tab in (("Workbench","Overview"), ("Assessment","Assessment"), ("Workshop","Workshop")):
            parser = FrameParser()
            parser.feed(workbench_document(WORKBENCH, view))
            sandbox = parser.frame["sandbox"].split()
            self.assertIn("allow-scripts", sandbox)
            self.assertIn("allow-downloads", sandbox)
            self.assertNotIn("allow-same-origin", sandbox)
            self.assertIn("connect-src 'none'", parser.frame["srcdoc"])
            self.assertIn("state.tab=" + repr(tab) + ";render();", parser.frame["srcdoc"])
        with self.assertRaises(ValueError):
            workbench_document(b"invalid", "Workbench")

    def test_guide_sections_and_no_direct_private_links(self):
        self.assertEqual(guide_pages(GUIDE), ["First & second", "Third"])
        s = (ROOT / "src/page_work_value_member.py").read_text()
        self.assertNotIn('href="/methodology/work-value-loop/', s)
        library = (ROOT / "src/page_reader_native.py").read_text()
        self.assertIn("render_workspace(session, user)", library)
        self.assertIn("render_entry()", library)


if __name__ == "__main__":
    unittest.main()
