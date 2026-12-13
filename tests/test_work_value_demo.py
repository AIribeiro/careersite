"""Public calculator, native rendering and same-session link regression checks."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from page_work_value_demo import capacity_result, preview_result, DEFAULTS, EXAMPLE, SEED
from site_reader_navigation import _parse_portfolio_route


class WorkValueDemoTests(unittest.TestCase):
    def test_overview_full_width_and_customer_journey(self):
        from page_work_value_loop import PRODUCT_CSS, work_value_loop
        with patch("page_work_value_loop.nav", return_value=""), patch("page_work_value_loop.footer", return_value=""), patch("work_value_registration.mark"), patch("advisory_service_visibility.service_enabled", return_value=False):
            rendered = work_value_loop()
        hero = rendered.split('data-analytics-section="wvl-product-hero"', 1)[1].split("</section>", 1)[0]
        self.assertIn("No account or technical background required", hero)
        self.assertIn("Download Executive Guide (PDF)", hero)
        self.assertIn("Assess my business problem", rendered)
        self.assertIn("Explore the interactive case", rendered)
        self.assertIn("Create my free workspace", rendered)
        self.assertIn("Save your assessment and continue", rendered)
        self.assertLess(rendered.index("Assess my business problem"), rendered.index("Save your assessment and continue"))
        self.assertNotIn("480 h", rendered)
        self.assertNotIn("Business Value Contract", rendered)
        self.assertIn(".site .wvl-product > section > .container", PRODUCT_CSS)
        self.assertIn("max-width:none", PRODUCT_CSS)
        self.assertIn("grid-template-columns:minmax(0,1fr)", PRODUCT_CSS)
        self.assertIn("width:calc(100% - 28px)", PRODUCT_CSS)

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

    def test_example_reference_and_hypothetical_decisions(self):
        r = preview_result(DEFAULTS)
        f = EXAMPLE["reference"]["finance"]
        self.assertTrue(SEED["example"])
        self.assertEqual(len(SEED["gates"]),5)
        self.assertEqual(len(SEED["work"]),7)
        self.assertEqual(r["decision"], EXAMPLE["reference"]["decision"])
        self.assertEqual(r["redesign_gain"],f["redesign_hours"])
        self.assertEqual(r["ai_gain"],f["incremental_ai_hours"])
        self.assertEqual(r["ai_net"],f["ai_monthly_net"])
        self.assertAlmostEqual(r["break_even"],f["ai_break_even_capture"],places=2)
        self.assertEqual(r["full_year"],f["combined_full_first_year_net"])
        self.assertEqual(r["full_net"],f["combined_full_monthly_net"])
        self.assertEqual(r["ai_year"],f["ai_first_year_net"])
        self.assertEqual(r["ai_net"],-8880)
        self.assertNotIn("warranty", SEED["project"].casefold())
        ready = {**DEFAULTS,"wvl_demo_quality":99.0,"wvl_demo_exceptions":0,
                 "wvl_demo_subgroup":98.0,"wvl_demo_critical":0,
                 "wvl_demo_assurance":True,"wvl_demo_costs_known":True,
                 "wvl_demo_red_run":14000.0,"wvl_demo_red_invest":125000.0,
                 "wvl_demo_finance_verified":True,"wvl_demo_run":18000.0,
                 "wvl_demo_workshop":"Proceed"}
        self.assertEqual(preview_result(ready)["decision"],"PROCEED TO REVIEW")
        self.assertEqual(preview_result(ready)["full_net"],56320)
        self.assertEqual(preview_result(ready)["full_year"],130560)
        self.assertEqual(preview_result(ready)["ai_year"],-74040)
        for k,v in (("wvl_demo_mode_5","AI-assisted"),("wvl_demo_mode_0","Eliminate"),
                    ("wvl_demo_exceptions",1),("wvl_demo_critical",1),
                    ("wvl_demo_target",90.0),("wvl_demo_subgroup",90.0),("wvl_demo_subgroup_target",90.0),("wvl_demo_evidence_0",False),
                    ("wvl_demo_costs_known",False),("wvl_demo_red_invest",999999.0)):
            self.assertEqual(preview_result({**ready,k:v})["decision"],"HOLD",k)
        self.assertEqual(preview_result({**ready,"wvl_demo_run":42000.0})["decision"],"REDESIGN")
        self.assertEqual(preview_result({**ready,"wvl_demo_workshop":"Stop"})["decision"],"STOP")
        self.assertEqual(preview_result(DEFAULTS)["decision"],"HOLD")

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
        self.assertEqual(at.metric[0].value, "480.0 h")
        self.assertEqual(at.metric[1].value, "-8,880 SEK")
        at.number_input(key="wvl_volume").set_value(3600).run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[0].value, "960.0 h")
        at.number_input(key="wvl_ai").set_value(35.0).run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertTrue(at.warning)
        at.button(key="wvl_reset").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[0].value, "480.0 h")
        at.button(key="wvl_demo_preset_review").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(at.metric[1].value, "15,120 SEK")
        at.selectbox(key="wvl_demo_mode_5").select("AI-assisted").run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertTrue(any("HOLD" in str(m.value) for m in at.markdown))
        at.button(key="wvl_reset").click().run()
        self.assertEqual(at.metric[1].value, "-8,880 SEK")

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
        self.assertEqual(at.metric[0].value, "480.0 h")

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
        self.assertIn('urlencode({"page": "work-value-demo", **attribution})', app)
        self.assertIn('urlencode({"page": "work-value-loop", **attribution})', app)
        self.assertIn('if resource == "executive-guide.pdf":', app)
        guide = ROOT / "static/work-value-loop/executive-guide.pdf"
        import hashlib
        self.assertEqual(hashlib.sha256(guide.read_bytes()).hexdigest(),
                         "58409c7b5d6ce9291d96e4af7b691573cf3c9113f2d3da38d79e23f6a26a0fc0")
        from page_work_value_loop import work_value_loop, work_value_feature
        with patch("page_work_value_loop.nav", return_value=""), patch("page_work_value_loop.footer", return_value=""), patch("work_value_registration.mark"), patch("advisory_service_visibility.service_enabled", return_value=False):
            pages = {}
            for view in ("", "learn", "approach", "tools", "example", "questions"):
                with patch("streamlit.query_params", {"view":view}):
                    pages[view] = work_value_loop()
        self.assertIn('href="?page=work-value-demo"', pages[""])
        self.assertIn('href="?page=readers&amp;methodology=work-value-loop"', pages[""])
        self.assertIn("Learn about the Studio", pages["learn"])
        self.assertIn("User handbook", pages["learn"])
        self.assertIn("Business Value Contract", pages["approach"])
        self.assertIn("Why this approach matters", pages["approach"])
        self.assertIn("New personal requests currently paused", pages["tools"])
        self.assertNotIn(">Request an Executive Advisory review</a>", pages["tools"])
        self.assertIn("480 h", pages["example"])
        self.assertIn("Multi-brand rental vehicle turnaround", pages["example"])
        self.assertIn("not an empirically validated framework", pages["questions"])
        for view in ("learn","approach","tools","example","questions"):
            self.assertIn("AI Decision Studio overview", pages[view])
            self.assertNotIn("Krasulya", pages[view])
        with patch("page_work_value_loop.nav", return_value=""), patch("page_work_value_loop.footer", return_value=""), patch("work_value_registration.mark"), patch("advisory_service_visibility.service_enabled", return_value=True), patch("streamlit.query_params", {"view":"tools"}):
            available = work_value_loop()
        self.assertIn(">Request an Executive Advisory review</a>", available)
        for origin in ("home", "advisory"):
            featured = work_value_feature(origin)
            self.assertIn('href="?page=work-value-loop"', featured)
            self.assertIn('href="?page=work-value-demo"', featured)
            self.assertIn("Free Reader membership".lower(), featured.lower())
            self.assertIn("Assess my business problem", featured)
            self.assertIn("without Advisory approval", featured)
        self.assertNotIn("work_value_feature", (ROOT / "src/page_home.py").read_text())

    def test_advisory_toolkit_is_single_and_governance_links_to_it(self):
        from page_ai_data_governance import ai_data_governance
        from page_public_services import advisory
        with patch("page_ai_data_governance.nav", return_value="<nav>Portfolio</nav>"), patch("page_ai_data_governance.footer", return_value=""):
            governance = ai_data_governance()
        self.assertIn('href="?page=work-value-loop"', governance)
        self.assertIn("governance-work-value-advisory", governance)
        self.assertEqual(_parse_portfolio_route("?page=advisory&section=work-value-loop"), {"page":"advisory","section":"work-value-loop"})
        self.assertIsNone(_parse_portfolio_route("?page=home&section=work-value-loop"))
        self.assertIsNone(_parse_portfolio_route("?page=advisory&section=unknown"))
        self.assertIsNone(_parse_portfolio_route("?page=advisory&section=work-value-loop&section=other"))
        for params in ({}, {"section":"work-value-loop"}):
            with patch("page_public_services.st.query_params", params), patch("page_public_services.viewer_is_admin", return_value=False), patch("page_public_services.service_enabled", return_value=False), patch("page_public_services.nav", return_value="<nav>Portfolio</nav>"), patch("page_public_services.footer", return_value=""):
                rendered = advisory()
            self.assertEqual(rendered.count('id="work-value-loop"'), 1)
            self.assertIn('data-analytics-section="advisory-work-value-loop"', rendered)
            self.assertGreater(rendered.index('id="work-value-loop"'), rendered.index('id="advisory-services"'))
            self.assertIn('advisory-ready-card advisory-ready-card--featured', rendered)
            self.assertIn('01 / 01', rendered)
            self.assertIn('No Advisory approval required.', rendered)
        from page_public_services import _ordered_advisory_cards, _ADVISORY_DEFAULT_ORDER
        card = '<article><span class="advisory-ready-number">01 / 06</span>{}</article>'
        services = {page: card.format(page) for page in _ADVISORY_DEFAULT_ORDER}
        services["work-value-loop"] = card.format("studio-first")
        for ranking in (_ADVISORY_DEFAULT_ORDER, tuple(reversed(_ADVISORY_DEFAULT_ORDER))):
            with patch("page_public_services._advisory_order_for_hour", return_value=ranking):
                catalogue = _ordered_advisory_cards(services)
            self.assertEqual(catalogue.count("studio-first"), 1)
            self.assertIn("01 / 07</span>studio-first", catalogue)
            for position, page in enumerate(ranking, 2):
                self.assertIn(f"{position:02d} / 07</span>{page}", catalogue)
        with patch("page_public_services._advisory_order_for_hour", side_effect=OSError("offline")):
            fallback = _ordered_advisory_cards(services)
        self.assertIn("01 / 07</span>studio-first", fallback)

    def test_product_journey_routes_and_legacy_alias(self):
        from html.parser import HTMLParser
        from urllib.parse import urlsplit
        from work_value_navigation import ROUTES, studio_navigation, legacy_studio_route
        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.anchors = []
            def handle_starttag(self, tag, attrs):
                if tag == "a":
                    self.anchors.append(dict(attrs))
        for active in (*ROUTES, "handbook", "approach", "tools", "example", "questions"):
            parsed = Links()
            parsed.feed(studio_navigation(active))
            self.assertEqual(len(parsed.anchors), len(ROUTES))
            self.assertEqual(sum(a.get("aria-current") in {"page","location"} for a in parsed.anchors), 1)
            if active not in ROUTES:
                self.assertEqual(sum(a.get("aria-current")=="location" for a in parsed.anchors),1)
            for a in parsed.anchors:
                u = urlsplit(a["href"])
                self.assertEqual(u.netloc, "jairribeiro.com")
                self.assertNotIn("advisory", u.query)
                self.assertIsNotNone(_parse_portfolio_route("?" + u.query))
        self.assertEqual(legacy_studio_route({"page":"advisory","section":"work-value-loop","source":"linkedin","token_hash":"secret"}), {"page":"work-value-loop","source":"linkedin"})
        self.assertIsNone(legacy_studio_route({"page":"advisory"}))
        for name in ("page_work_value_demo.py", "work_value_handbook.py"):
            self.assertNotIn("Back to Advisory", (ROOT / "src" / name).read_text())

    def test_studio_registration_retains_destination(self):
        from urllib.parse import parse_qs, urlsplit
        from page_reader_native import _request_email
        with patch("page_reader_native.st.query_params", {"page":"readers","methodology":"work-value-loop"}), patch("page_reader_native.st.session_state", {}), patch("page_reader_native._request_json") as request, patch("page_reader_native._callback_origin", return_value="https://jairribeiro.com"):
            _request_email("Test", "test@example.com", False, False)
            url = request.call_args.args[1]
            callback = parse_qs(urlsplit(url).query)["redirect_to"][0]
            self.assertEqual(parse_qs(urlsplit(callback).query), {"page":["readers"],"methodology":["work-value-loop"]})
            self.assertEqual(request.call_args.kwargs["payload"]["data"]["reader_editorial_opt_in"], False)


    def test_decision_studio_editorial_photography(self):
        from work_value_photography import ASSETS, studio_image, studio_photo
        import base64
        from io import BytesIO
        from PIL import Image
        for key in ASSETS:
            uri = studio_image(key)
            self.assertTrue(uri and uri.startswith("data:image/webp;base64,"))
            raw = base64.b64decode(uri.split(",", 1)[1])
            with Image.open(BytesIO(raw)) as im:
                self.assertEqual(im.size, (1440, 720))
                self.assertEqual(im.format, "WEBP")
                im.verify()
            rendered = studio_photo(key)
            self.assertIn("AI-generated editorial illustration", rendered)
            self.assertIn('width="1440" height="720"', rendered)
        self.assertEqual(studio_photo("unknown"), "")

if __name__ == "__main__":
    unittest.main()
