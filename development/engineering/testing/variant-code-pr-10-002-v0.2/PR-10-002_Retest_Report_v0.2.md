# PR-10-002 — Retest Report

## Record Identity

**Document Type:** Temporary Engineering Retest Report  
**Object Under Test:** `PR-10-002 — Variant Code Definition`  
**Rule Status:** Testing  
**Evidence Source:** `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`  
**Evidence Source SHA-256:** `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0`  
**Retest Plan SHA-256:** `C212DB8B2255F4CDB60C8F8AC1BB9D62EC123B45B091BE666F6F8A0980156DCF`  
**Execution Date:** 2026-07-13  
**Report Version:** 0.2  
**Report Status:** Closed

## Objective

Determine whether Registry Draft v1.1 supplies complete observable evidence for all responsibilities defined by `PR-10-002`, including the five responsibilities that were not demonstrated during the first Testing cycle.

## Engineering Question

> Can PR-10-002 now provide a fully enforceable and observable Variant Code boundary for SKU creation when tested against Registry Draft v1.1?

## Prior Result

```text
First Testing Cycle
PARTIAL PASS

Rule Decisions Matched
10 / 10

Observable Evidence
5 Demonstrated
5 Not Demonstrated
```

## Retest Method

Each scenario was executed on a fresh in-memory import of the exact Registry Draft v1.1 source. The rule decision and the observed Registry evidence were evaluated separately. No fixture-populated workbook was exported or saved.

## Results

| Test ID | Scenario | Rule Decision | Observable Evidence | Scenario Result |
|---|---|---|---|---|
| VCR-T01 | Valid Variant Code and matching allocation | ACCEPT | All six applicable row controls returned PASS. | PASS |
| VCR-T02 | Invalid abbreviated `VAR-1` | REJECT | Syntax and overall row returned FAIL as required. | PASS |
| VCR-T03 | `SIZE-0004` used as Variant Code | REJECT | Identifier-separation syntax and overall row returned FAIL. | PASS |
| VCR-T04 | `SKU-000001` used as Variant Code | REJECT | Identifier-separation syntax and overall row returned FAIL. | PASS |
| VCR-T05 | Duplicate `VAR-0001` within one Product | REJECT | Product-local uniqueness and allocation history failed both rows. | PASS |
| VCR-T06 | Same local code under two different Products | ACCEPT | Both rows passed all six controls. | PASS |
| VCR-T07 | Assigned Variant Code changed | REJECT | Immutable-assignment history and overall row returned FAIL. | PASS |
| VCR-T08 | Previously allocated code reused | REJECT | Non-reuse history and overall row returned FAIL. | PASS |
| VCR-T09 | Color stored separately from Variant Code | ACCEPT | `VAR-0001` remained in Variant Code, `COLR-TEST-001` remained in Color, and all controls passed. | PASS |
| VCR-T10 | Clean re-import, formula and source integrity | ACCEPT | Zero formula errors, ten baseline checks PASS, zero retained fixtures, unchanged hashes. | PASS |

## Result Summary

```text
Scenarios Executed
10

Rule Decisions Matched
10 / 10

Observable Evidence Demonstrated
10 / 10

Observable Evidence Not Demonstrated
0

PASS
10

FAIL
0

Overall Retest Result
PASS

Source Mutation
NONE
```

## Previously Missing Evidence

All five responsibilities previously marked `Not Demonstrated` are now demonstrated by Registry Draft v1.1:

| Responsibility | Retest Result |
|---|---|
| Exact `VAR-NNNN` format enforcement | DEMONSTRATED |
| Rejection of Size ID as Variant Code | DEMONSTRATED |
| Rejection of SKU ID as Variant Code | DEMONSTRATED |
| Immutable Variant Code assignment | DEMONSTRATED |
| Non-reuse within one Product | DEMONSTRATED |

## Confirmed Responsibility Boundary

Within the authorized test scope, `PR-10-002` reproducibly distinguishes:

- valid and invalid Variant Code syntax;
- Variant Code from Size ID and SKU ID;
- Product-local uniqueness from permitted cross-Product reuse of the local sequence;
- original allocation from prohibited mutation;
- historical allocation from prohibited reuse;
- Variant Code identity from separately stored variant characteristics.

## Source Integrity

| Source | SHA-256 Before | SHA-256 After | Result |
|---|---|---|---|
| Registry Draft v1.1 | `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0` | `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0` | PASS |
| Operational Registry v1.0 | `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B` | `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B` | PASS |
| HOLSTORY Production Rules | `5B8943CD2165BDC7AC55D55A4FB088F340E8A8C6025AC45AC0FEAA255855475F` | `5B8943CD2165BDC7AC55D55A4FB088F340E8A8C6025AC45AC0FEAA255855475F` | PASS |
| Retest Plan v0.2 | `C212DB8B2255F4CDB60C8F8AC1BB9D62EC123B45B091BE666F6F8A0980156DCF` | `C212DB8B2255F4CDB60C8F8AC1BB9D62EC123B45B091BE666F6F8A0980156DCF` | PASS |

## Authority Boundary

This PASS confirms the behavior of `PR-10-002` within the authorized Retest only. It does not:

- change `PR-10-002` to `Approved`;
- make `PR-10-002` mandatory knowledge;
- approve Registry Draft v1.1;
- replace the operational Registry;
- assign or reserve a Variant Code;
- register an SKU;
- modify Product or Product Passport records;
- authorize publication.

## Final State

```text
PR-10-002
Testing

Retest Execution
Completed

Overall Retest Result
PASS

Observable Evidence
10 / 10 Demonstrated

Registry Draft v1.1
Non-binding — Unchanged

Operational Registry v1.0
Approved — Unchanged

PR-10-002 Approved Authorization
Ready — Not Conducted
```

