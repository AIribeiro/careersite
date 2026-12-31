from __future__ import annotations

from html import escape


# Employment history, not client endorsements or a partnership claim.
# External original logos remain separate lightweight assets rather than
# increasing the size of the Streamlit page HTML with embedded base64 images.
EMPLOYERS = (
    ("MSX International", "https://www.msxi.com/", "https://www.onetrust.com/content/dam/onetrust/brand/content/graphic/thumbnail/customer/OT-customer-logo-MSX-international.png", "msx"),
    ("Volvo Group", "https://www.volvogroup.com/", "https://commons.wikimedia.org/wiki/Special:FilePath/Volvo_logo.svg", "volvo"),
    ("Kimberly-Clark", "https://www.kimberly-clark.com/", "https://commons.wikimedia.org/wiki/Special:FilePath/Kimberly-Clark_logo.svg", "kimberly"),
    ("IBM", "https://www.ibm.com/", "https://commons.wikimedia.org/wiki/Special:FilePath/IBM_logo.svg", "ibm"),
    ("Hewlett Packard Enterprise", "https://www.hpe.com/", "https://commons.wikimedia.org/wiki/Special:FilePath/Hewlett_Packard_Enterprise_logo_2025_expanded.svg", "hpe"),
)

_STYLE = """
<style>
.site .career-employers{
  background:#ffffff;
  border-top:1px solid #d8c9b9;
  border-bottom:1px solid #dacbb9;
  color:#172238;
}
.site .career-employers .container{padding:18px 0 16px}
.site .career-employers-head{text-align:center;margin:0 auto 10px}
.site .career-employers-head h2{font:600 15px/1.35 Arial,sans-serif;color:#405164;margin:0}
.site .career-employers-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;max-width:1060px;padding:0;margin:auto;list-style:none}
.site .career-employer{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:58px;gap:6px;color:#324459}
.site .career-employer-logo{display:flex;height:24px;align-items:center;justify-content:center;width:100%;filter:grayscale(1)}
.site .career-employer-logo img{max-width:min(100%,108px);max-height:24px;object-fit:contain}
.site .career-employer-name{font-size:12px;line-height:1.3;text-align:center}
.site .career-employer:hover .career-employer-logo,.site .career-employer:focus-visible .career-employer-logo{filter:none}
.site .career-employer:focus-visible{outline:2px solid #943b11}
@media(max-width:760px){
  .site .career-employers .container{padding:16px 0 14px}
  .site .career-employers-head{margin-bottom:12px}
  .site .career-employers-grid{grid-template-columns:repeat(3,minmax(0,1fr));row-gap:8px}
  .site .career-employers-grid li:nth-child(4){border-left:0}
  .site .career-employer{min-height:58px;padding:4px 7px;gap:6px}
}
@media(max-width:440px){
  .site .career-employers-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site .career-employers-grid li:nth-child(odd){border-left:0}
  .site .career-employers-grid li:nth-child(even){border-left:1px solid rgba(38,50,65,.16)}
}
@media(prefers-reduced-motion:reduce){
  .site .career-employer{transition:none}
}
</style>
"""


def home_employer_strip() -> str:
    cards = []
    for name, url, image_url, logo_kind in EMPLOYERS:
        image = (
            f'<img src="{escape(image_url, quote=True)}" alt="" '
            'loading="lazy" decoding="async">'
        )
        cards.append(
            '<li>'
            f'<a class="career-employer career-employer--{logo_kind}" '
            f'href="{escape(url, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer" aria-label="{escape(name, quote=True)} — official website">'
            f'<span class="career-employer-logo">{image}</span>'
            f'<span class="career-employer-name">{escape(name)}</span>'
            '</a></li>'
        )
    return (
        _STYLE
        + '<section class="career-employers" aria-labelledby="career-employers-title" '
        'data-analytics-section="home-employer-history"><div class="container">'
        '<div class="career-employers-head">'
        '<h2 id="career-employers-title">Where I’ve worked</h2>'
        '</div><ul class="career-employers-grid">'
        + "".join(cards)
        + '</ul></div></section>'
    )
