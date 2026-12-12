"""Print and verify the shared online handbook for distribution."""
from pathlib import Path
import hashlib, json, unicodedata
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from work_value_handbook import handbook_html,HANDBOOK,CHAPTERS,INTRODUCTION
from work_value_handbook_images import ASSET_DIR,manifest,screenshot
from work_value_field_help import FIELD_HELP
root=Path(__file__).resolve().parents[1]
version=HANDBOOK["version"]
target=ASSET_DIR/f"handbook-v{version}.pdf"
assert len(manifest()["images"])==38
assert all(screenshot(k) for k in manifest()["images"])
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1000,"height":1200},device_scale_factor=1)
    page.set_content(handbook_html(),wait_until="load")
    page.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
    page.evaluate("Promise.all(Array.from(document.images).map(i=>i.decode()))")
    assert page.locator("figure[data-studio-capture]").count()==38
    assert page.locator("img").evaluate_all("(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
    page.emulate_media(media="print")
    page.pdf(path=str(target),format="A4",prefer_css_page_size=True,print_background=True)
    browser.close()
pdf=PdfReader(target)
assert len(pdf.pages)>20
assert all(abs(float(p.mediabox.width)-595.28)<2 and abs(float(p.mediabox.height)-841.89)<2 for p in pdf.pages)
def norm(value):
    return " ".join(unicodedata.normalize("NFKC",value).replace("\u00ad","").replace("\u200b","").split()).casefold()
text=norm(" ".join(p.extract_text() or "" for p in pdf.pages))
for title,_,_ in FIELD_HELP.values():
    assert norm(title) in text, (title, text[max(0,text.find("main difficulty")-80):text.find("main difficulty")+120])
assert "the thinking behind the method" in norm(pdf.pages[0].extract_text() or "")
assert "worked complaint-resolution example" in text
for term in ("prepare my editable workflow","save observed value","add review reminders to my calendar","20 supported assessment currencies","find the right instructions for your task"):
    assert term in text,term
assert sum(len(p.images) for p in pdf.pages)>=38
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec={"version":version,"case_version":manifest()["case_version"],"capture_manifest_sha256":sha(ASSET_DIR/"manifest.json"),"handbook_source_sha256":sha(root/"src/work_value_handbook.json"),"sha256":sha(target),"pages":len(pdf.pages),"illustrations":38}
(ASSET_DIR/"pdf_manifest.json").write_text(json.dumps(spec,indent=2)+"\n")
print("Verified handbook",spec)
