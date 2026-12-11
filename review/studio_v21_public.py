"""Capture the genuine public renderer. Frame its unmodified pixels on portrait A4."""
import hashlib, json, textwrap, re, shutil, os
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from page_work_value_demo import DEFAULTS, preview_result, EXAMPLE
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets"/"studio_handbook"
OUT.mkdir(parents=True,exist_ok=True)
REVIEW=ROOT/"screenshot-review"
REVIEW.mkdir(exist_ok=True)
r=preview_result(DEFAULTS)
assert EXAMPLE["case_version"]=="rental-turnaround-2026-12-10-v1"
assert r["decision"]=="HOLD" and r["total_gain"]==480 and r["redesign_gain"]==300 and r["ai_gain"]==180 and r["ai_net"]==-8880
assert r["full_net"]==32320 and r["full_year"]==-61440 and r["ai_year"]==-266040
assert DEFAULTS["wvl_demo_quality"]==95 and DEFAULTS["wvl_demo_target"]==98
assert DEFAULTS["wvl_demo_subgroup"]==90 and DEFAULTS["wvl_demo_subgroup_target"]==95
assert DEFAULTS["wvl_demo_exceptions"]==3 and DEFAULTS["wvl_demo_critical"]==1
FONTS=Path("/usr/share/fonts/truetype/dejavu")
def font(n,style="sans"):
    return ImageFont.truetype(str(FONTS/("DejaVuSerif.ttf" if style=="serif" else "DejaVuSans-Bold.ttf" if style=="bold" else "DejaVuSans.ttf")),n)
NAVY="#173149"; COPPER="#a36b48"; MUTED="#536779"
items={}
def sheet(key,title,explanation,raw):
    image=Image.open(BytesIO(raw)).convert("RGB")
    assert image.width>800 and image.height>80
    canvas=Image.new("RGB",(2480,3508),"#fffdf9")
    d=ImageDraw.Draw(canvas)
    d.text((112,105),"AI DECISION STUDIO / INTERACTIVE CASE LAB",font=font(32,"bold"),fill=COPPER)
    d.text((112,170),title,font=font(66,"serif"),fill=NAVY)
    d.text((112,268),"Original fictional rental vehicle turnaround assessment",font=font(36),fill=MUTED)
    d.line((112,345,2368,345),fill=COPPER,width=4)
    factor=min(2256/image.width,2510/image.height)
    fit=image.resize((round(image.width*factor),round(image.height*factor)),Image.Resampling.LANCZOS)
    x=(2480-fit.width)//2; y=395
    canvas.paste(fit,(x,y))
    d.rectangle((x-2,y-2,x+fit.width+1,y+fit.height+1),outline="#ddd7cb",width=2)
    cy=y+fit.height+56
    d.text((112,cy),"Reading the example",font=font(38,"bold"),fill=NAVY);cy+=65
    for line in textwrap.wrap(explanation,width=100):
        d.text((112,cy),line,font=font(32),fill=NAVY);cy+=46
    assert cy<3320,(key,cy)
    d.line((112,3340,2368,3340),fill=COPPER,width=3)
    d.text((112,3370),"Jair Ribeiro | AI Decision Studio",font=font(31,"bold"),fill=NAVY)
    d.text((2368,3370),"jairribeiro.com",font=font(31),fill=NAVY,anchor="ra")
    d.text((112,3420),"Actual browser capture · Synthetic data · Public simulation, not a client result",font=font(28),fill=MUTED)
    png=REVIEW/(key+".png");canvas.save(png,dpi=(300,300),optimize=True)
    file=OUT/(key+".webp");canvas.save(file,"WEBP",lossless=True,method=6)
    items[key]={"file":file.name,"width":2480,"height":3508,"sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"title":title,"caption":explanation,"capture_pixels":[image.width,image.height],"source_commit":os.environ["STUDIO_SOURCE_COMMIT"],"context":"public Case Lab"}
    print("CAPTURE",key,image.size,file.stat().st_size,flush=True)
def active(page,tab):
    page.get_by_role("tab",name=tab,exact=True).click()
    panel=page.locator('[role="tabpanel"]:visible').first
    panel.wait_for(state="visible")
    page.wait_for_timeout(200)
    return panel
def shot(locator):
    locator.scroll_into_view_if_needed()
    return locator.screenshot(animations="disabled",timeout=30000)
def range_shot(page,panel,start,end):
    # Crop at real DOM boundaries; no synthetic controls or modified labels.
    start.scroll_into_view_if_needed()
    full=Image.open(BytesIO(shot(panel))).convert("RGB")
    pb=panel.bounding_box();a=start.bounding_box();b=end.bounding_box()
    assert pb and a and b
    scale=full.width/pb["width"]
    y1=max(0,round((a["y"]-pb["y"]-8)*scale))
    y2=min(full.height,round((b["y"]+b["height"]-pb["y"]+8)*scale))
    assert y2>y1
    buf=BytesIO();full.crop((0,y1,full.width,y2)).save(buf,format="PNG")
    return buf.getvalue()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=shutil.which("google-chrome") or None)
    page=browser.new_page(viewport={"width":1440,"height":1500},device_scale_factor=2)
    page.goto("http://127.0.0.1:8501/?page=work-value-demo",wait_until="domcontentloaded")
    page.get_by_role("button",name="Original example",exact=True).wait_for(timeout=90000)
    page.get_by_role("heading",name="HOLD",exact=True).wait_for(timeout=30000)
    page.evaluate("document.fonts.ready")
    for value in ("480.0 h","-8,880 SEK","95% / 98%"):
        assert page.get_by_text(value,exact=True).count()>0,value
    panel=active(page,"Case overview")
    sheet("overview","Case overview","The boundary, baseline and three alternatives are the starting point. The 34, 24 and 18 minutes measure coordination effort, not total elapsed vehicle turnaround time.",shot(panel))
    # Take the real preset controls and decision summary together.
    control=page.get_by_role("button",name="Original example",exact=True)
    controls=control.locator("xpath=ancestor::div[@data-testid='stHorizontalBlock'][1]")
    hold=page.get_by_role("heading",name="HOLD",exact=True)
    summary=hold.locator("xpath=ancestor::div[@data-testid='stVerticalBlockBorderWrapper'][1]")
    if not summary.count(): summary=hold.locator("xpath=ancestor::div[@data-testid='stVerticalBlock'][1]")
    controls.scroll_into_view_if_needed()
    a=controls.bounding_box();b=summary.bounding_box()
    assert a and b
    page.evaluate("(el)=>el.scrollIntoView({block:'start'})",controls.element_handle())
    a=controls.bounding_box();b=summary.bounding_box()
    assert a and b and b["y"]+b["height"]<1500
    raw=page.screenshot(clip={"x":a["x"],"y":max(0,a["y"]),"width":a["width"],"height":b["y"]+b["height"]-max(0,a["y"])},animations="disabled")
    sheet("experiments","Explore the four experiments","Restore Original example after changing assumptions. The public preview is a bounded simulation; the original HOLD remains justified by assurance and economics.",raw)
    panel=active(page,"Assessment")
    expanders=panel.locator('[data-testid="stExpander"]')
    assert expanders.count()==5
    for i,key,title,desc in [
        (0,"frame","01 · Frame the outcome","The Business Value Contract defines the process boundary, customer outcome, ownership, baseline and guardrails before the next commitment."),
        (1,"diagnose","02 · Diagnose the system","The Process Evidence Map records the fictional workflow evidence, observed sources of rework and control obligations."),
        (2,"reconstruct","03 · Reconstruct the work","The Future-State Work Architecture records credible alternatives, authority and the proposed allocation of work."),
        (3,"prove","04 · Prove the operation","The recorded original assurance evidence is adverse: 95% against 98% overall, 90% against 95% for the relevant cohort, three unowned exceptions and one critical missed escalation."),
        (4,"realize","05 · Realize the value","The ledger distinguishes modeled capacity, economic capture, recurring costs and the unresolved Finance verification.")]:
        for j in range(5):
            detail=expanders.nth(j).locator("details")
            if detail.count():
                opened=detail.get_attribute("open") is not None
                if opened != (j==i): detail.locator("summary").click()
            else:
                button=expanders.nth(j).locator("[aria-expanded]").first
                if (button.get_attribute("aria-expanded")=="true")!=(j==i):button.click()
        page.wait_for_timeout(220)
        sheet(key,title,desc,shot(expanders.nth(i)))
    # Gate overview: all five original stage decisions, no altered inputs.
    for j in range(5):
        d=expanders.nth(j).locator("details")
        if d.count() and d.get_attribute("open") is not None:d.locator("summary").click()
        elif not d.count():
            b=expanders.nth(j).locator("[aria-expanded]").first
            if b.get_attribute("aria-expanded")=="true":b.click()
    sheet("gates","Evidence gates","The five recorded stage decisions are separate from the overall recommendation. Proceed on an earlier stage is not authorization to release AI.",shot(panel))
    panel=active(page,"Work allocation")
    sheet("allocation","Work allocation","The original allocation retains qualified human approval and defect escalation, while using rules and AI assistance selectively. Execution modes are choices, not a maturity ladder.",shot(panel))
    panel=active(page,"Value model")
    assert panel.get_by_text("Monthly eligible vehicle returns",exact=True).count()==1
    sheet("finance","Value model","The original comparison releases 300 hours from redesign and 180 additional hours from AI. At 40% capture, incremental AI monthly net is −8,880 SEK. Capacity is not cash saved.",shot(panel))
    panel=active(page,"Assurance")
    sheet("assurance","Operational assurance","The public inputs reproduce the original 95% / 98% and 90% / 95% quality comparisons, three unresolved exceptions and one critical missed event. These are hypothetical controls, not approvals.",shot(panel))
    panel=active(page,"Workshop")
    sheet("workshop","Executive workshop","The fictional workshop records the accountable HOLD decision, named roles, next action and review date. A simulated Proceed cannot override an unresolved safeguard.",shot(panel))
    panel=active(page,"Results")
    start=panel.get_by_role("heading",name="Executive decision preview")
    end=panel.get_by_text("Incremental AI recurring break-even capture:",exact=False)
    sheet("results","Executive decision preview","The local public calculation separates redesign from incremental AI and includes both recurring costs. The original recommendation remains HOLD; Finance must verify the assumptions.",range_shot(page,panel,start,end))
    start=panel.get_by_role("heading",name="Findings and actions")
    end=panel.get_by_text("Combined first-year net is negative",exact=False).first
    sheet("findings","Why the decision remains HOLD","Read the actual findings rather than treating checked evidence items as approval. Resolve mandatory safeguards and test the incremental business case.",range_shot(page,panel,start,end))
    browser.close()
manifest={"schema_version":1,"case_version":EXAMPLE["case_version"],"source_commit":os.environ["STUDIO_SOURCE_COMMIT"],"capture":"Actual local Streamlit public renderer; Chromium; original fixture; portrait A4 2480x3508; public preview only","images":items}
(OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
(REVIEW/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(items)==14,len(items)
