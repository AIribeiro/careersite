"""Publication boundaries for public editorial readers: pure policy tests."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from article_access import article_is_locked, first_published_at
from weekly_ai_reader_access import latest_weekly_ai_slug, weekly_ai_is_premium
from briefing_reader_access import briefing_is_locked, briefing_unlock_at

UTC = timezone.utc

def item(kind, slug, date, status="published"):
    return SimpleNamespace(kind=kind, slug=slug, published_at=date, status=status,
                           category="Weekly AI" if kind == "Weekly Brief" else "Governance",
                           updated_at="2030-01-01T10:00:00Z")

class ReleaseWindowsTests(unittest.TestCase):
    def test_article_and_weekly_require_both_conditions(self):
        for kind, predicate in (("Article", article_is_locked), ("Weekly Brief", weekly_ai_is_premium)):
            previous = item(kind, "previous", "2026-12-01T12:00:00Z")
            successor = item(kind, "successor", "2026-12-03T12:00:00Z")
            expiry = first_published_at(previous) + timedelta(days=7)
            with self.subTest(kind=kind):
                self.assertTrue(predicate(previous, published=[previous, successor], now=expiry - timedelta(microseconds=1)))
                self.assertFalse(predicate(previous, published=[previous, successor], now=expiry))
                self.assertTrue(predicate(previous, published=[previous], now=expiry + timedelta(days=365)))
                self.assertTrue(predicate(successor, published=[previous, successor], now=expiry + timedelta(days=365)))

    def test_weekly_uses_actual_publication_not_iso_week_date_or_revision(self):
        previous = item("Weekly Brief", "weekly-ai-2026-12-18", "2026-12-18T18:00:00Z")
        delayed = item("Weekly Brief", "weekly-ai-2026-12-11", "2026-12-22T18:00:00Z")
        draft = item("Weekly Brief", "weekly-ai-2026-12-25", "2026-12-25T18:00:00Z", "draft")
        self.assertEqual(latest_weekly_ai_slug([previous, delayed, draft]), delayed.slug)

    def test_briefings_unlock_at_calendar_month_even_when_latest(self):
        b = item("Executive Briefing", "briefing", "2026-11-19T13:00:00+01:00")
        unlock = datetime(2026, 12, 19, 12, tzinfo=UTC)
        self.assertEqual(briefing_unlock_at(b), unlock)
        self.assertTrue(briefing_is_locked(b, now=unlock - timedelta(microseconds=1)))
        self.assertFalse(briefing_is_locked(b, now=unlock))
        self.assertFalse(briefing_is_locked(b, now=unlock + timedelta(days=1)))

    def test_briefing_month_end_and_dst_keep_stockholm_local_time(self):
        b = item("Executive Briefing", "briefing", "2027-01-31T12:00:00+01:00")
        self.assertEqual(briefing_unlock_at(b), datetime(2027, 2, 28, 11, tzinfo=UTC))
        b.published_at = "2027-03-15T12:00:00+01:00"
        self.assertEqual(briefing_unlock_at(b), datetime(2027, 4, 15, 10, tzinfo=UTC))

    def test_missing_dates_fail_closed_and_unpublished_content_is_not_entitled(self):
        b = item("Executive Briefing", "briefing", "invalid")
        w = item("Weekly Brief", "weekly", "")
        self.assertTrue(briefing_is_locked(b))
        self.assertTrue(weekly_ai_is_premium(w, published=[w]))
        self.assertFalse(briefing_is_locked(item("Article", "article", "")))
        self.assertFalse(weekly_ai_is_premium(item("Article", "article", ""), published=[]))
        self.assertFalse(briefing_is_locked(item("Executive Briefing", "draft", "", "draft")))
        self.assertFalse(weekly_ai_is_premium(item("Weekly Brief", "draft", "", "draft"), published=[]))

if __name__ == "__main__":
    unittest.main()
