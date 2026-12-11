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
# Crop a visually verified excerpt of the original complete rendered rows.
# The source is the current-release public browser capture, not a reconstruction.
import subprocess
source="bf97ac8d823da6be4aa9a33983a0fdc47d333bfe"
raw=subprocess.check_output(["git","show",source+":assets/studio_handbook/allocation.webp"])
original=json.loads(subprocess.check_output(["git","show",source+":assets/studio_handbook/manifest.json"]))["images"]["allocation"]
assert hashlib.sha256(raw).hexdigest()==original["sha256"]
ow,oh=original["capture_pixels"]
factor=min(2256/ow,2510/oh)
w,h=round(ow*factor),round(oh*factor)
x=(2480-w)//2
im=Image.open(BytesIO(raw)).convert("RGB").crop((x,395,x+w,395+h))
# Verified in the 900-pixel-wide visual inspection: complete rows 03–05
# begin at y=480 and end at y=1054. No partial controls are included.
lo=round(478*w/900)
hi=round(1057*w/900)
assert 0<lo<hi<h
buf=BytesIO();im.crop((0,lo,w,hi)).save(buf,format="PNG")
sheet("allocation","Work allocation — selected activities","Actual public Case Lab excerpt showing validated duplicate work removal and two AI-assisted activities. Three of seven activities are shown; qualified human readiness approval and defect escalation remain mandatory, as explained in the chapter.",buf.getvalue())
manifest["images"]["allocation"]["context"]="public Case Lab (selected activity excerpt)"
(ASSETS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
assert len(manifest["images"])==23
