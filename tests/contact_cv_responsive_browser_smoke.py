"""Browser geometry checks for the unified Contact & CV page.

Use the actual renderer and shared CSS. Test ordinary viewports and an
oversized masked frame with the same explicit phone canvas and zoom as prod.
"""
from pathlib import Path
import sys
from unittest.mock import patch
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from page_cv_downloads import cv_downloads
from site_styles import CSS

with patch("streamlit.session_state", {}):
    markup = cv_downloads()
document = '<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">' + CSS + '<div class="site">' + markup + '</div>'

def geometry(page):
    return page.evaluate("""() => {
      const root=document.querySelector('#cv-editorial');
      const grid=root.querySelector('.hero-grid');
      const photo=root.querySelector('.portrait-frame');
      const name=root.querySelector('.hero-name');
      const cols=selector => getComputedStyle(root.querySelector(selector)).gridTemplateColumns.split(' ').length;
      const r=el => el.getBoundingClientRect();
      return {width:root.clientWidth, overflow:root.scrollWidth-root.clientWidth,
        heroCols:cols('.hero-grid'), metricCols:cols('.ledger-inner'),
        downloadCols:cols('.profile-download-grid'), nameTop:r(name).top,
        photoTop:r(photo).top, photoWidth:photo.offsetWidth,
        photoHeight:photo.offsetHeight, heroHeight:grid.offsetHeight,
        downloadCount:root.querySelectorAll('#cv-downloads a[download]').length};
    }""")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1440,"height":900})
    page.set_content(document,wait_until="domcontentloaded")
    for width in (1440,1024,834,768,600,430,390,320,1024):
        page.set_viewport_size({"width":width,"height":900})
        g=geometry(page)
        print(width,g,flush=True)
        assert g["overflow"] <= 2, (width,g)
        assert g["heroCols"] == 2, (width,g)
        assert g["downloadCount"] == 3, (width,g)
        if width <= 599:
            assert g["metricCols"] == 2 and g["downloadCols"] == 1, (width,g)
            assert g["photoWidth"] <= 140 and g["photoHeight"] <= 175, (width,g)
            assert abs(g["nameTop"]-g["photoTop"]) < 90, (width,g)
            assert g["heroHeight"] < 650, (width,g)
        else:
            assert abs(g["heroHeight"]-g["photoHeight"]) <= 2, (width,g)
        if 599 < width <= 950:
            assert g["metricCols"] == 2 and g["downloadCols"] == 2, (width,g)
            assert abs(g["nameTop"]-g["photoTop"]) < 300, (width,g)
        elif width > 950:
            assert g["metricCols"] == 4 and g["downloadCols"] == 3, (width,g)
    # Replicate a 980px child viewport scaled back to a real 390px canvas.
    page.set_viewport_size({"width":980,"height":900})
    page.locator(".site").evaluate("(e) => {e.style.width='390px';e.style.zoom=String(980/390)}")
    g=geometry(page)
    print("masked-390",g,flush=True)
    assert 385 <= g["width"] <= 395 and g["overflow"] <= 2, g
    assert g["metricCols"] == 2 and g["downloadCols"] == 1 and g["photoWidth"] <= 140, g
    browser.close()

# Check the path into the CV from Home without a live editorial or network call.
from page_home import home
from site_image_styles import IMAGE_CSS
from site_embedded_mobile import support_masked_mobile_media

with patch("page_home.home_featured_article", return_value=""), patch("site_journey.query", return_value={}):
    preview = support_masked_mobile_media(CSS + IMAGE_CSS + '<div class="site">' + home() + '</div>')
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.route("**/*", lambda route: route.abort())
    page.set_content('<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">' + preview)
    for width in (1440, 1024, 820, 701, 430, 390, 320):
        page.set_viewport_size({"width": width, "height": 900})
        layout = page.evaluate("""() => {
            const rect = s => document.querySelector(s).getBoundingClientRect();
            const top = s => rect(s).top;
            return {
              overflow: document.documentElement.scrollWidth - innerWidth,
              imageHeight: rect('.home-conversation').height,
              cases: top('#leadership-in-practice'),
              twoColumns: top('.home-evidence-grid > :first-child') === top('.home-evidence-grid > :nth-child(2)'),
              figures: top('.home-scope'), voices: top('.home-voices'), history: top('.career-employers')
            };
        }""")
        print("Home", width, layout, flush=True)
        assert layout["overflow"] <= 2 and layout["imageHeight"] >= 140, layout
        assert layout["twoColumns"] == (width > 700), layout
        assert 0 < layout["cases"] < layout["figures"] < layout["voices"] < layout["history"]
        assert layout["cases"] < 850, layout
    browser.close()
