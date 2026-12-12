from pathlib import Path
import hashlib,json,shutil
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"/"studio_handbook"
OUT=ROOT/"handbook-review";OUT.mkdir(exist_ok=True)
manifest=json.loads((ASSETS/"manifest.json").read_text())
# Import only after manifest is written, so no stale cache.
from work_value_handbook import handbook_html,HANDBOOK
from work_value_handbook_images import illustrated_pdf
html=OUT/"AI_Decision_Studio_Handbook_v3.4.html"
html.write_text(handbook_html(),encoding="utf-8")
pdf=ASSETS/"handbook-v3.4.pdf"
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=shutil.which("google-chrome") or None)
    page=browser.new_page(viewport={"width":1200,"height":1400})
    page.goto(html.as_uri())
    page.locator("img").evaluate_all("(images)=>images.forEach(i=>i.loading='eager')")
    page.wait_for_function("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)",timeout=30000)
    assert page.locator("figure[data-studio-capture]").count()==34
    from work_value_handbook import CHAPTERS
    for chapter in CHAPTERS:
        assert page.locator("#"+chapter["id"]+" figure[data-studio-capture]").count()>=1,chapter["id"]
    page.pdf(path=str(pdf),format="A4",prefer_css_page_size=True,print_background=True)
    browser.close()
doc=PdfReader(str(pdf))
assert len(doc.pages)>=16
for p in doc.pages:
    assert abs(float(p.mediabox.width)-595.28)<2
    assert abs(float(p.mediabox.height)-841.89)<2
first=doc.pages[0].extract_text() or ""
assert "Why this methodology exists" in first,first
assert "How AI Decision Studio puts it into practice" in first,first
assert "The chapters that follow" in first,first
assert "Contents" not in first,first
assert "Contents" in (doc.pages[1].extract_text() or ""), "Expected contents after introduction"
content=" ".join(p.extract_text() or "" for p in doc.pages)
for title in ("Quick assessment","Business assessment","Enterprise assessment","Business Value Contract","Process Evidence Map","Future-State Work Architecture","Operational Assurance Case","Value Realization Ledger","50.72%","Other — specify","14/20","3/5"):
    assert title in content,title
n=sum(len(p.images) for p in doc.pages)
assert n>=34,n
assert "Krasulya" not in content
assert "recurring discussions with AI peers and business leaders" in content
spec={"version":"3.4","case_version":manifest["case_version"],"capture_manifest_sha256":hashlib.sha256((ASSETS/"manifest.json").read_bytes()).hexdigest(),"handbook_source_sha256":hashlib.sha256((ROOT/"src"/"work_value_handbook.json").read_bytes()).hexdigest(),"sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),"pages":len(doc.pages),"embedded_images":n}
(ASSETS/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
(OUT/"AI_Decision_Studio_User_Handbook_v3.4.pdf").write_bytes(pdf.read_bytes())
(OUT/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
assert illustrated_pdf()==pdf.read_bytes()
print(spec,flush=True)

# Detect stray text-only fragments, empty pages and lost figures.
short=[(i+1,len((p.extract_text() or "").strip())) for i,p in enumerate(doc.pages) if len((p.extract_text() or "").strip())<160 and not p.images]
assert not short,short
print("No almost-empty text-only pages",flush=True)
