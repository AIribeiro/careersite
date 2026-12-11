"""Capture the actual guided UI and generate matching A4 originals and compact PDF."""
import hashlib,json,textwrap,shutil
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
source_commit="928e142b6985e3f7f1da4421b94df709e7925d2a"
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
    sheet("quick","Quick assessment — weekly reporting","The fictional manager can compare simpler alternatives before considering AI. The three actions are preliminary and require no formal five-stage assessment.",panel.screenshot(animations="disabled"))
    page.get_by_role("button",name="Try invoice reconciliation",exact=True).click()
    panel.get_by_text("Monthly incremental AI net (SEK): -1,333.3",exact=True).wait_for(timeout=30000)
    assert "BUSINESS ASSESSMENT" in panel.inner_text()
    assert "66.7" in panel.inner_text() and "33.3" in panel.inner_text()
    assert "Supplier invoice reconciliation" in panel.inner_text()
    sheet("business","Business assessment — invoices","The fictional comparison separates redesign from incremental AI. Modeled additional AI benefit does not cover recurring costs. Payment approvals remain with authorized people.",panel.screenshot(animations="disabled"))
    # Responsive public path, genuine interface at mobile width.
    page.set_viewport_size({"width":390,"height":844})
    assert page.get_by_role("heading",name="Start with your business problem").is_visible()
    page.get_by_role("button",name="Start my own assessment",exact=True).click()
    page.get_by_text("Define the problem and intended outcome",exact=True).wait_for(timeout=30000)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+3")
    browser.close()
manifest["capture"]="Actual local Streamlit browser captures; original rental case and fictional guided assessment examples; A4 source sheets"
manifest["progressive_source_commit"]=source_commit
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==16
# Import only after manifest is written, so no stale cache.
from work_value_handbook import handbook_html,HANDBOOK
from work_value_handbook_images import illustrated_pdf
html=OUT/"AI_Decision_Studio_Handbook_v2.0.html"
html.write_text(handbook_html(),encoding="utf-8")
pdf=ASSETS/"handbook-v2.0.pdf"
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=shutil.which("google-chrome") or None)
    page=browser.new_page(viewport={"width":1200,"height":1400})
    page.goto(html.as_uri())
    page.locator("img").evaluate_all("(images)=>images.forEach(i=>i.loading='eager')")
    page.wait_for_function("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)",timeout=30000)
    assert page.locator("figure[data-studio-capture]").count()==17
    page.pdf(path=str(pdf),format="A4",prefer_css_page_size=True,print_background=True)
    browser.close()
doc=PdfReader(str(pdf))
assert len(doc.pages)>=16
for p in doc.pages:
    assert abs(float(p.mediabox.width)-595.28)<2
    assert abs(float(p.mediabox.height)-841.89)<2
content=" ".join(p.extract_text() or "" for p in doc.pages)
for title in ("Quick assessment","Business assessment","Enterprise assessment","Business Value Contract","Process Evidence Map","Future-State Work Architecture","Operational Assurance Case","Value Realization Ledger","50.72%"):
    assert title in content,title
n=sum(len(p.images) for p in doc.pages)
assert n>=17,n
spec={"version":"2.0","case_version":manifest["case_version"],"capture_manifest_sha256":hashlib.sha256((ASSETS/"manifest.json").read_bytes()).hexdigest(),"handbook_source_sha256":hashlib.sha256((ROOT/"src"/"work_value_handbook.json").read_bytes()).hexdigest(),"sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),"pages":len(doc.pages),"embedded_images":n}
(ASSETS/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
(OUT/"AI_Decision_Studio_User_Handbook_v2.0.pdf").write_bytes(pdf.read_bytes())
(OUT/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
assert illustrated_pdf()==pdf.read_bytes()
print(spec,flush=True)
