# Civic311: From records screening to service integrity and verification

**Venkataganesh Reddy Annapureddy | Independent research | December 17, 2026**  
**Research direction:** Preserve Civic311's original focus on integrity, transparency and accountability of government service records. Extend its detection method into an actionable, configurable, evidence-based solution. This is a research design and prototype, not an official audit or deployed municipal product.

## 1. Problem and practical research question

A service request can be administratively closed while remaining work, a duplicate, a referral, an exception or an unresolved discrepancy is not clearly represented. Existing public status records may not distinguish these outcomes. The objective is to help public agencies verify whether their reported service dispositions are supported by evidence, resolve discrepancies, and communicate what happened more accurately.

**Research question:** Can a policy-aware, interoperable verification layer improve the reliability of recorded nonemergency service dispositions, reduce avoidable reconciliation work and preserve meaningful transparency across agencies with different workflows?

Do not claim that a closed administrative record proves repair; nor assume that every active order is an improper closure. Distinguish a request's disposition, each work order's lifecycle, and independent evidence of service delivery. Support different local policies rather than impose one closure rule nationally. This makes the design relevant to cities, counties and state service desks, including places without a 311-branded system. Applicability must be established for each workflow.

## 2. Architecture and operational solution

1. **Ingest:** Read exports or authorized API responses from incumbent systems. Start with offline CSV/Excel imports; use Open311 GeoReport v2 where available for public request fields. Internal order linkage, history, disposition, timestamps and policy evidence may require additional authorized data.
2. **Normalize:** Maintain jurisdiction, department, service type, namespaced request/order keys, lifecycle timestamps and timezone/precision, raw and mapped status, event and linkage histories, disposition reason, parent/referral links, and provenance. Preserve source values; never infer relationships from location alone.
3. **Screen:** Find mixed status records, missing linkage, contradictory events, and ambiguous disposition labels; show counts and denominators. A screen is a lead, not a violation.
4. **Verify:** Reconstruct state at closure from traceable event history. Require documented applicable policy and checked exceptions. Classify the particular rule as consistent, inconsistent or indeterminate. Do not infer physical resolution or culpability. Where policy permits transfer, duplicate disposition or another administrative closure, require locally defined evidence. Support separate modules for other rules over time.
5. **Reconcile:** Assign a private review queue to accountable staff with reason, references and recommended next step. Reviewers can obtain missing evidence, correct linkage or metadata, reconcile status across systems, or reopen where authorized. Record disposition, owner, reasons and timestamps to support accountability. The prototype outputs recommendations only; it has no write access.
6. **Prevent:** After retrospective evaluation, trial an advisory pre-closure check in shadow mode. Evaluate false alarms and delay first. A later agency-approved workflow may require a reason or supervisor override for a genuine conflict. Never deny or delay emergency service; initial scope is nonemergency services.
7. **Communicate:** Agencies can separately communicate administrative disposition and actual service outcome when evidenced, e.g. referred, duplicate linked, work pending, verified service delivery, evidence unavailable. State or regional oversight dashboards should aggregate comparable measures and coverage; no public case-level identifiers or misleading league tables.

## 3. Evidence already established (Chicago)

The frozen January–March 2026 pothole release contains 20,662 rows, 20,291 unique service requests, and 20,170 completed requests. The grouping method identifies 36 completed requests with recorded active orders; 35 mixed closed/active two-order cases have recorded closure intervals of 0–3 minutes. Separately, 5,342 completed duplicate requests lack an explicit parent reference in the supplied export, 1,217 without a linked order. These are snapshot observations, not proof that work remained incomplete at closure, that policy was violated, or that the data release is citywide.

The existing 36-case follow-up is the first validation opportunity. Maintain Chicago as a fixed discovery cohort; add San Antonio and Tampa when records arrive, and other jurisdictions only when data and local workflow evidence are available. Anonymous Chicago request status may be unavailable by email. No new public-records requests or fees authorized by this phase.

## 4. Concrete evaluation protocol

- Stage 1: all 36 candidate requests and all 60 other completed nonduplicate requests with exactly two orders. Stage 2, subject to access and available resources: 60 deterministic stratified random cases from 18,857 other linked, unflagged completed requests. The included aggregate selection manifest documents strata and sampling weights. Stage 1 is 96 cases; both total 156. The 1,217 completed requests lacking orders require separate linkage/disposition evaluation; excluding them from the linked-order detector must be explicit.
- Obtain authoritative status and association event times, reason/disposition codes, policy versions and exception evidence. For each case, independent reviewers (ideally an agency subject-matter expert and a second reviewer, blinded to machine output) establish reference labels and source citations, then adjudicate conflicts. A lack of evidence remains indeterminate. Do not use a snapshot flag as ground truth.
- Compare snapshot-only screening to the event-level verifier on the same reference cases. Report precision, recall, false-alert rate, evidence coverage and indeterminate counts; avoid treating abstentions as correct decisions. For a sufficiently supported population estimate, use design weights with stratum-aware uncertainty and report the impact of missing labels. Small samples limit estimates of rare errors.
- Test prospective utility with a willing agency: review-queue time, validated correction yield, false alerts, time to reconcile, and percentage of dispositions supported by appropriate evidence. Baseline review workflow versus advisory mode; randomize or use a staged design when feasible and account for workload/service mix. Report observed changes, not invented savings or causal claims.
- For new jurisdictions, freeze an adapter, policy version and evaluation protocol before examining outcomes. Measure setup effort, schema mapping completeness, portability and failure cases. Do not directly compare raw city rates if scopes, dates, services or policy differ. A successful pilot would support transferability, not establish validation in all 50 states.

## 5. Adoption and security

Offer three adoption levels: export-only retrospective screen for small agencies; internal event-aware review for agencies with suitable data; and later shadow/pre-closure integration with local authorization. Require least-privilege read-only access, private evidence storage, role-based review permissions, documented data retention, evidence references, redacted aggregate reporting and immutable/tamper-evident audit design where appropriate. Hashes can help verify files have not changed relative to a recorded digest; they do not establish that source content is true. No resident contact, addresses or personnel information is necessary for the initial aggregate evaluation. Publicly released microdata may still be sensitive.

## 6. What is built and what is not

The companion ZIP contains a runnable Python proof of concept. It uses a jurisdiction/service/policy-scoped configuration and reconstructs order state before a recorded closure, taking checked exceptions into account. It assigns a recommended operational queue. Twenty-one automated synthetic tests passed, and the sample batch demonstrates two imaginary agency vocabularies and three dispositions. The code relies on a reviewer to establish historical completeness, policy applicability, timing and source references. It covers one rule family and expects one historical closure with a single verified linkage per order; ambiguous/missing linkage and unsupported rules need evidence reconciliation or additional implementation. It does not verify policy authenticity, physical repairs, live status, security controls or agency outcomes. It is not a replacement for the Chicago screening engine. No real city event history has yet been evaluated by this prototype. No state/city deployment or national validation has occurred.

Next deliverable: validate the Chicago cases against records received, add a real second jurisdiction configuration, then present results and an opt-in read-only pilot to government staff. Maintain the existing public-records monitoring and do not send correspondence or authorize fees without approval. AI assistance was used to implement and draft this research material.

## Supporting sources

- Chicago Office of Inspector General (2026, February 26). [Audit of 311 Service Request Process](https://igchicago.org/publications/311-service-request-audit/). Independent context for communication and status transparency issues.
- Open311. [GeoReport v2 specification](https://wiki.open311.org/GeoReport_v2/). Existing interoperable request schema with status and optional status explanation. Internal verification requires richer locally authorized evidence.
- Civic311 Phase 2 Chicago baseline (December 16, 2026). Researcher's prior reproducible analysis of records supplied in FOIA F159168-111926. The prior results are exploratory and administrative.
