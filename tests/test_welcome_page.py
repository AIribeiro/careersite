"""Source contract for the dedicated professional welcome route."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class WelcomePageTests(unittest.TestCase):
    def test_route_and_shared_design(self):
        page = (ROOT / "src/page_welcome.py").read_text()
        main = (ROOT / "main.py").read_text()
        self.assertIn('elif PAGE == "welcome":', main)
        self.assertIn('render_page = welcome', main)
        self.assertIn('nav("welcome")', page)
        self.assertIn('footer()', page)
        for route in ("impact", "ai-data-governance", "thinking", "briefings", "advisory", "about", "cv", "readers", "contact"):
            self.assertIn(route, page)
        self.assertIn('data-analytics-section="welcome-portfolio-guide"', page)
        self.assertIn('data-hq-event="welcome_', page)
        compile(page, "page_welcome.py", "exec")

    def test_analytics_route_and_privacy(self):
        aggregate = (ROOT / "src/site_aggregate_traffic.py").read_text()
        meta = (ROOT / "src/site_meta.py").read_text()
        self.assertIn('"welcome"', aggregate)
        self.assertIn("page === 'welcome' ? 'noindex,follow'", meta)

    def test_quick_access_has_four_distinct_cards(self):
        page = (ROOT / "src/page_welcome.py").read_text()
        quick = page.split('data-analytics-section="welcome-quick-links"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(quick.count('<article class="card welcome-card welcome-card--'), 4)
        for route in ("cv", "readers", "contact", "presence"):
            self.assertEqual(quick.count(f'href="?page={route}"'), 1)
        self.assertIn('data-hq-event="welcome_presence"', quick)
        self.assertIn("welcome-quick-grid", quick)
        self.assertIn("grid-template-columns:repeat(2,minmax(0,1fr))", page)
        self.assertIn("grid-template-columns:1fr", page)

    def test_approved_icon_collection_and_page_render(self):
        import base64
        import re
        import sys
        import types
        from unittest.mock import patch
        from xml.etree import ElementTree
        from html.parser import HTMLParser

        class CardParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.cards = []
                self.links = []
                self.icons = 0
            def handle_starttag(self, tag, attrs):
                a = dict(attrs)
                if tag == "article" and "welcome-card" in a.get("class", "").split():
                    self.cards.append(a["class"].split()[-1].removeprefix("welcome-card--"))
                if tag == "span" and a.get("class") == "welcome-card-icon":
                    self.assert_hidden(a)
                    self.icons += 1
                if tag == "a" and a.get("data-hq-event", "").startswith("welcome_"):
                    self.links.append((a.get("href"), a["data-hq-event"]))
            @staticmethod
            def assert_hidden(attrs):
                assert attrs.get("aria-hidden") == "true"

        assets = types.SimpleNamespace(HERO_URI="portrait", EMAIL="email", LINKEDIN="linkedin")
        components = types.SimpleNamespace(nav=lambda page: "", footer=lambda: "")
        sys.path.insert(0, str(ROOT / "src"))
        try:
            import welcome_card_style as style
            with patch.dict(sys.modules, {"site_assets": assets, "site_components": components}):
                namespace = {}
                exec(compile((ROOT / "src/page_welcome.py").read_text(), "page_welcome.py", "exec"), namespace)
                html = namespace["welcome"]()
            expected = ["impact", "ai-data-governance", "thinking", "briefings", "advisory", "about", "cv", "readers", "contact", "presence"]
            parser = CardParser()
            parser.feed(html)
            self.assertEqual(parser.cards, expected)
            self.assertEqual(parser.icons, 10)
            self.assertEqual(set(style.CARD_ART), set(expected))
            for route in expected:
                self.assertIn(("?page=" + route, "welcome_" + route.replace("-", "_")), parser.links)
            vectors = re.findall(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', html)
            self.assertEqual(len(vectors), 10)
            self.assertEqual(len(set(vectors)), 10)
            for vector in vectors:
                root = ElementTree.fromstring(base64.b64decode(vector))
                self.assertEqual(root.attrib["viewBox"], "0 0 48 48")
                self.assertEqual(root.attrib["stroke"], "#293e56")
                self.assertIn("#b86134", base64.b64decode(vector).decode())
            self.assertNotIn("<svg", html)
        finally:
            sys.path.pop(0)

    def test_compact_card_design_remains_scoped(self):
        style = (ROOT / "src/welcome_card_style.py").read_text()
        self.assertIn('grid-template-areas:"icon label" "icon title" "description description" "action action"', style)
        self.assertIn(".site .welcome-card-header{display:contents}", style)
        self.assertIn("width:48px;height:48px;", style)
        self.assertIn("padding:clamp(18px,2vw,24px)", style)
        self.assertIn("width:44px;height:44px;", style)
        self.assertIn(".site .welcome-card a.btn.text{min-height:44px}", style)
        self.assertIn("grid-template-rows:auto auto 1fr auto", style)
