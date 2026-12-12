"""Shared public/member handbook completeness, navigation and offline delivery."""
import sys
import unittest
from pathlib import Path
from html.parser import HTMLParser
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from work_value_handbook import HANDBOOK, CHAPTERS, INTRODUCTION, search_chapters, handbook_html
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
        self.assertEqual(HANDBOOK["version"],"3.7")
        self.assertNotIn("warranty", handbook_html().casefold())
        self.assertIn("vehicle turnaround", handbook_html().casefold())
        self.assertEqual(len(CHAPTERS),17)
        self.assertEqual(len({c["id"] for c in CHAPTERS}),17)
        doc = handbook_html()
        self.assertLess(doc.index('id="introduction"'), doc.index('id="contents"'))
        self.assertIn("The thinking behind the method", INTRODUCTION["body"])
        self.assertIn("recurring discussions with AI peers and business leaders", INTRODUCTION["body"])
        self.assertNotIn("Krasulya", doc)
        self.assertIn("NIST AI Risk Management Framework", INTRODUCTION["body"])
        for term in ("Prepare my editable workflow","Add suggested test drafts","Save observed value","Add review reminders to my calendar","question mark (?)","20 supported assessment currencies","Find the right instructions for your task"):
            self.assertIn(term,doc)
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
        self.assertEqual(len(search_chapters("")),17)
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
        self.assertEqual(at.selectbox(key="wvl_public_handbook_chapter").value,"introduction")
        at.button(key="wvl_public_handbook_intro_next").click().run()
        self.assertFalse(at.exception,str(at.exception))
        self.assertEqual(at.selectbox(key="wvl_public_handbook_chapter").value,"start")
        at.button(key="wvl_public_handbook_shortcut_finance").click().run()
        self.assertFalse(at.exception,str(at.exception))
        self.assertEqual(at.selectbox(key="wvl_public_handbook_chapter").value,"finance")
        at.button(key="wvl_public_handbook_previous").click().run()
        self.assertFalse(at.exception,str(at.exception))
        self.assertNotEqual(at.selectbox(key="wvl_public_handbook_chapter").value,"finance")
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
        self.assertIn("download_handbook_pdf",member)
        self.assertNotIn("Download the current user handbook (HTML)",member)
        self.assertIn('screenshot_html("experiments", screen=True)',public)
        self.assertIn("render_handbook(member=True",member)
        self.assertIn("download_handbook_pdf",member)
        self.assertIn('render_handbook(key_prefix="wvl_public_handbook")',demo)


    def test_illustrations_are_verified_a4_and_contextual(self):
        from work_value_handbook_images import PLACEMENTS, chapter_parts, manifest, screenshot, screenshot_html
        from io import BytesIO
        from PIL import Image
        self.assertEqual(set(PLACEMENTS),{c['id'] for c in CHAPTERS})
        self.assertEqual(set(manifest()["images"]),{key for pairs in PLACEMENTS.values() for _, key in pairs})
        self.assertEqual(len(manifest()["images"]),38)
        doc=handbook_html()
        for chapter in CHAPTERS:
            parts=list(chapter_parts(chapter))
            self.assertEqual("".join(v for k,v in parts if k=="text"),chapter["body"])
            self.assertTrue(any(k=="image" for k,v in parts),chapter["id"])
            from work_value_handbook import illustrated_chapter_html
            self.assertIn("data-studio-capture=",illustrated_chapter_html(chapter),chapter["id"])
            for kind,key in parts:
                if kind=="image":
                    item,data=screenshot(key)
                    self.assertIn('data-studio-capture="'+key+'"',doc)
                    self.assertIn("original fictional example",screenshot_html(key))
                    with Image.open(BytesIO(data)) as im:
                        self.assertEqual(im.size,(2480,3508))
                        self.assertEqual(im.format,"WEBP")
        self.assertIn("size:A4",doc)
        self.assertIn("Download the complete handbook (PDF)", (ROOT/"src/work_value_handbook.py").read_text())
        self.assertNotIn("Download the complete handbook (HTML)", (ROOT/"src/work_value_handbook.py").read_text())

    def test_compact_web_captures_preserve_actual_interface(self):
        from work_value_handbook_images import manifest, screenshot, screen_capture, screenshot_html
        from io import BytesIO
        from PIL import Image, ImageChops
        for key in manifest()["images"]:
            item, raw = screenshot(key)
            _, compact, width, height = screen_capture(key)
            ow, oh = item["capture_pixels"]
            factor = min(2256 / ow, 2510 / oh)
            self.assertEqual((width,height),(round(ow*factor),round(oh*factor)))
            self.assertLess(height,3508)
            x=(2480-width)//2
            with Image.open(BytesIO(raw)) as original, Image.open(BytesIO(compact)) as cropped:
                self.assertEqual(cropped.size,(width,height))
                self.assertIsNone(ImageChops.difference(original.crop((x,395,x+width,395+height)).convert("RGB"),cropped.convert("RGB")).getbbox())
            html=screenshot_html(key,screen=True)
            self.assertIn("wvl-handbook-figure--screen",html)
            self.assertIn(f'width="{width}" height="{height}"',html)
            self.assertIn('width="2480" height="3508"',screenshot_html(key))
        _,_,w,h=screen_capture("experiments")
        self.assertLess(h/w,0.3)
        self.assertIn("screenshot_html(value, screen=True)",(ROOT/"src/work_value_handbook.py").read_text())

if __name__=="__main__":
    unittest.main()
