# PR-10-002 — Testing Report

## Record Identity

**Document Type:** Temporary Engineering Test Record  
**Object:** `PR-10-002 — Variant Code Definition`  
**Rule Status:** Testing  
**Testing Date:** 2026-07-13  
**Registry Source SHA-256:** `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B`  
**Testing Status:** Completed  
**Overall Result:** PARTIAL PASS

## Engineering Question

> Can PR-10-002 provide an enforceable and observable Variant Code boundary for SKU creation, including format, Product-local uniqueness, separation from reference identifiers, immutability and non-reuse?

## Method

Every scenario used a fresh in-memory import of the authoritative Product Master Registry. No fixture-populated workbook was exported or saved. Each scenario recorded both the rule decision and the observable Registry evidence.

## Results

| Test ID | Scenario | Rule Decision | Registry Evidence | Test Result |
|---|---|---|---|---|
| VCT-T01 | Valid `VAR-0001` fixture | ACCEPT | DEMONSTRATED | PASS |
| VCT-T02 | Invalid abbreviated `VAR-1` | REJECT | NOT DEMONSTRATED | PASS |
| VCT-T03 | `SIZE-0004` used as Variant Code | REJECT | NOT DEMONSTRATED | PASS |
| VCT-T04 | `SKU-000001` used as Variant Code | REJECT | NOT DEMONSTRATED | PASS |
| VCT-T05 | Duplicate Product plus `VAR-0001` | REJECT | DEMONSTRATED | PASS |
| VCT-T06 | `VAR-0001` used under two different Products | ACCEPT | DEMONSTRATED | PASS |
| VCT-T07 | Assigned code changed to another code | REJECT | NOT DEMONSTRATED | PASS |
| VCT-T08 | Previously used code removed and reused | REJECT | NOT DEMONSTRATED | PASS |
| VCT-T09 | Color stored separately with valid code | ACCEPT | DEMONSTRATED | PASS |
| VCT-T10 | Clean re-import and source integrity | ACCEPT | DEMONSTRATED | PASS |

## Result Summary

```text
Scenarios Executed
10

Rule Decisions Matched
10

Scenario FAIL
0

Observable Registry Evidence
5 Demonstrated
5 Not Demonstrated

Overall Testing Result
PARTIAL PASS
```

## Confirmed

- `VAR-0001` is representable by a valid SKU fixture.
- Product-local duplicate Variant Codes are detected.
- The same local Variant Code can be used under different Products.
- Color and other attributes can remain separate from Variant Code.
- The rule produces the expected ACCEPT or REJECT decision in all tested scenarios.
- Every fixture was discarded and the authoritative Registry hash remained unchanged.

## Observable Evidence Not Demonstrated

The current Registry did not detect:

- invalid abbreviated format `VAR-1`;
- use of Size ID as Variant Code;
- use of SKU ID as Variant Code;
- mutation of an assigned Variant Code;
- reuse of a previously assigned Variant Code.

The current Change History structure does not retain prior Variant Code values as observable allocation history.

## Interpretation Boundary

`PARTIAL PASS` means:

- the Production Rule is internally actionable and made correct decisions;
- Product-local uniqueness is observable;
- full operational enforcement is not demonstrated by the current Registry.

This result does not establish a new Gap type, require a Registry change or authorize modification of the rule.

## Authority Boundary

Testing did not:

- modify Production Rules;
- modify the authoritative Registry;
- assign or reserve `VAR-0001`;
- register `SKU-000001`;
- approve `PR-10-002`;
- change `PASS-000001`;
- authorize publication.

## Final State

```text
PR-10-002
Testing

Testing Execution
Completed

Overall Result
PARTIAL PASS

Approved Authorization
Ready — Not Conducted

Variant Codes Assigned
0

SKU Records Created
0
```

