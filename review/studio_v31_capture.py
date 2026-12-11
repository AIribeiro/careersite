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
    b=page.get_by_role("button",name="Try weekly reporting",exact=True);b.wait_for(timeout=90000);b.click()
    panel=page.locator(".st-key-wvl_progress_result")
    panel.get_by_role("heading",name="Compare simpler automation first").wait_for(timeout=30000)
    panel.get_by_text("Monthly incremental AI net (SEK): 300.0",exact=True).wait_for(timeout=30000)
    def capture(key,title,caption,loc):
        loc.scroll_into_view_if_needed()
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(850)
        sheet(key,title,caption,loc.screenshot(animations="disabled"))
    finance=page.get_by_text("Add financial assumptions",exact=True).locator("xpath=ancestor::div[@data-testid='stExpander'][1]")
    fields=finance.locator('[data-testid="stNumberInput"] input')
    assert fields.count()==7,finance.inner_text()
    assert [float(v) for v in fields.evaluate_all("(els)=>els.map(e=>e.value)")] == [500,50,0,200,1000,2000,12]
    if not fields.first.is_visible():
        page.get_by_text("Add financial assumptions",exact=True).click()
    fields.first.wait_for(state="visible")
    capture("report_assumptions","Weekly reporting — financial assumptions","All fictional financial assumptions are populated. They are editable estimates, not measured or approved benefits.",finance)
    capture("quick","Quick assessment — weekly reporting","The fully populated fictional reporting example separates redesign from incremental AI and provides concrete next steps. No investment approval is implied.",panel)
    # Check actual CSS and gutters at desktop, tablet and phone sizes.
    root=page.locator(".st-key-wvl_progress_panel")
    for width in (1440,820,390):
        page.set_viewport_size({"width":width,"height":1200})
        page.wait_for_timeout(400)
        box=root.bounding_box();assert box and box["x"]>=15 and box["x"]+box["width"]<=width-15,(width,box)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+3"),width
        heading=panel.get_by_role("heading",name="Compare simpler automation first")
        assert "Georgia" in heading.evaluate("(e)=>getComputedStyle(e).fontFamily")
        pad=panel.evaluate("(e)=>parseFloat(getComputedStyle(e).paddingLeft)")
        assert pad>=16,pad
    page.set_viewport_size({"width":1440,"height":1500})
    capture("guided_choices","Choose a business process","The selected fictional reporting task and outcome illustrate the searchable lists; select Other — specify for an unlisted situation.",page.locator(".st-key-wvl_progress_decision"))
    page.get_by_role("button",name="Try invoice reconciliation",exact=True).click()
    panel.get_by_role("heading",name="Prioritize the non-AI comparison").wait_for(timeout=30000)
    panel.get_by_text("Monthly incremental AI net (SEK): -1,333.3",exact=True).wait_for(timeout=30000)
    capture("business","Business assessment — invoices","The negative modeled incremental AI result favors a separate redesign comparison. The original fictional financial inputs are unchanged.",panel)
    e=page.get_by_text("What evidence do you have? (optional)",exact=True).locator("xpath=ancestor::div[@data-testid='stMultiSelect'][1]")
    a=page.get_by_text("What could change without AI, and what could AI add? (optional)",exact=True).locator("xpath=ancestor::div[@data-testid='stMultiSelect'][1]")
    e.scroll_into_view_if_needed();page.wait_for_timeout(500)
    eb=e.bounding_box();ab=a.bounding_box();assert eb and ab
    clip={"x":eb["x"],"y":eb["y"],"width":eb["width"],"height":ab["y"]+ab["height"]-eb["y"]}
    assert clip["y"]>=0 and clip["y"]+clip["height"]<=1500
    sheet("guided_multi","Select evidence and alternatives","The original fictional invoice example demonstrates multi-select controls. Selections are self-reported, not independently verified evidence.",page.screenshot(clip=clip,animations="disabled"))
    page.close()
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=2)
    page.goto("http://127.0.0.1:8501/?page=work-value-demo&view=assess&review=ap",wait_until="domcontentloaded")
    panel=page.locator(".st-key-wvl_progress_result")
    panel.get_by_role("heading",name="Test invoice and transaction flow improvements before adding AI").wait_for(timeout=90000)
    capture("accounts_payable","Accounts payable — next decision","Illustrative selections without financial assumptions. The result gives specific measurements and alternatives without inventing evidence.",panel)
    browser.close()
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==30
