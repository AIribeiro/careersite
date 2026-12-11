"""Source-controlled editorial photography for Decision Studio.

Reuse article/briefing media rather than store duplicate images in the database.
All scenes are generated illustrations, not photographs of client engagements.
"""
import base64
import hashlib
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = {
    "methodology": {
        "slug": "redesigning-work-before-investing-in-enterprise-ai",
        "alt": "Illustrative scene of operational leaders examining a workflow in a vehicle service facility.",
        "sha": "db9621de2fea9a145a0efece42d7079864bc06e69230233f7b96646305223a8a",
        "bytes": 92800
    },
    "accountability": {
        "slug": "who-owns-the-return-on-ai-investment",
        "alt": "Illustrative scene of executives discussing investment evidence and business responsibilities.",
        "sha": "098175ddb74dd3cd778addfacb92c7ca5080261750693bb486c6abb3fa2c924a",
        "bytes": 74654
    },
    "alternatives": {
        "slug": "before-funding-an-ai-pilot-compare-three-ways-to-do-the-work",
        "alt": "Illustrative comparison of vehicle preparation using existing manual work, redesigned coordination and technology-assisted work.",
        "sha": "18e9f5fa38455bc4a41f9a741dc2c4486719af9a2c4544679a20f0609c5d8f9c",
        "bytes": 129256
    }
}
CSS = """<style>
.wvl-editorial-photo{margin:0 0 16px;min-width:0}
.wvl-editorial-photo img{display:block;width:100%;height:auto;aspect-ratio:2/1;object-fit:cover;border-radius:4px}
.wvl-editorial-photo figcaption{font-size:11px;line-height:1.45;margin:7px 0 0;color:inherit;opacity:.85}
.wvl-editorial-photo--case{max-width:760px;margin:18px auto 12px}
.wvl-editorial-photo--advisory{max-width:420px;float:right;margin:0 0 10px 24px}
@media(max-width:700px),(max-device-width:700px){.wvl-editorial-photo--advisory{float:none;max-width:none;margin:0 0 16px}.wvl-editorial-photo--case{max-width:none}}
</style>"""

@lru_cache(maxsize=3)
def studio_image(key):
    item = ASSETS.get(key)
    if not item:
        return None
    try:
        if key == "methodology":
            raw = base64.b64decode((ROOT / "assets" / "cms_headers" / item["slug"] / "part_01.b64").read_text().strip(), validate=True)
        else:
            raw = (ROOT / "static" / "briefing-artwork" / item["slug"] / "cover.webp").read_bytes()
        if len(raw) != item["bytes"] or hashlib.sha256(raw).hexdigest() != item["sha"] or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
            return None
        return "data:image/webp;base64," + base64.b64encode(raw).decode("ascii")
    except (OSError, ValueError):
        return None


def studio_photo(key, *, variant=""):
    uri = studio_image(key)
    if not uri:
        return ""
    variant = variant if variant in ("case", "advisory") else ""
    css_class = "wvl-editorial-photo" + (" wvl-editorial-photo--" + variant if variant else "")
    return (CSS + f'<figure class="{css_class}"><img src="{uri}" alt="{escape(ASSETS[key]["alt"], quote=True)}" width="1440" height="720" loading="lazy" decoding="async"><figcaption>AI-generated editorial illustration</figcaption></figure>')
