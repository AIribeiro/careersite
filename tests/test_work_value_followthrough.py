import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from work_value_followthrough import *
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough_pdf import decision_pdf
class FollowthroughTests(unittest.TestCase):
    def setUp(self):
        self.d={**EXAMPLES["invoice"],"example":False}
        self.s=to_enterprise(self.d)
        self.p=new_plan(self.s,self.d)
        self.item={"id":"a1111111-1111-4111-8111-111111111111","title":self.s["project"],"revision":1}
    def test_plan_and_formal_separation(self):
        self.assertEqual(len(self.p["tasks"]),4)
        self.assertEqual(len(self.p["tests"]),2)
        self.assertTrue(all(t["result"]=="Not run" for t in self.p["tests"]))
        self.assertEqual(validate_guided(self.d),self.d)
        self.assertTrue(all(t["status"]=="Not started" for t in self.p["tasks"]))
        self.assertTrue(all(not any(g["check"]) for g in self.s["gates"]))
        self.assertAlmostEqual(self.p["context"]["estimates"]["incremental_ai_monthly"],-1333.333333333333)
        self.assertEqual(len(new_plan(self.s)["tasks"]),5)
        with self.assertRaises(ValueError):new_plan(self.s,EXAMPLES["invoice"])
    def test_measurement(self):
        m={"baseline":20,"target":12,"actual":15,"direction":DIRECTIONS[0]}
        self.assertEqual(measurement(m),("Recorded target not met",5))
        self.assertEqual(measurement({**m,"actual":None}),("Not measured",None))
    def test_validation(self):
        with self.assertRaises(ValueError):validate_plan({**self.p,"priority":"Approved"})
        self.p["tasks"][0]["status"]="Approved"
        with self.assertRaises(ValueError):validate_plan(self.p)
    def test_revision_and_pdf(self):
        row={"assessment_id":self.item["id"],"revision":2,"source_revision":1,"plan":self.p}
        with patch("work_value_followthrough._rows",return_value=[row]) as request:
            save_plan("reader-token",self.item,self.p,row)
            args=request.call_args.args
            self.assertIn("revision=eq.2",args[1])
            self.assertEqual(args[2],"reader-token")
            self.assertEqual(set(args[3]),{"plan"})
        self.assertTrue(decision_pdf("Full improvement record",self.item,row).startswith(b"%PDF-"))
if __name__=="__main__":unittest.main()
