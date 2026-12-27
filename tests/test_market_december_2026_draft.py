"""Independent Market Signals December 2026 editorial gate (draft-only).

The scheduled releases through 22 December have been verified upstream.
Neither customer edition is approved. This test protects against accidental publication and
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
        cls.jobseeker=(BASE/"DECEMBER_2026_JOBSEEKER_DRAFT.md").read_text(encoding="utf-8")
        cls.policy=(BASE/"INDEPENDENT_RESEARCH_EDITORIAL_STANDARD.md").read_text(encoding="utf-8")
        cls.runbook=(BASE/"OWNER_MANAGEMENT_RUNBOOK.md").read_text(encoding="utf-8")

    def test_not_customer_published(self):
        m=self.manifest
        self.assertEqual(m["status"],"draft_internal_hold")
        self.assertIs(m["publish"],False)
        self.assertIsNone(m["issue_date"])
        self.assertEqual(m["target_release_date"],"2026-12-23")
        self.assertTrue(m["original_previous_edition_preserved"])
        self.assertTrue(m["no_private_career_evidence"])
        self.assertTrue(m["current_unapproved_upstream_records_disallowed_from_publication"])

    def test_hard_gates_and_verified_release_chronology(self):
        m=self.manifest
        self.assertEqual(len(m["required_future_releases"]),3)
        names=[x["publisher"] for x in m["required_future_releases"]]
        self.assertEqual(names,["Arbetsförmedlingen","Konjunkturinstitutet","Konjunkturinstitutet"])
        for x in m["required_future_releases"]:
            self.assertEqual(x["status"],"publisher_released_upstream_verified_pending_customer_approval")
            self.assertEqual(x["actual_publisher_release_date"], x["planned_release"][:10])
            self.assertLessEqual(x["actual_publisher_release_date"],m["source_refresh_as_of"][:10])
            self.assertLess(x["planned_release"][:10],m["target_release_date"])
        self.assertEqual(m["source_refresh_as_of"][:10],"2026-12-27")
        self.assertEqual(len(m["source_refresh_checkpoints"]),5)
        self.assertEqual(
            {r["source_key"]:r["new_upstream_record_count"]
             for r in m["primary_evidence"] if "new_upstream_record_count" in r},
            {"af_labour_market_outlook":7,"ki_economic_forecast":8,
             "ki_konjunkturbarometern":10,"scb_labour_market":8,"af_yrkesbarometer":9})
        self.assertTrue(all(not r["customer_release_approved"]
            for r in m["primary_evidence"] if "customer_release_approved" in r))
        self.assertGreaterEqual(len(m["qa_gates"]),7)
        self.assertIn("16 December",self.draft)
        self.assertIn("17 December",self.draft)
        self.assertIn("22 December 08:00",self.draft)
        self.assertEqual(self.manifest["planned_final_source_release"]["official_publication_time"],"2026-12-22T08:00:00+01:00")
        self.assertIn("HOLD",self.draft)

    def test_december_comparisons_and_occupation_coverage(self):
        evidence = {x["source_key"]:x for x in self.manifest["primary_evidence"]}
        ki = {x["id"]:x for x in evidence["ki_konjunkturbarometern"]["series"]}
        for key, values in {
            "ki_business_confidence_index": (109.4, 107.4, 106.9),
            "ki_business_employment_expectations_3m_net": (7, 7, 4),
            "ki_services_employment_expectations_3m_net": (4, 4, 1),
        }.items():
            self.assertEqual(tuple(ki[key][m] for m in ("oct","nov","dec")),values)
        scb = {x["id"]:x for x in evidence["scb_labour_market"]["series"]}
        self.assertEqual(scb["unemployment_rate_sa"]["v"],8.5)
        self.assertEqual(scb["unemployment_rate_unadjusted"]["v"],7.9)
        af = evidence["af_yrkesbarometer"]
        self.assertEqual((af["taxonomy"],af["lan"]),(29,"00"))
        self.assertEqual(len({x["yb_id"] for x in af["series"]}),14)
        self.assertEqual(sum(x["prognos"] is None for x in af["series"]),5)
        self.assertTrue((ROOT/self.manifest["source_refresh_report"]).is_file())

    def test_independent_source_register(self):
        sources=self.manifest["primary_evidence"]
        self.assertGreaterEqual(len({x["source_key"] for x in sources}),5)
        for source in sources:
            self.assertTrue(source["url"].startswith("https://"))
            self.assertTrue(source["status"] in (
                "verified_upstream_pending_edition_source_approval",
                "verified_upstream_source_family_needs_review",
                "hold_period_reconciliation_and_mislabeled_december_mtd",
                "published_prior_edition_requires_explicit_approval_for_new_evidence_manifest"))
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
        combined=self.draft+" "+self.jobseeker+" "+self.policy+" "+json.dumps(self.manifest)
        for prohibited in [
            "salary_floor_sek_month", "leoVegas", "kpmg", "personal job offer probability",
            "probability_working_30d", "private recruiter message", "a-kassa claimant"
        ]:
            self.assertNotIn(prohibited.lower(),combined.lower())
        self.assertIn("not published",combined.lower())
        self.assertIn("new immutable edition",self.draft.lower())

    def test_two_independent_customer_editions_are_mandatory(self):
        m=self.manifest
        self.assertEqual(m["edition_model_version"],"dual_edition_v1")
        self.assertEqual(set(m["editions"]),{"executive","jobseeker"})
        for key in ("executive","jobseeker"):
            entry=m["editions"][key]
            self.assertEqual(entry["publication_status"],"draft_internal_hold")
            self.assertIn("downloadable",entry["format"])
            self.assertIn("free after",entry["access"])
            self.assertTrue((ROOT/entry["manuscript"]).exists())
        self.assertNotEqual(
            m["editions"]["executive"]["manuscript"],
            m["editions"]["jobseeker"]["manuscript"]
        )
        self.assertTrue(m["shared_evidence_contract"]["release_policy"].startswith("Neither December edition"))
        self.assertTrue(m["previous_edition_unchanged"])
        self.assertIn("one",m["shared_evidence_contract"]["mode"])
        self.assertIn("two",m["shared_evidence_contract"]["mode"])

    def test_jobseeker_is_not_an_executive_summary(self):
        job=self.jobseeker
        for label in (
            "entry-level", "Five ways to read the market",
            "### 01 /", "### 02 /", "### 03 /", "### 04 /", "### 05 /",
            "Your four-week AI & Data career review",
            "Week 1", "Week 2", "Week 3", "Week 4",
            "job descriptions", "Svensk läsarvägledning",
            "not a job board"
        ):
            self.assertIn(label.lower(),job.lower())
        self.assertIn("INTERNAL, UNPUBLISHED",job)
        self.assertIn("Jobseeker Edition",self.policy)
        self.assertIn("Executive Edition",self.policy)
        self.assertIn("two-edition",self.runbook)

    def test_both_perspectives_in_existing_november_product(self):
        landing=(ROOT/"src/page_advisory_market_signals.py").read_text(encoding="utf-8")
        existing=(ROOT/"src/market_jobseeker_edition.py").read_text(encoding="utf-8")
        self.assertIn("Two editions. One evidence base.",landing)
        self.assertIn("Read the Executive Edition",landing)
        self.assertIn("Read the Jobseeker Edition",landing)
        self.assertIn("perspective=jobseeker",landing)
        self.assertIn("def jobseeker_market_pdf",existing)
        self.assertIn("Your four-week job-search plan",existing)
        # December stays in docs as unapproved; do not overwrite old numeric contracts.
        self.assertIn("JOBSEEKER_RELEASE = ",existing)
        self.assertIn("November 2026",existing)

    def test_customer_evidence_frozen_and_private_context_excluded(self):
        x=self.manifest["shared_evidence_contract"]
        self.assertIn("source code",x["identical_across_editions"])
        self.assertIn("revision vintage",x["identical_across_editions"])
        self.assertIn("reader question",x["distinct_across_editions"])
        combined=self.draft+" "+self.jobseeker
        self.assertNotIn("KPMG",combined)
        self.assertNotIn("LeoVegas",combined)
        self.assertIn("same",self.jobseeker.lower())
        self.assertIn("reconciliation",self.jobseeker.lower())

if __name__=="__main__":
    unittest.main()
