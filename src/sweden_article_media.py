"""Reader-safe rendering for the owner-approved Swedish AI article artwork.

Only these three explicitly published image assets are embedded. The premium
manuscript is never added to the anonymous preview.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from pathlib import Path
import re

SLUG = "sweden-is-adopting-ai-where-it-matters"
DIRECTORY = Path(__file__).resolve().parents[1] / "static" / "article-artwork" / SLUG
PUBLIC_BASE = (
    "https://raw.githubusercontent.com/AIribeiro/careersite/"
    "8d3df3acf2c8531a6e5675b30949268ac8e94dc2/static/article-artwork/" + SLUG
)
IMAGE_NAMES = frozenset(("header.webp", "infographic-evidence.webp", "infographic-sector-pathways.webp"))


@lru_cache(maxsize=3)
def image_src(name: str) -> str:
    if name not in IMAGE_NAMES:
        raise ValueError("Unapproved article artwork")
    try:
        data = (DIRECTORY / name).read_bytes()
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "data:image/webp;base64," + base64.b64encode(data).decode("ascii")
    except OSError:
        pass
    return PUBLIC_BASE + "/" + name


def inline_reader_images(slug: str, html: str) -> str:
    """Replace only the two known image src values; preserve all PDF links."""
    if slug != SLUG:
        return html
    for name in ("infographic-evidence.webp", "infographic-sector-pathways.webp"):
        url = PUBLIC_BASE + "/" + name
        html = html.replace('src="' + url + '"', 'src="' + image_src(name) + '"')
    return html


def public_figures(slug: str) -> str:
    """Public companion graphics, independently approved by the owner."""
    if slug != SLUG:
        return ""
    items = (
        ("infographic-evidence", "AI adoption in Sweden, MASAI mammography study and Volvo Tuve factory",
         "Evidence in focus: adoption figures, clinical research and the company-reported manufacturing example."),
        ("infographic-sector-pathways", "Swedish AI examples across healthcare, manufacturing, public administration, media, finance, telecom and defence",
         "Different AI pathways, shared operational responsibility. The wider examples include deployments, research and initiatives, not equivalent proof of outcomes."),
    )
    figures = []
    for stem, alt, caption in items:
        pdf = PUBLIC_BASE + "/" + SLUG + "-" + stem + ".pdf"
        figures.append(
            '<figure><img src="' + escape(image_src(stem + ".webp"), quote=True)
            + '" alt="' + escape(alt, quote=True) + '" loading="lazy" decoding="async">'
            '<figcaption>' + escape(caption) + ' '
            '<a href="' + escape(pdf, quote=True)
            + '" target="_blank" rel="noopener" download="' + SLUG + "-" + stem
            + '.pdf">Download infographic (PDF)</a>.</figcaption></figure>'
        )
    return (
        '<section class="article-body sweden-public-figures" '
        'data-analytics-section="sweden-ai-public-infographics" '
        'style="max-width:820px;width:100%;margin:32px auto;min-width:0">'
        '<h2>Explore the evidence and Swedish AI examples</h2>'
        + "".join(figures) + '</section>'
    )
