"""Single UTC release boundary for the 2027 Executive Handbooks.

The matching database policy independently enforces the same boundary.
"""
from datetime import datetime, timezone

RELEASE_AT = datetime(2026, 12, 22, 7, 0, tzinfo=timezone.utc)
RELEASE_LABEL = "22 December at 08:00 CET"
RELEASE_CTA = "Available 22 December · 08:00 CET"


def handbooks_available(now: datetime | None = None) -> bool:
    return (now if now is not None else datetime.now(timezone.utc)) >= RELEASE_AT
