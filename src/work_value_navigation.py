"""Product-local navigation for AI Decision Studio.

The public overview, handbook, case lab and authenticated workbench are one
customer journey. Reader and Advisory remain separate access arrangements.
Branded URLs are intentional: the existing same-session router intercepts
them inside the masked portfolio, and unhandled clicks have a safe public URL.
"""
from html import escape

ORIGIN = "https://jairribeiro.com"
ROUTES = {
    "overview": ("Overview", "?page=work-value-loop", "Discover what the Studio offers"),
    "assess": ("Start assessment", "?page=work-value-demo&view=assess", "Explore your own process and get suggested actions"),
    "case": ("Interactive case", "?page=work-value-demo", "Experiment with a fictional business case"),
    "learn": ("Learn", "?page=work-value-loop&view=learn", "Method, tools, examples and user handbook"),
    "workspace": ("My workspace", "?page=readers&methodology=work-value-loop", "Save your assessment and track progress"),
}
CSS = """<style>
.wvl-journey{background:#fffdf9;border-bottom:1px solid #ddd7cb;color:#173149;font:14px/1.45 system-ui,sans-serif}
.wvl-journey-inner{width:min(1200px,calc(100% - 32px));margin:auto;padding:16px 0}
.wvl-journey-title{display:block;color:#a36b48;font-size:11px;font-weight:800;letter-spacing:.10em;text-transform:uppercase;margin-bottom:10px}
.wvl-journey-links{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}
.wvl-journey-link{display:block;min-width:0;min-height:60px;padding:12px 14px;border:1px solid #ddd7cb;background:#fffdf9;text-decoration:none!important;color:#173149!important;overflow-wrap:anywhere}
.wvl-journey-link strong{display:block;font-size:14px;color:inherit}
.wvl-journey-link small{display:block;color:#536779;font-size:12px;margin-top:3px}
.wvl-journey-link[aria-current="page"],.wvl-journey-link[aria-current="location"]{border:2px solid #2d6d73;background:#e8eeed;padding:11px 13px}
.wvl-journey-link:hover{border-color:#a36b48}
.wvl-journey-link:focus-visible{outline:3px solid #a36b48;outline-offset:3px}
.wvl-journey-end{border-top:1px solid #ddd7cb;border-bottom:0}
.wvl-journey-note{margin:12px 0 0;color:#536779;font-size:12px;line-height:1.55}
@media(max-width:700px),(max-device-width:700px){.wvl-journey-links{grid-template-columns:repeat(2,minmax(0,1fr))}.wvl-journey-inner{width:calc(100% - 24px)}}
@media(max-width:340px){.wvl-journey-link{padding:10px 8px}.wvl-journey-link[aria-current="page"]{padding:9px 7px}}
</style>"""


def studio_navigation(active: str, *, closing: bool = False) -> str:
    if active not in ROUTES and active not in {"approach", "tools", "example", "questions", "handbook"}:
        raise ValueError("Unknown Decision Studio navigation context")
    links = []
    for key, (label, route, detail) in ROUTES.items():
        current = ' aria-current="page"' if key == active else ""
        if key == "learn" and active in {"approach", "tools", "example", "questions", "handbook"}:
            current = ' aria-current="location"'
        if active == "workspace" and key == "workspace":
            route += "&view=home"
            label = "Workspace home"
        links.append(
            f'<a class="wvl-journey-link" href="{escape(ORIGIN + "/" + route, quote=True)}" target="_self"'
            f' data-hq-event="wvl_journey_{active}_{key}"{current}>'
            f'<strong>{escape(label)}</strong><small>{escape(detail)}</small></a>'
        )
    heading = "Continue in AI Decision Studio" if closing else "AI Decision Studio · Navigation"
    if active in {"approach", "tools", "example", "questions", "handbook"}:
        heading += " / Learn"
    note = ("Save or export unsaved work before leaving the workspace. "
            "Return here when you are ready to continue." if active == "workspace" else
            "Try the assessment, handbook or case without an account. Create a free Reader account and verify your email when you want to save your work, manage an improvement plan or use the full Workbench.")
    return (CSS + '<nav class="wvl-journey' + (' wvl-journey-end' if closing else '') +
            '" aria-label="AI Decision Studio navigation"><div class="wvl-journey-inner">'
            '<span class="wvl-journey-title">' + heading + '</span><div class="wvl-journey-links">'
            + "".join(links) + '</div><p class="wvl-journey-note">' + note + '</p></div></nav>')


def legacy_studio_route(params: dict) -> dict | None:
    """Old Advisory product entry is a compatibility alias, not a detour."""
    if params.get("page") != "advisory" or params.get("section") != "work-value-loop":
        return None
    # Carry only known campaign fields; never propagate secrets or other views.
    attribution = {"source", "role", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"}
    return {"page": "work-value-loop", **{k: v for k, v in params.items() if k in attribution}}
