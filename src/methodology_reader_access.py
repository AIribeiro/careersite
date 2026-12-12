"""Permanent registered-reader delivery of methodology assets.

Payloads live in Supabase, never in the public checkout. Authentication is
verified through the existing first-party member session and the database
also enforces reader membership, confirmed email and active status.
"""
from __future__ import annotations

import base64
import hashlib
import binascii
import re
import time

from starlette.concurrency import run_in_threadpool
from starlette.responses import RedirectResponse, Response

from reader_membership import _refresh
from site_cms import _request_json, _rest_url
from site_member_http_auth import (
    ACCESS_COOKIE, REFRESH_COOKIE, EXPIRY_COOKIE, REFRESH_HEADROOM,
    _no_store, _set_session, _verified_member,
)

READER_URL = "/?page=readers&methodology=work-value-loop"
ASSETS = {
    "workbench": ("workbench.html", "text/html"),
    "example": ("synthetic-property-maintenance-example.html", "text/html"),
    "guide": ("guide.html", "text/html"),
    "guide-pdf": ("methodology-guide.pdf", "application/pdf"),
    "decision-map-pdf": ("decision-map.pdf", "application/pdf"),
}
ALIASES = {
    "workbench.html": "workbench", "guide.html": "guide",
    "methodology-guide.pdf": "guide-pdf", "decision-map.pdf": "decision-map-pdf",
}
MAX_BYTES = 2_000_000


def load_resource(token: str, resource: str) -> bytes | None:
    if resource not in ASSETS:
        return None
    filename, media = ASSETS[resource]
    rows = _request_json(
        "GET", _rest_url(
            "portfolio_methodology_resources?select=filename,media_type,content_b64,sha256"
            "&methodology=eq.work-value-loop&resource=eq." + resource + "&limit=1"
        ), token=token, timeout=15,
    )
    if not isinstance(rows, list) or len(rows) != 1:
        return None
    row = rows[0]
    encoded = row.get("content_b64")
    if row.get("filename") != filename or row.get("media_type") != media:
        raise ValueError("Invalid resource metadata.")
    if not isinstance(encoded, str) or len(encoded) > MAX_BYTES * 2:
        raise ValueError("Invalid resource size.")
    # PostgreSQL encode(bytea, 'base64') wraps output at 76 characters.
    # Accept only ASCII transport whitespace, then strictly verify the payload.
    encoded = re.sub(r"[ \t\r\n]", "", encoded)
    if len(encoded) > MAX_BYTES * 4 // 3 + 8:
        raise ValueError("Invalid resource size.")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Invalid resource encoding.") from exc
    if not data or len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != row.get("sha256"):
        raise ValueError("Resource integrity check failed.")
    if media == "application/pdf" and not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF signature.")
    if media == "text/html" and not data.lstrip().lower().startswith(b"<!doctype html>"):
        raise ValueError("Invalid HTML signature.")
    return data


async def registered_resource(request, resource: str) -> Response:
    resource = ALIASES.get(resource, resource)
    if resource not in ASSETS:
        return _no_store(Response("Resource not found", status_code=404))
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
                return _no_store(RedirectResponse(READER_URL, status_code=303))
            session = await run_in_threadpool(_refresh, refresh)
            token = str(session["access_token"])
        await run_in_threadpool(_verified_member, token)
        # Old guide URLs are compatibility routes. Never deliver an obsolete guide
        # from the archived database resource when the canonical handbook is public.
        if resource == "guide":
            response = RedirectResponse("/?page=work-value-demo&view=guide", status_code=303)
            return _set_session(response, request, session) if session else _no_store(response)
        if resource == "guide-pdf":
            from work_value_handbook_images import illustrated_pdf
            data = await run_in_threadpool(illustrated_pdf)
            if not data:
                return _no_store(RedirectResponse("/?page=work-value-demo&view=guide", status_code=303))
            response = Response(data, media_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="AI_Decision_Studio_User_Handbook.pdf"'})
            return _set_session(response, request, session) if session else _no_store(response)
        data = await run_in_threadpool(load_resource, token, resource)
        if resource in ("workbench","example"):
            from work_value_online_document import offline_currency_document
            data = offline_currency_document(data.decode("utf-8")).encode("utf-8")
        if data is None:
            return _no_store(RedirectResponse(READER_URL, status_code=303))
        filename, media = ASSETS[resource]
        headers = {}
        if media == "application/pdf":
            headers["Content-Disposition"] = 'attachment; filename="' + filename + '"'
        else:
            headers["Content-Security-Policy"] = (
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "img-src data: blob:; font-src data:; connect-src 'none'; "
                "object-src 'none'; base-uri 'none'; form-action 'none'"
            )
        response = Response(data, media_type=media, headers=headers)
        return _set_session(response, request, session) if session else _no_store(response)
    except (RuntimeError, ValueError, TimeoutError, KeyError, TypeError):
        return _no_store(RedirectResponse(READER_URL, status_code=303))
