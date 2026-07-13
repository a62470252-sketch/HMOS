# HOLSTORY-PROD-001 — Draft Product Identity Package

Document Type: Temporary Engineering Draft

Package Status: Draft Prepared

Identity Status: Candidate

Authority: Non-binding

Version: 0.1

Revision State: Owner Decisions Recorded

## 1. Objective

Prepare a traceable candidate identity set for one HOLSTORY product without registering corporate objects, changing approved HMOS documents or treating unresolved values as master data.

## 2. Scope

This package contains candidate representations of:

- Product;
- Product Passport;
- SKU;
- Product Identity attributes required for further engineering work.

It is not a corporate registry and does not authorize publication.

## 3. Candidate Identity Set

| Object | Candidate ID | Registration State |
| --- | --- | --- |
| Product | `HOLSTORY-PROD-001` | Not registered as an HMOS corporate object |
| Product Passport | `HOLSTORY-PASS-001` | Not registered |
| SKU | `HOLSTORY-SKU-001` | Not registered |
| SKU Variant Code | `SIZE-0004` | Candidate use of an approved size code |

The identifiers are authorized only for Draft engineering use. They do not constitute an approved corporate identification scheme.

## 4. Candidate Product

| Field | Value | Evidence / State |
| --- | --- | --- |
| Product ID | `HOLSTORY-PROD-001` | Owner-confirmed candidate identity |
| Internal Name | `«Египетская кошка»` | Confirmed by Product Owner |
| Lifecycle Status | Not assigned | Corporate Product creation not conducted |
| Creation Date | Not assigned | Corporate Product creation not conducted |
| Modification Date | Not assigned | Corporate Product creation not conducted |

## 5. Candidate Product Passport

| Field | Value | Evidence / State |
| --- | --- | --- |
| Passport ID | `HOLSTORY-PASS-001` | Draft-only candidate; format is not approved |
| Product ID | `HOLSTORY-PROD-001` | Candidate relationship |
| Internal Name | `«Египетская кошка»` | Confirmed by Product Owner |
| Brand | `BR-0001 — HOLSTORY` | Approved reference value |
| Category | `CAT-0002 — Картины` | Approved reference value; candidate assignment |
| Collection | `COL-0001 — Постоянный ассортимент` | Approved reference value; confirmed as the primary collection by Product Owner |
| Base Description | `Декоративная картина «Египетская кошка» на синтетическом холсте, натянутом на деревянный подрамник галерейным способом. Вертикальное изображение кошки в египетском церемониальном убранстве выполнено в тёмной сине-золотой палитре. Размер готового изделия — 35 × 44 см. Страна производства — Россия.` | Confirmed by Product Owner |
| Material | `MAT-0001 — Холст синтетический` | Approved reference value; canvas composition confirmed by Product Owner |
| Dimensions | `SIZE-0004 — 35 × 44 см` | Approved reference value; confirmed external dimensions of the current finished product |
| Package | Not established | Optional field |
| Storage Conditions | Not established | Optional field |
| Country of Origin | `CTR-0001 — Россия` | Approved reference value; country provided by owner |
| Manufacturer | Not established | Optional field |
| Passport Status | Not assigned | Master-data process not conducted |
| Creation Date | Not assigned | Passport registration not conducted |
| Modification Date | Not assigned | Passport registration not conducted |

## 6. Candidate SKU

| Field | Value | Evidence / State |
| --- | --- | --- |
| SKU ID | `HOLSTORY-SKU-001` | Draft-only candidate; format is not approved |
| Product ID | `HOLSTORY-PROD-001` | Candidate relationship |
| Passport ID | `HOLSTORY-PASS-001` | Candidate relationship |
| Variant Code | `SIZE-0004` | Candidate use of the approved size code |
| Size | `SIZE-0004 — 35 × 44 см` | Approved reference value |
| Color | `CLR-0007 — Черный` | Confirmed primary palette color; not a separate commercial color variant |
| Package | Not established | Optional SKU field |
| Execution | Current commercial execution | `35 × 44 см` is confirmed as the sole current execution; three additional sizes are planned |
| SKU Status | Not assigned | SKU creation process not conducted |
| Creation Date | Not assigned | SKU registration not conducted |
| Modification Date | Not assigned | SKU registration not conducted |

## 7. Additional Product Identity Observations

### Palette

Owner-confirmed observed palette mapped to approved color references:

- primary: `CLR-0007 — Черный`;
- additional: `CLR-0017 — Синий`;
- additional: `CLR-0012 — Золотой`;
- additional: `CLR-0019 — Коричневый`.

The palette remains an image-derived product observation confirmed by the Product Owner. It is not converted by this package into a new Product Passport field or an Approved marketplace characteristic.

### Style

No approved and authoritative style value was established for this product.

### Collection

Primary collection: `COL-0001 — Постоянный ассортимент`, confirmed by the Product Owner.

### Size Assortment

- `SIZE-0002 — 28 × 35 см` — planned future execution;
- `SIZE-0004 — 35 × 44 см` — current confirmed execution;
- `SIZE-0006 — 44 × 55 см` — planned future execution;
- `SIZE-0008 — 55 × 70 см` — planned future execution.

Only the current `35 × 44 см` execution is represented by `HOLSTORY-SKU-001`. Planned sizes require separate SKU objects when their commercial activation is authorized.

## 8. Artwork and Media Boundary

Source Artwork:

- filename: `525.jpeg`;
- format: JPEG;
- resolution: 800 × 1000 px;
- orientation: vertical;
- SHA-256: `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E`.

These values belong to Media or engineering evidence and are not Product Passport master-data fields.

Media registration is not completed because:

- Media ID is not assigned;
- the approved image-type reference does not provide a demonstrated type for source Artwork used to generate derivative marketplace media;
- Media approval has not been conducted.

## 9. Open Evidence Requirements

- Establish or approve corporate formats for Product ID, Passport ID and SKU ID.
- Register Product, Product Passport and the current SKU through approved HMOS processes.
- Verify the confirmed `35 × 44 см` dimensions through the master-data quality process before Product Passport approval.
- Create separate SKU records for planned sizes only when their commercial activation is authorized.
- Resolve source-Artwork image-type coverage before Media registration.

## 10. Use Boundary

This package may be used for:

- controlled engineering validation;
- preparation of downstream Draft relationships;
- completeness and traceability checks.

This package must not be used as:

- registered master data;
- an Approved Product Passport;
- an active SKU;
- an Approved Media record;
- a publication authorization;
- an external marketplace identifier source.

## 11. Current Result

```text
Draft Product Identity Package
Owner Decisions Recorded

Corporate Objects
Not Registered

Master Data
Not Approved

Publication Readiness
Not Achieved
```
