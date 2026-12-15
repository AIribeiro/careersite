"""Consistent end-of-page navigation for the portfolio's core pages.

The section is adapted to the page being read and never recommends itself.
All cards are first-party links and share the same tested CSS design.
"""
from __future__ import annotations

from html import escape
from typing import NamedTuple


class Destination(NamedTuple):
    number: str
    category: str
    title: str
    description: str
    call_to_action: str
    page: str
    analytics_event: str


# Preserve the originally published About routes, wording and analytics events.
DESTINATIONS = (
    Destination("01", "Leadership experience", "What I’ve led",
                "Selected responsibilities, trade-offs and contributions from enterprise AI and Data work.",
                "Explore experience", "impact", "about_next_impact"),
    Destination("02", "Governance & adoption", "How I approach the work",
                "The operating choices behind ownership, responsible use and bringing AI into everyday work.",
                "Explore governance", "ai-data-governance", "about_next_governance"),
    Destination("03", "Writing & perspectives", "How I think",
                "Articles, Weekly AI and Executive AI Briefings on the decisions facing business leaders.",
                "Explore Thinking", "thinking", "about_next_thinking"),
)

# Shared destination vocabulary. A destination is selected only when it is not
# the active page, avoiding confusing self-links.
_CARDS = {
    "impact": ("Leadership experience", "What I’ve led",
               "The responsibilities, choices and evidence behind my enterprise AI and Data work.",
               "Explore experience"),
    "ai-data-governance": ("Governance & adoption", "How I approach the work",
                           "How ownership, decision rights and practical controls support responsible AI use.",
                           "Explore governance"),
    "thinking": ("Writing & perspectives", "How I think",
                 "Articles, Weekly AI and Executive AI Briefings on enterprise AI decisions.",
                 "Explore Thinking"),
    "briefings": ("Executive AI Briefings", "Decisions for leaders",
                  "Focused executive guides to choices around governance, value and adoption.",
                  "Read the briefings"),
    "about": ("The personal journey", "Who I am",
              "The places, cultures and experiences that have shaped my work with people.",
              "Explore my story"),
    "certifications": ("AI, Data & Leadership Credentials", "Selected certifications",
                       "Verified learning across enterprise AI, governance, data and leadership.",
                       "Explore credentials"),
    "presence": ("Speaking & Publications", "Published and public contributions",
                 "Selected events, interviews, publications and externally documented work.",
                 "Explore contributions"),
    "advisory-market-demo": (
        "Public research sample", "Historical evidence review",
        "Read the June–August 2026 leadership-advertisement sample, including sources and limitations.",
        "View the public sample",
    ),
    "advisory-access&view=market-signals": (
        "Published Market Observatory", "November 2026 research",
        "Open the full published edition, reviewed dashboard observations and downloadable decision briefs.",
        "Open the full Observatory",
    ),
    "advisory": (
        "Executive Advisory", "Other Advisory services",
        "Explore decision-support services for enterprise AI investment, capability and adoption.",
        "Explore Advisory",
    ),
}

# Three destinations per page, ordered to serve a realistic next intent.
_PAGE_ROUTES = {
    "impact": ("ai-data-governance", "thinking", "about"),
    "ai-data-governance": ("impact", "briefings", "about"),
    "thinking": ("impact", "ai-data-governance", "about"),
    "contact": ("impact", "ai-data-governance", "thinking"),
    "certifications": ("impact", "presence", "about"),
    "presence": ("impact", "certifications", "thinking"),
    "advisory-market-signals": (
        "advisory-market-demo", "advisory-access&view=market-signals", "advisory"
    ),
}

_PAGE_COPY = {
    "about": (
        "From the story to the work.",
        "You’ve read a little about my journey. These are three ways to explore "
        "the responsibilities, choices and perspectives behind my work in AI and Data.",
    ),
    "impact": (
        "Explore the thinking behind the experience.",
        "The experience is one part of the picture. Continue with the governance "
        "choices, published perspectives or the personal story behind the work.",
    ),
    "ai-data-governance": (
        "Connect governance with the wider picture.",
        "Explore the experience behind this approach, decisions covered in "
        "Executive AI Briefings or the professional journey that shaped my perspective.",
    ),
    "thinking": (
        "Beyond the articles.",
        "Explore the leadership experience, operating approach and personal journey "
        "behind the perspectives shared here.",
    ),
    "contact": (
        "A little more context before we connect.",
        "If you would like to explore the work first, these three destinations "
        "offer a practical view of my experience, approach and published perspectives.",
    ),
    "certifications": (
        "Beyond the credential record.",
        "Explore the enterprise AI work, public contributions and career experience behind the learning.",
    ),
    "presence": (
        "Beyond the stage and publications.",
        "Explore the work, verified credentials and written perspectives behind these contributions.",
    ),
    "advisory-market-signals": (
        "Continue with the research.",
        "Review the public historical sample, open the complete published Observatory "
        "or explore related executive Advisory services.",
    ),
}


# These routes use the same design, vocabulary and measurement as the core pages.
# Account routes point to their existing authenticated entrypoints only.
_CARDS.update({
    "home": [
        "Portfolio",
        "Portfolio home",
        "Start with the experience, perspectives and services available here.",
        "Return home"
    ],
    "advisory": [
        "Executive advisory",
        "Explore Advisory",
        "Decision-support services for AI investment, adoption and governance.",
        "Explore Advisory"
    ],
    "readers": [
        "Reader library",
        "Premium Reader Library",
        "Complete Executive AI Briefings, current articles and Weekly AI.",
        "Open the library"
    ],
    "advisory-decision": [
        "AI investment",
        "Investment Decision Advisor",
        "Examine the case for an AI investment before committing resources.",
        "Explore the advisor"
    ],
    "advisory-rollout": [
        "AI adoption",
        "Rollout Readiness Advisor",
        "Examine organizational readiness before extending an AI rollout.",
        "Explore the advisor"
    ],
    "advisory-scorecard": [
        "AI portfolio",
        "Portfolio Prioritization Scorecard",
        "Compare initiatives and record the reasoning behind priorities.",
        "Explore the scorecard"
    ],
    "advisory-leadership": [
        "Executive leadership",
        "AI Leadership Workshop",
        "Examine leadership readiness and work through executive dilemmas.",
        "Explore the workshop"
    ],
    "advisory-renewal": [
        "AI portfolio",
        "Portfolio Renewal Advisor",
        "Reconsider whether an existing AI initiative deserves further investment.",
        "Explore the advisor"
    ],
    "advisory-market-signals": [
        "Market intelligence",
        "AI & Data Market Signals",
        "Examine sourced market evidence and its limits.",
        "Explore market signals"
    ]
})
_PAGE_ROUTES.update({
    "home": [
        "impact",
        "thinking",
        "advisory"
    ],
    "briefings": [
        "thinking",
        "readers",
        "advisory"
    ],
    "briefing": [
        "briefings",
        "thinking",
        "advisory"
    ],
    "advisory": [
        "advisory-decision",
        "briefings",
        "impact"
    ],
    "advisory-scorecard": [
        "advisory",
        "briefings",
        "ai-data-governance"
    ],
    "advisory-rollout": [
        "advisory",
        "thinking",
        "ai-data-governance"
    ],
    "advisory-decision": [
        "advisory",
        "briefings",
        "ai-data-governance"
    ],
    "advisory-leadership": [
        "advisory",
        "impact",
        "briefings"
    ],
    "advisory-renewal": [
        "advisory",
        "briefings",
        "thinking"
    ],
    "advisory-market-signals": [
        "advisory",
        "thinking",
        "impact"
    ],
    "advisory-market-demo": [
        "advisory",
        "thinking",
        "briefings"
    ],
    "readers": [
        "briefings",
        "thinking",
        "advisory"
    ],
    "advisory-access": [
        "advisory",
        "readers",
        "briefings"
    ],
    "analytics": [
        "thinking",
        "briefings",
        "advisory"
    ],
    "privacy": [
        "home",
        "thinking",
        "advisory"
    ]
})
_PAGE_COPY.update({
    "home": [
        "Explore the work behind this portfolio.",
        "Continue with leadership experience, published perspectives or executive advisory."
    ],
    "briefings": [
        "Take the next step from the briefings.",
        "Explore the wider writing, access the reader library or consider an executive decision-support service."
    ],
    "briefing": [
        "Continue beyond this briefing.",
        "Read other executive decisions, explore the wider analysis or examine the Advisory services."
    ],
    "advisory": [
        "Explore the evidence behind the advice.",
        "Move from executive decision support to related briefings and the leadership experience behind the approach."
    ],
    "advisory-scorecard": [
        "Continue with the wider decision.",
        "Explore the other Advisory services, relevant briefings and the governance approach."
    ],
    "advisory-rollout": [
        "Connect rollout readiness with the wider work.",
        "Continue with Advisory, published analysis or the governance principles behind adoption."
    ],
    "advisory-decision": [
        "Continue beyond the investment choice.",
        "Explore Advisory, executive briefings and practical governance considerations."
    ],
    "advisory-leadership": [
        "Connect leadership with real decisions.",
        "Explore related Advisory support, leadership experience and executive briefings."
    ],
    "advisory-renewal": [
        "Revisit the wider portfolio question.",
        "Explore Advisory, executive briefings and other perspectives on AI investment."
    ],
    "advisory-market-signals": [
        "Put market evidence in context.",
        "Continue with Advisory, the published analysis or leadership experience."
    ],
    "advisory-market-demo": [
        "Continue beyond the market example.",
        "Explore the Advisory offer, published perspectives and executive briefings."
    ],
    "readers": [
        "Continue exploring the portfolio.",
        "Discover the complete briefings collection, wider writing and available Advisory services."
    ],
    "advisory-access": [
        "Continue exploring the portfolio.",
        "Review the Advisory services, visit your Reader library or explore executive briefings."
    ],
    "analytics": [
        "Explore the published work.",
        "Continue with executive perspectives, briefings or Advisory services."
    ],
    "privacy": [
        "Return to the portfolio.",
        "Explore the portfolio, read published perspectives or review the Advisory services."
    ]
})


# The Market Signals public page has an established three-step visitor journey:
# Advisory overview, historical sample, then the full member review. Preserve
# those actual destinations within the common footer component.
_CARDS.update({
    "advisory-market-demo": (
        "Historical market evidence", "Explore the Market Observatory",
        "Examine the historical observations, their sources and limitations.",
        "Open the observatory",
    ),
    "advisory-access&view=market-signals": (
        "Member research", "Access the complete market review",
        "Open the verified Advisory account to work with the full report.",
        "Open the market review",
    ),
})
_PAGE_ROUTES["advisory-market-signals"] = (
    "advisory", "advisory-market-demo", "advisory-access&view=market-signals",
)
_PAGE_COPY["advisory-market-signals"] = (
    "Continue from the market evidence.",
    "Return to Advisory, examine the historical example or open the full member review.",
)


def _destinations_for(page: str) -> tuple[Destination, ...]:
    if page == "about":
        return DESTINATIONS
    if page not in _PAGE_ROUTES:
        raise ValueError(f"Unsupported portfolio navigation page: {page}")

    routes = list(_PAGE_ROUTES[page])
    # Never advertise a disabled Advisory service to a regular visitor.
    # Verify admin status through the established authorization function.
    if page != "advisory-market-signals" and any(
        route in {"advisory-decision", "advisory-rollout", "advisory-scorecard",
                  "advisory-leadership", "advisory-renewal", "advisory-market-demo"}
        for route in routes
    ):
        from advisory_service_visibility import (
            PAGE_SERVICES, service_enabled, viewer_is_admin,
        )
        admin = viewer_is_admin()
        routes = [
            route for route in routes
            if route not in PAGE_SERVICES
            or service_enabled(PAGE_SERVICES[route], admin=admin)
        ]
    for fallback in ("briefings", "thinking", "impact", "ai-data-governance", "about", "advisory", "home"):
        if len(routes) >= 3:
            break
        if fallback != page and fallback not in routes:
            routes.append(fallback)
    return tuple(
        Destination(f"{index:02d}", *_CARDS[route], route,
                    f"{page}_next_{route.replace('&view=', '_').replace('-', '_')}")
        for index, route in enumerate(routes[:3], 1)
    )

_CARDS.update({
    "work-value-loop": ("Decision-support product", "AI Decision Studio", "Explore the Work–Value Loop methodology and its decision instruments.", "Explore AI Decision Studio"),
    "work-value-demo": ("Public case lab", "Interactive case", "Explore the vehicle turnaround example and change its evidence, controls and economics.", "Explore the interactive case"),
    "work-value-demo&view=assess": ("Public assessment", "Start with a business problem", "Receive proportionate preliminary guidance before opening the full Workbench.", "Start assessment"),
    "work-value-demo&view=guide": ("Public handbook", "User handbook", "Understand the methodology, tools and interpretation of results.", "Read the user handbook"),
    "readers&methodology=work-value-loop": ("Your assessment", "My workspace", "Use your verified Reader account to assess your own process.", "Open your workspace"),
})
_PAGE_ROUTES.update({
    "work-value-loop": ("work-value-demo&view=assess", "work-value-demo&view=guide", "readers&methodology=work-value-loop"),
    "work-value-demo": ("work-value-loop", "work-value-demo&view=guide", "readers&methodology=work-value-loop"),
})
_PAGE_COPY.update({
    "work-value-loop": ("Put the methodology into practice.", "Explore the case, read the handbook or open your own assessment workspace."),
    "work-value-demo": ("Go beyond the illustrative comparison.", "Return to the product overview, consult the handbook or open your own assessment workspace."),
})


def portfolio_next_navigation(page: str) -> str:
    if page == "analytics":
        return _owner_next_navigation(page)
    from site_journey import closing, query
    q = query()
    if page == "thinking" and q.get("page") == "newsletter":
        page = "newsletter"
    return closing(page, q)


def _owner_next_navigation(page: str) -> str:
    """Render the same three-card closing design, tailored to the current page."""
    if page not in _PAGE_COPY:
        raise ValueError(f"Unsupported portfolio navigation page: {page}")
    destinations = _destinations_for(page)
    title, introduction = _PAGE_COPY[page]
    cards = []
    for dest in destinations:
        cards.append(
            f'<a class="about-next-card" href="?page={escape(dest.page, quote=True)}" '
            f'target="_self" data-hq-event="{escape(dest.analytics_event, quote=True)}">'
            '<span class="about-next-card-head">'
            f'<span class="about-next-card-category">{escape(dest.category)}</span>'
            f'<span class="about-next-card-number" aria-hidden="true">{dest.number}</span>'
            '</span>'
            f'<strong class="about-next-card-title">{escape(dest.title)}</strong>'
            f'<span class="about-next-card-description">{escape(dest.description)}</span>'
            '<span class="about-next-card-action">'
            f'<span>{escape(dest.call_to_action)}</span>'
            '<span class="about-next-card-arrow" aria-hidden="true">↗</span>'
            '</span></a>'
        )

    # Contact itself has clear direct-contact actions in its own footer;
    # repeating a Contact CTA in the closing navigator would go nowhere.
    if page == "contact":
        secondary = (
            '<span>Interested in the person behind the work?</span>'
            '<a href="?page=about" target="_self" '
            'data-hq-event="contact_next_about">Read About '
            '<span aria-hidden="true">↗</span></a>'
        )
    else:
        secondary = (
            '<span>Would you rather start a conversation?</span>'
            '<a href="?page=contact" target="_self" '
            f'data-hq-event="{page}_next_contact">Get in touch '
            '<span aria-hidden="true">↗</span></a>'
        )
    if page in {"presence", "certifications"}:
        secondary += (
            '<a class="btn text" href="?page=cv" target="_self" '
            f'data-hq-event="cv_choices_{page}_closing">View &amp; download my CV '
            '<span aria-hidden="true">→</span></a>'
        )
    return (
        f'<section class="about-next portfolio-next" id="{escape(page, quote=True)}-continue" '
        f'data-analytics-section="{escape(page, quote=True)}-next-destinations" '
        f'aria-labelledby="{escape(page, quote=True)}-next-title">'
        '<div class="container">'
        '<div class="about-next-header">'
        '<div><p class="eyebrow">Where to next?</p>'
        f'<h2 id="{escape(page, quote=True)}-next-title">{escape(title)}</h2></div>'
        f'<p>{escape(introduction)}</p>'
        '</div>'
        '<nav class="about-next-grid" aria-label="Continue exploring the portfolio">'
        + "".join(cards) + '</nav>'
        f'<div class="about-next-contact">{secondary}</div>'
        '</div></section>'
    )


def about_next_navigation() -> str:
    """Backwards-compatible About renderer used by the live About page."""
    return portfolio_next_navigation("about")
