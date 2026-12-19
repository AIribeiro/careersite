"""Executive AI Briefing reading policy: one calendar month of early access.

The original publication instant controls access; all published briefings
open automatically at their next-month anniversary, including the latest.
Calendar boundaries are Europe/Stockholm. Month-end anniversaries clamp to
the final date of the next month. Missing publication metadata fails closed.
Personal library functions and protected file downloads remain independent.
"""
from __future__ import annotations

from calendar import monthrange
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from article_access import first_published_at

STOCKHOLM = ZoneInfo("Europe/Stockholm")


def briefing_unlock_at(article) -> datetime | None:
    first = first_published_at(article)
    if first is None:
        return None
    local = first.astimezone(STOCKHOLM)
    year, month = (local.year + 1, 1) if local.month == 12 else (local.year, local.month + 1)
    day = min(local.day, monthrange(year, month)[1])
    return local.replace(year=year, month=month, day=day).astimezone(timezone.utc)


def briefing_is_locked(article, *, now: datetime | None = None) -> bool:
    if str(getattr(article, "kind", "") or "").strip().casefold() != "executive briefing":
        return False
    if str(getattr(article, "status", "") or "").casefold() != "published":
        return False
    expiry = briefing_unlock_at(article)
    if expiry is None:
        return True
    clock = now or datetime.now(timezone.utc)
    if clock.tzinfo is None:
        clock = clock.replace(tzinfo=timezone.utc)
    return clock.astimezone(timezone.utc) < expiry
