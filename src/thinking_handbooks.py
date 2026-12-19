"""Executive Handbook collection on the main Thinking landing page."""
from html import escape

# Keep the published volumes in the same oldest-first order as the library.
# New volumes belong here only once they are released.
VOLUMES = (
    ("01", "Manufacturing & Automotive", "handbook-1.jpg", "manufacturing",
     "Industrial AI adoption, operational value and the challenges of scaling across sites.", "48"),
    ("02", "Retail & Consumer Business", "retail-1.jpg?dec2026", "retail",
     "Where Swedish retailers use AI and which choices shoppers want to keep. December 2026.", "29"),
    ("03", "Banking, Finance & Insurance", "finance-dec2026-1.jpg", "finance",
     "Public evidence on AI adoption across banks, insurers and financial markets, sector analysis and Jair’s enterprise AI outlook for 2027.", "41"),
    ("04", "Professional & Business Services", "services-dec2026-1.jpg", "services",
     "Evidence on Swedish AI adoption, the economics of expertise and an enterprise AI leadership perspective.", "57"),
    ("05", "Public Services & Healthcare", "public-services-dec2026-1.jpg?december2026", "public-services",
     "Swedish clinical and municipal evidence, what it means for patients and residents, and where I would invest.", "39"),
)

HANDBOOK_COLLECTION_CSS = """<style>
.site #thinking-handbooks .handbook-catalog-grid{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px
}
.site #thinking-handbooks .handbook-catalog-grid .recent-card{
  min-width:0;display:flex;flex-direction:column;overflow:hidden
}
/* The full A4 cover is the object, rather than artwork inside a coloured banner.
   A slim spine/page block and soft contact shadow mirror the library cover. */
.site #thinking-handbooks .handbook-cover{
  display:flex;align-items:center;justify-content:center;position:relative;
  min-width:0;box-sizing:border-box;aspect-ratio:1.04;
  padding:12px 12px 30px;margin:0 0 13px;overflow:visible;
  background:transparent
}
.site #thinking-handbooks .handbook-book{
  position:relative;display:block;width:min(64%,190px);aspect-ratio:864/1221;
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
.site #thinking-handbooks .read{margin-top:auto;padding-top:12px}
@media(max-width:760px){
  .site #thinking-handbooks .handbook-catalog-grid{grid-template-columns:1fr}
  .site #thinking-handbooks .handbook-cover{aspect-ratio:auto;min-height:268px;padding:12px 12px 25px}
  .site #thinking-handbooks .handbook-book{width:min(57%,170px)}
}
</style>"""


def handbook_collection() -> str:
    cards = []
    for number, title, cover, anchor, description, pages in VOLUMES:
        href = f"?page=handbooks#handbook-{anchor}"
        edition = {"services": "December 2026 edition", "finance": "December 2026", "public-services": "December 2026"}.get(anchor, "2027 edition")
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
        '<p>How Swedish sectors are using AI today, examined through public evidence and Jair Ribeiro’s '
        'enterprise AI leadership perspective on 2027. Download free previews. Complete PDFs are free with a verified reader account.</p></div>'
        '<div class="handbook-catalog-grid">' + "".join(cards) + '</div>'
        '<a class="thinking-catalog-other-link" href="?page=handbooks" target="_self" '
        'data-hq-event="thinking_handbooks_library_open">Explore all Executive Handbooks →</a>'
        '</div></section>'
    )
