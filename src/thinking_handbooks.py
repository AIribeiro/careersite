"""Executive Handbook collection on the main Thinking landing page."""
from html import escape
from handbook_release import handbooks_available, RELEASE_LABEL

SERIES_EDITION = "2027 series"

# Keep the published volumes in the same oldest-first order as the library.
# New volumes belong here only once they are released.
VOLUMES = (
    ("01", "Manufacturing & Automotive", "handbook-1.jpg?v=20261219b", "manufacturing",
     "Industrial AI adoption, operational performance and the conditions for scaling across sites.", "48"),
    ("02", "Retail & Consumer Business", "retail-1.jpg?v=20261219b", "retail",
     "AI adoption in retail, customer experience and sustainable commercial value.", "29"),
    ("03", "Banking, Finance & Insurance", "finance-dec2026-1.jpg?v=20261219b", "finance",
     "AI adoption, business value and the risks facing regulated financial services.", "41"),
    ("04", "Professional & Business Services", "services-dec2026-1.jpg?v=20261219b", "services",
     "AI and the changing economics of expertise, service delivery and client value.", "57"),
    ("05", "Public Services & Healthcare", "public-services-dec2026-1.jpg?v=20261219b", "public-services",
     "AI adoption, public service quality, access to care and outcomes for patients and residents.", "39"),
)

HANDBOOK_COLLECTION_CSS = """<style>
.site #thinking-handbooks .handbook-catalog-grid{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px
}
.site #thinking-handbooks .handbook-catalog-grid .recent-card{
  min-width:0;min-height:0;height:auto;display:grid;
  grid-template-columns:clamp(88px,10vw,120px) minmax(0,1fr);
  grid-template-rows:auto;gap:14px;align-items:center;
  padding:14px;overflow:hidden
}
.site #thinking-handbooks .handbook-catalog-grid [data-handbook-volume="01"]{
  grid-column:1 / -1;order:-1;
  grid-template-columns:clamp(116px,14vw,154px) minmax(0,1fr);
  gap:20px;padding:18px;
  background:linear-gradient(110deg,#edf2ee,#fffdf8 66%);
  border-color:rgba(24,56,63,.22)
}
.site #thinking-handbooks .handbook-copy{
  min-width:0;display:flex;flex-direction:column;justify-content:center;gap:5px
}
/* The full A4 cover is the object, rather than artwork inside a coloured banner.
   A slim spine/page block and soft contact shadow mirror the library cover. */
.site #thinking-handbooks .handbook-cover{
  display:flex;align-items:center;justify-content:center;position:relative;
  grid-column:1;align-self:center;min-width:0;box-sizing:border-box;
  padding:4px 6px 10px;margin:0;overflow:visible;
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
.site #thinking-handbooks .recent-card :is(.kicker,h3,p,.read){margin:0;min-width:0;overflow-wrap:break-word}
.site #thinking-handbooks .recent-card h3{font-size:clamp(19px,2vw,24px);line-height:1.16}
.site #thinking-handbooks .recent-card p{font-size:13px;line-height:1.5}
.site #thinking-handbooks .recent-card .read{align-self:flex-start;padding-top:4px;line-height:1.4}
.site #thinking-handbooks [data-handbook-volume="01"] h3{font-size:clamp(23px,2.6vw,32px)}
.site #thinking-handbooks [data-handbook-volume="01"] p{font-size:14px;max-width:620px}
@media(max-width:820px){
  .site #thinking-handbooks .handbook-catalog-grid .recent-card{grid-template-columns:88px minmax(0,1fr);padding:12px;gap:10px}
  .site #thinking-handbooks .handbook-catalog-grid [data-handbook-volume="01"]{grid-template-columns:112px minmax(0,1fr);padding:15px;gap:16px}
}
/* Retain the 1 + 2-by-2 arrangement even at phone widths. On narrow
   cells, move the book above its descriptive copy instead of squashing it. */
@media(max-width:600px){
  .site #thinking-handbooks .handbook-catalog-grid{gap:9px}
  .site #thinking-handbooks .handbook-catalog-grid .recent-card{grid-template-columns:minmax(0,1fr);grid-template-rows:auto 1fr;align-items:start;gap:7px;padding:10px}
  .site #thinking-handbooks .handbook-catalog-grid [data-handbook-volume="01"]{grid-template-columns:90px minmax(0,1fr);grid-template-rows:auto;align-items:center;gap:12px;padding:12px}
  .site #thinking-handbooks .handbook-cover{padding:4px 5px 9px;width:100%;margin:auto}
  .site #thinking-handbooks .handbook-book{max-width:77px}
  .site #thinking-handbooks [data-handbook-volume="01"] .handbook-book{max-width:87px}
  .site #thinking-handbooks .handbook-copy{gap:5px;justify-content:flex-start}
  .site #thinking-handbooks .recent-card h3{font-size:17px}
  .site #thinking-handbooks .recent-card p{font-size:12px;line-height:1.4}
  .site #thinking-handbooks .recent-card .kicker{font-size:9px;letter-spacing:.07em}
  .site #thinking-handbooks .recent-card .read{font-size:11px}
  .site #thinking-handbooks [data-handbook-volume="01"] h3{font-size:21px}
  .site #thinking-handbooks [data-handbook-volume="01"] p{font-size:13px}
}
</style>"""


def handbook_collection() -> str:
    access_note = ("Explore any free preview; create a free reader account to download the complete series."
                   if handbooks_available() else f"Free previews are available now. The complete series launches on {RELEASE_LABEL}.")
    cards = []
    for number, title, cover, anchor, description, pages in VOLUMES:
        href = f"?page=handbooks#handbook-{anchor}"
        edition = SERIES_EDITION
        cards.append(
            f'<a class="recent-card" href="{href}" target="_self" data-handbook-volume="{number}" '
            f'data-hq-event="thinking_handbook_{anchor}_open">'
            f'<div class="handbook-cover"><span class="handbook-book"><img src="app/static/{cover}" '
            f'alt="{escape(title, quote=True)} handbook cover" width="864" height="1221" '
            'loading="lazy" decoding="async"></span></div>'
            f'<div class="handbook-copy"><div class="kicker">Volume {number} · {edition}</div>'
            f'<h3>{escape(title)}</h3><p>{escape(description)}</p>'
            f'<div class="read">{pages} pages · Free preview · Explore →</div></div></a>'
        )
    return (
        '<section class="section white cms-latest thinking-collection thinking-collection--handbooks" '
        'id="thinking-handbooks" data-analytics-section="thinking-executive-handbooks">'
        '<div class="container"><div class="head"><div>'
        '<p class="eyebrow">Executive Handbooks</p><h2>The State of AI in Sweden</h2></div>'
        f'<p>An annual series of sector research and enterprise AI leadership perspectives, examining AI adoption, business value and the decisions facing Swedish leaders. {access_note}</p></div>'
        '<div class="handbook-catalog-grid">' + "".join(cards) + '</div>'
        '<a class="thinking-catalog-other-link" href="?page=handbooks" target="_self" '
        'data-hq-event="thinking_handbooks_library_open">Explore all Executive Handbooks →</a>'
        '</div></section>'
    )
