import unittest
from datetime import date
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough import new_plan,validate_plan,record
from work_value_improvement import design_candidates,test_candidates,value_comparison,agenda,review_calendar
from work_value_followthrough_pdf import decision_pdf
class ImprovementTests(unittest.TestCase):
    def setUp(self):
        d={**EXAMPLES["report"],"example":False}
        self.s=to_enterprise(d);self.p=new_plan(self.s,d)
    def test_design_and_tests(self):
        self.p["design"]=design_candidates(self.s["project"],"Owner")
        self.assertIn("Source collection",[x["activity"] for x in self.p["design"]])
        self.assertTrue(all(not x["current"] and not x["evidence"] for x in self.p["design"]))
        self.p["measures"][0]["target"]=90
        tests=test_candidates(self.p,self.s["project"],"Owner",include_ai=True)
        self.assertEqual(len(tests),2)
        self.assertIn("90",tests[0]["threshold"])
        self.assertTrue(all(t["result"]=="Not run" for t in tests))
        self.p["tests"].extend(tests)
        self.assertEqual(test_candidates(self.p,self.s["project"],"Owner",include_ai=True),[])
        validate_plan(self.p)
        self.assertTrue(all(not any(g["check"]) for g in self.s["gates"]))
    def test_value_unknown_and_incremental(self):
        v=record(period="Fictional month",scope="Comparable 1000 cases",source="Test only",owner="Owner",volume=1000,a_minutes=12,b_minutes=8,c_minutes=6,b_capture=9000,b_cost=2000,c_capture=3000,c_cost=6000)
        self.p["value_records"]=[v]
        validate_plan(self.p)
        r=value_comparison(v)
        self.assertAlmostEqual(r["redesign_hours"],66.6666667)
        self.assertAlmostEqual(r["incremental_ai_hours"],33.3333333)
        self.assertEqual(r["redesign_monthly"],7000)
        self.assertEqual(r["incremental_ai_monthly"],-3000)
        self.assertIsNone(value_comparison({**v,"c_capture":None})["incremental_ai_monthly"])
        self.assertIsNone(value_comparison({**v,"b_minutes":None})["incremental_ai_hours"])
        self.assertTrue(decision_pdf("Full improvement record",{"title":"Test","revision":1},{"plan":self.p,"revision":1,"source_revision":1}).startswith(b"%PDF-"))
        with self.assertRaises(ValueError):validate_plan({**self.p,"value_records":[{**v,"volume":0}]})
    def test_agenda(self):
        self.p["tasks"][0].update(due="2026-01-01",status="Blocked")
        self.p["reviews"].append(record(date="2026-01-01",decision="Maintain and monitor",reason="Test",owner="Owner",next_review="2026-12-30"))
        self.assertEqual(len(agenda(self.p,date(2026,12,12))),2)
        cal=review_calendar(self.p)
        self.assertIn("BEGIN:VEVENT",cal)
        self.assertNotIn(self.s["project"],cal)
if __name__=="__main__":unittest.main()
