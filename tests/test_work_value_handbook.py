"""Shared public/member handbook completeness, navigation and offline delivery."""
import sys
import unittest
from pathlib import Path
from html.parser import HTMLParser
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from work_value_handbook import HANDBOOK, CHAPTERS, search_chapters, handbook_html
from site_reader_navigation import _parse_portfolio_route


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.anchors = []
    def handle_starttag(self,tag,attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and a.get("href","").startswith("#"):
            self.anchors.append(a["href"][1:])


class HandbookTests(unittest.TestCase):
    def test_complete_source_and_download(self):
        self.assertEqual(HANDBOOK["title"],"AI Decision Studio: the user handbook")
        self.assertIn("Enterprise AI Work–Value Loop",CHAPTERS[0]["body"])
        self.assertEqual(HANDBOOK["version"],"1.3")
        self.assertNotIn("warranty", handbook_html().casefold())
        self.assertIn("property maintenance", handbook_html().casefold())
        self.assertEqual(len(CHAPTERS),15)
        self.assertEqual(len({c["id"] for c in CHAPTERS}),15)
        doc = handbook_html()
        p = DocumentParser()
        p.feed(doc)
        self.assertEqual(len(p.ids),len(set(p.ids)))
        self.assertTrue(set(p.anchors)<=set(p.ids))
        self.assertIn('lang="en"',doc)
        self.assertIn("@media print",doc)
        self.assertNotIn("<script",doc)
        for c in CHAPTERS:
            self.assertIn(c["id"],p.ids)
        for term in ("Business Value Contract","Process Evidence Map","Future-State Work Architecture","Operational Assurance Case","Value Realization Ledger","50.72%","Retain result for saved revision","Save online","privacy@jairribeiro.com"):
            self.assertIn(term,doc)

    def test_search_and_navigation(self):
        self.assertEqual(len(search_chapters("")),15)
        self.assertIn("finance",[c["id"] for c in search_chapters("PAYBACK")])
        self.assertIn("saving",[c["id"] for c in search_chapters("save online")])
        self.assertEqual(search_chapters("nonexistentstring"),[])
        self.assertEqual(_parse_portfolio_route("?page=work-value-demo&view=guide"),{"page":"work-value-demo","view":"guide"})
        self.assertIsNone(_parse_portfolio_route("?page=home&view=guide"))
        self.assertIsNone(_parse_portfolio_route("?page=work-value-demo&view=account"))

    def test_public_native_handbook(self):
        code = ("import sys\n"
                f"sys.path.insert(0,{str(ROOT/'src')!r})\n"
                "import streamlit as st\n"
                "from page_work_value_demo import render_work_value_demo\n"
                "render_work_value_demo()\n")
        at = AppTest.from_string(code, default_timeout=20)
        at.query_params["view"]="guide"
        at.run()
        self.assertFalse(at.exception,str(at.exception))
        self.assertEqual(at.selectbox(key="wvl_public_handbook_chapter").value,"start")
        at.selectbox(key="wvl_public_handbook_chapter").select("results").run()
        self.assertFalse(at.exception,str(at.exception))
        at.text_input(key="wvl_public_handbook_search").set_value("payback").run()
        self.assertFalse(at.exception,str(at.exception))
        self.assertIn(at.selectbox(key="wvl_public_handbook_chapter").value,{"finance","troubleshoot"})

    def test_portfolio_links_and_shared_member_source(self):
        public=(ROOT/"src/page_work_value_loop.py").read_text()
        member=(ROOT/"src/page_work_value_member.py").read_text()
        demo=(ROOT/"src/page_work_value_demo.py").read_text()
        self.assertIn("?page=work-value-demo&amp;view=guide",public)
        self.assertIn("AI Decision Studio",public)
        self.assertIn("AI DECISION STUDIO",demo)
        self.assertIn("AI_Decision_Studio_User_Handbook.html",member)
        self.assertIn("render_handbook(member=True",member)
        self.assertIn("handbook_html()",member)
        self.assertIn('render_handbook(key_prefix="wvl_public_handbook")',demo)


if __name__=="__main__":
    unittest.main()
