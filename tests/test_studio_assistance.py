import unittest
from work_value_progressive import EXAMPLES,to_enterprise,RISKS
from work_value_followthrough import new_plan,validate_plan
from work_value_assistance import suggested_measures,current_assistance,worksheet,match_patterns
class AssistanceTests(unittest.TestCase):
    def setUp(self):
        self.d={**EXAMPLES["report"],"example":False}
        self.s=to_enterprise(self.d)
        self.p=new_plan(self.s,self.d)
    def test_seed_only_suggestions(self):
        self.assertEqual(len(self.p["measures"]),2)
        self.assertTrue(all(m["baseline"] is None and m["target"] is None and m["actual"] is None for m in self.p["measures"]))
        self.assertFalse(suggested_measures(self.s["project"],self.d["outcome"],"Owner",self.p["measures"]))
        self.assertEqual(validate_plan(self.p),self.p)
        self.assertTrue(all(not any(g["check"]) for g in self.s["gates"]))
    def test_reactive_steps(self):
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Establish the baseline")
        for m in self.p["measures"]:m.update(baseline=10,baseline_source="Fictional observation",baseline_window="Sample")
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Agree what success looks like")
        for m in self.p["measures"]:m["target"]=20
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Prepare the next comparison")
        for m in self.p["measures"]:m.update(actual=20,source="Fictional observation",period="Comparable sample")
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Review the observed results")
        self.p["tasks"][0]["status"]="Blocked"
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Resolve the blocked action")
        self.assertEqual(current_assistance(self.p,self.s,stale=True)["title"],"Reconcile your assessment and plan")
    def test_risk_and_test_failure(self):
        d={**EXAMPLES["invoice"],"example":False,"risk":RISKS[2]}
        s=to_enterprise(d);p=new_plan(s,d)
        self.assertEqual(current_assistance(p,s)["title"],"Confirm accountable scope and controls")
        p["tests"][0]["result"]="Below threshold"
        self.assertEqual(current_assistance(p,s)["title"],"Resolve the test findings")
        self.assertTrue(all(not any(g["check"]) for g in s["gates"]))
    def test_contextual_worksheets(self):
        self.assertIn("invoice receipt",worksheet("Supplier invoice reconciliation","Reduce waiting")["scope"])
        self.assertIn("source collection",worksheet("Weekly management reporting","Reduce manual effort")["scope"])
    def test_missing_sources_and_missed_target(self):
        for m in self.p["measures"]:m.update(baseline=10,target=20,actual=20,baseline_source="Source",baseline_window="Window",source="Source",period="Window")
        self.p["measures"][0]["source"]=""
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Prepare the next comparison")
        self.p["measures"][0]["source"]="Source"
        self.p["measures"][0]["actual"]=21 if self.p["measures"][0]["direction"]=="Lower is better" else 19
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Investigate the gap to target")
    def test_evidence_and_recorded_stop(self):
        from work_value_followthrough import record
        self.p["evidence"].append(record(stage="Diagnose",source="Fictional time study",observation="No measured value yet",date="2026-12-12",owner="Owner"))
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Turn your observations into measures")
        self.p["reviews"].append(record(date="2026-12-12",decision="Stop the proposed change",reason="Fictional stop",owner="Owner",next_review="2027-01-15"))
        self.assertEqual(current_assistance(self.p,self.s)["title"],"Review the recorded stop decision")
    def test_curated_patterns_are_bounded(self):
        rows=[{"code":"K03","terms":["queue","handoff"],"stage":"Diagnose"},{"code":"K06","terms":["payment authority"],"stage":"Prove"},{"code":"K12","terms":["supplier invoice"],"stage":"Reconstruct"}]
        self.assertEqual([x["code"] for x in match_patterns(rows,["Supplier invoice queue and handoff"],("Diagnose","Reconstruct"))],["K03","K12"])
        self.assertEqual(match_patterns(rows,["queueing"],("Diagnose",)),[])
if __name__=="__main__":unittest.main()
