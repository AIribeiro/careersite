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
    d.text((112,105),"AI DECISION STUDIO / USER HANDBOOK",font=font(32,"bold"),fill=COPPER)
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
    button=page.get_by_role("button",name="Try weekly reporting",exact=True)
    button.wait_for(timeout=90000)
    button.click()
    panel=page.locator(".st-key-wvl_progress_result")
    panel.get_by_role("heading",name="Compare simpler automation first",exact=True).wait_for(timeout=30000)
    assert "Weekly management reporting" in panel.inner_text() and "Measure success:" in panel.inner_text()
    page.evaluate("document.fonts.ready")
    sheet("quick","Quick assessment — weekly reporting","The actual guided result identifies a report preparation measurement, a comparison and the next decision. No formal release approval is implied.",panel.screenshot(animations="disabled"))
    page.get_by_role("button",name="Try invoice reconciliation",exact=True).click()
    panel.get_by_role("heading",name="Prioritize the non-AI comparison",exact=True).wait_for(timeout=30000)
    assert "Monthly incremental AI net (SEK): -1,333.3" in panel.inner_text()
    assert "Supplier invoice reconciliation" in panel.inner_text()
    sheet("business","Business assessment — invoices","The negative modeled incremental AI result shifts the next decision toward a separate redesign comparison. The original fictional financial inputs are unchanged.",panel.screenshot(animations="disabled"))
    page.get_by_role("button",name="Start my own assessment",exact=True).click()
    def choose(label, option):
        w=page.get_by_text(label,exact=True).locator("xpath=ancestor::div[@data-testid='stSelectbox'][1]")
        w.get_by_role("combobox").click()
        page.get_by_role("option",name=option,exact=True).click()
        page.wait_for_timeout(350)
    choose("What task or process would you like to improve?","Accounts payable processing")
    choose("What should improve?","Reduce waiting time and handoffs")
    choose("What is the main difficulty?","Waiting / handoffs")
    choose("How much of the operation is affected?","One business process")
    panel.get_by_role("heading",name="Test invoice and transaction flow improvements before adding AI",exact=True).wait_for(timeout=30000)
    body=panel.inner_text()
    assert "Accounts payable processing" in body and "queue age" in body and "Missing estimates: 6 of 6" in body
    sheet("accounts_payable","Accounts payable — next decision","Illustrative customer selections with no financial assumptions. The result gives concrete measurements and alternatives without inventing data or approving changes to payment authority.",panel.screenshot(animations="disabled"))
    page.set_viewport_size({"width":390,"height":844})
    assert page.get_by_role("heading",name="Test invoice and transaction flow improvements before adding AI",exact=True).is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+3")
    page.set_viewport_size({"width":1440,"height":1500})
    page.goto("http://127.0.0.1:8501/?page=work-value-demo",wait_until="domcontentloaded")
    hero=page.locator(".wvl-demo-hero")
    hero.wait_for(timeout=90000)
    assert "Public simulation · No registration · No saved records" in hero.inner_text()
    sheet("reference","Understand the public simulation boundary","The actual Case Lab header identifies the fictional learning case and the public simulation boundary. The formal member engine and saved records are separate.",hero.screenshot(animations="disabled"))
    manifest["images"]["reference"]["context"]="public Case Lab"
    browser.close()
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==25
