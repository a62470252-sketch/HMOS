# Candidate Variant Code Definition — Consistency Test Report

## Record Identity

**Document Type:** Temporary Engineering Test Record  
**Engineering Object:** Candidate Variant Code Definition  
**Candidate Format:** `VAR-NNNN`  
**Testing Date:** 2026-07-13  
**Testing Status:** Completed  
**Engineering Result:** Candidate Consistent

## Objective

Determine whether a non-semantic Product-local Variant Code can satisfy the existing mandatory `Код варианта` field without duplicating SKU ID, Size ID, architecture responsibilities or corporate objects.

## Approved Basis

- `02.03 — SKU`;
- `04.03 — Информационная модель SKU`;
- `HMOS-REF-012 — Справочник размеров`;
- `HOLSTORY_Product_Master_Registry_Registration_Definition_v1.0.md`;
- `HMOS_Product_Master_Registry_v1.0.xlsx`.

## Candidate Under Test

```text
Format
VAR-NNNN

Uniqueness Boundary
Product ID + Variant Code

Semantics
None

Assignment
Sequential within Product

Mutability
Immutable after assignment

Reuse
Not permitted within Product
```

Variant attributes remain in their existing SKU fields. Variant Code does not contain Size, Color, Package Contents or Execution values.

## Test Results

| Test ID | Verification | Result |
|---|---|---|
| VAR-T01 | Existing mandatory Variant Code field is addressed | PASS |
| VAR-T02 | `VAR-NNNN` syntax is deterministic | PASS |
| VAR-T03 | Variant Code remains separate from SKU ID | PASS |
| VAR-T04 | Variant Code remains separate from Size ID | PASS |
| VAR-T05 | Product plus Variant Code combinations are unique | PASS |
| VAR-T06 | Current and three planned size variants are representable | PASS |
| VAR-T07 | Additional variant-forming attributes do not change code syntax | PASS |
| VAR-T08 | Candidate code is non-semantic | PASS |
| VAR-T09 | Current Registry uniqueness control can represent the candidate | PASS |
| VAR-T10 | No new corporate object or architecture responsibility is introduced | PASS |

## Controlled Fixture

| State | Product | Variant Code | Size |
|---|---|---|---|
| Current | `PROD-000001` | `VAR-0001` | `SIZE-0004 — 35 × 44 см` |
| Planned | `PROD-000001` | `VAR-0002` | `SIZE-0002 — 28 × 35 см` |
| Planned | `PROD-000001` | `VAR-0003` | `SIZE-0006 — 44 × 55 см` |
| Planned | `PROD-000001` | `VAR-0004` | `SIZE-0008 — 55 × 70 см` |

The fixture does not reserve or assign any Variant Code or SKU ID.

## Result Summary

```text
Tests Executed
10

PASS
10

FAIL
0

Engineering Result
Candidate Consistent
```

## Confirmed

- The candidate is representable by the current SKU field boundary.
- The candidate does not reuse `SIZE-0004` as Variant Code.
- The candidate does not replace `SKU-000001`.
- The candidate supports the current and planned size assortment.
- The candidate can coexist with future Color, Package Contents or Execution differences.
- The current Registry can enforce uniqueness using Product ID plus Variant Code.

## Not Confirmed

- Practical operational suitability.
- Authorization to create a Draft definition.
- Authorization to assign `VAR-0001`.
- Authorization to register `SKU-000001`.
- Approval as permanent HOLSTORY knowledge.
- Preferred permanent target artifact.

## Final State

```text
Candidate Variant Code Definition
Consistent

Draft Preparation
Not Authorized

Variant Codes Assigned
0

SKU Records Created
0
```

