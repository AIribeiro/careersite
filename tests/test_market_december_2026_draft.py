"""Independent Market Signals December 2026 editorial gate (draft-only).

The future 16–17 December sources have not been released at the 12 December
editorial cutoff. This test protects against accidental publication and
against leakage of private career data into independent customer research.
"""
from pathlib import Path
import json
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"docs"/"market_signals"

class MarketSignalsDecemberDraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((BASE/"DECEMBER_2026_DRAFT_MANIFEST.json").read_text(encoding="utf-8"))
        cls.draft=(BASE/"DECEMBER_2026_EXECUTIVE_DRAFT.md").read_text(encoding="utf-8")
        cls.policy=(BASE/"INDEPENDENT_RESEARCH_EDITORIAL_STANDARD.md").read_text(encoding="utf-8")
        cls.runbook=(BASE/"OWNER_MANAGEMENT_RUNBOOK.md").read_text(encoding="utf-8")

    def test_not_customer_published(self):
        m=self.manifest
        self.assertEqual(m["status"],"draft_internal_hold")
        self.assertIs(m["publish"],False)
        self.assertIsNone(m["issue_date"])
        self.assertEqual(m["target_release_date"],"2026-12-18")
        self.assertTrue(m["original_previous_edition_preserved"])
        self.assertTrue(m["no_private_career_evidence"])
        self.assertTrue(m["current_unapproved_upstream_records_disallowed_from_publication"])

    def test_hard_gates_and_future_release_chronology(self):
        m=self.manifest
        self.assertEqual(len(m["required_future_releases"]),2)
        names=[x["publisher"] for x in m["required_future_releases"]]
        self.assertEqual(names,["Arbetsförmedlingen","Konjunkturinstitutet"])
        for x in m["required_future_releases"]:
            self.assertEqual(x["status"],"not_yet_published")
            self.assertLess(x["planned_release"][:10],m["target_release_date"])
        self.assertGreaterEqual(len(m["qa_gates"]),7)
        self.assertIn("16 December",self.draft)
        self.assertIn("17 December",self.draft)
        self.assertIn("HOLD",self.draft)

    def test_independent_source_register(self):
        sources=self.manifest["primary_evidence"]
        self.assertGreaterEqual(len({x["source_key"] for x in sources}),5)
        for source in sources:
            self.assertTrue(source["url"].startswith("https://"))
            self.assertTrue(source["status"] in (
                "verified_upstream_pending_edition_source_approval",
                "verified_upstream_source_family_needs_review",
                "hold_period_reconciliation_and_mislabeled_december_mtd"))
        for publisher in ["Arbetsförmedlingen","SCB","Konjunkturinstitutet","Brainville","TechSverige"]:
            self.assertIn(publisher,self.draft)
        self.assertIn("JOBTECH",self.draft.upper())
        self.assertIn("November seasonality",self.draft)

    def test_executive_usefulness_and_counterargument(self):
        for phrase in ["Executive assessment","Perspective 1","Perspective 2","Perspective 3",
                       "Perspective 4","Perspective 5","Counter-reading",
                       "Reversal evidence","Conditional outlook","Executive decisions"]:
            self.assertIn(phrase,self.draft)
        self.assertGreaterEqual(self.draft.count("**Decision:**"),5)
        self.assertGreaterEqual(self.draft.count("**Counter-reading:**"),5)
        self.assertGreaterEqual(self.draft.count("**Reversal evidence:**"),5)
        self.assertIn("Humanizer 2.1",self.policy)
        self.assertIn("private",self.policy.lower())
        self.assertIn("PUBLIC_ADVISORY",self.runbook)

    def test_separation_and_immutability(self):
        combined=self.draft+" "+self.policy+" "+json.dumps(self.manifest)
        for prohibited in [
            "salary_floor_sek_month", "leoVegas", "kpmg", "personal job offer probability",
            "probability_working_30d", "private recruiter message", "a-kassa claimant"
        ]:
            self.assertNotIn(prohibited.lower(),combined.lower())
        self.assertIn("not published",combined.lower())
        self.assertIn("new immutable edition",self.draft.lower())

if __name__=="__main__":
    unittest.main()
