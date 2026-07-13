# PR-10-002 — Retest Plan

## Record Identity

**Document Type:** Temporary Engineering Retest Plan  
**Object Under Test:** `PR-10-002 — Variant Code Definition`  
**Rule Status:** Testing  
**Observable Evidence Source:** `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`  
**Evidence Source SHA-256:** `1B8D45A00DC61A5C630605D9EA35CF929C94EE01DFFA25B24B8868352503C2E0`  
**Plan Version:** 0.2  
**Plan Status:** Prepared — Not Authorized for Execution

## Objective

Determine whether Registry Draft v1.1 supplies complete observable evidence for all responsibilities defined by `PR-10-002`, including the five responsibilities that were not demonstrated during the first Testing cycle, without changing the rule, the Draft, the operational Registry or corporate records.

## Engineering Question

> Can PR-10-002 now provide a fully enforceable and observable Variant Code boundary for SKU creation when tested against Registry Draft v1.1?

## Prior Testing Result

```text
PR-10-002 First Testing Cycle
PARTIAL PASS

Rule Decisions
10 / 10 matched

Observable Registry Evidence
5 Demonstrated
5 Not Demonstrated
```

Previously not demonstrated:

- exact `VAR-NNNN` format enforcement;
- rejection of Size ID as Variant Code;
- rejection of SKU ID as Variant Code;
- immutable assignment detection;
- non-reuse detection.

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

All SKU, Product, Passport and Variant Code values introduced during Retest are isolated non-registering fixtures.

## Evidence Separation

### Requirement Source

`PR-10-002` supplies the required behavior:

- exact `VAR-NNNN` format;
- Product-local allocation and uniqueness;
- separation from reference and corporate identifiers;
- non-semantic responsibility;
- authorized assignment boundary;
- immutability;
- non-reuse.

### Observable Evidence Source

An isolated in-memory import of Registry Draft v1.1 supplies observable evidence through:

- SKU row syntax control;
- Product, Passport and SKU relationship controls;
- Product plus Variant Code uniqueness control;
- one matching SKU Create event;
- Product ID plus Variant Code allocation history;
- immutable-assignment and non-reuse checks;
- workbook-level validation and formula integrity.

Registry Draft v1.1 remains non-binding. Its use as a Testing fixture does not approve or operationalize it.

## Retest Method

1. Verify the exact hashes and lifecycle states of `PR-10-002`, Registry Draft v1.1, the operational Registry and Production Rules.
2. Import a fresh in-memory instance of Registry Draft v1.1 for every scenario.
3. Apply only the minimum controlled fixture required by the scenario.
4. Record the decision required by `PR-10-002` separately from the observed Registry control result.
5. Do not export or save any fixture-populated workbook.
6. Scan the clean Draft for formula errors after all mutation scenarios.
7. Recompute all source hashes and confirm zero source mutation.

## Retest Scenarios

| Test ID | Scenario | Rule Decision | Required Observable Evidence |
|---|---|---|---|
| VCR-T01 | Valid `VAR-0001` with matching Product, Passport, SKU and Create allocation event | ACCEPT | All applicable SKU row controls return PASS. |
| VCR-T02 | Invalid abbreviated code `VAR-1` | REJECT | Variant syntax and overall row return FAIL. |
| VCR-T03 | `SIZE-0004` used as Variant Code | REJECT | Identifier-separation syntax and overall row return FAIL. |
| VCR-T04 | `SKU-000001` used as Variant Code | REJECT | Identifier-separation syntax and overall row return FAIL. |
| VCR-T05 | Duplicate `VAR-0001` within one Product | REJECT | Product-local uniqueness and allocation-history controls fail both rows. |
| VCR-T06 | `VAR-0001` used once under each of two different Products with valid relationships | ACCEPT | Both rows return PASS. |
| VCR-T07 | Current SKU Variant Code differs from its original Create allocation | REJECT | Immutable-assignment history and overall row return FAIL. |
| VCR-T08 | Previously allocated `VAR-0001` is assigned to another SKU in the same Product | REJECT | Non-reuse history and overall row return FAIL. |
| VCR-T09 | Color remains in its own field while Variant Code is valid | ACCEPT | Variant Code and characteristics remain separately observable; all row controls return PASS. |
| VCR-T10 | Clean re-import, formula scan and source hash comparison | ACCEPT | Zero formula errors, baseline PASS, zero retained fixtures and unchanged hashes. |

## Result Model

Each scenario records:

```text
Rule Decision
ACCEPT / REJECT

Observable Evidence
DEMONSTRATED / NOT DEMONSTRATED

Scenario Result
PASS / FAIL / INVALID
```

## Completion Criteria

### PASS

- all ten rule decisions match;
- all ten required observable results are demonstrated;
- the five previously missing responsibilities are demonstrated;
- no formula error or fixture persistence is found;
- all authoritative source hashes remain unchanged.

### PARTIAL PASS

All rule decisions match, but one or more required responsibilities remain not demonstrated by Registry Draft v1.1.

### FAIL

A prohibited case passes, a valid case fails, Product-local uniqueness becomes contradictory, or existing Registry behavior regresses.

### INVALID

The rule state, evidence-source identity, test isolation or source-integrity boundary cannot be established.

## Authority Boundary

Retest must not:

- modify `PR-10-002` or Production Rules;
- modify or approve Registry Draft v1.1;
- replace the operational Registry;
- assign or reserve any Variant Code;
- register any SKU, Product or Product Passport;
- change the status of `PR-10-002`;
- authorize publication;
- generalize evidence beyond the tested Variant Code responsibilities.

## Current State

```text
PR-10-002
Testing

Retest Plan
Prepared — Not Authorized for Execution

Retest
Not Started

Registry Draft v1.1
Testing Completed — PASS — Non-binding

Operational Registry v1.0
Approved — Unchanged

Variant Codes Assigned
0

SKU Records Created
0
```

