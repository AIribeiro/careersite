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
    d.text((112,105),"AI DECISION STUDIO / YOUR WORKSPACE",font=font(32,"bold"),fill=COPPER)
    d.text((112,170),title,font=font(64,"serif"),fill=NAVY)
    d.text((112,268),"Isolated fictional example · Handbook 3.6",font=font(36),fill=MUTED)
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
    manifest["images"][key]={"file":p.name,"width":2480,"height":3508,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"title":title,"caption":caption,"context":"public guided assessment","source_commit":source_commit,"documentation_version":"3.6","capture_pixels":[image.width,image.height]}
    print(key,image.size,p.stat().st_size,flush=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    url="http://127.0.0.1:8501/"
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=1.5)
    def capture(key,loc,caption=None,title=None,context=None):
        loc.wait_for(timeout=60000)
        loc.scroll_into_view_if_needed()
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)
        prior=manifest["images"].get(key,{})
        sheet(key,title or prior["title"],caption or prior["caption"],loc.screenshot(animations="disabled"))
        manifest["images"][key]["context"]=context or prior["context"]
    def go(query,locator):
        page.goto(url+query,wait_until="domcontentloaded")
        page.locator(locator).wait_for(timeout=60000)
    go("?review=report",".st-key-wvl_progress_decision")
    capture("guided_choices",page.locator(".st-key-wvl_progress_decision"),"Searchable reporting example with question-mark help beside each guided question. Use Other — specify for unlisted context.")
    capture("report_assumptions",page.locator(".st-key-wvl_progress_reporting_finance"),"Fictional SEK financial inputs and the assessment currency selector. Select ? for definitions, sources and examples.")
    capture("quick",page.locator(".st-key-wvl_progress_result"))
    go("?review=invoice",".st-key-wvl_progress_comparison")
    capture("guided_multi",page.locator(".st-key-wvl_progress_comparison"),"Fictional invoice comparison with field-level guidance. Evidence selections remain self-reported.")
    capture("business",page.locator(".st-key-wvl_progress_result"))
    go("?review=personal",".st-key-wvl_progress_join_card")
    capture("registration_preview",page.locator(".st-key-wvl_progress_join_card"),"Synthetic personal EUR assessment; save the plan to continue working, with optional temporary draft transfer.")
    capture("accounts_payable",page.locator(".st-key-wvl_progress_result"),"Synthetic invoice comparison in EUR. Values are illustrative; no evidence or approval is inferred.","Supplier invoice — EUR assessment")
    page.get_by_role("button",name="Create my free workspace and continue",exact=True).click()
    page.get_by_text("Continue working on your business problem.",exact=True).wait_for(timeout=30000)
    capture("registration_form",page.locator(".st-key-reader_flow"),"The registration screen displays the assessment currency and optional transfer; permanent saving is separate.")
    page.close()
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=1.5)
    go("?page=readers&methodology=work-value-loop&review=overview",".st-key-wvl_member_controls")
    capture("member_overview",page.locator(".st-key-wvl_member_controls"))
    page.close()
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=1.5)
    go("?page=readers&methodology=work-value-loop&review=action",".st-key-wvl_follow_first_action")
    capture("first_action",page.locator(".st-key-wvl_follow_first_action"),"Next-step guidance reacts to saved evidence, targets, blockers and reviews; it does not clear a formal safeguard.")
    def section(name):
        page.get_by_test_id("stRadio").filter(has_text="Continue your work").get_by_text(name,exact=True).click()
        page.wait_for_timeout(750)
    section("Improve workflow")
    capture("workflow_design",page.get_by_test_id("stExpander").filter(has_text="1. Invoice intake").first,"Editable candidate activities compare A, B and optional C, with an owner, evidence and controls.","Improve workflow — candidate design","member improvement workspace (isolated synthetic fixture)")
    section("Test plan")
    test_panel=page.get_by_test_id("stExpander").filter(has_text="Prepare tests from my workflow").first
    test_panel.locator("summary").click()
    capture("improvement_test",test_panel,"Prepare or refresh authorized comparative test drafts using workflow hypotheses and measure targets.")
    section("Business value")
    capture("observed_value",page.get_by_test_id("stExpander").filter(has_text="Fictional month").first,"Compare modeled and self-reported observed value in the saved currency; capacity is not cash.","Estimated versus observed value","member improvement workspace (isolated synthetic fixture)")
    section("Review results")
    capture("improvement_review",page.get_by_test_id("stExpander").filter(has_text="Elapsed time").first if page.get_by_test_id("stExpander").filter(has_text="Elapsed time").count() else page.get_by_test_id("stExpander").filter(has_text="Active handling time").first,"Review prepared outcome and guardrail measures. Unknowns remain blank; reported observations require comparable evidence.")
    section("Decision documents")
    capture("improvement_docs",page.locator(".st-key-wvl_follow_documents"))
    browser.close()
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==36
