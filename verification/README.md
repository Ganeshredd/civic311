# Civic311 operational verification proof of concept

Read Civic311_Research_Solution.md for the research design, evaluation protocol and limitations.
Uses Python's standard library for the demonstration. The examples are explicitly synthetic and not claims about any government.
Run from this directory:

    python -m unittest discover -v
    python closure_review.py --cases example_cases.json --policies example_policies.json --output local_review_queue.json

Output is a private review queue with evidence references and suggested action. This prototype never changes an agency record, calls an API, or contacts anyone. Keep real case-level input and output private. No real government policy is shipped. Each policy must be documented and approved for use by the responsible reviewers. Confirm version applicability, completeness of evidence and exception decisions independently. One selected closure per case, one verified historical link per order, and one supported rule family are required. For other cases, extend and validate the rule module rather than silently force a mapping. The test fixtures demonstrate rule behavior, not actual municipal performance.

The separate cohort_summary.json records a reproducible Chicago validation sample design; it is not a labeled evaluation. Optional select_cohorts.py requires the previous Civic311 v0.3 engine/config and the three private workbooks plus its dependencies. Run it from your private workspace:

    python select_cohorts.py --engine-dir /path/to/civic311 --input-dir /path/to/private-workbooks --aggregate-output cohort_summary_check.json

Do not publish private manifests or case-level output. This directory includes no raw government records. For real evidence and case-level outputs, use paths outside the repository; the included Chicago cohort summary is aggregate-only.
