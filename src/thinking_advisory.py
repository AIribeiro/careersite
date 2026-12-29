"""Public Advisory discovery on the main Thinking page."""
from html import escape

from advisory_service_visibility import PAGE_SERVICES, SERVICE_LABELS, service_visibility
from page_public_services import _ordered_advisory_cards


# Reuse local editorial images. Only primary landing pages belong here,
# never a member workspace, an assessment step or a direct PDF download.
SERVICES = {
    "work-value-loop": (
        "briefing-artwork/before-funding-an-ai-pilot-compare-three-ways-to-do-the-work/cover.webp", "",
        "Choose a process that slows your team down. Compare what you could change in the way people work with what AI could add.",
    ),
    "advisory-decision": (
        "briefing-artwork/who-owns-the-return-on-ai-investment/desktop.webp", "Is it worth funding?",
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
        "market-signals/previews/december-2026/executive-page-4.png", "Who’s hiring in Sweden?",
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
#thinking-advisory .ta-studio{grid-column:1/-1;display:grid;grid-template-columns:38% 1fr;background:#101d31;color:#fff}
#thinking-advisory .ta-studio img{display:block;width:100%;height:100%;aspect-ratio:2/1;object-fit:cover}
#thinking-advisory .ta-studio h3{font-size:clamp(25px,3vw,34px)}
#thinking-advisory .ta-studio p{color:#e0e6ee;max-width:52ch}
#thinking-advisory .ta-studio .ta-more{margin-top:3px;color:#ffbd8b}
@media(max-width:950px){#thinking-advisory .ta-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
@media(max-width:640px){
#thinking-advisory .ta-grid{grid-template-columns:minmax(0,1fr);gap:12px}
#thinking-advisory .ta-studio{display:flex}
#thinking-advisory .ta-studio img{height:auto}
#thinking-advisory .ta-card:not(.ta-studio){display:grid;grid-template-columns:30% minmax(0,1fr);align-items:start}
#thinking-advisory .ta-preview{display:block;padding:13%}
#thinking-advisory .ta-preview span{display:none}
#thinking-advisory .ta-copy{padding:14px;gap:7px}
#thinking-advisory .ta-copy p{font-size:14px}
}
</style>"""


def advisory_collection() -> str:
    try:
        enabled = service_visibility()
    except (RuntimeError, ValueError, OSError):
        # The public Studio and Advisory overview are always available.
        enabled = {}

    cards = {}
    for page, (image, question, summary) in SERVICES.items():
        studio = page == "work-value-loop"
        if not studio and not enabled.get(PAGE_SERVICES[page]):
            continue
        title = "AI Decision Studio" if studio else SERVICE_LABELS[PAGE_SERVICES[page]]
        thumbnail = f'<img src="app/static/{image}" alt="" loading="lazy" decoding="async">'
        if not studio:
            thumbnail = (
                '<div class="ta-preview" aria-hidden="true">'
                f'<span>{escape(question)}</span>{thumbnail}</div>'
            )
        cards[page] = (
            f'<a class="ta-card{" ta-studio" if studio else ""}" href="?page={page}" target="_self" '
            f'data-hq-event="thinking_{page.replace("-", "_")}_open">'
            f'{thumbnail}'
            f'<div class="ta-copy"><h3>{escape(title)}</h3><p>{escape(summary)}</p>'
            '<span class="ta-more">Explore <span aria-hidden="true">→</span></span></div></a>'
        )
    grid = _ordered_advisory_cards(cards) if len(cards) > 1 else cards["work-value-loop"]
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
