"""Public Advisory discovery on the main Thinking page."""
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from advisory_service_visibility import PAGE_SERVICES, SERVICE_LABELS, service_visibility
from market_signals_publications import publication_catalogue
from page_public_services import advisory_traffic_order


ROOT = Path(__file__).resolve().parents[1]
STOCKHOLM = ZoneInfo("Europe/Stockholm")
MARKET = "advisory-market-signals"
# Public launches predating the rolling release feed, or missing from it.
# Later page releases and approved editions automatically supersede these.
LAUNCHES = {
    "work-value-loop": "2026-12-10T11:12:23Z",
    "advisory-decision": "2026-11-15T07:15:09Z",
    "advisory-leadership": "2026-11-15T15:47:34Z",
    "advisory-scorecard": "2026-11-14T17:23:32Z",
    "advisory-rollout": "2026-11-14T21:21:20+01:00",
    "advisory-renewal": "2026-11-16T19:19:23+01:00",
    MARKET: "2026-11-17T09:47:15+01:00",
}


# Reuse local editorial images. Only primary landing pages belong here,
# never a member workspace, an assessment step or a direct PDF download.
SERVICES = {
    "work-value-loop": (
        "briefing-artwork/before-funding-an-ai-pilot-compare-three-ways-to-do-the-work/cover.webp", "",
        "Choose a process that slows your team down. Compare what you could change in the way people work with what AI could add.",
    ),
    "advisory-decision": (
        "briefing-artwork/who-owns-the-return-on-ai-investment/mobile.webp", "Is it worth funding?",
        "Weigh the evidence for funding an AI proposal and see what a pilot still needs to prove.",
    ),
    "advisory-rollout": (
        "briefing-artwork/scaling-ai-across-the-enterprise-reuse-and-change/desktop.webp", "Ready to expand?",
        "Find out what other teams need to repeat the results of a successful pilot.",
    ),
    "advisory-scorecard": (
        "briefing-artwork/too-many-ai-opportunities-too-little-capacity/desktop.webp", "What comes first?",
        "Compare competing proposals when your team has the capacity to take on only a few.",
    ),
    "advisory-leadership": (
        "briefing-artwork/emotional-intelligence-ai-leadership-adoption/desktop.webp", "Who takes the lead?",
        "Work through a difficult AI decision together and agree on who takes responsibility.",
    ),
    "advisory-renewal": (
        "briefing-artwork/would-you-fund-the-same-ai-initiatives-today/desktop.webp", "Still worth the cost?",
        "Consider what an existing initiative has delivered and where its next round of funding could do more.",
    ),
    "advisory-market-signals": (
        "", "Where is demand growing?",
        "See what Sweden’s AI and data job market means for your hiring plans or your next role.",
    ),
}

ADVISORY_COLLECTION_CSS = """<style>
#thinking-advisory .ta-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
#thinking-advisory .ta-card{display:flex;flex-direction:column;background:#fff;color:#132236;border:1px solid #16233426;text-decoration:none!important;min-width:0}
#thinking-advisory .ta-card:is(:hover,:focus-visible){border-color:#ad512e;box-shadow:0 6px 18px #12203112}
#thinking-advisory .ta-card:focus-visible{outline:2px solid #ad512e;outline-offset:3px}
#thinking-advisory .ta-preview{display:grid;grid-template-columns:1fr 32%;align-items:center;gap:6%;padding:5% 7%;background:linear-gradient(115deg,#112339,#28475a);color:#fff}
#thinking-advisory .ta-card:nth-child(3n) .ta-preview{background:linear-gradient(115deg,#113339,#275b5b)}
#thinking-advisory .ta-card:nth-child(3n+1) .ta-preview{background:linear-gradient(115deg,#202a3c,#464c65)}
#thinking-advisory .ta-preview span{font:500 clamp(20px,2.1vw,30px)/1.13 Georgia,serif;text-wrap:balance}
#thinking-advisory .ta-preview span:before{content:"";display:block;width:32px;height:2px;background:#edac79;margin-bottom:12px}
#thinking-advisory .ta-preview img{display:block;width:100%;height:auto;aspect-ratio:210/297;object-fit:contain;background:white;box-shadow:0 6px 12px #0004;transform:rotate(3deg)}
#thinking-advisory .ta-copy{display:flex;flex-direction:column;flex:1;padding:20px;gap:10px;justify-content:center;min-width:0}
#thinking-advisory h3{margin:0;color:inherit;font:500 clamp(21px,2vw,26px)/1.16 Georgia,serif;overflow-wrap:anywhere}
#thinking-advisory .ta-copy p{color:#495668;font-size:15px;line-height:1.55;margin:0}
#thinking-advisory .ta-more{font-size:13px;font-weight:700;color:#9b421e;margin-top:auto}
#thinking-advisory .ta-featured{grid-column:1/-1;display:grid;grid-template-columns:38% 1fr;background:#101d31;color:#fff}
#thinking-advisory .ta-card > img{display:block;width:100%;height:auto;aspect-ratio:2/1;object-fit:cover}
#thinking-advisory .ta-featured > img{height:100%}
#thinking-advisory .ta-featured .ta-preview{grid-template-columns:1fr 30%;padding:5% 8%}
#thinking-advisory .ta-featured .ta-preview span{font-size:clamp(20px,2.1vw,30px)}
#thinking-advisory .ta-release{font:700 11px/1.4 Arial,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:#ffbd8b}
#thinking-advisory .ta-featured h3{font-size:clamp(25px,3vw,34px)}
#thinking-advisory .ta-featured p{color:#e0e6ee;max-width:52ch}
#thinking-advisory .ta-featured .ta-more{margin-top:3px;color:#ffbd8b}
@media(max-width:950px){#thinking-advisory .ta-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
@media(max-width:640px){
#thinking-advisory .ta-grid{grid-template-columns:minmax(0,1fr);gap:12px}
#thinking-advisory .ta-featured{display:flex}
#thinking-advisory .ta-featured > img{height:auto}
#thinking-advisory .ta-featured .ta-preview{display:grid}
#thinking-advisory .ta-featured .ta-preview span{display:block}
#thinking-advisory .ta-card:not(.ta-featured) > img{aspect-ratio:1/1}
#thinking-advisory .ta-card:not(.ta-featured){display:grid;grid-template-columns:30% minmax(0,1fr);align-items:start}
#thinking-advisory .ta-preview{display:block;padding:13%}
#thinking-advisory .ta-preview span{display:none}
#thinking-advisory .ta-copy{padding:14px;gap:7px}
#thinking-advisory .ta-copy p{font-size:14px}
}
</style>"""


def _releases():
    """Read published routes, never file modification times or view counts."""
    try:
        feed = json.loads((ROOT / "data/portfolio_release_feed.json").read_text("utf-8"))
        rows = feed.get("items", [])
        return rows if isinstance(rows, list) else []
    except (OSError, ValueError, AttributeError):
        return []


def _latest(visible, now):
    dates = {}

    def record(page, stamp):
        if page not in visible:
            return
        try:
            when = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
        except ValueError:
            return
        if when.tzinfo is None:
            when = when.replace(tzinfo=STOCKHOLM)
        if when <= now and (page not in dates or when > dates[page]):
            dates[page] = when

    for page, launch in LAUNCHES.items():
        record(page, launch)
    for row in _releases():
        if not isinstance(row, dict) or row.get("status", "published") != "published":
            continue
        if str(row.get("key", "")).startswith(("page:", "editorial:")):
            page = str(row.get("href", "")).partition("&")[0].partition("#")[0]
            if page.startswith("?page="):
                record(page[6:], row.get("date"))

    edition = None
    if MARKET in visible:
        try:
            today = now.astimezone(STOCKHOLM).date().isoformat()
            edition = max(
                (item for item in publication_catalogue()
                 if item.get("status") == "published" and item["published_on"] <= today),
                key=lambda item: item["published_on"], default=None,
            )
        except (OSError, ValueError, KeyError, TypeError):
            edition = None
        if edition:
            record(MARKET, edition["published_on"])
    featured = max(dates, key=dates.get) if dates else next(iter(visible))
    return featured, dates.get(featured), edition


def advisory_collection() -> str:
    try:
        enabled = service_visibility()
    except (RuntimeError, ValueError, OSError):
        # The public Studio and Advisory overview are always available.
        enabled = {}

    visible = [page for page in SERVICES
               if page == "work-value-loop" or enabled.get(PAGE_SERVICES[page])]
    featured, released, edition = _latest(visible, datetime.now(timezone.utc))
    cards = {}
    for page in visible:
        image, question, summary = SERVICES[page]
        studio = page == "work-value-loop"
        title = "AI Decision Studio" if studio else SERVICE_LABELS[PAGE_SERVICES[page]]
        if page == MARKET and edition:
            previews = edition["perspectives"]["executive"].get("preview_files") or []
            if not previews and edition.get("perspectives", {}).get("jobseeker"):
                previews = edition["perspectives"]["jobseeker"].get("preview_files") or []
            if previews:
                image = previews[0]["path"].removeprefix("static/")
                question = previews[0].get("heading") or question
        thumbnail = (
            f'<img src="app/static/{escape(image)}" alt="" loading="lazy" decoding="async">'
            if image else ""
        )
        if not studio:
            thumbnail = (
                '<div class="ta-preview" aria-hidden="true">'
                f'<span>{escape(question)}</span>{thumbnail}</div>'
            )
        highlight = page == featured
        if highlight and page == MARKET and edition:
            summary = edition.get("title") or summary
        label = ""
        if highlight and released:
            month = released.astimezone(STOCKHOLM).strftime("%B %Y")
            label = f'<span class="ta-release">Latest release · {month}</span>'
        cards[page] = (
            f'<a class="ta-card{" ta-featured" if highlight else ""}" href="?page={page}" target="_self" '
            f'data-hq-event="thinking_{page.replace("-", "_")}_open">'
            f'{thumbnail}'
            f'<div class="ta-copy">{label}<h3>{escape(title)}</h3><p>{escape(summary)}</p>'
            '<span class="ta-more">Explore <span aria-hidden="true">→</span></span></div></a>'
        )
    order = advisory_traffic_order() if len(cards) > 1 else ()
    grid = cards[featured] + "".join(
        cards[page] for page in order if page in cards and page != featured
    )
    return (
        '<section class="section paper thinking-collection thinking-collection--advisory" '
        'id="thinking-advisory" data-analytics-section="thinking-advisory">'
        '<div class="container"><div class="head"><div><p class="eyebrow">Advisory</p>'
        '<h2>Which AI decision are you facing?</h2></div>'
        '<p>Start with a question from your own team. Explore where to invest, when to expand '
        'a pilot or how to rethink work that takes too long.</p></div>'
        f'<div class="ta-grid">{grid}</div>'
        '<a class="thinking-catalog-other-link" href="?page=advisory" target="_self" '
        'data-hq-event="thinking_advisory_overview">Explore all Advisory services →</a>'
        '</div></section>'
    )
