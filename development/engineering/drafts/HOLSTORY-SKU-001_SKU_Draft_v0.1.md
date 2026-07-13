# HOLSTORY-SKU-001 — SKU Draft

Document Type: Temporary Engineering Draft

Model: HMOS-AI-010 — Информационная модель SKU

Draft Version: 0.1

Revision State: Owner Decisions Recorded

Authority: Non-binding

Corporate Registration: Not Conducted

Approved: No

## 1. Objective

Represent one candidate commercial execution of `HOLSTORY-PROD-001` in the exact field boundary of the approved HMOS SKU Information Model without creating a corporate SKU, external marketplace SKU or unsupported variant attributes.

## 2. Mandatory Fields

| HMOS Field | Candidate Value | Authority State |
| --- | --- | --- |
| SKU ID | `HOLSTORY-SKU-001` | Candidate ID authorized for Draft use only; corporate format not approved |
| Product ID | `HOLSTORY-PROD-001` | Candidate relationship; Product not registered |
| Passport ID | `HOLSTORY-PASS-001` | Candidate relationship; Product Passport not registered |
| Код варианта | `SIZE-0004` | Candidate reuse of the approved size identifier for the sole current commercial execution |
| Статус SKU | `Создан` | Candidate lifecycle value; corporate transition not conducted |
| Дата создания | `2026-07-12` | Engineering Draft date; not a corporate SKU registration date |
| Дата изменения | `2026-07-12` | Engineering Draft date; not a corporate SKU change date |

## 3. Optional Fields with Supported Values

| HMOS Field | Candidate Value | Evidence State |
| --- | --- | --- |
| Размер | `SIZE-0004 — 35 × 44 см` | Confirmed external dimensions of the current finished product, mapped to an approved reference value |

## 4. Optional Fields Omitted

### Цвет

Omitted from the SKU record.

Artwork palette observations do not demonstrate a commercial color variant of the product.

### Комплектация

Omitted. Package contents are not established.

### Исполнение

The current commercial execution is `35 × 44 см`.

Three additional size executions are planned but are not represented by this SKU:

- `SIZE-0002 — 28 × 35 см`;
- `SIZE-0006 — 44 × 55 см`;
- `SIZE-0008 — 55 × 70 см`.

No future SKU ID is pre-created or authorized by this Draft.

## 5. Variant Boundary

Current demonstrated execution:

```text
Product
HOLSTORY-PROD-001

SKU
HOLSTORY-SKU-001

Size
SIZE-0004 — 35 × 44 см
```

Each planned size must receive a separate SKU and a unique variant combination when its commercial activation is authorized. This Draft does not pre-create or authorize those future SKU objects.

## 6. Marketplace Boundary

This SKU Draft does not define:

- Wildberries barcode;
- Wildberries vendor code;
- External SKU ID;
- price;
- stock;
- package dimensions;
- gross weight;
- marketplace subject or attributes;
- publication status.

These values belong to later corporate or marketplace processes.

## 7. Structural Conformance Check

| Check | Result |
| --- | --- |
| All HMOS-AI-010 mandatory fields represented | PASS |
| Product relationship represented | PASS |
| Passport relationship represented | PASS |
| Approved size value used | PASS |
| Unsupported optional values omitted | PASS |
| Marketplace identifiers excluded | PASS |
| Corporate SKU ID format approved | Not Demonstrated |
| Product corporate object exists | Not Demonstrated |
| Product Passport corporate object exists | Not Demonstrated |
| Variant Code policy approved | Not Demonstrated |
| Corporate SKU creation completed | Not Demonstrated |

## 8. Recorded Owner Decisions and Remaining Process

Recorded:

1. `35 × 44 см` is confirmed as the sole current commercial execution.
2. Registration preparation is authorized for Candidate SKU ID `HOLSTORY-SKU-001`.
3. Three additional size executions are planned: `28 × 35 см`, `44 × 55 см`, and `55 × 70 см`.

Remaining:

1. Confirm the corporate Variant Code policy during registration preparation.
2. Complete Product and Product Passport registration before SKU registration.
3. Initiate the approved Product-management process for current SKU creation.
4. Register future size SKUs only after separate commercial activation decisions.

## 9. Use Boundary

This Draft may be used for:

- structural review against HMOS-AI-010;
- preparation of Draft Media and Marketplace Card relationships;
- controlled completeness checks.

It must not be used as:

- a registered SKU;
- an active marketplace offer;
- a Wildberries barcode or vendor code;
- a source for prices, stock or logistics;
- publication authorization.

## 10. Current Result

```text
SKU Structural Draft
PASS

Corporate SKU Registration
Not Conducted

Commercial Variant Confirmation
Current execution confirmed; future executions planned

Active SKU
Does Not Exist
```

## 11. Version History

| Draft Version | State | Change |
| --- | --- | --- |
| 0.1 | Prepared | Initial normalized candidate representation aligned to HMOS-AI-010. |
| 0.1 | Owner Decisions Recorded | Current size confirmed and three future size executions recorded without creating additional SKU objects. |
