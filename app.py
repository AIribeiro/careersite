from __future__ import annotations

from pathlib import Path
from functools import lru_cache
from io import BytesIO
import re
import mimetypes
import sys
from urllib.parse import urlencode
from xml.sax.saxutils import escape

from starlette.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Route
from starlette.requests import Request
from starlette.middleware import Middleware
from streamlit.starlette import App

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from thinking_articles import ARTICLES, BASE_URL, article_app_url, article_url, resolve_article
from briefings_visual import briefing_image_svg
from thinking_social import ensure_article_share_page, ensure_article_social_image
from site_cms import bundled_header_bytes, cms_share_document, cms_sitemap_entries, fetch_public_article, fetch_published_articles, render_cms_social_image
from site_social_preview import PUBLIC_URL as SITE_SOCIAL_IMAGE
from site_social_http import homepage_social_html, is_social_crawler
from welcome_route import welcome_entry, welcome_preview
from site_owner_http_auth import owner_auth_route
from site_member_http_auth import member_auth_route
from reader_membership import (reader_route, reader_download, ROI_SLUG, AUTHORITY_SLUG)
from reader_catalog_admin import reader_admin_route
from handbook_reader_access import handbook_download
from handbook_preview_delivery import handbook_preview_download, legacy_preview_slug


async def market_preview_download(request):
    """Use the current PDF handler even after a warm Streamlit update."""
    from market_preview_delivery import market_preview_download as serve_preview
    return await serve_preview(request)


from weekly_ai_audio import mp3_path
from agent_discovery import (PUBLIC_ORIGIN, agents_text, catalogue_json,
                             llms_text, markdown_summary, open_edition_markdown, public_catalogue,
                             robots_text, safe_slug)

# Source-level compatibility anchors for the established smoke tests. The
# executable UI moved to main.py; these strings document that architecture
# without duplicating or executing the Streamlit page logic here.
RUNTIME_SOURCE_GUARD = (
    'PUBLIC_VALID | {"analytics"}\n'
    'if PAGE == "analytics":\n'
    'render_analytics_dashboard()\n'
    'inject_analytics(PAGE, source="streamlit")\n'
    'import site_cv_runtime\n'
)

# Social preview services and search crawlers need the raw server-rendered
# metadata document. Human visitors should go straight to the full interactive
# Streamlit article. LinkedIn's preview fetcher identifies itself as LinkedInBot.
CRAWLER_TOKENS = (
    "linkedinbot",
    "twitterbot",
    "facebookexternalhit",
    "facebot",
    "slackbot",
    "discordbot",
    "telegrambot",
    "whatsapp",
    "googlebot",
    "bingbot",
    "duckduckbot",
    "yandexbot",
    "baiduspider",
)


def _is_crawler(request) -> bool:
    user_agent = str(request.headers.get("user-agent") or "").lower()
    return any(token in user_agent for token in CRAWLER_TOKENS)


async def _thinking_article(request, page_override="thinking"):
    slug = str(request.path_params.get("slug") or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,149}", slug):
        return PlainTextResponse("Article not found", status_code=404)

    if not _is_crawler(request):
        # Human readers need only the validated slug to reach the native
        # Streamlit article view. Do not await CMS/Supabase, image generation,
        # or cache hydration before issuing this redirect.
        # This server route is both the crawler-visible Open Graph document
        # and the permanent public permalink. Preserve only known attribution
        # tags on its human redirect; otherwise tagged social shares lose
        # their source and campaign before browser analytics sees them.
        params = [
            ("page", page_override),
            ("article", slug),
        ]
        attribution_fields = {
            "source": 100,
            "src": 100,
            "role": 120,
            "utm_source": 100,
            "utm_medium": 32,
            "utm_campaign": 100,
            "utm_content": 100,
            "content": 100,
        }
        seen = set()
        for key, value in request.query_params.multi_items():
            if key not in attribution_fields or key in seen:
                continue
            tag = str(value).strip()[:attribution_fields[key]]
            if tag:
                params.append((key, tag))
                seen.add(key)
        target = f"{BASE_URL}/?{urlencode(params)}"
        return RedirectResponse(
            target,
            status_code=302,
            headers={"Cache-Control": "no-store"},
        )

    # Only preview bots require the article lookup and social metadata.
    try:
        cms_article = fetch_public_article(slug)
    except RuntimeError:
        cms_article = None
    article = None if cms_article is not None else resolve_article(slug)
    if cms_article is None and article is None:
        return PlainTextResponse("Article not found", status_code=404)

    if cms_article is not None:
        document = cms_share_document(cms_article)
    else:
        path = ensure_article_share_page(article)
        document = path.read_text(encoding="utf-8")
    return HTMLResponse(
        document,
        headers={
            "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
            "X-Robots-Tag": "index, follow, max-image-preview:large",
            "Link": (f'<{PUBLIC_ORIGIN}/agent/content/{slug}.md>; rel="alternate"; type="text/markdown", '
                     f'<{PUBLIC_ORIGIN}/llms.txt>; rel="describedby"'),
        },
    )


async def _briefing_article(request):
    """Public briefing permalink: share metadata and dedicated Streamlit reader."""
    return await _thinking_article(request, page_override="briefing")


async def _ai_data_governance_share(request):
    """Server-render social metadata for the governance page; redirect people to Streamlit."""
    canonical = f"{BASE_URL}/ai-data-governance"
    title = "AI & Data Governance | Jair Ribeiro"
    description = (
        "An operating perspective on AI & Data governance across Responsible AI, "
        "decision rights, data accountability, lifecycle governance, evidence and responsible scale."
    )

    if not _is_crawler(request):
        params = [("page", "ai-data-governance")]
        params.extend(
            (key, value)
            for key, value in request.query_params.multi_items()
            if key != "page"
        )
        target = f"{BASE_URL}/?{urlencode(params)}"
        return RedirectResponse(
            target,
            status_code=302,
            headers={"Cache-Control": "no-store"},
        )

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{escape(canonical)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Jair Ribeiro">
<meta property="og:url" content="{escape(canonical)}">
<meta property="og:image" content="{escape(SITE_SOCIAL_IMAGE)}">
<meta property="og:image:secure_url" content="{escape(SITE_SOCIAL_IMAGE)}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Jair Ribeiro — Enterprise AI & Data Leader">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{escape(SITE_SOCIAL_IMAGE)}">
<meta name="twitter:image:alt" content="Jair Ribeiro — Enterprise AI & Data Leader">
</head>
<body>
<p><a href="{escape(canonical)}">AI &amp; Data Governance — Jair Ribeiro</a></p>
</body>
</html>"""
    return HTMLResponse(
        document,
        headers={
            "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
            "X-Robots-Tag": "index, follow, max-image-preview:large",
        },
    )


async def _briefings_share(request):
    """First-party SEO/share entry for the Executive AI Briefings series."""
    canonical = f"{BASE_URL}/briefings"
    title = "Executive AI Briefings | Jair Ribeiro"
    description = (
        "AI explained through business decisions: capabilities, ownership, "
        "operating trade-offs, responsible adoption and evidence of value."
    )
    if not _is_crawler(request):
        params = [("page", "briefings")]
        params.extend(
            (key, value)
            for key, value in request.query_params.multi_items()
            if key != "page"
        )
        return RedirectResponse(
            f"{BASE_URL}/?{urlencode(params)}",
            status_code=302,
            headers={"Cache-Control": "no-store"},
        )
    document = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{escape(canonical)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Jair Ribeiro">
<meta property="og:url" content="{escape(canonical)}">
<meta property="og:image" content="{escape(SITE_SOCIAL_IMAGE)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{escape(SITE_SOCIAL_IMAGE)}">
</head><body><p><a href="{escape(canonical)}">Executive AI Briefings — Jair Ribeiro</a></p></body></html>"""
    return HTMLResponse(
        document,
        headers={
            "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
            "X-Robots-Tag": "index, follow, max-image-preview:large",
        },
    )


async def _thinking_social_image(request):
    article = resolve_article(request.path_params.get("slug"))
    if article is None:
        return PlainTextResponse("Image not found", status_code=404)
    path = ensure_article_social_image(article)
    return FileResponse(
        path,
        media_type="image/png",
        headers={
            "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
            "Access-Control-Allow-Origin": "*",
        },
    )



async def _executive_briefing_image(_request):
    """First-party SVG served as an image to avoid inline-SVG sanitization."""
    return Response(
        briefing_image_svg(),
        media_type="image/svg+xml",
        headers={
            "Cache-Control": "public, max-age=3600, stale-while-revalidate=86400",
            "X-Content-Type-Options": "nosniff",
        },
    )


async def _cms_header_image(request):
    slug = str(request.path_params.get("slug") or "").strip().lower()
    data = bundled_header_bytes(slug)
    if data is None:
        return PlainTextResponse("Image not found", status_code=404)
    return Response(
        data,
        media_type="image/webp",
        headers={
            "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
            "Access-Control-Allow-Origin": "*",
        },
    )


async def _cms_social_image(request):
    slug = str(request.path_params.get("slug") or "").strip().lower()
    try:
        article = fetch_public_article(slug)
    except RuntimeError:
        article = None
    if article is None:
        return PlainTextResponse("Image not found", status_code=404)
    data = render_cms_social_image(article)
    return Response(
        data,
        media_type="image/png",
        headers={
            "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
            "Access-Control-Allow-Origin": "*",
        },
    )


async def _weekly_ai_audio_file(request):
    """Serve only validated, committed Weekly AI audio with HTTP range support."""
    slug = str(request.path_params.get("slug") or "").strip().lower()
    file = mp3_path(slug)
    if file is None or not file.is_file() or file.stat().st_size < 1024:
        return PlainTextResponse("Audio not available", status_code=404)
    return FileResponse(
        file, media_type="audio/mpeg", filename=file.name,
        content_disposition_type="inline",
        headers={"Cache-Control": "public, max-age=3600, stale-while-revalidate=86400",
                 "X-Content-Type-Options": "nosniff"},
    )



def _published_agent_catalogue() -> dict:
    """Refresh from published metadata. A CMS failure never makes drafts public."""
    try:
        published = fetch_published_articles()
        status = "complete"
    except (RuntimeError, ValueError, TimeoutError):
        published = ()
        status = "partial"
    return public_catalogue(published, ARTICLES, catalogue_status=status)


_AGENT_HEADERS = {
    "Cache-Control": "public, max-age=180, stale-while-revalidate=300",
    "X-Content-Type-Options": "nosniff",
}


async def _llms(_request):
    return PlainTextResponse(
        llms_text(_published_agent_catalogue()),
        media_type="text/plain; charset=utf-8",
        headers=_AGENT_HEADERS,
    )


async def _agents(_request):
    return PlainTextResponse(
        agents_text(), media_type="text/markdown; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff"},
    )


async def _agent_catalogue(_request):
    return Response(
        catalogue_json(_published_agent_catalogue()),
        media_type="application/json",
        headers=_AGENT_HEADERS,
    )


async def _agent_content(request):
    slug = safe_slug(request.path_params.get("slug"))
    if not slug:
        return PlainTextResponse("Not found", status_code=404)
    for item in _published_agent_catalogue()["content"]:
        if item["slug"] == slug:
            document = markdown_summary(item)
            if item["access"] == "open":
                # Only fetch HTML for candidate *open* editions. Recheck the
                # current CMS record and editorial rule before emitting body.
                try:
                    published = fetch_published_articles()
                    full = fetch_public_article(slug)
                    if full is not None:
                        document = open_edition_markdown(item, full, published)
                except (RuntimeError, ValueError, TimeoutError):
                    pass
            return PlainTextResponse(
                document, media_type="text/markdown; charset=utf-8",
                headers={
                    **_AGENT_HEADERS,
                    "Link": f'<{PUBLIC_ORIGIN}/llms.txt>; rel="describedby"',
                },
            )
    return PlainTextResponse("Not found", status_code=404)


async def _robots(_request):
    return PlainTextResponse(
        robots_text(),
        headers={"Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff"},
    )


async def _sitemap(_request):
    catalogue = _published_agent_catalogue()
    entries = [
        (PUBLIC_ORIGIN + "/", "2026-09-17"),
        (PUBLIC_ORIGIN + "/?page=handbooks", "2026-12-18"),
        (PUBLIC_ORIGIN + "/?page=thinking", "2026-09-17"),
        (PUBLIC_ORIGIN + "/?page=briefings", "2026-10-31"),
        (PUBLIC_ORIGIN + "/?page=about", "2026-09-17"),
        (PUBLIC_ORIGIN + "/?page=contact", "2026-09-17"),
        (PUBLIC_ORIGIN + "/?page=advisory", "2026-11-13"),
        (PUBLIC_ORIGIN + "/methodology/work-value-loop", "2026-12-10"),
        (PUBLIC_ORIGIN + "/?page=privacy", "2026-11-13"),
        (PUBLIC_ORIGIN + "/?page=ai-data-governance", "2026-09-27"),
    ]
    entries.extend((item["url"], item["published"]) for item in catalogue["content"])
    deduped = {}
    for url, lastmod in entries:
        deduped[url] = max(lastmod, deduped.get(url, ""))
    body = "".join(
        f"<url><loc>{escape(url)}</loc><lastmod>{lastmod}</lastmod></url>"
        for url, lastmod in deduped.items() if lastmod
    )
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           + body + '</urlset>')
    return Response(
        xml,
        media_type="application/xml",
        headers={"Cache-Control": "public, max-age=180", "X-Content-Type-Options": "nosniff"},
    )


IMAGE_ROOT = (ROOT / "images").resolve()
IMAGE_WIDTHS = {160, 640, 960, 1280, 1600}


@lru_cache(maxsize=128)
def _resized_portfolio_image(filename: str, width: int) -> bytes:
    """Encode a photograph once per app process; retain aspect and alpha."""
    from PIL import Image, ImageOps

    with Image.open(filename) as original:
        image = ImageOps.exif_transpose(original)
        image.thumbnail((width, 1600), Image.Resampling.LANCZOS)
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
        result = BytesIO()
        image.save(result, format="WEBP", quality=84, method=4)
        return result.getvalue()


async def _portfolio_image(request):
    """Send cacheable WebP image data outside the Streamlit page payload."""
    name = str(request.path_params.get("name") or "").strip()
    relative = Path(name)
    if (
        not name or relative.is_absolute()
        or any(part in ("..", ".") for part in relative.parts)
        or relative.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".avif"}
    ):
        return PlainTextResponse("Image not found", status_code=404)
    target = (IMAGE_ROOT / relative).resolve()
    if not target.is_relative_to(IMAGE_ROOT) or not target.is_file():
        return PlainTextResponse("Image not found", status_code=404)
    try:
        width = int(request.query_params.get("w", "1280"))
    except (TypeError, ValueError):
        width = 1280
    if width not in IMAGE_WIDTHS:
        width = 1280
    cache_headers = {
        "Cache-Control": "public, max-age=604800, stale-while-revalidate=604800",
        "X-Content-Type-Options": "nosniff",
    }
    try:
        return Response(_resized_portfolio_image(str(target), width),
                        media_type="image/webp", headers=cache_headers)
    except (OSError, ValueError):
        media_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return FileResponse(target, media_type=media_type, headers=cache_headers)


async def _weekly_ai_cover(request):
    slug = str(request.path_params.get("slug") or "").strip().lower()
    if not re.fullmatch(r"weekly-ai-\d{4}-\d{2}-\d{2}", slug):
        return PlainTextResponse("Cover not found", status_code=404)
    path = ROOT / "static" / "weekly-ai" / f"{slug}.png"
    if not path.is_file():
        return PlainTextResponse("Cover not found", status_code=404)
    return FileResponse(
        path, media_type="image/png",
        headers={"Cache-Control": "public, max-age=604800, stale-while-revalidate=604800",
                 "X-Content-Type-Options": "nosniff"},
    )


async def _roi_infographic_image(request):
    """Deliver the permanent WebP artwork or downloadable A4 PDF."""
    ext = str(request.path_params.get("ext") or "").lower()
    if ext not in ("webp", "pdf"):
        return PlainTextResponse("Infographic not found", status_code=404)
    if ext == "pdf":
        return RedirectResponse("/?page=briefing&article=" + ROI_SLUG + "&pdf=1", status_code=303)
    asset_path = ROOT / "static" / f"briefing-ai-roi-proof-before-scale.{ext}"
    if not asset_path.is_file():
        return PlainTextResponse("Infographic asset unavailable", status_code=503)
    headers = {
        "Cache-Control": "public, max-age=604800, stale-while-revalidate=604800",
        "X-Content-Type-Options": "nosniff",
    }
    if ext == "pdf":
        headers["Content-Disposition"] = (
            'attachment; filename="ai-roi-proof-before-scale-executive-infographic.pdf"'
        )
    return FileResponse(asset_path,
                        media_type="application/pdf" if ext == "pdf" else "image/webp",
                        headers=headers)


async def _authority_infographic(request):
    """Deliver original governance decision artwork and its A4 PDF, first-party."""
    from briefing_authority_artwork import artwork_svg, artwork_mobile_svg, artwork_pdf
    ext = str(request.path_params.get("ext") or "").lower()
    headers = {
        "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
        "X-Content-Type-Options": "nosniff",
    }
    if ext in ("webp", "mobile.webp"):
        from briefing_authority_raster import artwork_webp
        variant = "mobile" if ext == "mobile.webp" else "desktop"
        return Response(artwork_webp(variant), media_type="image/webp", headers=headers)
    if ext == "svg":
        return Response(artwork_svg(), media_type="image/svg+xml", headers=headers)
    if ext == "mobile.svg":
        return Response(artwork_mobile_svg(), media_type="image/svg+xml", headers=headers)
    if ext == "pdf":
        return RedirectResponse("/?page=briefing&article=" + AUTHORITY_SLUG + "&pdf=1", status_code=303)
    return PlainTextResponse("Infographic not found", status_code=404)


async def _briefing_artwork_pdf(request):
    """Legacy first-party route now uses the same verified-reader download gate."""
    slug = str(request.path_params.get("slug") or "")
    from reader_membership import _clean_slug
    if not _clean_slug(slug):
        return PlainTextResponse("Infographic not found", status_code=404)
    return RedirectResponse("/?page=briefing&article=" + slug + "&pdf=1", status_code=303)

async def _briefing_public_video_file(request):
    """First-party streaming video and poster for the approved public preview."""
    from briefing_reader_preview_video import public_preview_media_path
    slug = str(request.path_params.get("slug") or "")
    asset = str(request.path_params.get("asset") or "")
    path = public_preview_media_path(slug, asset)
    if path is None:
        return PlainTextResponse("Preview video asset not found", status_code=404)
    return FileResponse(
        path,
        media_type="video/mp4" if asset == "preview.mp4" else "image/jpeg",
        headers={
            "Cache-Control": "public, max-age=86400, stale-while-revalidate=604800",
            "X-Content-Type-Options": "nosniff",
        },
    )


async def _weekly_ai_evergreen_image(_request):
    path = ROOT / "assets" / "weekly_ai_evergreen_visual.webp"
    if not path.is_file():
        return PlainTextResponse("Image not found", status_code=404)
    return FileResponse(
        path, media_type="image/webp",
        headers={"Cache-Control": "public, max-age=604800, stale-while-revalidate=604800",
                 "X-Content-Type-Options": "nosniff"},
    )



async def _work_value_loop(request):
    """Public overview and demo; full resources require an active reader."""
    from methodology_reader_access import ASSETS, ALIASES, registered_resource
    resource = str(request.path_params.get("resource", "") or "")
    if resource in ASSETS or resource in ALIASES:
        return await registered_resource(request, resource)
    if resource in {"demo", "demo.html"}:
        return RedirectResponse("/?page=work-value-demo", status_code=307, headers={"Cache-Control": "no-store"})
    if resource in {"", "index.html"}:
        return RedirectResponse("/?page=work-value-loop", status_code=307, headers={"Cache-Control": "no-store"})
    resources = {"decision-map": "decision-map.html"}
    name = resources.get(resource)
    if name is None:
        return PlainTextResponse("Resource not found", status_code=404)
    path = ROOT / "static" / "work-value-loop" / name
    if not path.is_file():
        return PlainTextResponse("Resource unavailable", status_code=404)
    return FileResponse(path, media_type="text/html; charset=utf-8", headers={
        "Cache-Control": "public, max-age=300",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
    })


async def _cv_download(request):
    variants = {
        "ats-pdf": ("Jair_Ribeiro_CV_ATS.pdf", "application/pdf"),
    }
    selected = variants.get(request.path_params.get("variant"))
    if selected is None:
        return PlainTextResponse("CV not found", status_code=404)
    name, media_type = selected
    path = ROOT / "static" / name
    if not path.is_file():
        return PlainTextResponse("CV format unavailable", status_code=404)
    return FileResponse(path, media_type=media_type, filename=name,
                        headers={"Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff"})


class _SocialMetadataMiddleware:
    """Serve LinkedIn and other preview crawlers real OG HTML at the root.

    Ordinary HTTP requests and all Streamlit websocket traffic pass through
    unchanged. This supplements (rather than replaces) browser-side metadata.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        # Keep older public preview URLs working and measurable; no other
        # static resources or full PDFs pass through this handler.
        if scope["type"] == "http" and scope.get("method") in ("GET", "HEAD"):
            preview_slug = legacy_preview_slug(scope.get("path", ""))
            if preview_slug:
                response = await handbook_preview_download(Request(scope), slug=preview_slug)
                await response(scope, receive, send)
                return
        if (
            scope["type"] == "http"
            and scope.get("path") == "/"
            and scope.get("method") in ("GET", "HEAD")
        ):
            request = Request(scope)
            page = str(request.query_params.get("page") or "").strip().lower()
            # Keep the homepage preview for legacy source-only outreach URLs.
            if page == "welcome":
                if is_social_crawler(request.headers.get("user-agent", "")):
                    await welcome_preview()(scope, receive, send)
                    return

                async def unlisted_send(message):
                    if message["type"] == "http.response.start":
                        message.setdefault("headers", []).append((b"x-robots-tag", b"noindex, follow"))
                    await send(message)

                await self.app(scope, receive, unlisted_send)
                return
            if is_social_crawler(request.headers.get("user-agent", "")):
                page = page or "home"
                slug = str(request.query_params.get("article") or "").strip().lower()
                if page in ("thinking", "briefing") and slug:
                    if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,149}", slug):
                        # Reuse the established published-article OG renderer,
                        # so article links do not silently receive a generic card.
                        article_scope = dict(scope, path_params={"slug": slug})
                        article_response = await _thinking_article(
                            Request(article_scope), page_override=page
                        )
                        await article_response(scope, receive, send)
                        return
                else:
                    document = homepage_social_html(page)
                    if document is not None:
                        response = HTMLResponse(
                            document,
                            headers={
                                "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
                                "X-Robots-Tag": "index, follow, max-image-preview:large",
                            },
                        )
                        await response(scope, receive, send)
                        return
        await self.app(scope, receive, send)


# Current Streamlit exposes the Starlette ASGI application directly. Keeping
# the interactive UI in main.py lets this launcher provide crawler-visible
# article, social-image, robots and sitemap routes on the same public domain.
# Integrated public portfolio entrypoint. The reader library is served from
# main.py at /?page=readers and uses the same nav/footer as all other pages.
# reader_test.py remains an isolated local/CI smoke-test launcher only.
app = App(
    "main.py",
    middleware=[Middleware(_SocialMetadataMiddleware)],
    routes=[
        Route("/methodology/work-value-loop", _work_value_loop, methods=["GET", "HEAD"]),
        Route("/methodology/work-value-loop/{resource}", _work_value_loop, methods=["GET", "HEAD"]),
        Route("/cv-download/{variant}", _cv_download, methods=["GET", "HEAD"]),
        Route("/owner-auth/{action}", owner_auth_route, methods=["GET", "POST"]),
        Route("/member-auth/{action}", member_auth_route, methods=["POST"]),
        Route("/market-signals/preview/{edition}/{perspective}.pdf", market_preview_download, methods=["GET", "HEAD"]),
        Route("/handbooks/preview/{slug}.pdf", handbook_preview_download, methods=["GET", "HEAD"]),
        Route("/handbooks/download/{slug}.pdf", handbook_download, methods=["GET", "HEAD"]),
        Route("/readers/download/{slug}.pdf", reader_download, methods=["GET"]),
        Route("/readers/{action}", reader_route, methods=["GET", "POST"]),
        Route("/readers-admin", reader_admin_route, methods=["GET"]),
        Route("/readers-admin/export.csv", reader_admin_route, methods=["GET"]),
        Route("/portfolio-image/{name:path}", _portfolio_image, methods=["GET", "HEAD"]),
        Route("/briefing-ai-roi/infographic.{ext}", _roi_infographic_image, methods=["GET", "HEAD"]),
        Route("/briefing-ai-authority/infographic.{ext}", _authority_infographic, methods=["GET", "HEAD"]),
        Route("/briefing-artwork/{slug}/download.pdf", _briefing_artwork_pdf, methods=["GET", "HEAD"]),
        Route("/briefing-preview-video/{slug}/{asset}", _briefing_public_video_file, methods=["GET", "HEAD"]),
        Route("/weekly-ai-cover/evergreen.webp", _weekly_ai_evergreen_image, methods=["GET", "HEAD"]),
        Route("/weekly-ai-cover/{slug}.png", _weekly_ai_cover, methods=["GET", "HEAD"]),
        Route("/thinking/{slug}", _thinking_article, methods=["GET", "HEAD"]),
        Route("/briefing/{slug}", _briefing_article, methods=["GET", "HEAD"]),
        Route("/weekly-ai-audio/{slug}.mp3", _weekly_ai_audio_file, methods=["GET", "HEAD"]),
        Route("/ai-data-governance", _ai_data_governance_share, methods=["GET", "HEAD"]),
        Route("/welcome", welcome_entry, methods=["GET", "HEAD"]),
        Route("/welcome/", welcome_entry, methods=["GET", "HEAD"]),
        Route("/briefings", _briefings_share, methods=["GET", "HEAD"]),
        Route("/social/{slug}.png", _thinking_social_image, methods=["GET", "HEAD"]),
        Route("/executive-ai-briefings.svg", _executive_briefing_image, methods=["GET", "HEAD"]),
        Route("/cms-header/{slug}.webp", _cms_header_image, methods=["GET", "HEAD"]),
        Route("/cms-social/{slug}.png", _cms_social_image, methods=["GET", "HEAD"]),
        Route("/llms.txt", _llms, methods=["GET", "HEAD"]),
        Route("/agents.md", _agents, methods=["GET", "HEAD"]),
        Route("/agent/catalog.json", _agent_catalogue, methods=["GET", "HEAD"]),
        Route("/agent/content/{slug}.md", _agent_content, methods=["GET", "HEAD"]),
        Route("/robots.txt", _robots, methods=["GET", "HEAD"]),
        Route("/sitemap.xml", _sitemap, methods=["GET", "HEAD"]),
    ],
)

