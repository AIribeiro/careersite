"""Source contracts for the opt-in compact QA mode (not a browser E2E test)."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class CompactQATelemetryTests(unittest.TestCase):
    def test_compact_mode_requires_all_three_explicit_signals(self):
        collector = (ROOT / "src/site_analytics.py").read_text(encoding="utf-8")
        self.assertIn("params.get('qa_telemetry') === 'compact'", collector)
        self.assertIn("win.navigator.webdriver === true", collector)
        self.assertIn("incomingSource === 'internal_qa'", collector)
        self.assertIn("['smoke', 'renewal_smoke'].includes", collector)
        self.assertIn("if (compactQa && verboseQaEvents.includes(eventName))", collector)
        self.assertNotIn("'page_view', 'article_view'", collector.split("const verboseQaEvents =")[1].split(";")[0])

    def test_only_routine_health_workflow_opts_in(self):
        routine = (ROOT / ".github/workflows/p0-production-health.yml").read_text(encoding="utf-8")
        analytics = (ROOT / ".github/workflows/analytics-live-periods.yml").read_text(encoding="utf-8")
        self.assertIn("source=internal_qa&role=smoke&qa_telemetry=compact", routine)
        self.assertNotIn("qa_telemetry=compact", analytics)

if __name__ == "__main__":
    unittest.main()
