import copy
import unittest
from closure_review import evaluate, run
from test_policy_verify import base

def fixtures():
    case={**base(),"jurisdiction":"Example municipality","service_type":"potholes","request_id":"DEMO-001","policy_id":"MUNI-v1"}
    policy={"jurisdiction":case["jurisdiction"],"service_type":case["service_type"],"policy_id":"MUNI-v1","policy_ref":"synthetic:policy","rule":"all_linked_orders_terminal","approved_for_review":True,"terminal_statuses":["closed","canceled"],"nonterminal_statuses":["active"]}
    return case, policy

class OperationalTests(unittest.TestCase):
    def test_action(self):
        c,p=fixtures(); self.assertEqual(evaluate(c,[p])["queue"],"supervisor_review")
    def test_missing_history(self):
        c,p=fixtures(); c["complete_history_and_linkage"]=False
        self.assertEqual(evaluate(c,[p])["queue"],"evidence_reconciliation")
    def test_other_jurisdiction(self):
        c,p=fixtures(); c["jurisdiction"]="Example state agency"
        self.assertEqual(evaluate(c,[p])["outcome"],"indeterminate")
    def test_other_local_vocabulary(self):
        c,p=fixtures(); c.update(jurisdiction="Example state agency",service_type="road maintenance",policy_id="STATE-v2")
        p.update(jurisdiction=c["jurisdiction"],service_type=c["service_type"],policy_id=c["policy_id"],terminal_statuses=["done"],nonterminal_statuses=["assigned"])
        c["orders"][0]["events"][0]["status"]="done"
        self.assertEqual(evaluate(c,[p])["queue"],"no_rule_exception_detected")
    def test_case_cannot_override_policy(self):
        c,p=fixtures(); c["terminal_statuses"]=["active"]; c["nonterminal_statuses"]=["closed"]
        self.assertEqual(evaluate(c,[p])["outcome"],"rule_inconsistent")
    def test_unapproved_policy(self):
        c,p=fixtures(); p["approved_for_review"]=False
        self.assertEqual(evaluate(c,[p])["outcome"],"indeterminate")
    def test_duplicate_case(self):
        c,p=fixtures()
        with self.assertRaises(ValueError): run([c,copy.deepcopy(c)],[p])
    def test_ambiguous_policy(self):
        c,p=fixtures(); self.assertEqual(evaluate(c,[p,p])["outcome"],"indeterminate")
    def test_service_scope(self):
        c,p=fixtures(); c["service_type"]="animal control"
        self.assertEqual(evaluate(c,[p])["outcome"],"indeterminate")
