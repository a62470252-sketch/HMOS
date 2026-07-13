# HOLSTORY-WB-CARD-001 — Marketplace Card Draft

Document Type: Temporary Engineering Draft

Model: HMOS-AI-013 — Информационная модель карточки маркетплейса

Draft Version: 0.1

Authority: Non-binding

Marketplace Creation: Not Conducted

Publication: Not Authorized

## 1. Objective

Represent the candidate HMOS Marketplace Card metadata for one Wildberries offer without creating a Wildberries listing, assigning external identifiers or treating incomplete Product, SKU, Media and content inputs as approved.

## 2. Mandatory Fields

| HMOS Field | Candidate Value | Authority State |
| --- | --- | --- |
| Marketplace Card ID | `HOLSTORY-WB-CARD-001` | Candidate ID for Draft use only; corporate format not approved |
| Product ID | `HOLSTORY-PROD-001` | Candidate relationship; Product not registered |
| SKU ID | `HOLSTORY-SKU-001` | Candidate relationship; SKU not registered |
| Marketplace ID | `MP-0001 — Wildberries` | Approved and active HMOS reference value |
| Статус карточки | `Черновик` | Candidate lifecycle value; corporate card creation not conducted |
| Статус синхронизации | `Не синхронизирована` | Candidate descriptive value; approved synchronization-status vocabulary not found |
| Версия карточки | `0.1` | Engineering Draft version only |
| Дата создания | `2026-07-12` | Engineering Draft date; not a corporate card-registration date |
| Дата последнего обновления | `2026-07-12` | Engineering Draft date; not a marketplace synchronization date |

## 3. Optional Fields Omitted

| HMOS Field | State | Reason |
| --- | --- | --- |
| External Card ID | Omitted | Wildberries card does not exist |
| External SKU ID | Omitted | Wildberries offer does not exist |
| Дата последней синхронизации | Omitted | No synchronization has occurred |

## 4. Candidate Content Relationships

### Product Passport

```text
Candidate Passport ID
HOLSTORY-PASS-001

State
Structural Draft only
```

The Product Passport is not registered or Approved.

### SEO

```text
Draft SEO Package
HOLSTORY-PROD-001_SEO_Package_v0.1.md

Overall Result
PARTIAL
```

Title and Description are prepared as Draft content. The exact Wildberries subject and category-specific characteristic IDs are not established.

### Media

Source Artwork is identified, but no approved Media ID, approved source-Artwork image type or approved Media status exists.

### Visual Package

```text
Production-Ready Slides
0

Marketplace Visual Package
Not Ready
```

## 5. Candidate Wildberries Content

### Title

```text
Картина на холсте Египетская кошка
```

State: Draft — 34 characters.

### Description

```text
Декоративная картина на печатном холсте с изображением кошки в египетском церемониальном образе. Фронтальная композиция выполнена в темной сине-золотой палитре и дополнена орнаментальными мотивами. Холст натянут на деревянный подрамник галерейным способом. Вертикальный формат подходит для оформления гостиной, спальни или кабинета. Изображение станет выразительным акцентом современного интерьера и подойдет в качестве подарка ценителям кошек и египетской эстетики.
```

State: Draft — 466 characters.

### Brand

```text
HOLSTORY
```

HMOS reference is approved. Wildberries brand registration and subject compatibility are not verified.

## 6. Missing Wildberries Data

- exact Wildberries subject ID;
- subject-specific characteristic IDs;
- required characteristic values;
- seller vendor code;
- barcode;
- package length, width and height;
- gross weight;
- package contents;
- manufacturer;
- required conformity-document data, if applicable;
- media URLs;
- prices and stock;
- external card and SKU identifiers.

## 7. Synchronization Status Gap

HMOS-AI-013 requires a synchronization status but does not define its allowed values or reference source.

`Не синхронизирована` is used here only as a readable Candidate description of current reality. It is not claimed as an approved normative status.

## 8. Structural Conformance Check

| Check | Result |
| --- | --- |
| All HMOS-AI-013 mandatory fields represented | PASS |
| Product relationship represented | PASS |
| SKU relationship represented | PASS |
| Marketplace uses approved reference | PASS |
| External IDs omitted correctly | PASS |
| Last synchronization date omitted correctly | PASS |
| Corporate Marketplace Card ID format approved | Not Demonstrated |
| Synchronization status vocabulary approved | Not Demonstrated |
| Product and SKU corporate objects exist | Not Demonstrated |
| Approved Product Passport available | Not Demonstrated |
| Approved Media available | Not Demonstrated |
| Complete Wildberries attributes available | Not Demonstrated |
| Marketplace Visual Package available | Not Demonstrated |

## 9. Use Boundary

This Draft may be used for:

- structural review against HMOS-AI-013;
- preparation of a future publication-readiness checklist;
- traceability of missing marketplace inputs.

It must not be used to:

- create or edit a Wildberries card;
- publish a product;
- assign external IDs;
- claim synchronization;
- upload media;
- set prices or stock;
- bypass Product, SKU, Media, content or QA gates.

## 10. Current Result

```text
Marketplace Card Structural Draft
PASS

Wildberries Card
Does Not Exist

Synchronization
Not Conducted

Publication Readiness
Not Achieved
```

## 11. Version History

| Draft Version | State | Change |
| --- | --- | --- |
| 0.1 | Prepared | Initial candidate representation aligned to HMOS-AI-013. |

