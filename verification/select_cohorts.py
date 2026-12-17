"""Select a documented Chicago discovery verification cohort; no row-level output by default.

Run from Civic311 research workspace with the existing v0.3 civic311.py and
configs/chicago-q1-2026.json. Use --private-manifest ONLY in private storage.
The stage-2 stratified sample is for audit design, not evidence of violations.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

SEED = "Civic311-Q1-2026-protocol-2026-12-17-v1"
SAMPLE_BUDGET = 60

def select(a):
    complete = a[a.status.eq("completed")]
    candidates = complete[complete.active]
    comparison = complete[~complete.active & complete.orders.eq(2) & complete.duplicate.eq(False)]
    # Other linked, unflagged completed requests; do not include the whole
    # two-order comparison cohort again. Cases with no linked order cannot
    # be evaluated by this detector and belong to a separate evidence-gap study.
    pool = complete[~complete.active & complete.orders.gt(0) & ~complete.index.isin(comparison.index)].copy()
    pool["order_band"] = pool.orders.map(lambda n:"one" if n==1 else "two" if n==2 else "three_plus")
    pool["duplicate_band"] = pool.duplicate.map(lambda x:"duplicate" if x else "nonduplicate")
    strata = list(pool.groupby(["month","order_band","duplicate_band"],sort=True))
    if len(strata)>SAMPLE_BUDGET or len(pool)<SAMPLE_BUDGET:
        raise ValueError("Sample budget incompatible with strata")
    # Allocate at least one per stratum; then add one at a time to largest
    # remaining population-per-next-slot ratio. Fixed lexicographic tie order.
    # Reproducible pseudorandom sampling without replacement within each stratum.
    quota={key:1 for key,_ in strata}
    size={key:len(group) for key,group in strata}
    while sum(quota.values())<SAMPLE_BUDGET:
        key=max((k for k in quota if quota[k]<size[k]),key=lambda k:(size[k]/(quota[k]+1),k))
        quota[key]+=1
    samples=[]; allocation=[]
    for key,group in strata:
        rng=random.Random(int(hashlib.sha256((SEED+"|"+str(key)).encode()).hexdigest(),16))
        ids=rng.sample(sorted(group.index),quota[key])
        samples.extend(ids)
        allocation.append({"month":key[0],"order_band":key[1],"duplicate_band":key[2],
                           "population":size[key],"sample":len(ids),"design_weight":size[key]/len(ids)})
    assert set(candidates.index).isdisjoint(comparison.index)
    assert set(samples).isdisjoint(candidates.index) and set(samples).isdisjoint(comparison.index)
    assert len(samples)==SAMPLE_BUDGET and len(set(samples))==SAMPLE_BUDGET
    counts={"discovery_active_order_candidates":len(candidates),
            "two_order_nonduplicate_comparison_census":len(comparison),
            "other_linked_unflagged_pool":len(pool),
            "additional_stratified_sample":len(samples),
            "stage1_total":len(candidates)+len(comparison),
            "stage1_and_2_total":len(candidates)+len(comparison)+len(samples),
            "no_linked_order_completed_excluded_from_status_detector_evaluation":int(complete.orders.eq(0).sum()),
            "candidate_order_count":{str(k):int(v) for k,v in candidates.orders.value_counts().sort_index().items()}}
    report={"seed":SEED,"sample_budget":SAMPLE_BUDGET,"counts":counts,"strata":allocation,
            "notes":["Candidates and comparisons are not validated outcome labels.",
                     "Chicago is discovery; this protocol is not a historical preregistration.",
                     "Stage 2 weights apply only to the other linked unflagged pool. The two-order comparison is a census and has weight 1.",
                     "Missing evidence must be reported as indeterminate; no available case may be silently dropped."]}
    private={"stage1_candidates":list(map(str,candidates.index)),
             "stage1_comparison":list(map(str,comparison.index)),
             "stage2_sample":list(map(str,samples))}
    return report,private

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine-dir",required=True,type=Path)
    p.add_argument("--input-dir",required=True,type=Path)
    p.add_argument("--aggregate-output",required=True,type=Path)
    p.add_argument("--private-manifest",type=Path)
    args=p.parse_args()
    sys.path.insert(0,str(args.engine_dir.resolve()))
    from civic311 import load_inputs,group_requests
    c=json.loads((args.engine_dir/"configs/chicago-q1-2026.json").read_text())
    d,_=load_inputs(sorted(args.input_dir.glob("*.xlsx")),c)
    a=group_requests(d)
    report,private=select(a)
    args.aggregate_output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    if args.private_manifest:
        args.private_manifest.write_text(json.dumps(private,indent=2)+"\n")
    print(json.dumps(report["counts"],indent=2))
if __name__=="__main__":
    main()
