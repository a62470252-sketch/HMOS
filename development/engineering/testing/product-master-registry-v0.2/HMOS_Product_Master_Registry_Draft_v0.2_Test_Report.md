# HMOS Product Master Registry Draft v0.2 — Test Report

## Record Identity

**Document Type:** Temporary Engineering Test Record  
**Object:** HMOS Product Master Registry Draft v0.2  
**Testing Date:** 2026-07-13  
**Testing Status:** Completed  
**Overall Result:** PASS

## Objective

Determine whether the empty physical Registry Draft v0.2 implements the approved Product Master Registry Registration Definition v1.0 sufficiently for controlled multi-row registration, identifier control, relationship validation, change traceability, and repeatable clean re-import.

## Authority Boundary

Testing was performed against the authorized Draft workbook only.

Testing did not:

- approve the physical Registry;
- reserve or assign corporate identifiers;
- register Product, Product Passport, or SKU objects;
- change the approved Registration Definition;
- preserve any test fixture as corporate knowledge;
- authorize operational use.

## Tested Source

**File:** `HMOS_Product_Master_Registry_Draft_v0.2.xlsx`  
**Expected SHA-256:** `9BC5FD3CAB24E5E4B574C8A812CB20799E84C3EBF2FA64FA804FF1223CA2FC9B`  
**SHA-256 before Testing:** `9BC5FD3CAB24E5E4B574C8A812CB20799E84C3EBF2FA64FA804FF1223CA2FC9B`  
**SHA-256 after Testing:** `9BC5FD3CAB24E5E4B574C8A812CB20799E84C3EBF2FA64FA804FF1223CA2FC9B`

## Test Method

Each mutation scenario was executed on a freshly imported in-memory instance of the source workbook. No test-populated workbook was exported or saved. The final integrity check confirmed that the source file remained byte-identical.

## Results

| Test ID | Verification | Result |
|---|---|---|
| PMR2-T01 | Empty baseline returns eight PASS checks and overall PASS | PASS |
| PMR2-T02 | Initial Product, Passport, and SKU identifiers are candidates and remain NOT RESERVED | PASS |
| PMR2-T03 | A valid Product ledger assignment advances the next candidate to `PROD-000002` | PASS |
| PMR2-T04 | Duplicate Corporate ID entries are detected | PASS |
| PMR2-T05 | Invalid Product, Passport, and SKU identifier syntax is detected | PASS |
| PMR2-T06 | Multiple valid Product rows pass row validation | PASS |
| PMR2-T07 | A missing mandatory Product field is detected | PASS |
| PMR2-T08 | A Product Passport referencing a missing Product is detected | PASS |
| PMR2-T09 | Two Product Passports linked to one Product are detected | PASS |
| PMR2-T10 | An SKU referencing a missing Product and Passport is detected | PASS |
| PMR2-T11 | An SKU and Product Passport Product mismatch is detected | PASS |
| PMR2-T12 | Duplicate Product plus Variant Code combinations are detected | PASS |
| PMR2-T13 | An Approved Product Passport without Verification Date and Result is detected | PASS |
| PMR2-T14 | Multiple Change History events are supported | PASS |
| PMR2-T15 | The test fixture `Египетская кошка` is absent from corporate tables after Testing | PASS |
| PMR2-T16 | A fresh re-import restores the empty baseline with zero corporate, ledger, and history records | PASS |
| PMR2-T17 | The source workbook SHA-256 remains unchanged | PASS |

## Result Summary

```text
Tests Executed
17

PASS
17

FAIL
0

Overall Testing Result
PASS
```

## Confirmed Results

- The workbook supports more than one valid Product row.
- Identifier syntax and duplicate Corporate IDs are detectable.
- Product, Product Passport, and SKU relationship violations are detectable.
- Duplicate Product Passport ownership and duplicate Product plus Variant Code combinations are detectable.
- Approval-specific Product Passport verification fields are enforced.
- Multiple Change History events can be recorded.
- Identifier candidates remain non-reserved until a valid ledger assignment is introduced.
- Test mutations do not survive a fresh source import.
- The tested source remained unchanged.

## Not Confirmed by This Test

- Approval of the physical Registry.
- Operational readiness for corporate registration.
- Assignment of `PROD-000001`, `PASS-000001`, or `SKU-000001`.
- Approval of any Product, Product Passport, SKU, Variant Code, or marketplace publication object.
- Suitability beyond the tested Registration Definition and authorized scenarios.

## Final State

```text
Physical Registry Draft v0.2
Testing Completed — PASS

Source Workbook
Unchanged

Corporate Records
0

Corporate IDs Assigned or Reserved
0

Approved Authorization
Not Conducted
```

