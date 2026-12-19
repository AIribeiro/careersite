"""Executive Handbook collection on the main Thinking landing page."""
from html import escape

# Keep the three published volumes in the same oldest-first order as the library.
# New volumes belong here only once they are released.
VOLUMES = (
    ("01", "Manufacturing & Automotive", "handbook-1.jpg", "manufacturing",
     "Take an AI proposal from the factory floor to a funding decision.", "48"),
    ("02", "Retail & Consumer Business", "retail-1.jpg", "retail",
     "Test what AI adds to margin after discounts, returns and operating costs.", "61"),
    ("03", "Banking, Finance & Insurance", "finance-1.jpg?v=2", "finance",
     "Set decision limits, test costs and examine how to handle customer challenges.", "35"),
)

HANDBOOK_COLLECTION_CSS = """<style>
.site #thinking-handbooks .handbook-catalog-grid{
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px
}
.site #thinking-handbooks .handbook-catalog-grid .recent-card{
  min-width:0;display:flex;flex-direction:column;overflow:hidden
}
.site #thinking-handbooks .handbook-cover{
  display:grid;place-items:center;aspect-ratio:16/10;overflow:hidden;
  background:#132c3b;margin:0 0 18px
}
.site #thinking-handbooks .handbook-cover img{
  display:block;width:100%;height:100%;max-height:100%;object-fit:contain;min-height:0
}
.site #thinking-handbooks .read{margin-top:auto;padding-top:12px}
@media(max-width:760px){
  .site #thinking-handbooks .handbook-catalog-grid{grid-template-columns:1fr}
  .site #thinking-handbooks .handbook-cover{aspect-ratio:16/9}
}
</style>"""


def handbook_collection() -> str:
    cards = []
    for number, title, cover, anchor, description, pages in VOLUMES:
        href = f"?page=handbooks#handbook-{anchor}"
        cards.append(
            f'<a class="recent-card" href="{href}" target="_self" '
            f'data-hq-event="thinking_handbook_{anchor}_open">'
            f'<div class="handbook-cover"><img src="app/static/{cover}" '
            f'alt="{escape(title, quote=True)} handbook cover" width="864" height="1221" '
            'loading="lazy" decoding="async"></div>'
            f'<div class="kicker">Volume {number} · 2027 edition</div>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            f'<div class="read">{pages} pages · Free PDF · Explore →</div></a>'
        )
    return (
        '<section class="section white cms-latest thinking-collection thinking-collection--handbooks" '
        'id="thinking-handbooks" data-analytics-section="thinking-executive-handbooks">'
        '<div class="container"><div class="head"><div>'
        '<p class="eyebrow">Executive Handbooks</p><h2>The State of AI in Sweden</h2></div>'
        '<p>Sector-by-sector research, practical decision worksheets and evidence for leaders '
        'making choices about AI in 2027. Free to read and download without registration.</p></div>'
        '<div class="handbook-catalog-grid">' + "".join(cards) + '</div>'
        '<a class="thinking-catalog-other-link" href="?page=handbooks" target="_self" '
        'data-hq-event="thinking_handbooks_library_open">Explore all Executive Handbooks →</a>'
        '</div></section>'
    )
