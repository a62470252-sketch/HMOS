# PR-10-002 — Variant Code Definition — Draft Definition

## Record Identity

**Document Type:** Temporary Engineering Draft Definition  
**Candidate Rule ID:** `PR-10-002`  
**Draft Version:** 0.1  
**Status:** Draft Definition Prepared  
**Authority:** Non-binding  
**Production Rules Recording:** Not Conducted

## Objective

Transform the consistent Candidate Variant Code Definition into the minimum Production Rule form without changing its meaning, assigning a Variant Code or creating an SKU.

## Preferred Target

```text
Artifact
HOLSTORY_Production_Rules.md

Section
10. Product

Candidate Rule ID
PR-10-002
```

This target is preferred but recording is not authorized by this Draft Definition.

## Draft Production Rule Definition

### PR-10-002

- **ID:** `PR-10-002`
- **Status:** Draft
- **Section / Layout:** Product / SKU Variant Code
- **Rule:**

  1. Every HOLSTORY SKU must have one internal Variant Code in the format:

     ```text
     VAR-NNNN
     ```

     where `NNNN` is a zero-padded four-digit sequence.

  2. The sequence is allocated within one Product, beginning with `VAR-0001`.

  3. The controlled uniqueness key is:

     ```text
     Product ID + Variant Code
     ```

  4. Variant Code is non-semantic. Size, Color, Package Contents, Execution and other variant-forming characteristics are stored only in their existing SKU fields and are not encoded in Variant Code.

  5. Variant Code is assigned only through an authorized SKU creation event after checking all existing Variant Codes for the Product.

  6. After assignment, Variant Code does not change and is not reused within the Product.

  7. Variant Code does not replace SKU ID and does not serve as an external marketplace identifier.

- **Forbidden:**

  - Use a Size ID, Color ID or other reference identifier as Variant Code.
  - Encode Size, Color, Package Contents, Execution or marketplace data in Variant Code.
  - Assign the same Variant Code to more than one SKU within one Product.
  - Change or reuse an assigned Variant Code within the Product.
  - Treat Variant Code as SKU ID, Wildberries vendor code, barcode or external SKU.
  - Assign a Variant Code without an authorized SKU creation event.

- **Reason:**

  Provide a stable internal modification code for the mandatory `Код варианта` field while keeping corporate SKU identity and variant-forming characteristics separate and preserving Product-level uniqueness and traceability.

- **Knowledge:** Required after Approved lifecycle completion only
- **Owner:** HOLSTORY Project
- **Applies To:**

  - Product
  - SKU
  - Product Master Registry
  - SKU creation process

- **Version Introduced:** Not introduced — Draft
- **Approved date:** Not applicable — Draft

## Candidate Mapping

| Candidate Responsibility | Draft Location | Preserved |
|---|---|---|
| Format `VAR-NNNN` | Rule 1 | Yes |
| Product-local sequence | Rule 2 | Yes |
| Product ID + Variant Code uniqueness | Rule 3 | Yes |
| Non-semantic code | Rule 4 | Yes |
| Authorized assignment | Rule 5 | Yes |
| Immutability and non-reuse | Rule 6 | Yes |
| Separation from SKU ID | Rule 7 | Yes |
| Separation from Size ID | Forbidden | Yes |

## Controlled Example

```text
Product ID
PROD-000001

Candidate SKU ID
SKU-000001

Candidate Variant Code
VAR-0001

Size
SIZE-0004 — 35 × 44 см
```

The example is non-registering. `VAR-0001` and `SKU-000001` are not assigned or reserved.

## Explicit Exclusions

This Draft Definition does not:

- modify `02.03 — SKU`;
- modify `04.03 — Информационная модель SKU`;
- modify the Product Master Registry Registration Definition;
- modify `HMOS-REF-012 — Справочник размеров`;
- record `PR-10-002` in Production Rules;
- assign or reserve any Variant Code;
- register any SKU;
- authorize Testing, Approved or publication states;
- define marketplace identifiers.

## Final State

```text
Draft Definition
Prepared

Semantic Change
None Intended — Not Yet Verified

Production Rules
Not Modified

Recording Authorization
Not Conducted

PR-10-002 Production Rule
Does Not Exist

Variant Codes Assigned
0

SKU Records Created
0
```

