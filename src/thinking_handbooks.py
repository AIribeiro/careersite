"""Executive Handbook collection on the main Thinking landing page."""
from html import escape

# Keep the published volumes in the same oldest-first order as the library.
# New volumes belong here only once they are released.
VOLUMES = (
    ("01", "Manufacturing & Automotive", "handbook-1.jpg?v=20261219b", "manufacturing",
     "What would convince you to take an AI pilot from one factory to the next?", "48"),
    ("02", "Retail & Consumer Business", "retail-1.jpg?v=20261219b", "retail",
     "How does a better forecast change what shoppers find on the shelf?", "29"),
    ("03", "Banking, Finance & Insurance", "finance-dec2026-1.jpg?v=20261219b", "finance",
     "Where could banks and insurers be relying on the same models and suppliers?", "41"),
    ("04", "Professional & Business Services", "services-dec2026-1.jpg?v=20261219b", "services",
     "When AI speeds up a first draft, who gains from the time saved?", "57"),
    ("05", "Public Services & Healthcare", "public-services-dec2026-1.jpg?v=20261219b", "public-services",
     "Does less paperwork mean a resident gets a call back sooner?", "39"),
)

HANDBOOK_COLLECTION_CSS = """<style>
.site #thinking-handbooks .handbook-catalog-grid{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px
}
.site #thinking-handbooks .handbook-catalog-grid .recent-card{
  min-width:0;display:grid;grid-template-columns:clamp(110px,13vw,150px) minmax(0,1fr);
  grid-template-rows:auto auto 1fr auto;column-gap:18px;row-gap:5px;
  align-items:start;padding:16px;overflow:hidden;align-content:center
}
/* The full A4 cover is the object, rather than artwork inside a coloured banner.
   A slim spine/page block and soft contact shadow mirror the library cover. */
.site #thinking-handbooks .handbook-cover{
  display:flex;align-items:center;justify-content:center;position:relative;
  grid-column:1;grid-row:1 / 5;align-self:center;min-width:0;box-sizing:border-box;
  padding:8px 8px 14px;margin:0;overflow:visible;
  background:transparent
}
.site #thinking-handbooks .handbook-book{
  position:relative;display:block;width:100%;max-width:132px;aspect-ratio:864/1221;
  transform:rotate(2.5deg);transform-origin:50% 70%;
  border:1px solid rgba(24,56,63,.32);
  box-shadow:-3px 3px 0 #f6f1e7,-5px 5px 0 #d9ded6,-7px 7px 0 #89968f,
    2px 18px 26px -8px rgba(17,34,40,.34),0 5px 11px -4px rgba(17,34,40,.23);
  transition:transform .22s ease,box-shadow .22s ease
}
.site #thinking-handbooks .handbook-book::after{
  content:"";position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(90deg,rgba(0,0,0,.19),rgba(255,255,255,.13) 1.6%,transparent 4%);
}
.site #thinking-handbooks .handbook-book img{
  display:block;width:100%;height:100%;aspect-ratio:864/1221;
  object-fit:contain;object-position:center;background:#132c3b
}
.site #thinking-handbooks .recent-card:hover .handbook-book,
.site #thinking-handbooks .recent-card:focus-visible .handbook-book{
  transform:translateY(-3px) rotate(1deg);
  box-shadow:-3px 3px 0 #f6f1e7,-5px 5px 0 #d9ded6,-7px 7px 0 #89968f,
    3px 22px 30px -8px rgba(17,34,40,.39),0 5px 11px -4px rgba(17,34,40,.23)
}
@media(prefers-reduced-motion:reduce){
  .site #thinking-handbooks .handbook-book{transition:none}
}
.site #thinking-handbooks .recent-card :is(.kicker,h3,p,.read){grid-column:2;margin:0;min-width:0}
.site #thinking-handbooks .recent-card h3{font-size:clamp(20px,2.1vw,25px);line-height:1.15}
.site #thinking-handbooks .recent-card p{font-size:13px;line-height:1.5}
.site #thinking-handbooks .recent-card .read{align-self:end;padding-top:4px}
@media(max-width:820px){
  .site #thinking-handbooks .handbook-catalog-grid{grid-template-columns:1fr}
  .site #thinking-handbooks .handbook-catalog-grid .recent-card{grid-template-columns:118px minmax(0,1fr);padding:14px;column-gap:16px}
}
@media(max-width:440px){
  .site #thinking-handbooks .handbook-catalog-grid .recent-card{grid-template-columns:88px minmax(0,1fr);padding:12px;column-gap:12px}
  .site #thinking-handbooks .handbook-cover{padding:5px 5px 10px}
  .site #thinking-handbooks .recent-card h3{font-size:19px}
}
</style>"""


def handbook_collection() -> str:
    cards = []
    for number, title, cover, anchor, description, pages in VOLUMES:
        href = f"?page=handbooks#handbook-{anchor}"
        edition = "2027 edition" if anchor == "manufacturing" else "December 2026"
        cards.append(
            f'<a class="recent-card" href="{href}" target="_self" '
            f'data-hq-event="thinking_handbook_{anchor}_open">'
            f'<div class="handbook-cover"><span class="handbook-book"><img src="app/static/{cover}" '
            f'alt="{escape(title, quote=True)} handbook cover" width="864" height="1221" '
            'loading="lazy" decoding="async"></span></div>'
            f'<div class="kicker">Volume {number} · {edition}</div>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            f'<div class="read">{pages} pages · Free preview · Explore →</div></a>'
        )
    return (
        '<section class="section white cms-latest thinking-collection thinking-collection--handbooks" '
        'id="thinking-handbooks" data-analytics-section="thinking-executive-handbooks">'
        '<div class="container"><div class="head"><div>'
        '<p class="eyebrow">Executive Handbooks</p><h2>The State of AI in Sweden</h2></div>'
        '<p>Five handbooks on decisions facing Swedish leaders, from expanding a factory pilot to improving patient care. I draw on Swedish research and my experience leading AI and data teams. Preview any volume without signing in. A free verified reader account gives you all five full PDFs.</p></div>'
        '<div class="handbook-catalog-grid">' + "".join(cards) + '</div>'
        '<a class="thinking-catalog-other-link" href="?page=handbooks" target="_self" '
        'data-hq-event="thinking_handbooks_library_open">Explore all Executive Handbooks →</a>'
        '</div></section>'
    )
