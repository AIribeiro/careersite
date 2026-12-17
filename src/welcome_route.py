"""Public but unlisted entry point for professional introductions."""
from urllib.parse import urlencode

from starlette.responses import HTMLResponse, RedirectResponse

from site_social_http import homepage_social_html, is_social_crawler


def welcome_preview():
    return HTMLResponse(homepage_social_html("welcome"), headers={
        "Cache-Control": "public, max-age=300",
        "X-Robots-Tag": "noindex, follow",
    })


async def welcome_entry(request):
    if is_social_crawler(request.headers.get("user-agent", "")):
        return welcome_preview()

    # Stay in the same embedded application, including Streamlit Cloud's
    # path prefix. Never re-embed the domain's outer forwarding frame.
    root = "../" if request.url.path.endswith("/") else "./"
    params = {"page": "welcome"}
    for key in ("embed", "source", "src", "utm_source", "utm_medium", "utm_campaign", "utm_content"):
        value = request.query_params.get(key, "").strip()
        if value:
            params[key] = value[:150]
    if not any(key in params for key in ("source", "src", "utm_source")):
        params["source"] = "outreach"
    return RedirectResponse(root + "?" + urlencode(params), status_code=302, headers={
        "Cache-Control": "no-store",
        "X-Robots-Tag": "noindex, follow",
    })
