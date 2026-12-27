"""Public preview PDFs and independent delivery counters.

No cookies, identity or browser identifiers are forwarded to the counter.
A request is not a unique reader or proof that a file was saved.
"""
from pathlib import Path
import logging
import re

from thinking_handbooks import VOLUMES

PREVIEW_SLUGS = frozenset(volume[3] for volume in VOLUMES)
# Use Streamlit Cloud's direct app route. The outer URL serves the HTML shell.
PREVIEW_BASE = "https://jairribeiro-ai.streamlit.app/~/+/handbooks/preview"
PREVIEW_EDITION = "2026-12-27"
STATIC = Path(__file__).resolve().parents[1] / "static"


def preview_href(slug: str) -> str:
    if slug not in PREVIEW_SLUGS:
        raise ValueError("Invalid handbook volume")
    return f"{PREVIEW_BASE}/{slug}.pdf?v={PREVIEW_EDITION}"


def legacy_preview_slug(path: str) -> str | None:
    match = re.fullmatch(r"/(?:~/\+/)?app/static/handbook-([a-z-]+)-preview\.pdf", path)
    return match.group(1) if match and match.group(1) in PREVIEW_SLUGS else None


def record_preview_delivery(slug: str) -> None:
    if slug not in PREVIEW_SLUGS:
        return
    try:
        from site_cms import _request_json, _rest_url
        _request_json("POST", _rest_url("rpc/careersite_handbook_preview_record_v1"),
                      payload={"p_volume": slug}, timeout=5)
    except (RuntimeError, ValueError, TimeoutError, OSError):
        logging.getLogger(__name__).warning("Could not record handbook preview delivery.")


def countable_preview_request(request) -> bool:
    if request.method != "GET":
        return False
    purpose = " ".join(request.headers.get(k, "") for k in ("purpose", "sec-purpose")).lower()
    if any(x in purpose for x in ("prefetch", "prerender", "preview")):
        return False
    # A resumed/noninitial range must not inflate one delivery; an initial
    # byte-range or ordinary full GET is one delivery. FileResponse only runs
    # its background task after a successful response.
    byte_range = request.headers.get("range", "")
    return not byte_range or bool(re.fullmatch(r"bytes=0-[0-9]*", byte_range))


async def handbook_preview_download(request, *, slug: str | None = None):
    from starlette.background import BackgroundTask
    from starlette.responses import FileResponse, PlainTextResponse

    slug = slug or str(request.path_params.get("slug") or "")
    if slug not in PREVIEW_SLUGS:
        return PlainTextResponse("Preview not found", status_code=404)
    filename = "handbook-" + slug + "-preview.pdf"
    path = STATIC / filename
    if not path.is_file():
        return PlainTextResponse("Preview unavailable", status_code=404)
    return FileResponse(
        path, media_type="application/pdf",
        filename=f"handbook-{slug}-preview-{PREVIEW_EDITION}.pdf",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
        background=BackgroundTask(record_preview_delivery, slug)
        if countable_preview_request(request) else None,
    )
