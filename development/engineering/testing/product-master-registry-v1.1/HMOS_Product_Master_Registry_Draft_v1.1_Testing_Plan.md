# HMOS Product Master Registry Draft v1.1 — Testing Plan

## Record Identity

**Document Type:** Temporary Engineering Testing Plan  
**Object Under Test:** `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`  
**Draft SHA-256:** `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0`  
**Operational Source SHA-256:** `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B`  
**Plan Version:** 1.0  
**Plan Status:** Prepared — Not Authorized for Execution

## Objective

Determine whether Registry Draft v1.1 provides complete, observable and reproducible controls for Variant Code format, identifier separation, Product-local uniqueness, authorized assignment, immutability and non-reuse while preserving existing Product, Passport, identifier and history controls.

## Engineering Question

> Can Registry Draft v1.1 provide all observable evidence required by PR-10-002 without changing registered Product and Passport data, assigning corporate objects or modifying the operational Registry?

## Immutable Sources

```text
Operational Registry
HMOS_Product_Master_Registry_v1.0.xlsx

Production Rule
PR-10-002 — Testing

Registered Product
PROD-000001

Registered Product Passport
PASS-000001 — Проверен
```

The authoritative operational Registry and Production Rules are read-only sources during testing.

## Test Method

1. Compute and record source hashes before Testing.
2. Import a fresh in-memory instance of Draft v1.1 for every mutation scenario.
3. Apply only the minimum controlled fixture required by the scenario.
4. Observe Row Validation, Change History controls and workbook Validation.
5. Do not export or save any fixture-populated workbook.
6. Re-import the clean Draft and operational Registry after all scenarios.
7. Confirm both source hashes are unchanged.

## Controlled Fixture

```text
Product ID
PROD-000001

Passport ID
PASS-000001

SKU ID
SKU-000001

Variant Code
VAR-0001

Size
SIZE-0004 — 35 × 44 см
```

The fixture has no corporate authority and does not reserve any identifier.

## Test Scenarios

| Test ID | Scenario | Required Observation |
|---|---|---|
| RCV-T01 | Clean Draft baseline | Ten workbook checks return PASS, overall result PASS, zero SKU rows and zero Variant Code history values. |
| RCV-T02 | Copied Product and Passport integrity | `PROD-000001`, `PASS-000001`, their factual values, Ledger and prior Change History match the operational source. |
| RCV-T03 | Valid SKU and Create history | `SKU-000001` with `VAR-0001` and matching Product/Passport/Create event passes every row control. |
| RCV-T04 | Invalid abbreviated `VAR-1` | Variant syntax fails and overall SKU row fails. |
| RCV-T05 | `SIZE-0004` used as Variant Code | Identifier-separation syntax fails and overall SKU row fails. |
| RCV-T06 | `SKU-000001` used as Variant Code | Identifier-separation syntax fails and overall SKU row fails. |
| RCV-T07 | Duplicate `VAR-0001` within one Product | Product-local uniqueness and Variant History controls fail for duplicated rows. |
| RCV-T08 | `VAR-0001` under two different Products | Both SKU rows pass when Product, Passport and Create-event relationships are valid. |
| RCV-T09 | Missing Create event | Valid-looking SKU row fails Authority + Variant History. |
| RCV-T10 | Create event references wrong Product | SKU row fails Authority + Variant History. |
| RCV-T11 | Create event references wrong SKU | SKU row fails Authority + Variant History. |
| RCV-T12 | Assigned Variant Code changed | Current SKU value no longer matches immutable Create evidence and fails Authority + Variant History. |
| RCV-T13 | Previously assigned Variant Code reused by another SKU in the Product | Both affected rows fail non-reuse control. |
| RCV-T14 | Existing Change History preservation | `CHG-000001` through `CHG-000003` remain unchanged in every clean re-import. |
| RCV-T15 | Formula and clean re-import integrity | No formula errors; clean Draft returns its baseline after all scenarios. |
| RCV-T16 | Source integrity | Draft v1.1 and operational Registry v1.0 SHA-256 values remain unchanged. |

## Result Model

Each scenario receives:

```text
Expected Control Result
PASS / FAIL

Observed Control Result
PASS / FAIL / NOT DEMONSTRATED

Scenario Result
PASS / FAIL / INVALID
```

## Completion Criteria

### PASS

- All 16 scenarios return their required observations.
- No formula errors are present.
- No fixture persists.
- Both source hashes remain unchanged.

### PARTIAL PASS

- Existing Registry behavior remains intact and some Variant Code controls work, but at least one authorized control responsibility is not demonstrated.

### FAIL

- A prohibited Variant Code passes;
- a valid controlled fixture fails;
- Product-local uniqueness, immutability or non-reuse produces a contradictory result;
- existing Product, Passport, Ledger or Change History behavior regresses.

### INVALID

- Source identity cannot be established;
- rule status or Draft hash differs from the authorized sources;
- test isolation or source-integrity verification cannot be completed.

## Authority Boundary

Testing must not:

- modify the Draft source;
- modify the operational Registry;
- modify Production Rules;
- assign `VAR-0001`;
- register `SKU-000001`;
- change `PROD-000001` or `PASS-000001`;
- approve Draft v1.1;
- approve `PR-10-002`;
- authorize publication.

## Current State

```text
Testing Plan
Prepared — Not Authorized for Execution

Registry Draft v1.1
Non-binding

Testing
Not Started

Operational Registry v1.0
Approved — Unchanged

Corporate SKU Records
0

Variant Codes Assigned
0
```

