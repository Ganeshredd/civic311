"""Read-only operational adapter for the Civic311 event-level research prototype.

Policies are externally reviewed configurations, not automatically discovered laws.
No city systems are contacted or altered. Output is private and may contain internal IDs.
"""
import argparse
import json
from collections import Counter
from pathlib import Path
from policy_verify import verify

ACTIONS = {
    "rule_consistent": ("no_rule_exception_detected", "Retain evidence and continue routine review; do not infer physical completion."),
    "rule_inconsistent": ("supervisor_review", "Review linked order and closure rationale; correct records or reopen only if authorized."),
    "indeterminate": ("evidence_reconciliation", "Obtain missing evidence, confirm local disposition policy or reconcile event/linkage history; reassess.")
}

def evaluate(case, policies):
    try:
        if not all(isinstance(case.get(k), str) and case[k].strip() for k in ("jurisdiction","service_type","request_id","policy_id")):
            raise ValueError("Missing jurisdiction, service, request, or policy identifier")
        matches = [p for p in policies if p.get("policy_id")==case["policy_id"] and p.get("jurisdiction")==case["jurisdiction"] and p.get("service_type")==case["service_type"]]
        if len(matches) != 1:
            raise ValueError("No unique locally scoped policy configuration")
        p = matches[0]
        if p.get("rule") != "all_linked_orders_terminal" or p.get("approved_for_review") is not True:
            raise ValueError("Unsupported or unapproved policy configuration")
        if case.get("policy_applicable") is not True:
            raise ValueError("Applicability of policy version not confirmed by reviewer")
        # Enforce local version and vocabulary: input case cannot override these.
        result=verify({**case, "policy_ref":p["policy_ref"], "terminal_statuses":p["terminal_statuses"], "nonterminal_statuses":p["nonterminal_statuses"]})
    except (KeyError,TypeError,ValueError,AttributeError) as e:
        result={"outcome":"indeterminate","reason":str(e),"evidence_refs":[]}
    queue, action=ACTIONS[result["outcome"]]
    return {"jurisdiction":case.get("jurisdiction"),"service_type":case.get("service_type"),"request_id":case.get("request_id"),"policy_id":case.get("policy_id"),**result,"queue":queue,"recommended_action":action}

def run(cases, policies):
    if not isinstance(cases,list) or not isinstance(policies,list) or not all(isinstance(x,dict) for x in cases+policies):
        raise ValueError("Cases and policies must be JSON arrays of objects")
    keys=[(c.get("jurisdiction"),c.get("service_type"),c.get("request_id")) for c in cases]
    if len(set(keys))!=len(keys):
        raise ValueError("Duplicate case key: supply one selected closure per case for this prototype")
    results=[evaluate(c, policies) for c in cases]
    return {"scope":"Single documented closure rule. Not proof of repair or wrongdoing.",
            "count":len(results),"outcomes":dict(Counter(r["outcome"] for r in results)),"private_review_queue":results}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases",type=Path,required=True)
    parser.add_argument("--policies",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    result=run(json.loads(a.cases.read_text()),json.loads(a.policies.read_text()))
    a.output.write_text(json.dumps(result,indent=2)+"\n")

if __name__=="__main__":
    main()
