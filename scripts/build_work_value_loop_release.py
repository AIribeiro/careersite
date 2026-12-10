"""One-time source-locked artwork build for the Work–Value Loop briefing.
No publication or CMS approval is performed by this script.
"""
from pathlib import Path
from io import BytesIO
import base64, tempfile, hashlib, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from build_briefing_artwork_bundle import bundle

ROOT = Path(__file__).resolve().parents[1]
SLUG = "before-funding-an-ai-pilot-compare-three-ways-to-do-the-work"
FP = "aff0b61bbccc06e5642f2f46f4bdabb522404c3c1827f184b64ae0e2fd62ac3c"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
NAVY, INK, TEAL, COPPER, STEEL = "#09253e", "#17334a", "#226b73", "#a46b46", "#536e88"
WARM, WHITE, MUTED = "#f6f3ed", "#ffffff", "#485e70"
TITLE = "Compare three ways to do the work"
DECK = "Before funding an AI pilot, test what redesign alone can achieve."
CARDS = [
 ("A", "Existing operation", "Establish a credible baseline.", "Same eligible cases, current quality, waiting and handling time.", STEEL),
 ("B", "Redesigned without AI", "Test the simpler alternative.", "Preserve necessary controls; change inputs, flow or work allocation.", TEAL),
 ("C", "Redesigned with AI", "Isolate the incremental AI contribution.", "Add AI where justified; include review, failures and exception cost.", COPPER),
]
CHECKS = [
 ("Scope and baseline", "Process owner", "Same eligible population and meaningful reference window"),
 ("Controls and alternatives", "Control and process owners", "Mandatory obligations preserved or formally replaced"),
 ("Data and test design", "Data owner and evaluation lead", "Representative cases; quality and safety thresholds"),
 ("Release and recovery", "Release authority", "Access, escalation, human intervention and recovery tested"),
 ("Economics", "Benefits owner and Finance", "Non-overlapping benefits, full costs and a capture mechanism"),
]
def font(size,bold=False): return ImageFont.truetype(FONT+("-Bold.ttf" if bold else ".ttf"),size)
def wrapped(draw, text, x, y, width, size, color, bold=False, leading=1.28):
    f=font(size,bold); line=""; lines=[]
    for word in text.split():
        trial=(line+" "+word).strip()
        if line and draw.textlength(trial,font=f)>width:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    for line in lines:
        assert draw.textlength(line,font=f)<=width, line
        draw.text((x,y),line,font=f,fill=color,anchor="lt")
        y += round(size*leading)
    return y
def gradient(im, x0, y0, x1, y1, top, bottom):
    from PIL import ImageColor
    d=ImageDraw.Draw(im); a=ImageColor.getrgb(top); b=ImageColor.getrgb(bottom)
    for y in range(y0,y1):
        t=(y-y0)/max(1,y1-y0-1)
        d.line((x0,y,x1,y),fill=tuple(round(a[i]+t*(b[i]-a[i])) for i in range(3)))
def card(d, x,y,w,h,record,fs):
    n,title,desc,detail,color=record
    d.rounded_rectangle((x+3,y+6,x+w+3,y+h+6),radius=18,fill="#e1e4e6")
    d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=WHITE,outline="#d7e0e5",width=2)
    d.rounded_rectangle((x+18,y+18,x+18+fs*2,y+18+fs*2),radius=10,fill=color)
    d.text((x+18+fs,y+18+fs),n,fill=WHITE,font=font(fs,True),anchor="mm")
    yy=wrapped(d,title,x+18+fs*2+18,y+23,w-18-fs*2-45,fs,INK,True)
    yy=max(yy,y+18+fs*2)+18
    yy=wrapped(d,desc,x+22,yy,w-44,fs-4,INK,True)+8
    yy=wrapped(d,detail,x+22,yy,w-44,fs-6,MUTED)
    assert yy<=y+h-12,(title,yy,y+h)
def draw_variant(mobile, portrait):
    W,H=(800,3180) if mobile else (1600,1850)
    im=Image.new("RGB",(W,H),WARM);d=ImageDraw.Draw(im)
    pad=32 if mobile else 64
    header=325 if mobile else 290
    gradient(im,0,0,W-1,header,"#082238","#14466a")
    d=ImageDraw.Draw(im)
    d.line((pad,42,pad+100,42),fill="#0dc5e4",width=5)
    wrapped(d,"EXECUTIVE AI BRIEFING  /  INVESTMENT DECISION",pad,60,W-2*pad,24,"#a8d7e5",True)
    y=wrapped(d,TITLE,pad,105,W-2*pad,49 if mobile else 70,WHITE,True)
    y=wrapped(d,DECK,pad,y+10,W-2*pad,28 if mobile else 32,"#d4e5ef")
    assert y<header-12,(y,header)
    y=header+36
    y=wrapped(d,"01  /  Compare alternatives on the same business outcome",pad,y,W-2*pad,29 if mobile else 30,INK,True)+18
    if mobile:
        for record in CARDS: card(d,pad,y,W-2*pad,290,record,35);y+=310
    else:
        gap=20;cw=(W-2*pad-2*gap)//3
        for i,record in enumerate(CARDS):card(d,pad+i*(cw+gap),y,cw,355,record,31)
        y+=375
    y+=15
    y=wrapped(d,"02  /  Evidence the investment committee needs",pad,y,W-2*pad,30,INK,True)+12
    rh=193 if mobile else 110
    for i,(name,owner,criterion) in enumerate(CHECKS):
        d.rounded_rectangle((pad,y,W-pad,y+rh-8),radius=12,fill=WHITE,outline="#dce3e6",width=2)
        d.text((pad+18,y+17),f"{i+1:02}",font=font(24,True),fill=TEAL,anchor="lt")
        if mobile:
            yy=wrapped(d,name,pad+76,y+13,W-2*pad-100,30,INK,True)
            yy=wrapped(d,owner,pad+76,yy+4,W-2*pad-100,25,MUTED)
            yy2=wrapped(d,criterion,pad+76,yy+8,W-2*pad-100,29,INK)
        else:
            yy=wrapped(d,name,pad+76,y+15,415,25,INK,True)
            yy=wrapped(d,owner,pad+76,yy+2,415,20,MUTED)
            assert yy<=y+rh-10,(name,yy,y+rh)
            yy2=wrapped(d,criterion,pad+535,y+19,W-pad-(pad+535)-20,26,INK)
        assert yy2<=y+rh-7,(criterion,yy2,y+rh)
        y+=rh
    y+=14
    d.rounded_rectangle((pad,y,W-pad,y+(205 if mobile else 142)),radius=16,fill="#e2edf0",outline="#b6d2d7",width=2)
    yy=wrapped(d,"03  /  Make the next commitment",pad+20,y+18,W-2*pad-40,29,INK,True)
    yy=wrapped(d,"Proceed, redesign, hold or stop. Fund the smallest fair experiment that protects quality and required controls.",pad+20,yy+8,W-2*pad-40,27,INK)
    y+=221 if mobile else 158
    d.line((pad,y,W-pad,y),fill="#b98058",width=3)
    y+=18
    yy=wrapped(d,"Do not count released hours as proven savings. Compare incremental AI cost and benefit against redesign alone.",pad,y,W-2*pad,24,MUTED)
    footer=H-(160 if mobile else 140)
    assert yy<=footer-12,(mobile,yy,footer)
    gradient(im,0,footer,W-1,H-1,"#112e48","#09253e")
    d=ImageDraw.Draw(im)
    thumb=ImageOps.fit(portrait,(90,90),centering=(.5,.36))
    mask=Image.new("L",(90,90));ImageDraw.Draw(mask).ellipse((0,0,89,89),fill=255)
    d.ellipse((pad,footer+23,pad+98,footer+121),fill=WHITE)
    im.paste(thumb,(pad+4,footer+27),mask)
    d.text((pad+118,footer+25),"Jair Ribeiro",font=font(31,True),fill=WHITE,anchor="lt")
    d.text((pad+118,footer+67),"AI LEADER",font=font(19,True),fill="#91d6e5",anchor="lt")
    wrapped(d,"Enterprise AI Adoption · Governance · Business Transformation",pad+118,footer+94,W-pad*2-120,18,"#d0dde6")
    return im


def main():
    photo=Image.open(BytesIO(base64.b64decode((ROOT/"images/advisory-portrait.webp.b64").read_text().strip()))).convert("RGB")
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);desktop=draw_variant(False,photo);mobile=draw_variant(True,photo)
        desktop.save(tmp/"desktop.png");mobile.save(tmp/"mobile.png")
        c=canvas.Canvas(str(tmp/"infographic.pdf"),pagesize=A4)
        w,h=A4
        # The desktop composition is near-square; retain the exact approved
        # content and preserve margins in landscape-independent A4 printing.
        scale=min((w-32)/desktop.width,(h-32)/desktop.height)
        ww,hh=desktop.width*scale,desktop.height*scale
        c.drawImage(ImageReader(desktop),(w-ww)/2,(h-hh)/2,ww,hh);c.save()
        target=ROOT/"static/briefing-artwork"/SLUG
        if target.exists():
            prior=json.loads((target/"manifest.json").read_text())
            assert prior["revision"]=="v1-2026-12-10" and prior["article_fingerprint"]==FP, "Refusing to overwrite an unrelated artwork revision"
        result=bundle(slug=SLUG,article_fingerprint=FP,revision="v2-2026-12-10",desktop=tmp/"desktop.png",mobile=tmp/"mobile.png",pdf=tmp/"infographic.pdf",heading=TITLE,deck=DECK,out_root=tmp/"verified")
        target.mkdir(parents=True,exist_ok=True)
        for f in (tmp/"verified"/SLUG).iterdir():
            shutil.copyfile(f,target/f.name)
        print(json.dumps(result,indent=2))
if __name__=="__main__":main()
