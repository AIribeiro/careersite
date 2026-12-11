import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from page_work_value_demo import DEFAULTS, preview_result, EXAMPLE

p = preview_result(DEFAULTS)
assert EXAMPLE["case_version"] == "rental-turnaround-2026-12-10-v1"
assert p["decision"] == "HOLD"
assert p["total_gain"] == 480 and p["redesign_gain"] == 300 and p["ai_gain"] == 180
assert p["ai_net"] == -8880
assert DEFAULTS["wvl_demo_quality"] == 95 and DEFAULTS["wvl_demo_target"] == 98
out = Path("screenshot-review")
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=2)
    page.goto("http://127.0.0.1:8501/?page=work-value-demo", wait_until="domcontentloaded")
    page.get_by_role("button", name="Original example", exact=True).wait_for(timeout=90000)
    page.get_by_role("heading", name="HOLD", exact=True).wait_for(timeout=30000)
    page.get_by_role("tab", name="Value model", exact=True).click()
    page.get_by_role("heading", name="Compare three operating alternatives", exact=True).wait_for(timeout=30000)
    assert page.get_by_text("480.0 h", exact=True).count() >= 1
    assert page.get_by_text("-8,880 SEK", exact=True).count() >= 1
    assert page.get_by_text("95% / 98%", exact=True).count() >= 1
    # Crop the genuine browser viewport, not a reconstruction. Keep original
    # fictional-case explanation, scenario controls, decision and value inputs.
    caption = page.get_by_text("The original evidence is the same synthetic case used in the Reader workbench.", exact=False)
    caption.scroll_into_view_if_needed()
    caption.evaluate("(el) => el.scrollIntoView({block:'start'})")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(500)
    box = page.locator(".st-key-wvl_demo_content").bounding_box()
    cb = caption.bounding_box()
    assert box and cb
    x = max(0, int(box["x"])-12)
    y = max(0, int(cb["y"])-12)
    width = min(1440-x, int(box["width"])+24)
    height = 1100-y
    assert height > 700
    page.screenshot(path=str(out / "AI_Decision_Studio_Original_Case.png"), clip={"x":x, "y":y, "width":width, "height":height}, animations="disabled")
    (out / "capture-notes.json").write_text(json.dumps({"case_version":EXAMPLE["case_version"],"source_commit":"3a490f295e46b72b57387bd01a9853c0c342be3d","capture":"Actual local Streamlit public renderer; Chromium; cropped viewport; Value model tab; original example; no live production verification","decision":p["decision"],"released_hours":p["total_gain"],"incremental_ai_monthly_net_sek":p["ai_net"],"quality":"95% / 98%","fixture":EXAMPLE["seed"]["calc"]}, indent=2))
    browser.close()
