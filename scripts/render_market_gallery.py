"""Render only the approved cover and sample pages from one full Market Signals PDF.

Usage: python scripts/render_market_gallery.py 2026-12-28 executive /private/report.pdf
Build dependency: PyMuPDF and Pillow. Never copy the input PDF to the web root.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def render(key, audience, pdf):
    catalogue = json.loads((ROOT / "data/market_signals_publication_history.json").read_text("utf-8"))
    entry = next(row for row in catalogue["editions"] if row["key"] == key and row["status"] == "published")
    reader = entry["perspectives"][audience]
    samples = reader.get("preview_files") or reader["sample_pages"]
    pages = [1] + [item["page"] for item in samples]
    if len(pages) not in (2, 3) or len(set(pages)) != len(pages):
        raise ValueError("Select the cover and one or two distinct sample pages")
    raw = pdf.read_bytes()
    target = ROOT / "static" / "market-signals" / "gallery" / key
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if any(type(n) is not int or not 1 <= n <= len(doc) for n in pages):
            raise ValueError("Page outside this report")
        cover = " ".join(doc[0].get_text().lower().split())
        if audience not in cover or "market" not in cover:
            raise ValueError("Check the edition and audience")
        if "jobseeker" in cover and audience == "executive":
            raise ValueError("Expected the Executive cover")
        target.mkdir(parents=True, exist_ok=True)
        for n in pages:
            page = doc[n-1]
            scale = 1060 / page.rect.width
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB, alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            image.save(target / f"{audience}-{n}.webp", quality=89, method=5)
        print(key, audience, len(doc), pages, sha256(raw).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key")
    parser.add_argument("audience", choices=["executive", "jobseeker"])
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    render(args.key, args.audience, args.pdf)
