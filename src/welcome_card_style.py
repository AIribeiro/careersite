"""Owner-approved welcome-page vector icon collection and scoped card design.

Use CSS background SVGs, as on Home, so Streamlit's HTML sanitizer never
strips the artwork. No third-party requests, scripts or icon fonts.
"""
from base64 import b64encode

# route: (card tint, icon tint, eyebrow color, accent rule, vector geometry)
CARD_ART = {
    "impact": ("#f8fafb", "#e6edf2", "#51677c", "#91a5b6", "<rect x=\"5\" y=\"6\" width=\"38\" height=\"36\" rx=\"3\"/><path d=\"M12 15h24M12 20v14M20 34V27M28 34V23M36 34V13\"/><path d=\"M12 28l8-6 8 2 8-11\" stroke=\"#b86134\" stroke-width=\"2.3\"/><circle cx=\"36\" cy=\"13\" r=\"2.5\" fill=\"#b86134\" stroke=\"none\"/>"),
    "ai-data-governance": ("#faf9f5", "#eee9df", "#986142", "#c3ac91", "<path d=\"M24 4 40 11v14c0 8-7 14-16 19C15 39 8 33 8 25V11Z\"/><circle cx=\"24\" cy=\"16\" r=\"3\"/><circle cx=\"16\" cy=\"29\" r=\"3\"/><circle cx=\"32\" cy=\"29\" r=\"3\"/><path d=\"M24 19v4m-8 3v-3h16v3\" stroke=\"#b86134\" stroke-width=\"2\"/><path d=\"M20 35l3 3 6-6\" stroke=\"#b86134\" stroke-width=\"2\"/>"),
    "thinking": ("#fcf9f6", "#f1e4d9", "#986142", "#c99473", "<path d=\"M7 7h25v34H7zM13 14h13M13 20h10M13 26h7M13 34h12\"/><path d=\"m25 28 13-17 5 4-13 17-7 3Z\" fill=\"#f1e4d9\" stroke=\"#b86134\" stroke-width=\"2\"/><path d=\"m35 15 5 4M25 28l5 4\" stroke=\"#b86134\"/>"),
    "briefings": ("#f7f9fa", "#e1e8ee", "#51677c", "#7e8da0", "<rect x=\"6\" y=\"6\" width=\"36\" height=\"29\" rx=\"2\"/><path d=\"M24 35v8M15 43h18\"/><path d=\"m24 11 7 8-7 8-7-8Z\" stroke=\"#b86134\" stroke-width=\"2\"/><path d=\"M24 27v3M17 19h-5M31 19h5\"/><circle cx=\"12\" cy=\"19\" r=\"1.7\" fill=\"#293e56\"/><circle cx=\"36\" cy=\"19\" r=\"1.7\" fill=\"#293e56\"/>"),
    "advisory": ("#fcfaf7", "#efe6d8", "#986142", "#c6b290", "<circle cx=\"24\" cy=\"24\" r=\"18\"/><path d=\"M24 3v7M24 38v7M3 24h7M38 24h7\"/><path d=\"m32 13-5 14-11 8 5-14Z\" fill=\"#b86134\" fill-opacity=\".13\" stroke=\"#b86134\" stroke-width=\"2\"/><circle cx=\"24\" cy=\"24\" r=\"2\" fill=\"#293e56\"/>"),
    "about": ("#f7f9fa", "#e7edf0", "#51677c", "#91a5b6", "<circle cx=\"24\" cy=\"24\" r=\"18\"/><ellipse cx=\"24\" cy=\"24\" rx=\"8\" ry=\"18\"/><path d=\"M6 24h36M10 14h28M10 34h28\"/><path d=\"M12 30 24 13 34 25\" stroke=\"#b86134\" stroke-width=\"2.2\" stroke-dasharray=\"3 4\"/><circle cx=\"12\" cy=\"30\" r=\"3\" fill=\"#b86134\" stroke=\"#e7edf0\"/><circle cx=\"24\" cy=\"13\" r=\"3\" fill=\"#b86134\" stroke=\"#e7edf0\"/><circle cx=\"34\" cy=\"25\" r=\"3\" fill=\"#b86134\" stroke=\"#e7edf0\"/>"),
    "cv": ("#faf9f6", "#eee9e1", "#986142", "#c9b9a3", "<path d=\"M9 4h21l9 9v31H9zM30 4v10h9\"/><circle cx=\"21\" cy=\"17\" r=\"4\"/><path d=\"M14 28v-2c0-5 14-5 14 0v2M14 33h19M14 38h13\"/><path d=\"M34 25v6m-3-3 3 3 3-3\" stroke=\"#b86134\" stroke-width=\"2\"/>"),
    "readers": ("#f7f9fb", "#e3eaf2", "#51677c", "#7e8da0", "<path d=\"M24 12C18 7 11 7 5 9v28c7-2 13-1 19 4 6-5 12-6 19-4V9c-6-2-13-2-19 3v29\"/><path d=\"M11 16c3-1 6 0 8 2M11 23c3-1 6 0 8 2M11 30c3-1 6 0 8 2M29 25c3-2 6-3 8-2M29 32c3-2 6-3 8-2\"/><path d=\"M30 9v11l4-3 4 3V8\" fill=\"#b86134\" stroke=\"#b86134\"/>"),
    "contact": ("#fcf9f6", "#f2e3d9", "#986142", "#d39a73", "<path d=\"M5 8h29v21H16L8 35v-6H5Z\"/><path d=\"M34 18h9v18h-4v7l-9-7H20v-7\" stroke=\"#b86134\" stroke-width=\"2\"/><circle cx=\"13\" cy=\"18\" r=\"1.7\" fill=\"#293e56\" stroke=\"none\"/><circle cx=\"20\" cy=\"18\" r=\"1.7\" fill=\"#293e56\" stroke=\"none\"/><circle cx=\"27\" cy=\"18\" r=\"1.7\" fill=\"#293e56\" stroke=\"none\"/>"),
    "presence": ("#fcfaf6", "#f0e8d7", "#986142", "#d7c6a5", "<rect x=\"17\" y=\"5\" width=\"14\" height=\"25\" rx=\"7\"/><path d=\"M12 20v4a12 12 0 0 0 24 0v-4M24 36v7M15 43h18M18 13h12M18 19h12\"/><path d=\"m39 3 1.5 4.5L45 9l-4.5 1.5L39 15l-1.5-4.5L33 9l4.5-1.5Z\" fill=\"#b86134\" stroke=\"none\"/><path d=\"M5 13v9M9 15v5\" stroke=\"#b86134\"/>"),
}

def _icon_data(paths: str) -> str:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" '
        'fill="none" stroke="#293e56" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round">'
        + paths + '</svg>'
    )
    return b64encode(svg.encode("utf-8")).decode("ascii")


WELCOME_CARD_CSS = """
<style>
.site .welcome-card-grid{gap:clamp(14px,1.6vw,18px);align-items:stretch}
.site .welcome-card-grid>.welcome-card{
  position:relative;overflow:hidden;isolation:isolate;
  display:grid;grid-template-columns:48px minmax(0,1fr);
  grid-template-areas:"icon label" "icon title" "description description" "action action";
  grid-template-rows:auto auto 1fr auto;
  column-gap:12px;row-gap:5px;min-width:0;
  padding:clamp(18px,2vw,24px);border:1px solid #ded8ce;
  border-radius:8px;background:linear-gradient(150deg,#fffefa,var(--welcome-card-bg,#faf9f5));
  box-shadow:0 4px 15px rgba(22,36,49,.035);
  transition:border-color .18s ease,box-shadow .18s ease;
}
.site .welcome-card-grid>.welcome-card:before{
  content:"";position:absolute;top:0;left:0;width:100%;height:2px;
  background:var(--welcome-accent,#c9b9a3);pointer-events:none;
}
.site .welcome-card-grid>.welcome-card:focus-within,
.site .welcome-card-grid>.welcome-card:hover{
  border-color:var(--welcome-accent,#c9b9a3);
  box-shadow:0 7px 20px rgba(22,36,49,.065);
}
/* Let the existing decorative icon and eyebrow share the compact heading grid.
   Text, DOM reading order, links and analytics stay unchanged. */
.site .welcome-card-header{display:contents}
.site .welcome-card-icon{
  grid-area:icon;align-self:start;
  display:block;width:48px;height:48px;
  border:1px solid rgba(41,62,86,.10);border-radius:8px;
  background-color:var(--welcome-icon-bg,#eee9df);
  background-image:var(--welcome-icon);background-repeat:no-repeat;
  background-position:center;background-size:34px 34px;
}
.site .welcome-card .org{
  grid-area:label;align-self:end;min-width:0;
  color:var(--welcome-label,#986142);font-size:10px;line-height:1.4;
  letter-spacing:.11em;font-weight:850;overflow-wrap:break-word;
}
.site .welcome-card h3{
  grid-area:title;min-width:0;align-self:start;
  margin:0;color:#203244;font:500 clamp(21px,2vw,26px)/1.16 Georgia,serif;
  letter-spacing:-.018em;overflow-wrap:break-word;
}
.site .welcome-card p{
  grid-area:description;min-width:0;margin:6px 0 2px;
  max-width:56ch;color:#58616c;line-height:1.6;font-size:14px;
}
.site .welcome-card a.btn.text{
  grid-area:action;justify-self:start;justify-content:flex-start;align-self:end;
  margin:0;min-height:36px;padding:5px 0;
  color:#95512f!important;text-decoration:none;font-weight:800;
  font-size:13px;line-height:1.5;white-space:normal;text-align:left;
  border:1px solid transparent;border-radius:0;width:fit-content;max-width:100%;
}
.site .welcome-card a.btn.text:hover{color:#6e391e!important;text-decoration:underline}
.site .welcome-card a.btn.text:focus-visible{outline:2px solid #b86134;outline-offset:3px}
@media(max-width:700px){
  .site .welcome-card-grid>.welcome-card{
    padding:18px;grid-template-columns:44px minmax(0,1fr);column-gap:11px
  }
  .site .welcome-card-icon{width:44px;height:44px;background-size:31px 31px}
  .site .welcome-card a.btn.text{min-height:44px}
}
@media(prefers-reduced-motion:reduce){.site .welcome-card-grid>.welcome-card{transition:none}}
</style>
"""

# All selectors are local to these cards; the original grid rules stay intact.
WELCOME_CARD_CSS += "<style>" + "".join(
    '.site .welcome-card--' + route + '{'
    '--welcome-card-bg:' + bg + ';--welcome-icon-bg:' + tint + ';'
    '--welcome-label:' + label + ';--welcome-accent:' + accent + ';'
    '--welcome-icon:url("data:image/svg+xml;base64,' + _icon_data(paths) + '");}'
    for route, (bg, tint, label, accent, paths) in CARD_ART.items()
) + "</style>"


def card_header(label: str) -> str:
    """The icon is decorative; the existing eyebrow and title name its purpose."""
    from html import escape
    return (
        '<div class="welcome-card-header">'
        '<span class="welcome-card-icon" aria-hidden="true"></span>'
        '<span class="org">' + escape(label) + '</span></div>'
    )
