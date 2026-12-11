from pathlib import Path
import shutil
import hashlib,json
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from work_value_handbook import handbook_html,HANDBOOK
from work_value_handbook_images import manifest,illustrated_pdf
root=Path(__file__).resolve().parents[1]
folder=root/"assets"/"studio_handbook"
out=root/"handbook-review";out.mkdir(exist_ok=True)
html=out/"AI_Decision_Studio_Handbook_v1.5.html"
html.write_text(handbook_html(),encoding="utf-8")
pdf=folder/"handbook-v1.5.pdf"
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True, executable_path=shutil.which("google-chrome") or None)
    page=browser.new_page(viewport={"width":1200,"height":1400})
    page.goto(html.as_uri())
    page.locator("img").evaluate_all("(images)=>images.forEach(i=>i.loading='eager')")
    page.wait_for_function("Array.from(document.images).every(i=>i.complete && i.naturalWidth===2480)",timeout=30000)
    assert page.locator("figure[data-studio-capture]").count()==15
    page.pdf(path=str(pdf),format="A4",prefer_css_page_size=True,print_background=True)
    browser.close()
doc=PdfReader(str(pdf))
assert len(doc.pages)>=15
for p in doc.pages:
    assert abs(float(p.mediabox.width)-595.28)<2
    assert abs(float(p.mediabox.height)-841.89)<2
content=" ".join(p.extract_text() or "" for p in doc.pages)
for title in ("Business Value Contract","Process Evidence Map","Future-State Work Architecture","Operational Assurance Case","Value Realization Ledger","50.72%"):
    assert title in content,title
n=sum(len(p.images) for p in doc.pages)
assert n>=15,n
spec={"version":"1.5","case_version":manifest()["case_version"],"capture_manifest_sha256":hashlib.sha256((folder/"manifest.json").read_bytes()).hexdigest(),"handbook_source_sha256":hashlib.sha256((root/"src"/"work_value_handbook.json").read_bytes()).hexdigest(),"sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),"pages":len(doc.pages),"embedded_images":n}
(folder/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
(out/"AI_Decision_Studio_Handbook_v1.5.pdf").write_bytes(pdf.read_bytes())
(out/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
assert illustrated_pdf()==pdf.read_bytes()
print(spec,flush=True)
