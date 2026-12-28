# Civic311

Independent municipal data integrity and closure verification framework.

Civic311 analyzes existing 311 request and linked work-order exports. It preserves the many-orders-per-request relationship, screens recorded status combinations, distinguishes evidence gaps, and produces aggregate-only reports. It does **not** determine whether physical work occurred or whether a city violated its closure policy.

## v0.4: actionable verification prototype

Civic311's mission remains improving integrity, transparency and accountability of public service records. The new prototype extends retrospective screening toward evidence-based reconciliation and, after evaluation, advisory checks before closure. It is designed to work alongside existing municipal, county and state systems rather than replace them.

- **Screen** existing source exports and identify candidates/evidence gaps (v0.3).
- **Verify** the applicable locally documented rule against traceable event and association history, rather than treating a current status as historical proof.
- **Reconcile** confirmed rule inconsistencies through supervisor review, unresolved evidence through an evidence-reconciliation queue, and consistent results through routine evidence retention.
- **Prevent** avoidable inconsistencies through future, agency-approved shadow-mode checks; no live write access or automatic closure/reopening is implemented.

[Research design and validation plan](verification/Civic311_Research_Solution.md) · [Runnable prototype](verification/README.md) · [Synthetic review-queue example](verification/example_review_queue.json)

[Standards alignment and research gates](research/standards-alignment.md) — reference-based quality and security guidance; no compliance claim.

```bash
cd verification
python -m unittest discover -v
python closure_review.py --cases example_cases.json --policies example_policies.json --output local_review_queue.json
```

The example agencies are fictional, and no real government policy is embedded. The new prototype is read-only and tests one rule family with two synthetic local vocabularies, not physical repair or all service dispositions. Real-world validation requires appropriate records and policy evidence. No real case history has yet been evaluated by this component. An agency pilot and external evaluation remain future work.

## Chicago baseline (v0.3 research release)

Chicago 311 City Services supplied three workbooks for pothole complaints opened January–March 2026 in response to FOIA F159168-111926 (November 25, 2026). The input file hashes are pinned in the Chicago configuration.

| Metric | Observed |
|---|---:|
| Source rows | 20,662 |
| Unique requests | 20,291 |
| Completed requests | 20,170 |
| Completed requests with active order | 36 (0.178%) |
| Completed duplicate requests without explicit parent-ID evidence | 5,342 |
| Unique requests meeting at least one screen | 5,378 |

Among completed nonduplicate requests with exactly two orders, 35 records with both a closed and active order had a median recorded opening-to-closing interval of 1 minute. All 35 were within 3 minutes. The other 60 had a median of 11,278 minutes (7.83 days). The threshold is exploratory, not a verified false-closure classifier. Status at the time of closure, physical repair, applicable policies and transition histories are unavailable.

[Aggregate dashboard source](docs/index.html) · [Frozen aggregate report](data/chicago-potholes-2026-q1.json) · [Chicago mapping](configs/chicago-q1-2026.json)

Download/open docs/index.html in a browser for an offline interactive dashboard. No API, internet connection, analytics, or raw data is required. GitHub Pages can serve the docs directory; this repository does not assume Pages is enabled.

## Reproduce privately

Requires Python 3.12; install pandas and openpyxl in a virtual environment.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
node tests/dashboard.test.js
python civic311.py --config configs/chicago-q1-2026.json --output chicago-local.json /private/path/to/three-workbooks/*.xlsx
python build_dashboard.py --output local-dashboard.html chicago-local.json
```

The workbook files must match the three pinned SHA-256 hashes. The CLI takes explicit input files and validates the complete source set before writing a report. Names, source file paths, case identifiers, addresses and individual work-order identifiers are excluded from the output. Keep original data outside the repository and review aggregate reports for disclosure risk before publishing. Do not add FOIA attachments, correspondence or microdata.

## Methodology

1. Validate a source-specific column/status configuration, scope, workbook integrity and timestamp format. Unknown or ambiguous status values fail closed.
2. Group all linked rows by request ID. Reject conflicting request metadata, order IDs mapping to inconsistent requests/statuses, and unparseable or negative intervals. The current adapter assumes one work-order ID belongs to one request; a genuine many-to-many schema requires an explicit adapter.
3. Flag completed requests with any mapped active order; identify completed requests without a linked order and duplicate records lacking visible parent identifiers. Report unique review candidates using a set union. Missing duplicate labels are not treated as zero.
4. Compare recorded duration only within completed nonduplicate two-order cohorts (mixed closed and active vs. no active). Other active two-order cases are counted separately. All rates use completed requests as the denominator; monthly cohorts use opening month.
5. Emit aggregate JSON and static, offline dashboard. Do not merge city records automatically.

## Adding a city or state agency

No synthetic results are presented as actual municipal findings. San Antonio, Tampa and any later city must be added only when records arrive and scope and semantics are validated.

Copy the Chicago config into a new release-specific configuration. Replace release ID, city, scope, provenance, timestamp format, exact source-column names, status maps, duplicate flag mapping and source constraints. Remove the Chicago hashes; after obtaining and verifying the new inputs, pin their hashes. A normalized schema requires request_id, request_status, order_id, order_status, opened and closed; duplicate and parent_id are optional. Do not guess meanings. Completed requests must have valid closing timestamps; releases missing necessary fields require a documented new adapter. If an order can genuinely belong to multiple requests or have event-level statuses, preserve those relationships rather than coercing them to this adapter.

Run the CLI for the new release and validate its output. After disclosure review, regenerate the dashboard with the Chicago report plus the new aggregate report:

```bash
python build_dashboard.py --output docs/index.html data/chicago-potholes-2026-q1.json path/to/new-aggregate.json
```

For event-level verification, additionally configure and independently confirm applicable policy versions, status vocabularies, event/linkage completeness and exceptions; see the [verification guide](verification/README.md).

The release selector keeps each cohort distinct. Cross-city comparisons require comparable coverage, service types, status meanings and policy, and are not automatic. Pending cities are not counted as zero.

## Status and limits

The Chicago raw workbooks were reprocessed using this engine. The aggregate counts agree with the phase-two replication baseline. This is an independent research project, not a government audit or peer-reviewed publication. No actual case resolution or time of work-order transition has been independently established. For future validation, obtain event histories and applicable disposition rules, review candidates and matched comparison cases, and record whether evidence explains closure, contradicts policy, or remains indeterminate.

Automated Python tests cover the analysis, guardrails, privacy exclusions and deterministic dashboard generation; the JavaScript test exercises the data/filter contract without a browser. The public repository carries aggregate results and code, not underlying municipal records. AI was used to assist implementation and analysis.
