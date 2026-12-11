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
    d.text((112,105),"AI DECISION STUDIO / MY IMPROVEMENTS",font=font(32,"bold"),fill=COPPER)
    d.text((112,170),title,font=font(64,"serif"),fill=NAVY)
    d.text((112,268),"Fictional learning example · Registered workspace",font=font(36),fill=MUTED)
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
    page.goto("http://127.0.0.1:8501/",wait_until="domcontentloaded")
    page.get_by_role("button",name="My assessments, plans and results",exact=True).wait_for(timeout=90000)
    # Refresh the prior member overview screenshot because navigation changed.
    panel=page.locator(".st-key-wvl_member_controls")
    page.evaluate("document.fonts.ready")
    sheet("member_overview","My workspace — start with your decision","Actual member renderer with an isolated fictional identity. My assessments, plans and results opens the follow-through workspace.",panel.screenshot(animations="disabled"))
    manifest["images"]["member_overview"]["context"]="member workspace (isolated test session)"
    page.get_by_role("button",name="My assessments, plans and results",exact=True).click()
    page.get_by_role("heading",name="My improvement workspace",exact=True).wait_for(timeout=30000)
    page.get_by_text("Establish the baseline · Not started",exact=True).wait_for(timeout=30000)
    def capture(key,title,caption,locator):
        locator.scroll_into_view_if_needed()
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(800)
        sheet(key,title,caption,locator.screenshot(animations="disabled"))
        manifest["images"][key]["context"]="member improvement workspace (isolated synthetic fixture)"
    # Capture the complete action card, not the entire long page.
    action=page.get_by_text("Establish the baseline · Not started",exact=True).locator("xpath=ancestor::div[@data-testid='stExpander'][1]")
    capture("improvement_plan","Action plan — work and responsibility","Actual generated action for the fictional invoice case, with owner, milestone, progress and completion evidence. No action has been approved or performed.",action)
    page.get_by_text("Test plan",exact=True).click()
    page.get_by_text("Redesign without AI · Not run",exact=True).wait_for(timeout=30000)
    test=page.get_by_text("Redesign without AI · Not run",exact=True)
    test.click()
    capture("improvement_test","Comparative test design","The actual proposed non-AI comparison template remains Not run. Edit the sample, thresholds, safeguards and owner before an authorized test.",test.locator("xpath=ancestor::div[@data-testid='stExpander'][1]"))
    page.get_by_text("Review results",exact=True).click()
    result=page.get_by_text("Invoice active handling time · Recorded target not met",exact=True)
    result.wait_for(timeout=30000)
    capture("improvement_review","Record and review actual outcomes","Fictional 12-minute baseline, 8-minute target and 9-minute observation illustrate a reported improvement without meeting the target. No real client result is implied.",result.locator("xpath=ancestor::div[@data-testid='stExpander'][1]"))
    page.get_by_text("Decision documents",exact=True).click()
    first=page.get_by_role("button",name="Download Decision summary (PDF)",exact=True)
    first.wait_for(timeout=30000)
    last=page.get_by_role("button",name="Download Advisory discussion brief (PDF)",exact=True)
    first.scroll_into_view_if_needed(); page.wait_for_timeout(500)
    a=first.bounding_box(); b=last.bounding_box()
    if not(a and b):raise ValueError("Missing document controls")
    x=max(0,a["x"]-12);y=max(0,a["y"]-12);w=min(1440-x,max(a["width"],b["width"])+24);h=min(1500-y,b["y"]+b["height"]-y+12)
    sheet("improvement_docs","Decision documents","Actual download controls for the saved fictional improvement record. PDFs use reported information and never authorize release.",page.screenshot(clip={"x":x,"y":y,"width":w,"height":h},animations="disabled"))
    manifest["images"]["improvement_docs"]["context"]="member improvement workspace (isolated synthetic fixture)"
    with page.expect_download() as download:
        first.click()
    download.value.save_as(OUT/"Example_Decision_Summary.pdf")
    from pypdf import PdfReader
    text=" ".join(p.extract_text() or "" for p in PdfReader(OUT/"Example_Decision_Summary.pdf").pages)
    assert "Supplier invoice reconciliation" in text and "No automatic authorization" in text
    page.get_by_text("Action plan",exact=True).click()
    action=page.get_by_text("Establish the baseline · Not started",exact=True).locator("xpath=ancestor::div[@data-testid='stExpander'][1]")
    action.get_by_role("textbox",name="Accountable owner",exact=True).fill("Synthetic process owner")
    action.get_by_role("button",name="Save action",exact=True).click()
    page.get_by_text("Improvement record saved.",exact=True).wait_for(timeout=30000)
    assert action.get_by_role("textbox",name="Accountable owner",exact=True).input_value()=="Synthetic process owner"
    page.set_viewport_size({"width":390,"height":844})
    assert page.get_by_role("heading",name="My improvement workspace").is_visible()
    browser.close()
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==29
