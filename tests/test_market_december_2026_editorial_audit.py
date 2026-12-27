"""Editorial release-hold QA for the two December 2026 Market Signals drafts.

This is a *local content contract*, not original-source re-verification.
The owner still must approve every December source record and both PDFs.
"""
from pathlib import Path
import json
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/"docs"/"market_signals"

class DecemberMarketSignalsEditorialAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exec=(DOCS/"DECEMBER_2026_EXECUTIVE_DRAFT.md").read_text(encoding="utf-8")
        cls.job=(DOCS/"DECEMBER_2026_JOBSEEKER_DRAFT.md").read_text(encoding="utf-8")
        cls.audit=(DOCS/"DECEMBER_2026_EDITORIAL_AUDIT_20261213.md").read_text(encoding="utf-8")
        cls.manifest=json.loads((DOCS/"DECEMBER_2026_DRAFT_MANIFEST.json").read_text(encoding="utf-8"))

    def test_december_still_unpublished_and_all_sources_need_approval(self):
        m=self.manifest
        self.assertIs(m["publish"],False)
        self.assertEqual(m["status"],"draft_internal_hold")
        self.assertEqual(m["release_readiness"],"not_ready")
        self.assertIs(m["editorial_audit"]["public_content_approved"],False)
        self.assertIs(m["editorial_audit"]["evidence_manifest_approved"],False)
        self.assertIs(m["editorial_audit"]["both_pdf_generated"],False)
        self.assertEqual(m["specialist_min_version"],"1.2.0")
        self.assertEqual(set(m["editions"]),{"executive","jobseeker"})
        self.assertTrue(all(x["customer_release_approved"] is False for x in m["primary_evidence"]))
        self.assertEqual(set(m["customer_claim_policy"]["quarantined_sources"]),
                         {"techsverige_market_analysis","af_jobtech_target_demand"})

    def test_no_directional_claim_from_quarantined_jobtech_count(self):
        self.assertIn("### Quarantined inputs — editorial reconciliation only",self.exec)
        before_quarantine=self.exec.split("### Quarantined inputs",1)[0]
        self.assertNotIn("22, November",before_quarantine)
        self.assertNotIn("29 in October",before_quarantine)
        self.assertIn("**excluded from the December directional assessment**",self.job)
        self.assertIn("different upper-age limits",self.job)
        self.assertIn("not establish",self.job.lower())
        for s in ["2026-12-10","November","hold_period_reconciliation_and_mislabeled_december_mtd"]:
            self.assertIn(s,json.dumps(self.manifest))

    def test_af_denominator_and_counterevidence(self):
        for body in (self.exec,self.job):
            for token in ("16–65","16–66","27,658","27,567","144,727","119,400"):
                self.assertIn(token,body)
            self.assertIn("not",body.lower())
        self.assertIn("4,317",self.exec)
        self.assertIn("4,089",self.exec)
        self.assertIn("not scb aku",self.audit.lower())

    def test_ai_adoption_measurements_keep_population_and_survey_break(self):
        for body in (self.exec,self.job):
            self.assertIn("49%",body)
            self.assertIn("85%",body)
            self.assertIn("2026",body)
            self.assertTrue("industry" in body.lower() or "sector" in body.lower())
            self.assertIn("2025",body)
        self.assertIn("62%",self.job)
        self.assertIn("non-users who considered but chose not to adopt AI",self.job)
        self.assertIn("source review",self.exec.lower())

    def test_ki_and_brainville_not_misrepresented_as_ai_hiring(self):
        for body in (self.exec,self.job):
            self.assertIn("107.4 to 106.9",body)
            self.assertIn("+7 to +4",body)
            self.assertIn("+4 to +1",body)
            self.assertIn("8.6% in October to 8.5% in November",body)
            self.assertNotIn("108.0",body)
            self.assertIn("Brainville",body)
            self.assertIn("23.8%",body)
            self.assertIn("not",body.lower())
        self.assertIn("next three months slipped from +7 to +4",self.exec)
        self.assertIn("cannot establish that AI consultants",self.exec)
        self.assertIn("cross-discipline",self.job)

    def test_independent_publication_gate_and_editorial_source_integrity(self):
        m=self.manifest
        self.assertEqual(m["target_release_date"],"2026-12-23")
        self.assertEqual(
            [x["status"] for x in m["required_future_releases"]],
            ["publisher_released_upstream_verified_pending_customer_approval",
             "publisher_released_upstream_verified_pending_customer_approval",
             "publisher_released_upstream_verified_pending_customer_approval"])
        self.assertIn("16 December",self.exec)
        self.assertIn("17 December",self.exec)
        self.assertIn("22 December",self.exec)
        self.assertIn("22 December",self.job)
        self.assertIn("source-checked candidate",self.job.lower())
        self.assertIn("no representative direct employer-requirements dataset",self.job.lower())
        self.assertIn("Source verification is not customer approval",self.job)
        self.assertIn("source approval",self.audit)
        self.assertIn("advisory sales incentive",self.audit.lower())

    def test_no_personal_cos_data_or_private_interview_in_public_manuscripts(self):
        combined=(self.exec+" "+self.job).lower()
        for prohibited in ["leovegas","kpmg","betsson","probability_working_30d",
                           "salary_floor_sek_month","jair's interviews","monthly a-kassa"]:
            self.assertNotIn(prohibited,combined)
        self.assertIn("Jobseeker Edition",self.job)
        self.assertIn("Executive Edition",self.exec)

if __name__=="__main__":
    unittest.main()
