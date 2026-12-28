"""Public excerpts only. Full reports remain in the authenticated Advisory reader."""
from pathlib import Path

PREVIEW_BASE = "https://jairribeiro-ai.streamlit.app/~/+/market-signals/preview"
PREVIEW_DIR = Path(__file__).resolve().parents[1] / "data" / "market_signals_previews"
# Keep request paths separate from disk paths. No generic report or archive lookup.
PREVIEWS = {
    ("2026-12-28", "executive"): "2026-12-28/executive-preview.pdf",
    ("2026-12-28", "jobseeker"): "2026-12-28/jobseeker-preview.pdf",
}


def preview_href(edition: str, perspective: str) -> str:
    if (edition, perspective) not in PREVIEWS:
        return ""
    return f"{PREVIEW_BASE}/{edition}/{perspective}.pdf"


async def market_preview_download(request):
    from starlette.responses import FileResponse, PlainTextResponse

    edition = request.path_params["edition"]
    perspective = request.path_params["perspective"]
    relative = PREVIEWS.get((edition, perspective))
    if not relative or not (PREVIEW_DIR / relative).is_file():
        return PlainTextResponse("Preview not found", status_code=404)
    from starlette.background import BackgroundTask
    from handbook_preview_delivery import countable_preview_request
    from advisory_analytics import record_activity

    return FileResponse(
        background=BackgroundTask(record_activity, "preview", "market-" + perspective)
        if countable_preview_request(request) else None,
        path=PREVIEW_DIR / relative, media_type="application/pdf",
        filename=f"Market-Signals-{edition}-{perspective.title()}-Preview.pdf",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )
