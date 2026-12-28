# Civic311 standards alignment

**Research documentation addendum — 28 December 2026**

Civic311's objective remains the development and scientific validation of a configurable framework for government service-record integrity, accountability and digital trust. This addendum documents how research quality, security and data engineering references inform the existing research process. It does not modify the algorithm, data, research objective, phase order, or exploratory Chicago findings.

## References and their distinct roles

| Reference | Role |
|---|---|
| [PRISMA 2020](https://www.prisma-statement.org/prisma-2020) and [PRISMA-S (2021)](https://www.prisma-statement.org/prisma-search) | Transparent literature screening and reproducible search reporting |
| [NIST CSF 2.0 (2024)](https://doi.org/10.6028/NIST.CSWP.29) | Governance and cybersecurity risk-management outcomes |
| [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), [release 5.2.0](https://csrc.nist.gov/news/2025/nist-releases-revision-to-sp-800-53-controls), and [SP 800-53A Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final) | Selected security/privacy controls and future assessment methods, scoped and tailored with an agency |
| [ISO/IEC 25012:2008](https://www.iso.org/standard/35736.html) | Structured-data quality model |
| [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) | Requirements engineering and traceability (revision in development) |
| [IEEE 1012-2024](https://standards.ieee.org/ieee/1012/7324/) | System/software verification and validation |
| [IEEE Access author guidelines](https://ieeeaccess.ieee.org/authors/preparing-your-article/) | Candidate venue's submission, reproducibility and publication ethics guidance |

Official reference pages were checked on 28 December 2026. These references guide the project; no standards certification, regulatory conformance, completed PRISMA review or formal control assessment is claimed. Full normative texts of commercial standards were not retrieved, and editions must be rechecked before formal use.

## Traceability matrix

The acceptance checks below are Civic311 project requirements informed by these references, not verbatim standards clauses or assessed control results.

| Requirement | Reference | Evidence needed | Current status |
|---|---|---|---|
| Transparent research gap and search | PRISMA / PRISMA-S | Database/platform exports, deduplication, screening, full-text exclusions, appraisal, independent review and limitations | Initial structured discovery; full review open |
| Verifiable requirements and local policy | 29148; CSF Govern/Identify | Traceable requirement, rule version, scope, source and test acceptance criteria | Existing proof of concept; formal design pending |
| Source integrity and data quality | 25012; SP 800-53 SI/CM | Pinned inputs, documented mapping, missingness, linkage checks and reference-label agreement | Exploratory screening and input-hash checks; independent accuracy pending |
| Historical rule verification | 1012; 29148 | Regression tests for event histories, policy scope, exceptions and abstention; independent case labels | Synthetic tests; no real event-level validation |
| Authorized access and private evidence | CSF Protect; SP 800-53 AC/AU | Read-only ingest, role boundaries, access tests, redaction, retention and protected evidence | Read-only prototype; deployment unassessed |
| Accountable reconciliation | CSF Detect/Respond; SP 800-53 AU/CM | Protected review history, evidence reference, human authorization, corrective decisions and audit checks | Advisory review queue; no live correction |
| External validity | 1012; 25012 | Same-case baseline comparisons, accuracy, coverage, uncertainty and review effort; separately frozen agency adapters | Pending independent evidence and suitable jurisdictions |
| Operational resilience and reproducibility | CSF Govern/Recover; 800-53A; IEEE author guidance | Authorized pilot, operational assessment, reference-linked claims, versioned replication package and disclosures | No deployment or completed manuscript review |

## Research gates (unchanged)

1. Complete the systematic literature review and defensible gap.
2. Freeze formal research design, outcomes, comparisons, sampling, independent labels, governance and requirements.
3. Develop/test the solution while preserving the existing baseline.
4. Independently validate against authoritative events and applicable local policies.
5. Evaluate additional jurisdictions as suitable evidence arrives.
6. Prepare the scholarly manuscript, reproducibility package and implementation guide; seek peer review and opt-in agency adoption.

The Chicago results already inspected are exploratory. Synthetic tests demonstrate software behavior, not actual municipal service delivery. Additional cities can enter the evidence collection pipeline while the literature review is underway; no outcome analysis should bypass the prospective methodology gate. Missing evidence remains indeterminate, and Civic311 must not substitute a generic policy for a jurisdiction's applicable rules.

See the [existing design and validation plan](../verification/Civic311_Research_Solution.md) for the technical scope. The locked research gates control when planned evaluation begins. No private municipal records or case-level identifiers belong in the public repository.
