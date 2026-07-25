# HOLSTORY Product Master Registry — Registration Definition

Document Type: Registration Definition

Version: 1.1 Working

Status: Testing

Authority: Non-binding working update. Approved Registration Definition v1.0 remains controlling until separate approval.

Registry Implementation: Working update of Approved Product Master Registry v1.0

Corporate Registration: No new Product, Product Passport, SKU, identifier or Variant Code is authorized by this document.

## 1. Purpose

Define the minimum registration contract for unique and traceable Product, Product Passport and SKU records without changing HMOS architecture or approved object responsibilities.

## 2. Approved Basis

- `HMOS-SYS-004 — Правила кодирования документов и объектов`: every object identifier is unique, permanent and non-reusable.
- `02.01 — Товар`: governs the Product object boundary.
- `02.02 — Паспорт товара`: one managed Product Passport is the master-data source for one Product.
- `02.03 — SKU`: every commercial modification is a separate SKU belonging to one Product and one Product Passport.
- `03.02 — Управление товаром`: governs Product and SKU creation and lifecycle operations.
- `03.03 — Управление мастер-данными`: governs Product Passport creation, verification, approval and publication of master data.
- `HMOS-AI-054 — 04.01 Информационная модель товара`: defines Product identity, lifecycle, mandatory Product fields, Product ownership and separation from Product Passport and SKU responsibilities.
- `HMOS-AI-009 — 04.02 Информационная модель паспорта товара`: defines Product Passport fields and integrity rules.
- `HMOS-AI-010 — 04.03 Информационная модель SKU`: defines SKU fields and unique variant-combination rules.
- `04.08 — Правила качества данных`: requires completeness, accuracy, currency, integrity, consistency and traceability.

## 3. Identifier Contract

### Product ID

```text
Format
PROD-NNNNNN

Validation Pattern
^PROD-[0-9]{6}$
```

### Product Passport ID

```text
Format
PASS-NNNNNN

Validation Pattern
^PASS-[0-9]{6}$
```

### SKU ID

```text
Format
SKU-NNNNNN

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
7. Sequence allocation checks the full authoritative table before assignment.
8. Engineering aliases remain traceability metadata and are not corporate identifiers.
9. The existence of this Definition does not reserve any identifier.

## 4. Logical Registry Boundary

```text
One Product Master Registry

├── Products
├── Product Passports
└── SKUs
```

The three tables form one controlled master-data boundary. This Definition establishes their logical contract only. It does not select or approve an Excel workbook, database, service or other physical implementation.

## 5. Products Table

### HMOS-AI-054 Object Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Product ID | Yes | Unique Product identifier |
| Internal Name | Yes | Stable internal Product name |
| Lifecycle Status | Yes | Current Product lifecycle state |
| Creation Date | Yes | Corporate creation date |
| Modification Date | Yes | Last corporate change date |

### Registration Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to pre-registration engineering records |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered reason or authorization reference |
| Data Owner | Yes | Responsible owner |
| Verification State | Yes | Result of required quality checks |

The Product Data Owner is the Company. This Definition does not assign a specific organizational unit as the operational Registry owner.

## 6. Product Passports Table

### HMOS-AI-009 Object Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Passport ID | Yes | Unique Product Passport identifier |
| Product ID | Yes | Link to Products table |
| Internal Name | Yes | Full internal name |
| Brand | Yes | Approved Brand reference |
| Category | Yes | Approved Category reference |
| Collection | When available | Approved Collection reference |
| Base Description | Yes | Stable Product description |
| Material | When available | Approved primary Material reference |
| Dimensional Characteristics | When available | Approved Size reference and Product dimensions |
| Package Contents | When available | Product contents |
| Storage Conditions | When available | Storage requirements |
| Country of Origin | When available | Approved Country reference |
| Manufacturer | When available | Manufacturer reference or supported value |
| Passport Status | Yes | Current Passport lifecycle state |
| Creation Date | Yes | Corporate creation date |
| Modification Date | Yes | Last corporate change date |

### Registration Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to pre-registration engineering records |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered authorization reference |
| Data Owner | Yes | Responsible master-data owner |
| Source Evidence | Yes | Traceable evidence for factual values |
| Verification Date | Yes before approval | Date of quality verification |
| Verification Result | Yes before approval | Completeness and quality result |

## 7. SKUs Table

### HMOS-AI-010 Object Fields

| Field | Required | Purpose |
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

### Registration Control Fields

| Field | Required | Purpose |
| --- | --- | --- |
| Engineering Alias | No | Traceability to pre-registration engineering records |
| Record Version | Yes | Registered row version |
| Change Basis | Yes | Registered authorization reference |
| Data Owner | Yes | Responsible owner |
| Verification State | Yes | Duplicate and relationship check result |

## 8. Variant Code Contract

1. Every HOLSTORY SKU has one internal Variant Code in the format `VAR-NNNN`.
2. `NNNN` is a zero-padded four-digit sequence from `0001` through `9999`. `VAR-0000` is forbidden.
3. The sequence is allocated separately within each Product and begins with `VAR-0001`.
4. The controlled uniqueness key is `Product ID + Variant Code`.
5. Variant Code is non-semantic. Size, Color, Package Contents, Execution and other variant-forming characteristics remain in their existing SKU fields and are not encoded in Variant Code.
6. The next Variant Code is calculated from the full assignment history for the Product. A calculated candidate has state `NOT RESERVED` and does not become assigned without an authorized SKU creation event.
7. Variant Code is assigned only through an authorized SKU `Create` event recorded in Change History with Product ID, empty Previous Variant Code and the assigned New Variant Code.
8. The creation event must contain the corresponding SKU ID, event date, Change Basis, Authorization Reference and Data Owner.
9. After assignment, Variant Code does not change.
10. An assigned Variant Code is never reused within the Product, including after the SKU is deleted, archived, rejected or otherwise becomes inactive.
11. Variant Code does not replace SKU ID and is not a Wildberries vendor code, barcode or other external marketplace identifier.

## 9. Relationship and Integrity Contract

1. Every Product ID occurs once in Products.
2. Every active Product has no more than one active Product Passport.
3. Every Product Passport links to exactly one existing Product.
4. Every SKU links to exactly one existing Product and one existing Product Passport.
5. SKU Product ID equals the Product ID referenced by its Product Passport.
6. One Product may have multiple SKUs.
7. The variant-forming combination is unique within one Product.
8. Brand, Category, Collection, Material, Size, Color and Country references use active approved values.
9. Draft or Testing records do not become Approved master data solely because they exist in the Registry.
10. Changes preserve prior values through version or change history.

## 10. Responsibility Separation

- Product stores corporate identity and lifecycle state.
- Product Passport stores detailed master data.
- SKU stores data of one commercial Product modification.
- Product-management processes govern Product and SKU lifecycle operations.
- Master-data processes govern Product Passport verification and approval.

These responsibilities are not duplicated.

## 11. Registration Preconditions

Before assigning a corporate identifier:

1. the physical authoritative Registry implementation is separately authorized;
2. the full sequence for the object type is checked;
3. mandatory object fields are complete;
4. references use active approved values;
5. relationships and duplicate constraints pass verification;
6. a Change Basis and Data Owner are recorded;
7. object creation is authorized through the applicable approved HMOS process.

## 12. Explicit Exclusions

This Definition does not:

- create or approve a physical Product Master Registry implementation;
- assign, reserve or register a Product, Product Passport or SKU identifier;
- approve a Product, Product Passport or SKU record;
- assign, reserve or register a Variant Code;
- establish a Wildberries barcode, vendor code or external SKU;
- approve marketplace content, price, stock or logistics data;
- recreate, replace, modify or approve `04.01`, `04.02` or `04.03`;
- authorize publication.

## 13. Validation Evidence

The approved contract was derived from and validated through:

- Registration Definition Draft v0.2;
- `REG-T01–REG-T17`: 17 PASS / 0 FAIL;
- negative tests of the non-registering Product Master Registry prototype;
- source-integrity verification of the Draft and controlled fixture.

Validation evidence remains an engineering record and is not part of the operational Registry.

The v1.1 Working controls must additionally demonstrate:

- acceptance of `VAR-0001` through `VAR-9999` and rejection of `VAR-0000` and malformed values;
- Product-local uniqueness of `Product ID + Variant Code`;
- calculation of the next non-reserved candidate from complete Product history;
- existence and completeness of the authorized SKU `Create` event;
- agreement between the SKU row and Change History;
- immutability and permanent non-reuse of every assigned Variant Code;
- `PASS` for all populated Registry rows before approval.

## 14. Version History

| Version | State | Change |
| --- | --- | --- |
| 1.0 | Approved | Minimum identifier, logical registry, field, relationship and authority contract prepared from the authorized and retested Draft v0.2. |
| 1.1 Working | Testing | Adds the proposed Variant Code contract and validation requirements without creating or changing corporate records. |
