"""Authenticated Executive Handbook delivery.

The public checkout contains selected-page previews only. Full PDFs reside in
the existing reader-protected Supabase resource table, where RLS requires an
active, confirmed member profile. Never use a public URL or local-file fallback.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import re
from site_cms import _request_json, _rest_url
from handbook_release import handbooks_available

HANDBOOKS = {
    "manufacturing": ("Manufacturing & Automotive",
        "The_State_of_AI_in_Swedish_Manufacturing_and_Automotive_2027.pdf", 48),
    "retail": ("Retail & Consumer Business",
        "The_State_of_AI_in_Retail_and_Consumer_Business_2027.pdf", 29),
    "finance": ("Banking, Finance & Insurance",
        "The_State_of_AI_in_Banking_Finance_and_Insurance_2027.pdf", 41),
    "services": ("Professional & Business Services", "The_State_of_AI_in_Professional_and_Business_Services_2027.pdf", 57),
    "public-services": ("Public Services & Healthcare", "The_State_of_AI_in_Public_Services_and_Healthcare_December_2026.pdf", 39),
}
def download_name(slug: str) -> str:
    """Keep the original storage key for verification and use the cover date for readers."""
    filename = HANDBOOKS[slug][1]
    return filename if slug == "manufacturing" else filename.replace("_2027.pdf", "_December_2026.pdf")


MAX_BYTES = 16_000_000


def load_full_handbook(token: str, slug: str) -> bytes | None:
    if not handbooks_available() or slug not in HANDBOOKS or not isinstance(token, str) or not token.strip():
        return None
    _, filename, _ = HANDBOOKS[slug]
    rows = _request_json("GET", _rest_url(
        "portfolio_methodology_resources?select=filename,media_type,content_b64,sha256"
        "&methodology=eq.executive-handbooks&resource=eq." + slug + "&limit=1"
    ), token=token, timeout=40)
    if not isinstance(rows, list) or len(rows) != 1:
        return None
    row = rows[0]
    if row.get("filename") != filename or row.get("media_type") != "application/pdf":
        raise ValueError("Invalid handbook metadata.")
    encoded = row.get("content_b64")
    if not isinstance(encoded, str) or len(encoded) > MAX_BYTES * 2:
        raise ValueError("Invalid handbook size.")
    encoded = re.sub(r"[ \t\r\n]", "", encoded)
    if len(encoded) > MAX_BYTES * 4 // 3 + 8:
        raise ValueError("Invalid handbook size.")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Invalid handbook encoding.") from exc
    if (not data.startswith(b"%PDF-") or len(data) > MAX_BYTES
        or hashlib.sha256(data).hexdigest() != row.get("sha256")):
        raise ValueError("Handbook integrity check failed.")
    return data



def record_handbook_download(token: str, user_id: str, slug: str) -> None:
    """Reuse the existing reader download history, with a distinct type."""
    if not handbooks_available() or slug not in HANDBOOKS or not token or not user_id:
        return
    try:
        _request_json("POST", _rest_url("portfolio_reader_downloads"), token=token,
            payload={"user_id": user_id, "article_slug": "handbook-" + slug,
                     "source": "handbook_download"}, timeout=10)
    except (RuntimeError, ValueError, TimeoutError, OSError):
        # A telemetry failure must not block a verified reader's download.
        import logging
        logging.getLogger(__name__).warning("Could not record handbook download.")


async def handbook_download(request):
    """Cookie-backed download endpoint. Authorization is checked on every
    request; no full PDF is served from static assets or a public object URL.
    Browser sessions without persistent cookies can sign in through the native
    Reader page, which has its own verified-session download control.
    """
    import time
    from starlette.concurrency import run_in_threadpool
    from starlette.responses import RedirectResponse, Response
    from reader_membership import _refresh
    from site_member_http_auth import (
        ACCESS_COOKIE, REFRESH_COOKIE, EXPIRY_COOKIE, REFRESH_HEADROOM,
        _verified_member, _no_store, _set_session,
    )
    slug = str(request.path_params.get("slug") or "")
    if slug not in HANDBOOKS:
        return _no_store(Response("Handbook not found", status_code=404))
    reader_url = "/?page=readers&handbook=" + slug
    if not handbooks_available():
        return _no_store(RedirectResponse(reader_url, status_code=303))
    token = str(request.cookies.get(ACCESS_COOKIE) or "")
    refresh = str(request.cookies.get(REFRESH_COOKIE) or "")
    session = None
    try:
        try:
            expiry = int(request.cookies.get(EXPIRY_COOKIE) or "0")
        except (ValueError, TypeError):
            expiry = 0
        if not token or expiry <= time.time() + REFRESH_HEADROOM:
            if not refresh:
                return _no_store(RedirectResponse(reader_url, status_code=303))
            session = await run_in_threadpool(_refresh, refresh)
            token = str(session["access_token"])
        user = await run_in_threadpool(_verified_member, token)
        data = await run_in_threadpool(load_full_handbook, token, slug)
        if data is None:
            return _no_store(RedirectResponse(reader_url, status_code=303))
        filename = download_name(slug)
        if request.method != "HEAD":
            await run_in_threadpool(record_handbook_download, token, str(user["id"]), slug)
        response = Response(
            data if request.method != "HEAD" else b"",
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="' + filename + '"',
                     "Content-Length": str(len(data))},
        )
        return _set_session(response, request, session) if session else _no_store(response)
    except (RuntimeError, ValueError, TimeoutError, KeyError, TypeError, OSError):
        return _no_store(RedirectResponse(reader_url, status_code=303))
