"""Capture the actual guided UI and generate matching A4 originals and compact PDF."""
import hashlib,json,textwrap,shutil,os
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from work_value_progressive import EXAMPLES,estimate,preliminary
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"/"studio_handbook"
OUT=ROOT/"handbook-review";OUT.mkdir(exist_ok=True)
manifest=json.loads((ASSETS/"manifest.json").read_text())
source_commit=os.environ["STUDIO_SOURCE_COMMIT"]
NAVY="#173149";COPPER="#a36b48";MUTED="#536779"
FONTS=Path("/usr/share/fonts/truetype/dejavu")
def font(n,style="sans"):
    return ImageFont.truetype(str(FONTS/("DejaVuSerif.ttf" if style=="serif" else "DejaVuSans-Bold.ttf" if style=="bold" else "DejaVuSans.ttf")),n)
def sheet(key,title,caption,raw):
    image=Image.open(BytesIO(raw)).convert("RGB")
    assert image.width>800 and image.height>200
    canvas=Image.new("RGB",(2480,3508),"#fffdf9")
    d=ImageDraw.Draw(canvas)
    d.text((112,105),"AI DECISION STUDIO / GUIDED ASSESSMENT",font=font(32,"bold"),fill=COPPER)
    d.text((112,170),title,font=font(64,"serif"),fill=NAVY)
    d.text((112,268),"Fictional learning example · Preliminary guidance",font=font(36),fill=MUTED)
    d.line((112,345,2368,345),fill=COPPER,width=4)
    factor=min(2256/image.width,2510/image.height)
    fit=image.resize((round(image.width*factor),round(image.height*factor)),Image.Resampling.LANCZOS)
    x=(2480-fit.width)//2;y=395
    canvas.paste(fit,(x,y))
    d.rectangle((x-2,y-2,x+fit.width+1,y+fit.height+1),outline="#ddd7cb",width=2)
    cy=y+fit.height+56
    d.text((112,cy),"Reading the example",font=font(38,"bold"),fill=NAVY);cy+=65
    for line in textwrap.wrap(caption,width=100):
        d.text((112,cy),line,font=font(32),fill=NAVY);cy+=46
    assert cy<3320,(key,cy)
    d.line((112,3340,2368,3340),fill=COPPER,width=3)
    d.text((112,3370),"Jair Ribeiro | AI Decision Studio",font=font(31,"bold"),fill=NAVY)
    d.text((2368,3370),"jairribeiro.com",font=font(31),fill=NAVY,anchor="ra")
    d.text((112,3420),"Actual browser capture · Synthetic data · Not an investment or release approval",font=font(27),fill=MUTED)
    p=ASSETS/(key+".webp");canvas.save(p,"WEBP",lossless=True,method=6)
    canvas.save(OUT/(key+"_A4.png"),dpi=(300,300),optimize=True)
    (OUT/(key+"_compact.png")).write_bytes(raw)
    manifest["images"][key]={"file":p.name,"width":2480,"height":3508,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"title":title,"caption":caption,"context":"public guided assessment","source_commit":source_commit,"capture_pixels":[image.width,image.height]}
    print(key,image.size,p.stat().st_size,flush=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=shutil.which("google-chrome") or None)
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=2)
    page.goto("http://127.0.0.1:8501/?page=work-value-demo&view=assess",wait_until="domcontentloaded")
    page.get_by_role("button",name="Try weekly reporting",exact=True).wait_for(timeout=90000)
    page.get_by_role("button",name="Try weekly reporting",exact=True).click()
    panel=page.locator(".st-key-wvl_progress_result")
    panel.get_by_role("heading",name="Compare simpler automation first",exact=True).wait_for(timeout=30000)
    assert "QUICK ASSESSMENT" in panel.inner_text()
    assert "Weekly management reporting" in panel.inner_text()
    page.evaluate("document.fonts.ready")
    field=page.get_by_text("What task or process would you like to improve?",exact=True)
    box=field.locator("xpath=ancestor::div[@data-testid='stSelectbox'][1]")
    box.get_by_role("combobox").click()
    page.get_by_role("option",name="Weekly management reporting",exact=True).wait_for(timeout=10000)
    # Capture the actual open searchable dropdown and adjacent fields, not a synthetic overlay.
    box.scroll_into_view_if_needed()
    b=box.bounding_box(); menu=page.get_by_role("listbox").first.bounding_box(); assert b and menu
    x=max(0,min(b["x"],menu["x"])-10); y=max(0,min(b["y"],menu["y"])-10); width=min(1440-x,max(b["x"]+b["width"],menu["x"]+menu["width"])-x+10);height=min(1500-y,max(b["y"]+b["height"],menu["y"]+menu["height"])-y+10)
    sheet("guided_choices","Choose a business process","Search the actual list or choose an appropriate process. The catalog includes Other — specify for an unlisted task; no default business facts are invented.",page.screenshot(clip={"x":x,"y":y,"width":width,"height":height},animations="disabled"))
    page.keyboard.press("Escape")
    sheet("quick","Quick assessment — weekly reporting","The fictional manager can compare simpler alternatives before considering AI. The three actions are preliminary and require no formal five-stage assessment.",panel.screenshot(animations="disabled"))
    page.get_by_role("button",name="Try invoice reconciliation",exact=True).click()
    panel.get_by_text("Monthly incremental AI net (SEK): -1,333.3",exact=True).wait_for(timeout=30000)
    assert "BUSINESS ASSESSMENT" in panel.inner_text()
    assert "66.7" in panel.inner_text() and "33.3" in panel.inner_text()
    assert "Supplier invoice reconciliation" in panel.inner_text()
    evidence=page.get_by_text("What evidence do you have? (optional)",exact=True).locator("xpath=ancestor::div[@data-testid='stMultiSelect'][1]")
    alternatives=page.get_by_text("What could change without AI, and what could AI add? (optional)",exact=True).locator("xpath=ancestor::div[@data-testid='stMultiSelect'][1]")
    # Capture evidence and alternatives together from their actual parent block.
    e=evidence.bounding_box(); a=alternatives.bounding_box(); assert e and a
    evidence.scroll_into_view_if_needed(); e=evidence.bounding_box(); a=alternatives.bounding_box(); assert e and a
    if e["y"]<0 or a["y"]+a["height"]>1500: page.evaluate("(el)=>el.scrollIntoView({block:'start'})",evidence.element_handle()); e=evidence.bounding_box();a=alternatives.bounding_box()
    x=max(0,e["x"]-8);y=max(0,e["y"]-8);width=min(1440-x,e["width"]+16);height=min(1500-y,a["y"]+a["height"]-y+8)
    sheet("guided_multi","Select evidence and alternatives","The actual invoice example demonstrates the multi-select controls. A selection is a self-reported category, not independently verified evidence.",page.screenshot(clip={"x":x,"y":y,"width":width,"height":height},animations="disabled"))
    sheet("business","Business assessment — invoices","The fictional comparison separates redesign from incremental AI. Modeled additional AI benefit does not cover recurring costs. Payment approvals remain with authorized people.",panel.screenshot(animations="disabled"))
    # Responsive public path, genuine interface at mobile width.
    page.set_viewport_size({"width":390,"height":844})
    assert page.get_by_role("heading",name="Start with your business problem").is_visible()
    page.get_by_role("button",name="Start my own assessment",exact=True).click()
    page.get_by_text("Define the problem and intended outcome",exact=True).wait_for(timeout=30000)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+3")
    page.set_viewport_size({"width":1440,"height":1500})
    page.goto("http://127.0.0.1:8501/?review=member",wait_until="domcontentloaded")
    page.get_by_role("button",name="Start guided assessment",exact=True).wait_for(timeout=30000)
    panel=page.locator(".st-key-wvl_member_controls")
    assert "Workspace sections" in panel.inner_text() and "Open the workbench" in panel.inner_text()
    sheet("member_overview","My workspace — start with your decision","Actual registered-workspace renderer using an isolated synthetic identity. Guided assessment is the entry point; the full Workbench, example, workshop and guide remain available.",panel.screenshot(animations="disabled"))
    manifest["images"]["member_overview"]["context"]="member workspace (isolated test session)"
    browser.close()
manifest["capture"]="Actual local Streamlit and protected member renderer captures; original fictional examples; A4 source sheets"
manifest["progressive_source_commit"]=source_commit
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
manifest["images"].update(json.loads((ASSETS/"member_capture_manifest.json").read_text()))
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==23
