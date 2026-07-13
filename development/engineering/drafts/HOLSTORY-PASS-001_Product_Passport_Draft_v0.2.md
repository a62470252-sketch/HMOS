# HOLSTORY-PASS-001 — Product Passport Draft

Document Type: Temporary Engineering Draft

Model: HMOS-AI-009 — Информационная модель паспорта товара

Draft Version: 0.2

Revision State: Owner Decisions Recorded

Authority: Non-binding

Corporate Registration: Not Conducted

Approved: No

## 1. Objective

Represent the candidate Product Passport in the exact field boundary of the approved HMOS Product Passport Information Model without storing Media metadata, marketplace data or unsupported master-data values.

## 2. Mandatory Fields

| HMOS Field | Candidate Value | Authority State |
| --- | --- | --- |
| Passport ID | `HOLSTORY-PASS-001` | Candidate ID authorized for Draft use only; corporate format not approved |
| Product ID | `HOLSTORY-PROD-001` | Owner-confirmed Candidate Product ID; Product not registered |
| Внутреннее наименование | `«Египетская кошка»` | Confirmed by Product Owner |
| Бренд | `BR-0001 — HOLSTORY` | Approved reference value; candidate assignment |
| Категория | `CAT-0002 — Картины` | Approved reference value; candidate assignment |
| Базовое описание | `Декоративная картина на холсте с фронтальным изображением кошки в египетском церемониальном убранстве, выполненная в тёмной сине-золотой палитре.` | AI-prepared candidate; owner confirmation required |
| Статус паспорта | `Заполняется` | Candidate lifecycle value; corporate transition not conducted |
| Дата создания | `2026-07-12` | Engineering Draft date; not a corporate registration date |
| Дата изменения | `2026-07-12` | Engineering Draft date; not a corporate master-data change date |

## 3. Optional Fields with Supported Values

| HMOS Field | Candidate Value | Evidence State |
| --- | --- | --- |
| Размерные характеристики | `SIZE-0004 — 35 × 44 см` | Confirmed external dimensions of the current finished product, mapped to an approved reference value |
| Страна происхождения | `CTR-0001 — Россия` | Owner-provided country mapped to an approved reference value |
| Коллекция | `COL-0001 — Постоянный ассортимент` | Approved reference value; confirmed as the primary collection by Product Owner |
| Материал | `MAT-0001 — Холст синтетический` | Approved reference value; canvas composition confirmed by Product Owner |
| Базовое описание | `Декоративная картина «Египетская кошка» на синтетическом холсте, натянутом на деревянный подрамник галерейным способом. Вертикальное изображение кошки в египетском церемониальном убранстве выполнено в тёмной сине-золотой палитре. Размер готового изделия — 35 × 44 см. Страна производства — Россия.` | Confirmed by Product Owner |

## 4. Optional Fields Omitted from the Candidate Record

### Комплектация

Omitted. Package contents are not established.

### Условия хранения

Omitted. No supported storage requirements are available.

### Производитель

Omitted. Manufacturer is not established.

## 5. Relationship Boundary

### Product

```text
Candidate Product ID
HOLSTORY-PROD-001
```

The Product corporate object is not registered.

### SKU

```text
Candidate SKU ID
HOLSTORY-SKU-001

Candidate Variant Code
SIZE-0004

Size
SIZE-0004 — 35 × 44 см
```

The SKU corporate object is not registered.

### Media

Artwork filename, file path, hash, format, pixel dimensions, color mode, orientation, DPI and ICC data are excluded from this Product Passport Draft.

They belong to Media or engineering evidence.

## 6. Structural Conformance Check

| Check | Result |
| --- | --- |
| All HMOS-AI-009 mandatory fields represented | PASS |
| Product relationship represented | PASS |
| Brand uses approved reference | PASS |
| Category uses approved reference | PASS |
| Dimensions use approved reference | PASS |
| Country uses approved reference | PASS |
| Collection uses approved reference | PASS |
| Material uses approved reference | PASS |
| Internal name confirmed by Product Owner | PASS |
| Base description confirmed by Product Owner | PASS |
| Unsupported optional values omitted | PASS |
| Media metadata excluded | PASS |
| Marketplace content excluded | PASS |
| Corporate Passport ID format approved | Not Demonstrated |
| Product corporate object exists | Not Demonstrated |
| Data-owner confirmation of name and description | PASS |
| Master-data process completed | Not Demonstrated |
| Corporate Product Passport approval | Not Demonstrated |

## 7. Recorded Owner Decisions and Remaining Process

Recorded:

1. Internal Name confirmed as `«Египетская кошка»`.
2. Base Description confirmed.
3. Registration preparation authorized for `HOLSTORY-PASS-001` and `HOLSTORY-PROD-001`.
4. Canvas composition confirmed as synthetic; primary material mapped to `MAT-0001`.
5. Current finished-product dimensions confirmed as `35 × 44 см`.
6. Primary collection confirmed as `COL-0001`.

Remaining:

1. Register the Product and Product Passport through approved HMOS processes.
2. Perform completeness and data-quality checks.
3. Verify dimensional traceability in the corporate master-data history.
4. Obtain responsible approval before using the Passport as an authoritative source.

## 8. Use Boundary

This Draft may be used for:

- structural review against HMOS-AI-009;
- preparation of linked Draft SKU, Semantic Core and Media relationships;
- controlled engineering planning.

It must not be used as:

- a registered Product Passport;
- an Approved authoritative dimensional source;
- approved master data;
- a source for production publication;
- authorization to modify another HMOS object.

## 9. Current Result

```text
Product Passport Structural Draft
PASS

Corporate Registration
Not Conducted

Data Owner Confirmation
Completed for recorded candidate values

Approved Product Passport
Does Not Exist
```

## 10. Version History

| Draft Version | State | Change |
| --- | --- | --- |
| 0.2 | Prepared | Normalized candidate representation aligned to HMOS-AI-009; Media and evidence fields excluded. |
| 0.2 | Owner Decisions Recorded | Confirmed name, base description, current dimensions, collection and synthetic-canvas material recorded without corporate registration or approval. |
