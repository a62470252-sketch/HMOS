# HOLSTORY Product Master Registry — Registration Definition Draft

Document Type: Temporary Engineering Draft

Draft Version: 0.2

Status: Revised Draft Prepared

Authority: Non-binding

Registry Implementation: Not Created

Corporate Registration: Not Conducted

Approved: No

## 1. Objective

Define the minimum candidate registration contract required to test unique and traceable registration of Product, Product Passport and SKU instances without modifying HMOS architecture, approved Core Object Model documents or existing registries.

## 2. Approved Basis

This Draft is constrained by the following approved HMOS responsibilities:

- `HMOS-SYS-004 — Правила кодирования документов и объектов`: every object identifier is unique, permanent and non-reusable; object identifier structure is delegated to Core Object Model.
- `02.01 — Товар`: Product has an identifier, internal name, lifecycle status, creation date and modification date.
- `02.02 — Паспорт товара`: one managed Product Passport is the master-data source for one Product.
- `02.03 — SKU`: every commercial modification is a separate SKU belonging to one Product and one Product Passport.
- `03.02 — Управление товаром`: governs Product and SKU creation and lifecycle operations.
- `03.03 — Управление мастер-данными`: governs Product Passport creation, verification, approval and publication of master data.
- `HMOS-AI-054 — 04.01 Информационная модель товара`: defines the Product identity, lifecycle, mandatory Product fields, Product ownership boundary and separation from Product Passport and SKU responsibilities.
- `04.02 — Информационная модель паспорта товара`: defines Product Passport fields and integrity rules.
- `04.03 — Информационная модель SKU`: defines SKU fields and unique variant-combination rules.
- `04.08 — Правила качества данных`: requires completeness, accuracy, currency, integrity, consistency and traceability.

This Draft applies the approved Product boundary defined by `HMOS-AI-054`. It does not replace, extend or modify `04.01 — Информационная модель товара`.

## 3. Candidate Identifier Contract

### Product ID

```text
Format
PROD-NNNNNN

First Candidate Value
PROD-000001

Validation Pattern
^PROD-[0-9]{6}$
```

### Product Passport ID

```text
Format
PASS-NNNNNN

First Candidate Value
PASS-000001

Validation Pattern
^PASS-[0-9]{6}$
```

### SKU ID

```text
Format
SKU-NNNNNN

First Candidate Value
SKU-000001

Validation Pattern
^SKU-[0-9]{6}$
```

### Common Rules

1. The prefix identifies only the corporate object type.
2. `NNNNNN` is a zero-padded six-digit sequence.
3. Every identifier is unique within its object type.
4. An identifier is assigned once and never changed.
5. Deleted, archived or rejected identifiers are never reused.
6. Brand, category, size, marketplace and lifecycle state are not encoded in the identifier.
7. Sequence allocation must check the full authoritative table before assignment.
8. Engineering aliases remain traceability metadata and are not corporate identifiers.

## 4. Candidate Registry Boundary

Preferred logical storage:

```text
One Product Master Registry

├── Products
├── Product Passports
└── SKUs
```

The three tables form one controlled master-data boundary. This Draft defines their logical contract only. It does not authorize an Excel workbook, database, service or other physical implementation.

## 5. Products Table

### HMOS-AI-054 Object Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Product ID | Yes | Unique Product identifier |
| Internal Name | Yes | Stable internal Product name |
| Lifecycle Status | Yes | Current Product lifecycle state |
| Creation Date | Yes | Corporate creation date |
| Modification Date | Yes | Last corporate change date |

### Candidate Registry Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to pre-registration Drafts |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered reason or authorization reference |
| Data Owner | Yes | Responsible owner |
| Verification State | Yes | Result of required quality checks |

The Registry Control Fields are candidate operational metadata. They do not extend the Product corporate object until tested and authorized.

Under `HMOS-AI-054`, the Product Data Owner is the Company. This Draft does not assign a specific organizational unit as the operational Registry owner.

## 6. Product Passports Table

### HMOS Object Fields

| Field | Required by HMOS-AI-009 | Purpose |
| --- | --- | --- |
| Passport ID | Yes | Unique Product Passport identifier |
| Product ID | Yes | Link to Products table |
| Internal Name | Yes | Full internal name |
| Brand | Yes | Approved Brand reference |
| Category | Yes | Approved Category reference |
| Collection | When available | Approved Collection reference |
| Base Description | Yes | Stable Product description |
| Material | When available | Approved primary Material reference |
| Dimensional Characteristics | When available | Approved Size reference and product dimensions |
| Package Contents | When available | Product contents |
| Storage Conditions | When available | Storage requirements |
| Country of Origin | When available | Approved Country reference |
| Manufacturer | When available | Manufacturer reference or value allowed by approved rules |
| Passport Status | Yes | Current Passport lifecycle state |
| Creation Date | Yes | Corporate creation date |
| Modification Date | Yes | Last corporate change date |

### Candidate Registry Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to the Passport Draft |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered authorization reference |
| Data Owner | Yes | Responsible master-data owner |
| Source Evidence | Yes | Traceable evidence for factual values |
| Verification Date | Yes before approval | Date of quality verification |
| Verification Result | Yes before approval | Completeness and quality result |

## 7. SKUs Table

### HMOS Object Fields

| Field | Required by HMOS-AI-010 | Purpose |
| --- | --- | --- |
| SKU ID | Yes | Unique SKU identifier |
| Product ID | Yes | Link to Products table |
| Passport ID | Yes | Link to Product Passports table |
| Variant Code | Yes | Internal modification code |
| Size | When available | Approved Size reference |
| Color | When variant-forming | Approved Color reference |
| Package Contents | When available | SKU-specific contents |
| Execution | When available | Commercial execution difference |
| SKU Status | Yes | Current SKU lifecycle state |
| Creation Date | Yes | Corporate creation date |
| Modification Date | Yes | Last corporate change date |

### Candidate Registry Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to the SKU Draft |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered authorization reference |
| Data Owner | Yes | Responsible owner |
| Verification State | Yes | Duplicate and relationship check result |

## 8. Relationship and Integrity Contract

1. Every Product ID occurs once in Products.
2. Every active Product has no more than one active Product Passport.
3. Every Product Passport links to exactly one existing Product.
4. Every SKU links to exactly one existing Product and one existing Product Passport.
5. SKU Product ID must equal the Product ID referenced by its Passport.
6. One Product may have multiple SKUs.
7. The variant-forming combination must be unique within one Product.
8. References to Brand, Category, Collection, Material, Size, Color and Country must use active approved reference values.
9. No Draft or Testing record may be treated as Approved master data solely because it exists in the Registry.
10. All changes preserve prior values through version or change history.

## 9. Controlled Test Fixture — «Египетская кошка»

The following values are a non-registering controlled fixture. They do not create corporate objects.

### Products Fixture

| Field | Candidate Test Value |
| --- | --- |
| Product ID | `PROD-000001` |
| Engineering Alias | `HOLSTORY-PROD-001` |
| Internal Name | `«Египетская кошка»` |
| Lifecycle Status | `Создан` — fixture only |

### Product Passports Fixture

| Field | Candidate Test Value |
| --- | --- |
| Passport ID | `PASS-000001` |
| Engineering Alias | `HOLSTORY-PASS-001` |
| Product ID | `PROD-000001` |
| Internal Name | `«Египетская кошка»` |
| Brand | `BR-0001 — HOLSTORY` |
| Category | `CAT-0002 — Картины` |
| Collection | `COL-0001 — Постоянный ассортимент` |
| Base Description | Owner-confirmed Base Description from the Product Passport Draft |
| Material | `MAT-0001 — Холст синтетический` |
| Dimensional Characteristics | `SIZE-0004 — 35 × 44 см` |
| Country of Origin | `CTR-0001 — Россия` |
| Passport Status | `Заполняется` — fixture only |

### SKUs Fixture

| Field | Candidate Test Value |
| --- | --- |
| SKU ID | `SKU-000001` |
| Engineering Alias | `HOLSTORY-SKU-001` |
| Product ID | `PROD-000001` |
| Passport ID | `PASS-000001` |
| Variant Code | `SIZE-0004` — candidate use pending Variant Code policy validation |
| Size | `SIZE-0004 — 35 × 44 см` |
| SKU Status | `Создан` — fixture only |

Planned sizes `SIZE-0002`, `SIZE-0006` and `SIZE-0008` are excluded from the first fixture. No future SKU ID is reserved.

## 10. Minimum Testing Plan

### Engineering Question

Can the Revised Registration Definition represent one Product in conformance with `HMOS-AI-054`, one Product Passport and one current SKU with unique identifiers, complete mandatory fields, valid references and reproducible relationships without changing approved HMOS object responsibilities?

### Checks

| Check ID | Check |
| --- | --- |
| REG-T01 | Every candidate ID matches its object pattern. |
| REG-T02 | Candidate IDs are unique within their object tables. |
| REG-T03 | Product Passport references an existing Product. |
| REG-T04 | SKU references the same existing Product as its Product Passport. |
| REG-T05 | All mandatory Product fields defined by `HMOS-AI-054` and all mandatory fields defined by the approved Product Passport and SKU models are represented. |
| REG-T06 | All reference values used by the fixture exist and are active. |
| REG-T07 | No duplicate active Passport exists for the Product. |
| REG-T08 | No duplicate SKU variant combination exists for the Product. |
| REG-T09 | Engineering aliases remain separate from corporate IDs. |
| REG-T10 | The confirmed `35 × 44 см` dimensions remain traceable to owner evidence and are not marked Approved before master-data verification. |
| REG-T11 | Planned sizes do not create or reserve future SKU IDs. |
| REG-T12 | The fixture can be reproduced without altering this Draft. |

### Success Criteria

Testing passes only if REG-T01 through REG-T12 pass and no approved HMOS responsibility is changed or bypassed.

Testing PASS would demonstrate consistency and testability of the Draft. It would not approve the ID formats, create the Registry or register the fixture objects.

## 11. Explicit Exclusions

This Draft does not:

- create `HMOS_Product_Master_Registry.xlsx`;
- register Product, Product Passport or SKU objects;
- reserve `PROD-000001`, `PASS-000001` or `SKU-000001`;
- modify `02.01`, `02.02`, `02.03`, `04.02` or `04.03`;
- recreate, replace, modify or approve `04.01 — Информационная модель товара`;
- define a database technology;
- authorize future size SKUs;
- approve Product Passport data;
- satisfy `QA-SIZE-03`;
- authorize publication.

## 12. Unresolved Evidence

- Corporate approval of the three ID formats has not been conducted.
- Physical Registry implementation has not been selected or authorized.
- The authoritative owner of the operational Registry is not established in the available approved corpus.
- Variant Code policy for use of `SIZE-0004` as the internal SKU modification code is not explicitly established.
- Corporate registration and master-data approval procedures have not been executed for the fixture.

## 13. Current Result

```text
Candidate Registration Definition
Transformed into Draft

Draft Registration Definition v0.2
Revised — Not Tested

Product Master Registry
Does Not Exist

Corporate Objects
Not Registered

Approved
No
```

## 14. Version History

| Version | State | Change |
| --- | --- | --- |
| 0.1 | Draft Prepared | Initial minimum registration contract, logical table boundary and controlled test fixture. |
| 0.2 | Revised Draft Prepared | Added the approved `HMOS-AI-054` basis, removed obsolete absence statements and preserved the v0.1 identifier, registry and fixture contract. |
