"""Place one contextual next step after editorial reading and before the footer."""
from __future__ import annotations

from site_journey import LABEL, closing, query

LANDING_PAGES = frozenset(LABEL)


def inject_portfolio_continuation(
    document: str, page: str, *, article_slug: str = "", weekly_archive: bool = False
) -> str:
    # Welcome ends with a personal contact invitation and the shared footer.
    if page == "welcome":
        return document
    if page not in LANDING_PAGES or "<main" not in document or "</main>" not in document:
        return document
    if 'class="about-next portfolio-next"' in document:
        return document
    q = query()
    if article_slug:
        q["article"] = article_slug
    if weekly_archive:
        q["weekly_ai"] = "archive"
    index = document.rfind("</main>")
    return document[:index] + closing(page, q) + document[index:]
