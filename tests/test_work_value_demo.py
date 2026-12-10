"""Public calculator, native rendering and same-session link regression checks."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_work_value_demo import capacity_result
from site_reader_navigation import _parse_portfolio_route


class WorkValueDemoTests(unittest.TestCase):
    def test_default_and_additivity(self):
        r = capacity_result(1000, 30, 20, 12)
        self.assertAlmostEqual(r["total_gain"], 300)
        self.assertAlmostEqual(r["redesign_gain"], 1000 * 10 / 60)
        self.assertAlmostEqual(r["ai_gain"], 1000 * 8 / 60)
        self.assertAlmostEqual(r["percent"], 60)
        self.assertAlmostEqual(r["redesign_gain"] + r["ai_gain"], r["total_gain"])

    def test_zero_and_adverse_scenarios(self):
        self.assertEqual(capacity_result(100, 30, 30, 30)["total_gain"], 0)
        self.assertEqual(capacity_result(100, 30, 20, 32)["ai_gain"], -20)
        self.assertLess(capacity_result(100, 30, 20, 32)["total_gain"], 0)
        self.assertEqual(capacity_result(100, 30, 0, 0)["percent"], 100)
        with self.assertRaises(ValueError):
            capacity_result(100, 0, 20, 12)

    def test_native_navigation_allowlist(self):
        self.assertEqual(_parse_portfolio_route("?page=work-value-demo"), {"page":"work-value-demo"})
        self.assertEqual(_parse_portfolio_route("?page=work-value-loop"), {"page":"work-value-loop"})
        self.assertEqual(_parse_portfolio_route("?page=readers&methodology=work-value-loop"), {"page":"readers","methodology":"work-value-loop"})
        self.assertIsNone(_parse_portfolio_route("?page=home&methodology=work-value-loop"))
        self.assertIsNone(_parse_portfolio_route("?page=readers&methodology=unknown"))

    def test_native_widget_rerun_and_reset(self):
        source = (
            "import sys\n"
            f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
            "import streamlit as st\n"
            "from site_native_shell import native_header, native_footer\n"
            "from page_work_value_demo import render_work_value_demo\n"
            "st.html(native_header('work-value-demo'))\n"
            "render_work_value_demo()\n"
            "st.html(native_footer('work-value-demo'))\n"
        )
        at = AppTest.from_string(source, default_timeout=20).run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[0].value, "300.0 h")
        self.assertEqual(at.metric[1].value, "60.0%")
        at.number_input(key="wvl_volume").set_value(2000).run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[0].value, "600.0 h")
        at.number_input(key="wvl_ai").set_value(35.0).run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertTrue(at.warning)
        at.button(key="wvl_reset").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[0].value, "300.0 h")

    def test_article_native_button_opens_demo_in_session(self):
        source = (
            "import sys\n"
            f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
            "import streamlit as st\n"
            "from page_work_value_demo import render_article_demo_action, render_work_value_demo\n"
            "if st.query_params.get('page') == 'work-value-demo':\n"
            "    render_work_value_demo()\n"
            "else:\n"
            "    render_article_demo_action()\n"
        )
        at = AppTest.from_string(source, default_timeout=20).run()
        self.assertFalse(at.exception, str(at.exception))
        at.button(key="wvl_article_demo_open").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.query_params.get("page"), ["work-value-demo"])
        self.assertEqual(at.metric[0].value, "300.0 h")

    def test_article_hero_split_preserves_wrappers(self):
        from page_work_value_demo import split_article_at_hero
        html = '<nav>Menu</nav><main class="article-early-preview"><section>Hero</section><section>Body</section></main><footer>Footer</footer>'
        opening, closing = split_article_at_hero(html)
        self.assertEqual(opening, '<nav>Menu</nav><main class="article-early-preview"><section>Hero</section></main>')
        self.assertEqual(closing, '<main class="article-early-preview"><section>Body</section></main><footer>Footer</footer>')
        self.assertIsNone(split_article_at_hero("<p>No article</p>"))

    def test_old_route_has_compatibility_redirect(self):
        app = (ROOT / "app.py").read_text()
        self.assertIn('if resource in {"demo", "demo.html"}:', app)
        self.assertIn('RedirectResponse("/?page=work-value-demo", status_code=307', app)
        page = (ROOT / "src/page_work_value_loop.py").read_text()
        self.assertNotIn('href="/methodology/work-value-loop/demo"', page)
        from page_work_value_loop import work_value_loop, work_value_feature
        with patch("page_work_value_loop.nav", return_value=""), patch("page_work_value_loop.footer", return_value=""), patch("advisory_service_visibility.service_enabled", return_value=False):
            rendered = work_value_loop()
        self.assertIn('href="?page=work-value-demo"', rendered)
        self.assertIn('href="?page=readers&amp;methodology=work-value-loop"', rendered)
        self.assertIn("New personal requests currently paused", rendered)
        self.assertNotIn(">Discuss a process</a>", rendered)
        self.assertIn("Business Value Contract", rendered)
        self.assertIn("300 h", rendered)
        self.assertIn("not an empirically validated framework", rendered)
        with patch("page_work_value_loop.nav", return_value=""), patch("page_work_value_loop.footer", return_value=""), patch("advisory_service_visibility.service_enabled", return_value=True):
            available = work_value_loop()
        self.assertIn(">Discuss a process</a>", available)
        for origin in ("home", "advisory"):
            featured = work_value_feature(origin)
            self.assertIn('href="?page=work-value-loop"', featured)
            self.assertIn('href="?page=work-value-demo"', featured)
            self.assertIn("Free Reader membership".lower(), featured.lower())
        self.assertIn("work_value_feature('home')", (ROOT / "src/page_home.py").read_text())
        self.assertIn("work_value_feature('advisory')", (ROOT / "src/page_public_services.py").read_text())


if __name__ == "__main__":
    unittest.main()
