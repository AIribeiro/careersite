"""Weekly AI uses the same publication gate as editorial Articles.

The newest covered week among published issues stays Premium regardless of age.
A superseded issue becomes public only after 168 hours from its original
publication. Drafts, issue dates and later edits never start or end the window.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, TYPE_CHECKING

from article_access import EARLY_ACCESS_DURATION, first_published_at

if TYPE_CHECKING:
    from site_cms import CmsArticle


def latest_weekly_ai_slug(published: Iterable["CmsArticle"]) -> str | None:
    from thinking_weekly_brief import edition_order_key, is_weekly_brief
    eligible = [
        item for item in published
        if is_weekly_brief(item)
        and str(item.status).casefold() == "published"
        and first_published_at(item) is not None
        and str(item.slug or "")
    ]
    if not eligible:
        return None
    return str(max(eligible, key=edition_order_key).slug)


def weekly_ai_is_premium(
    article: "CmsArticle", *, published: Iterable["CmsArticle"] | None = None,
    now: datetime | None = None,
) -> bool:
    """Fail closed if publication timing or the actual successor is unknown."""
    from thinking_weekly_brief import is_weekly_brief
    if not is_weekly_brief(article) or str(article.status).casefold() != "published":
        return False
    first = first_published_at(article)
    if first is None:
        return True
    clock = now or datetime.now(timezone.utc)
    if clock.tzinfo is None:
        clock = clock.replace(tzinfo=timezone.utc)
    if clock.astimezone(timezone.utc) < first + EARLY_ACCESS_DURATION:
        return True
    if published is None:
        from site_cms import fetch_published_articles
        try:
            published = fetch_published_articles()
        except (RuntimeError, ValueError, TimeoutError):
            return True
    latest = latest_weekly_ai_slug(published)
    return not latest or str(article.slug) == latest
