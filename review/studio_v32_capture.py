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
    d.text((112,105),"AI DECISION STUDIO / CONTINUE YOUR WORK",font=font(32,"bold"),fill=COPPER)
    d.text((112,170),title,font=font(64,"serif"),fill=NAVY)
    d.text((112,268),"Isolated fictional example · Registration journey",font=font(36),fill=MUTED)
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
    url="http://127.0.0.1:8501/"
    page.goto(url+"?page=work-value-demo&view=assess",wait_until="domcontentloaded")
    card=page.locator(".st-key-wvl_progress_join_card")
    card.wait_for(timeout=90000)
    assert "Start here:" in card.inner_text() and "Success measure:" in card.inner_text()
    def capture(key,title,caption,loc,context):
        loc.scroll_into_view_if_needed()
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(800)
        sheet(key,title,caption,loc.screenshot(animations="disabled"))
        manifest["images"][key]["context"]=context
    capture("registration_preview","Your improvement plan preview","Actual public guided output for a fictional accounts-payable problem. The registration invitation follows the result and precedes optional file exports.",card,"public guided assessment (isolated example)")
    card.get_by_role("button",name="Create my free workspace and continue",exact=True).click()
    form=page.locator(".st-key-reader_flow")
    form.get_by_text("Continue working on your business problem.",exact=True).wait_for(timeout=30000)
    assert "Accounts payable processing" in form.inner_text()
    transfer=form.get_by_role("checkbox",name="Temporarily hold my de-identified assessment",exact=False)
    assert not transfer.is_checked()
    capture("registration_form","Create your free workspace","Actual registration form with an optional, unchecked temporary draft-transfer choice. The original guided inputs are not permanently saved at registration.",form,"Reader registration (isolated example)")
    # This fixture intercepts all outbound auth and temporary-stage requests.
    form.get_by_role("textbox",name="First name",exact=True).fill("Example")
    form.get_by_role("textbox",name="Email address",exact=True).fill("studio-example@example.invalid")
    form.get_by_text("Temporarily hold my de-identified assessment",exact=False).click()
    assert transfer.is_checked()
    form.get_by_role("button",name="Send verification link · Continue my work",exact=True).click()
    page.get_by_text("Synthetic transfer confirmed; no email sent.",exact=True).wait_for(timeout=30000)
    page.close()
    # A separate browser context models opening the email link on a fresh device.
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=2)
    page.goto(url+"?page=readers&methodology=work-value-loop&review=resume",wait_until="domcontentloaded")
    panel=page.locator(".st-key-wvl_progress_join_resume_panel")
    panel.wait_for(timeout=90000)
    assert "Accounts payable processing" in panel.inner_text()
    capture("registration_resume","Resume your assessment","Actual member interface showing an eligible temporary draft in an isolated verified-member fixture. Review or discard it before permanent saving.",panel,"member workspace (isolated synthetic fixture)")
    panel.get_by_role("button",name="Resume assessment",exact=True).click()
    page.get_by_role("heading",name="Create your improvement plan",exact=True).wait_for(timeout=30000)
    assert page.get_by_text("Your assessment has been restored.",exact=False).is_visible()
    assert page.get_by_text("Accounts payable processing",exact=True).count()>0
    page.close()
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=2)
    page.goto(url+"?page=readers&methodology=work-value-loop&review=action",wait_until="domcontentloaded")
    panel=page.locator(".st-key-wvl_follow_first_action")
    panel.wait_for(timeout=90000)
    capture("first_action","Begin the first recommended action","Actual first-action onboarding for a fictional saved improvement plan. Confirm the owner and milestone, then record evidence; no task is automatically completed.",panel,"member improvement workspace (isolated synthetic fixture)")
    browser.close()
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==34
