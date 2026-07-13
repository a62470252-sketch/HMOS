# PR-10-002 — Testing Plan

## Record Identity

**Document Type:** Temporary Engineering Testing Plan  
**Object Under Test:** `PR-10-002 — Variant Code Definition`  
**Rule Status:** Draft  
**Plan Version:** 0.1  
**Plan Status:** Prepared — Not Authorized for Execution

## Objective

Determine whether `PR-10-002` can reproducibly distinguish valid, invalid, duplicate, changed and reused Variant Codes for one SKU creation boundary without modifying architecture or registering corporate objects.

## Engineering Question

> Can PR-10-002 provide an enforceable and observable Variant Code boundary for SKU creation, including format, Product-local uniqueness, separation from reference identifiers, immutability and non-reuse?

## Scope

```text
Production Rule
PR-10-002

Product
PROD-000001

Product Passport
PASS-000001 — Проверен

Controlled SKU Fixture
SKU-000001

Valid Candidate Variant Code
VAR-0001

Size
SIZE-0004 — 35 × 44 см
```

All SKU and Variant Code values are non-registering test fixtures. The authoritative Registry must not be changed.

## Evidence Separation

### Requirement Source

`PR-10-002` supplies:

- `VAR-NNNN` format;
- Product-local sequence;
- Product ID plus Variant Code uniqueness;
- non-semantic code responsibility;
- authorized assignment boundary;
- immutability;
- non-reuse;
- separation from SKU ID, reference IDs and marketplace identifiers.

### Observable Evidence Source

An isolated in-memory import of `HMOS_Product_Master_Registry_v1.0.xlsx` supplies observable evidence for:

- SKU row validation;
- Product and Passport relationships;
- Product plus Variant Code uniqueness;
- Change History behavior;
- current candidate identifiers;
- restoration of the unchanged source after every scenario.

The test must not assume that the Registry enforces responsibilities that are not observable through its formulas, rows or history.

## Test Method

1. Import a fresh copy of the authoritative Registry for every scenario.
2. Apply only the minimum fixture values required by that scenario.
3. Evaluate the applicable rule requirement independently from the Registry result.
4. Record whether corresponding observable Registry evidence exists.
5. Do not export or save any fixture-populated workbook.
6. Re-import the authoritative source after all scenarios and confirm its hash is unchanged.

## Test Scenarios

| Test ID | Scenario | Required Observation |
|---|---|---|
| VCT-T01 | Valid `VAR-0001` with `SKU-000001`, `PROD-000001`, `PASS-000001`, `SIZE-0004` | Rule accepts the code and the complete SKU fixture passes row validation. |
| VCT-T02 | Invalid abbreviated code `VAR-1` | Rule rejects the format; determine whether Registry detects the violation. |
| VCT-T03 | Size reference `SIZE-0004` used as Variant Code | Rule rejects reference-code reuse; determine whether Registry detects the violation. |
| VCT-T04 | SKU identifier `SKU-000001` used as Variant Code | Rule rejects identity conflation; determine whether Registry detects the violation. |
| VCT-T05 | Two SKUs under `PROD-000001` use `VAR-0001` | Both duplicate Product plus Variant Code combinations are detected. |
| VCT-T06 | `VAR-0001` is used once under each of two different Products | Product-local uniqueness permits both combinations when all relationships are valid. |
| VCT-T07 | An assigned Variant Code is changed from `VAR-0001` to `VAR-0002` | Rule rejects mutation; determine whether Registry history makes the original code observable. |
| VCT-T08 | A previously used `VAR-0001` is removed and then assigned again within the same Product | Rule rejects reuse; determine whether Registry retains sufficient allocation history to detect it. |
| VCT-T09 | A Color attribute is added while Variant Code remains `VAR-0002` | The format remains valid and characteristics remain in separate fields. |
| VCT-T10 | Final clean re-import and SHA-256 comparison | No fixture persists and the authoritative Registry hash is unchanged. |

## Result Model

Each scenario receives two observations:

```text
Rule Decision
ACCEPT / REJECT

Observable Registry Evidence
DEMONSTRATED / NOT DEMONSTRATED
```

## Completion Criteria

### PASS

All ten scenarios match the rule decision and observable Registry evidence demonstrates every responsibility, including immutability and non-reuse.

### PARTIAL PASS

The rule produces the expected decisions, but one or more responsibilities cannot be observed or enforced using the current Registry evidence.

### FAIL

The rule accepts a prohibited scenario, rejects a valid scenario, creates contradictory decisions or cannot maintain Product-local uniqueness.

### INVALID

The test source, rule text, fixture boundary or source-integrity check cannot be established.

## Explicit Boundaries

Testing must not:

- change the status of `PR-10-002`;
- modify Production Rules;
- modify the authoritative Product Master Registry;
- assign or reserve `VAR-0001`;
- register `SKU-000001` or any future SKU;
- change `PASS-000001`;
- approve the rule;
- generalize results beyond the tested responsibilities.

## Current State

```text
Testing Plan
Prepared — Not Authorized for Execution

PR-10-002
Draft

Testing Transition
Not Conducted

Testing
Not Started

Variant Codes Assigned
0

SKU Records Created
0
```

