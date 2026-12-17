import copy
import unittest
from policy_verify import verify

def base():
    return {"policy_applicable":True,"policy_ref":"synthetic:policy",
            "complete_history_and_linkage":True,"timestamps_comparable":True,
            "closure_ref":"synthetic:closure","closed_at":"2026-01-01T12:00:00+00:00",
            "terminal_statuses":["closed","canceled"],"nonterminal_statuses":["active"],
            "exception":"not_applicable","exception_ref":"synthetic:exception-check",
            "orders":[{"order_id":"synthetic:A","linked_at":"2026-01-01T11:00:00+00:00",
              "link_ref":"synthetic:link","events":[{"at":"2026-01-01T11:30:00+00:00","status":"active","ref":"synthetic:event"}]}]}
class Tests(unittest.TestCase):
    def test_inconsistent(self):self.assertEqual(verify(base())["outcome"],"rule_inconsistent")
    def test_policy_exception(self):
        x=base();x["exception"]="applicable";self.assertEqual(verify(x)["outcome"],"rule_consistent")
    def test_unknown_exception(self):
        x=base();x["exception"]="unknown";self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_gap(self):
        x=base();x["complete_history_and_linkage"]=False;self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_policy_missing(self):
        x=base();x["policy_ref"]="";self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_timezone_naive(self):
        x=base();x["closed_at"]="2026-01-01T12:00:00";self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_tied_timestamp(self):
        x=base();x["orders"][0]["events"][0]["at"]=x["closed_at"];self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_reopened_later(self):
        x=base();x["orders"][0]["events"][0]["status"]="closed"
        x["orders"][0]["events"].append({"at":"2026-01-01T13:00:00+00:00","status":"active","ref":"synthetic:later"})
        self.assertEqual(verify(x)["outcome"],"rule_consistent")
    def test_later_link(self):
        x=base();x["orders"][0]["events"][0]["status"]="closed"
        later=copy.deepcopy(x["orders"][0]);later["order_id"]="synthetic:B";later["linked_at"]="2026-01-01T14:00:00+00:00";later["events"][0]["status"]="active"
        x["orders"].append(later);self.assertEqual(verify(x)["outcome"],"rule_consistent")
    def test_unmapped_status(self):
        x=base();x["orders"][0]["events"][0]["status"]="unmapped";self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_ambiguous_same_time(self):
        x=base();event=copy.deepcopy(x["orders"][0]["events"][0]);event["status"]="closed";x["orders"][0]["events"].append(event)
        self.assertEqual(verify(x)["outcome"],"indeterminate")
    def test_evidence_ref_missing(self):
        x=base();x["orders"][0]["events"][0]["ref"]="";self.assertEqual(verify(x)["outcome"],"indeterminate")

if __name__=="__main__":unittest.main()
