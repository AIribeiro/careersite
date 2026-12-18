"""Shared career guide. All destinations are ordinary, bookmarkable public links."""
from __future__ import annotations

from html import escape
from pathlib import Path
import re

CSS = Path(__file__).with_name("site_journey.css").read_text(encoding="utf-8")
GUIDE = ("career", "cases", "people", "recommendations", "contact")
CASES = ("ai-portfolio-decisions", "operational-governance", "ai-adoption-learning", "customer-interview-analyzer", "client-engagement-delivery")
CHAPTERS = {"impact": ("career", "cases", "people", *CASES), "about": ("recommendations",)}
LABEL = {
    "handbooks": "Executive Handbooks",
    "home": "Home", "welcome": "Welcome", "career": "Career", "cases": "Leadership cases",
    "impact": "AI Leadership", "people": "How I lead", "recommendations": "Recommendations",
    "about": "About Jair", "presence": "Speaking & publications", "certifications": "Credentials",
    "contact": "Contact & CV", "downloads": "CV downloads", "email": "Get in touch", "privacy": "Privacy & data",
    "ai-portfolio-decisions": "AI portfolio decisions", "operational-governance": "Analytics leadership",
    "ai-adoption-learning": "Practical AI learning", "customer-interview-analyzer": "GenAI product development",
    "client-engagement-delivery": "Client engagement & delivery",
    "ai-data-governance": "AI & Data Governance", "more": "More AI & data projects",
    "thinking": "Thinking", "article": "Article", "weekly": "Weekly AI archive", "issue": "Weekly AI",
    "briefings": "Executive AI Briefings", "briefing": "Briefing", "newsletter": "Newsletter",
    "readers": "Reader Library", "advisory": "Advisory", "work-value-loop": "AI Decision Studio",
    "work-value-demo": "Interactive case", "handbook": "User handbook", "assess": "Start assessment",
    "workspace": "My workspace", "advisory-access": "Advisory account",
    "advisory-market-signals": "Market Signals", "advisory-market-demo": "Market sample",
    "advisory-decision": "AI investment decisions", "advisory-rollout": "Rollout readiness",
    "advisory-scorecard": "Portfolio prioritization", "advisory-leadership": "Leadership workshop",
    "advisory-renewal": "Portfolio renewal", "edition": "Market review",
}
URL = {key: "?page=" + key for key in LABEL}
URL.update({key: "?page=" + page + "&chapter=" + key for page, keys in CHAPTERS.items() for key in keys})
URL.update(weekly="?page=thinking&weekly_ai=archive", handbook="?page=work-value-demo&view=guide",
           assess="?page=work-value-demo&view=assess", workspace="?page=readers&methodology=work-value-loop",
           downloads="?page=contact#cv-downloads", email="?page=contact#contact-pathways",
           more="?page=impact#additional-ai-data-usecases")
PARENT = {
    **{key: "career" for key in ("about", "presence", "certifications", "recommendations")},
    **{key: "cases" for key in (*CASES, "people", "ai-data-governance")},
    **{key: "thinking" for key in ("article", "weekly", "handbooks", "briefings", "newsletter", "readers")},
    "briefing": "briefings", "issue": "weekly", "work-value-loop": "advisory",
    **{key: "advisory" for key in LABEL if key.startswith("advisory-")},
    **{key: "work-value-loop" for key in ("work-value-demo", "handbook", "assess", "workspace")},
    "edition": "advisory-market-signals", "advisory-market-demo": "advisory-market-signals",
}


def query():
    try:
        import streamlit as st
        return dict(st.query_params)
    except (AttributeError, RuntimeError, ImportError):
        return {}


def destination(page, q):
    chapter = q.get("chapter", "")
    if chapter in CHAPTERS.get(page, ()):
        return chapter
    if page == "thinking":
        if q.get("article"):
            return "issue" if q["article"].startswith("weekly-ai-") else "article"
        if q.get("weekly_ai") == "archive":
            return "weekly"
    if page == "readers" and q.get("methodology") == "work-value-loop":
        return "workspace"
    if page == "work-value-demo":
        return {"guide": "handbook", "assess": "assess"}.get(q.get("view"), page)
    if page == "advisory-market-signals" and q.get("edition"):
        return "edition"
    return page


def context(active):
    q = query()
    page = q.get("page", active)
    if page == "cv":
        page = "contact"
    if page not in LABEL or page in ("article", "issue", "edition"):
        page = active
    return destination(page, q)


def link(key, label="", *, cls="", event="", current=False, fragment=""):
    mark = ' aria-current="page"' if current else ""
    return (f'<a class="{cls}" href="{escape(URL[key] + fragment)}" target="_self"{mark} '
            f'data-hq-event="{event or "guide_" + key.replace("-", "_")}">{escape(label or LABEL[key])}</a>')


def guide(current="", *, closing=False, recommended=""):
    steps = []
    current_index = GUIDE.index(current) if current in GUIDE else -1
    for i, key in enumerate(GUIDE, 1):
        content = f'<span>0{i}</span> {escape(LABEL[key])}'
        if closing and current_index >= 0:
            hint = "Previous" if i - 1 == current_index - 1 else "Next" if i - 1 == current_index + 1 else ""
            if hint:
                content += f'<small class="jr-step-hint">{hint}</small>'
        elif closing and recommended == key:
            content += '<small class="jr-step-hint">Recommended next</small>'
        if current == key:
            steps.append(f'<strong aria-current="step">{content}</strong>')
        else:
            steps.append(f'<a href="{escape(URL[key])}" target="_self" data-hq-event="career_step_{i}">{content}</a>')
    css_class = "jr-guide jr-guide-closing" if closing else "jr-guide"
    return (f'<div class="{css_class}"><div class="jr-wrap"><h2>Explore my career</h2>'
            '<nav aria-label="Career guide">' + "".join(steps) + '</nav></div></div>')


def header(active, icon, signed_in=False, member=False):
    key = context(active)
    root = key
    while root in PARENT:
        root = PARENT[root]
    if root == "impact":
        root = "cases"
    main = "".join(link(k, name, current=k == root, cls="jr-tab") for k, name in (
        ("career", "Career"), ("cases", "AI Leadership"), ("thinking", "Thinking"), ("advisory", "Advisory")))
    services = ["advisory", "work-value-loop", "handbook", "work-value-demo", "assess", "workspace"]
    # Reuse the service catalogue on Advisory. Other pages can open the same
    # list via its index without a new database dependency on every page load.
    if root == "advisory":
        try:
            from advisory_service_visibility import PAGE_SERVICES, service_visibility
            status = service_visibility()
            services.extend(page for page, code in PAGE_SERVICES.items() if status.get(code) and page in LABEL)
        except (ImportError, RuntimeError, ValueError, TimeoutError, KeyError, OSError):
            pass
    services.append("advisory-access")
    groups = (
        ("Career", ("home", "career", "recommendations", "about", "certifications", "presence")),
        ("AI Leadership", ("cases", *CASES, "more", "people", "ai-data-governance")),
        ("Thinking", ("thinking", "handbooks", "briefings", "weekly", "newsletter", "readers")),
        ("Advisory", services), ("Contact & CV", ("contact", "downloads", "email", "privacy")),
    )
    def item(k):
        if k == "readers" and signed_in:
            return link(k, "My Library", event="reader_member_nav", current=k == key)
        if k == "advisory-access" and member:
            return link(k, "My Advisory", event="advisory_member_nav", current=k == key)
        return link(k, current=k == key)
    directory = "".join('<div><h3>' + escape(title) + '</h3>' + "".join(item(k) for k in keys) + '</div>'
                        for title, keys in groups)
    crumbs = []
    parent = key
    while parent in PARENT:
        parent = PARENT[parent]
        crumbs.insert(0, link(parent))
    if key != "home":
        crumbs = [link("home"), *crumbs, '<span aria-current="page">' + escape(LABEL.get(key, "Portfolio")) + '</span>']
    # Native services already supply their own local breadcrumbs.
    if key in {"home", "readers", "workspace", "advisory-access", "work-value-demo", "handbook", "assess"}:
        trail = ""
    else:
        trail = '<nav aria-label="Breadcrumb">' + '<i aria-hidden="true">/</i>'.join(crumbs) + '</nav>'
    contact = link("contact", cls="jr-contact", event="contact_nav", current=key == "contact")
    return f'''<style>{CSS}</style><nav class="nav jr-nav" aria-label="Main" data-journey="{key}">
<div class="navin jr-wrap"><a class="brand" href="?page=home" target="_self" aria-label="Jair Ribeiro, Home">{icon}<div><strong>Jair Ribeiro</strong><span>Enterprise AI &amp; Data Leader</span></div></a>
<div class="jr-tabs">{main}</div>{contact}
<details class="jr-directory"><summary><span>All pages</span><b>Menu</b> <i aria-hidden="true">☰</i></summary>
<div class="jr-panel"><div class="jr-menu-title">All pages<button type="button" class="jr-close">Close ×</button></div>
<div class="jr-groups">{directory}</div></div></details></div></nav>
<div class="jr-trail"><div class="jr-wrap">{trail}<button type="button" class="jr-back" hidden>Back</button></div></div>'''


def recommendation(key, slug=""):
    if key in GUIDE:
        i = GUIDE.index(key)
        return GUIDE[i+1] if i+1 < len(GUIDE) else ""
    if key in ("article", "briefing", "issue"):
        if re.search(r"adopt|literacy|learning|sweden|skills|workforce", slug):
            return "ai-adoption-learning"
        if re.search(r"invest|portfolio|prioriti|return-on|value|fund", slug):
            return "ai-portfolio-decisions"
        if re.search(r"govern|responsible|agent|risk|trust|oversight", slug):
            return "ai-data-governance"
        if re.search(r"prototype|genai|generative|product-development", slug):
            return "customer-interview-analyzer"
        return "cases"
    return {
        "home": "career", "welcome": "career", "impact": "people", "about": "recommendations",
        "certifications": "cases", "presence": "cases", "ai-data-governance": "operational-governance",
        "operational-governance": "recommendations", "thinking": "cases", "handbooks": "ai-portfolio-decisions", "briefings": "ai-data-governance",
        "weekly": "thinking", "readers": "thinking", "newsletter": "thinking", "advisory": "work-value-loop",
        "work-value-loop": "ai-portfolio-decisions", "work-value-demo": "work-value-loop",
        "assess": "work-value-loop", "handbook": "work-value-demo", "advisory-rollout": "ai-adoption-learning",
        "advisory-leadership": "people", "advisory-market-demo": "advisory-market-signals",
        "advisory-market-signals": "thinking", "edition": "thinking", "advisory-access": "advisory",
        "workspace": "work-value-loop", "privacy": "home",
    }.get(key, "people" if key in CASES else "ai-portfolio-decisions" if key.startswith("advisory-") else "career")


def closing(page, q):
    """The same five-step footer on every public route; no repeated destinations."""
    key = destination(page, q)
    opening = (f'<section class="about-next portfolio-next" id="{page}-continue" '
               f'data-analytics-section="{page}-next-destinations">')
    if key in GUIDE:
        return opening + guide(key, closing=True) + '</section>'
    nxt = recommendation(key, q.get("article", ""))
    prev = PARENT.get(key)
    left = ""
    if prev and prev not in (*GUIDE, nxt, key):
        left = f'<div><small>Explore</small>{link(prev, "← " + LABEL[prev])}</div>'
    right = ""
    if nxt and nxt not in (*GUIDE, key):
        right = f'<div class="jr-next"><small>Recommended next</small>{link(nxt, LABEL[nxt] + " →", event="guide_next_" + nxt.replace("-", "_"))}</div>'
    extra = ('<nav class="jr-end" aria-label="Continue exploring"><div class="jr-wrap">'
             + left + right + '</div></nav>') if left or right else ""
    return opening + extra + guide(closing=True, recommended=nxt) + '</section>'


def related(*destinations):
    roles = {
        "volvo-manager": ("recommendations", "Read my manager’s recommendation", "#volvo-manager"),
        "msx": ("career", "MSX International", "#role-msx"),
        "volvo": ("career", "Volvo Trucks", "#role-volvo-trucks"),
        "volvo-group": ("career", "Volvo Group", "#role-volvo-group"),
        "ibm": ("career", "IBM", "#role-ibm"),
    }
    links = []
    for key in destinations:
        if key in roles:
            target, label, fragment = roles[key]
            links.append(link(target, label + " →", fragment=fragment))
        else:
            links.append(link(key, LABEL[key] + " →"))
    return '<div class="jr-related">' + "".join(links) + '</div>'
