# HMOS Product Master Registry Draft v1.1 — Test Report

## Record Identity

**Document Type:** Temporary Engineering Test Report  
**Object Under Test:** `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`  
**Draft SHA-256:** `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0`  
**Operational Registry SHA-256:** `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B`  
**Production Rules SHA-256:** `5B8943CD2165BDC7AC55D55A4FB088F340E8A8C6025AC45AC0FEAA255855475F`  
**Testing Plan:** `HMOS_Product_Master_Registry_Draft_v1.1_Testing_Plan.md`  
**Execution Date:** 2026-07-13  
**Report Version:** 1.0  
**Report Status:** Closed

## Objective

Determine whether Registry Draft v1.1 provides complete, observable and reproducible controls for Variant Code format, identifier separation, Product-local uniqueness, authorized assignment, immutability and non-reuse while preserving existing Product, Passport, identifier and history controls.

## Engineering Question

> Can Registry Draft v1.1 provide all observable evidence required by PR-10-002 without changing registered Product and Passport data, assigning corporate objects or modifying the operational Registry?

## Authorized Scope

```text
Production Rule
PR-10-002 — Testing

Operational Registry
HMOS_Product_Master_Registry_v1.0.xlsx

Registry Draft
HMOS_Product_Master_Registry_Draft_v1.1.xlsx

Registered Product
PROD-000001

Registered Product Passport
PASS-000001 — Проверен
```

Each scenario was executed on a fresh in-memory import. Controlled fixture data was not exported, registered or retained.

## Testing Results

| Test ID | Scenario | Observed Result | Scenario Result |
|---|---|---|---|
| RCV-T01 | Clean Draft baseline | Ten validation checks PASS; overall PASS; zero SKU rows; zero Variant Code history values. | PASS |
| RCV-T02 | Copied Product, Passport, Ledger and history integrity | All compared source ranges are identical to the operational Registry. | PASS |
| RCV-T03 | Valid SKU and Create history | All six SKU row controls return PASS. | PASS |
| RCV-T04 | Invalid abbreviated `VAR-1` | Syntax and overall SKU row return FAIL as required. | PASS |
| RCV-T05 | `SIZE-0004` used as Variant Code | Identifier-separation syntax and overall SKU row return FAIL as required. | PASS |
| RCV-T06 | `SKU-000001` used as Variant Code | Identifier-separation syntax and overall SKU row return FAIL as required. | PASS |
| RCV-T07 | Duplicate `VAR-0001` within one Product | Product-local uniqueness and Variant History controls fail both duplicated rows. | PASS |
| RCV-T08 | `VAR-0001` under two different Products | Both independently valid Product-local assignments pass all row controls. | PASS |
| RCV-T09 | Missing Create event | Variant History and overall SKU row return FAIL as required. | PASS |
| RCV-T10 | Create event references wrong Product | Variant History control returns FAIL as required. | PASS |
| RCV-T11 | Create event references wrong SKU | Variant History control returns FAIL as required. | PASS |
| RCV-T12 | Assigned Variant Code changed | Immutable assignment evidence no longer matches; Variant History and overall row return FAIL. | PASS |
| RCV-T13 | Previously assigned code reused | Variant History and overall row return FAIL as required. | PASS |
| RCV-T14 | Existing Change History preservation | `CHG-000001` through `CHG-000003` remain unchanged; new control fields remain empty for copied events. | PASS |
| RCV-T15 | Formula and clean re-import integrity | No formula errors found; ten baseline validation checks remain PASS. | PASS |
| RCV-T16 | Source integrity | Draft, operational Registry and Production Rules hashes are identical before and after execution. | PASS |

## Result Summary

```text
Scenarios Executed
16

PASS
16

FAIL
0

Overall Testing Result
PASS

Source Mutation
NONE
```

## Confirmed Controls

Testing demonstrated that Registry Draft v1.1 can observably enforce:

- Variant Code syntax `VAR-NNNN`;
- separation of Variant Code from Size ID and SKU ID;
- Product-local uniqueness;
- valid reuse of the same local Variant Code under different Products;
- linkage to one matching SKU Create event and Product allocation history;
- immutable Variant Code assignment;
- prohibition of Variant Code reuse within a Product;
- preservation of existing Product, Product Passport, ID Ledger and Change History records;
- formula integrity and reproducible clean baseline behavior.

## Source Integrity

| Source | SHA-256 Before | SHA-256 After | Result |
|---|---|---|---|
| Registry Draft v1.1 | `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0` | `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0` | PASS |
| Operational Registry v1.0 | `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B` | `AB41BC7ED78D5A5EB2CBC8BC4F4FF2878A60D6C04765FA751BAC97A17CD33F7B` | PASS |
| HOLSTORY Production Rules | `5B8943CD2165BDC7AC55D55A4FB088F340E8A8C6025AC45AC0FEAA255855475F` | `5B8943CD2165BDC7AC55D55A4FB088F340E8A8C6025AC45AC0FEAA255855475F` | PASS |

## Authority Boundary

This report confirms the Testing result only. It does not:

- approve Registry Draft v1.1;
- replace `HMOS_Product_Master_Registry_v1.0.xlsx`;
- change `PR-10-002` from `Testing`;
- assign `VAR-0001`;
- register `SKU-000001`;
- modify `PROD-000001` or `PASS-000001`;
- authorize publication.

## Final State

```text
Registry Draft v1.1 Testing
Completed

Overall Result
PASS

Registry Draft v1.1
Non-binding

Operational Registry v1.0
Approved — Unchanged

PR-10-002
Testing — Unchanged

Corporate SKU Records
0

Variant Codes Assigned
0

Next Lifecycle Stage
Registry Draft v1.1 Approved Authorization — Ready — Not Conducted
```

