"""Authentic A4 captures of the public examples and isolated synthetic member Workbench."""
import base64, hashlib, json
from functools import lru_cache
from html import escape
from pathlib import Path
from io import BytesIO
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "studio_handbook"
CASE = json.loads((ROOT / "src" / "work_value_public_example.json").read_text(encoding="utf-8"))
PLACEMENTS = {
    "start": [(None, "overview")],
    "progressive": [("## Business assessment","guided_choices"),("## Business assessment","report_assumptions"),("## Business assessment","quick"),("## Read your recommendation","guided_multi"),("## Read your recommendation","business"),("## Enterprise assessment","accounts_payable")],
    "first-session": [("## When the full Workbench is needed","registration_preview"),("## When the full Workbench is needed","registration_form"),("## Who should contribute?", "member_overview")],
    "followthrough": [("## Your next step and success measures","registration_resume"),("## Action plan and evidence","first_action"),("## Improve workflow","improvement_plan"),("## Improve workflow","investigation_guide"),("## Compare and test","workflow_design"),("## Record actual outcomes","improvement_test"),("## Business value — compare estimated and observed outcomes","improvement_review"),("## Review agenda and continued improvement","observed_value"),("## Documents and portfolio","review_agenda"),("## Formal review and advisory","improvement_docs")],
    "frame": [("## Why it matters", "frame")],
    "diagnose": [("## When to move on", "diagnose")],
    "reconstruct": [("## Use the Work allocation tab", "reconstruct"), ("## When to move on", "allocation")],
    "prove": [("## Try it in the vehicle turnaround example", "prove"), ("## When to move on", "assurance")],
    "realize": [("## Why this stage never really ends", "realize")],
    "gates": [("## If information is missing", "gates")],
    "finance": [("## Avoid common mistakes", "finance")],
    "results": [("## What the engine produces", "member_inputs"),("## Keep the result current", "member_results")],
    "workshop": [("## Plan the work after the session", "workshop")],
    "case-lab": [("## Public and member experiences", "experiments"),(None,"results")],
    "saving": [("## Reopen or delete a saved copy","member_saving")],
    "reference": [("## Intellectual foundations","reference")],
    "troubleshoot": [("## I have a positive monthly result but no first-year result", "member_findings"),("## I have a positive monthly result but no first-year result", "findings")],
}
STYLE = """<style>
.wvl-handbook-figure{max-width:780px;margin:22px auto 28px;padding:12px;border:1px solid #ddd7cb;background:#fffdf9;min-width:0}
.wvl-handbook-figure img{display:block;width:100%;height:auto;aspect-ratio:2480/3508;object-fit:contain}
.wvl-handbook-figure--screen{padding:0;border:0;background:transparent;margin:18px auto 22px}
.wvl-handbook-figure--screen img{aspect-ratio:auto;object-fit:contain;display:block;width:100%;height:auto;border:1px solid #ddd7cb;border-radius:4px}
.wvl-handbook-figure figcaption{font-size:13px;line-height:1.55;color:#536779;margin:10px 0 0}
.wvl-handbook-figure figcaption strong{color:#173149}
@media print{.wvl-handbook-figure{break-inside:avoid;border:0;margin:5mm 0;padding:0;max-width:none}.wvl-handbook-figure img{width:auto;max-width:100%;height:auto;max-height:210mm;object-fit:contain;margin:auto}.wvl-handbook-figure figcaption{display:block;font-size:9pt;line-height:1.35}}
</style>"""

@lru_cache(maxsize=1)
def manifest():
    try:
        value = json.loads((ASSET_DIR / "manifest.json").read_text(encoding="utf-8"))
        if value.get("schema_version") != 1 or value.get("case_version") != CASE["case_version"]:
            return {}
        return value
    except (OSError, ValueError, TypeError):
        return {}

@lru_cache(maxsize=38)
def screenshot(key):
    item = manifest().get("images", {}).get(key)
    if not item or item.get("file") != key + ".webp":
        return None
    try:
        data = (ASSET_DIR / item["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            return None
        with Image.open(BytesIO(data)) as im:
            if im.size != (2480,3508) or im.format != "WEBP":
                return None
            im.verify()
        return item, data
    except (OSError, ValueError, KeyError, TypeError):
        return None

def chapter_parts(chapter):
    body = chapter["body"]
    cursor = 0
    for anchor,key in PLACEMENTS.get(chapter["id"], ()):
        end = len(body) if anchor is None else body.find("\n"+anchor,cursor)
        if end < cursor:
            raise ValueError("Handbook illustration anchor not found: "+chapter["id"])
        if body[cursor:end]:
            yield "text",body[cursor:end]
        yield "image",key
        cursor=end
    if body[cursor:]:
        yield "text",body[cursor:]

@lru_cache(maxsize=38)
def screen_capture(key):
    """Extract the original interface rectangle from the verified A4 sheet.

    The capture generator placed the fitted browser pixels at y=395, centered
    horizontally, with a maximum size of 2256 x 2510. Reuse its exact geometry.
    Never crop by guessing from text or color, and never stretch the image.
    """
    result = screenshot(key)
    if not result:
        return None
    item, data = result
    try:
        width, height = item["capture_pixels"]
        if width <= 0 or height <= 0:
            return None
        factor = min(2256 / width, 2510 / height)
        w, h = round(width * factor), round(height * factor)
        x, y = (2480 - w) // 2, 395
        if w <= 0 or h <= 0 or x < 0 or x + w > 2480 or y + h > 3508:
            return None
        with Image.open(BytesIO(data)) as image:
            clipped = image.crop((x, y, x + w, y + h))
            out = BytesIO()
            clipped.save(out, "WEBP", lossless=True, method=4)
        return item, out.getvalue(), w, h
    except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError):
        return None


def screenshot_html(key, *, screen=False):
    result = screen_capture(key) if screen else screenshot(key)
    if not result:
        return ""
    if screen:
        item, data, width, height = result
    else:
        item, data = result
        width, height = 2480, 3508
    variant = " wvl-handbook-figure--screen" if screen else ""
    uri="data:image/webp;base64,"+base64.b64encode(data).decode("ascii")
    title=escape(item["title"])
    context=escape(item.get("context","public Case Lab"))
    cap=escape(item["caption"])
    return (f'<figure class="wvl-handbook-figure{variant}" data-studio-capture="{escape(key,quote=True)}">'
            f'<img src="{uri}" width="{width}" height="{height}" loading="lazy" decoding="async" alt="{title}: actual {context} screenshot, original fictional example. {cap}">'
            f'<figcaption><strong>{title} — {context}.</strong> {cap} '
            'Actual browser capture of a fictional learning example, not a client result or release authorization. '
            + ('' if item.get("documentation_version") in ("3.6","3.7") else 'Earlier interface capture; current labels, help controls or workspace features may differ. ')
            + '</figcaption></figure>')

@lru_cache(maxsize=1)
def illustrated_pdf():
    try:
        spec=json.loads((ASSET_DIR/"pdf_manifest.json").read_text(encoding="utf-8"))
        version=json.loads((ROOT/"src"/"work_value_handbook.json").read_text(encoding="utf-8"))["version"]
        data=(ASSET_DIR/f"handbook-v{version}.pdf").read_bytes()
        if (spec.get("version")==version and spec.get("case_version")==CASE["case_version"]
            and spec.get("capture_manifest_sha256")==hashlib.sha256((ASSET_DIR/"manifest.json").read_bytes()).hexdigest()
            and spec.get("handbook_source_sha256")==hashlib.sha256((ROOT/"src"/"work_value_handbook.json").read_bytes()).hexdigest()
            and data.startswith(b"%PDF-") and hashlib.sha256(data).hexdigest()==spec.get("sha256")):
            return data
    except (OSError,ValueError,TypeError,KeyError):
        pass
    return None
