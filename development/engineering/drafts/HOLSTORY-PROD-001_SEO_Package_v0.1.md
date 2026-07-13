# HOLSTORY-PROD-001 — Draft SEO Package

Document Type: Temporary Engineering Draft

Package Status: PARTIAL

Authority: Non-binding

Version: 0.1

Review Date: 2026-07-12

## 1. Objective

Prepare a source-backed Draft SEO Package for the candidate product identity `HOLSTORY-PROD-001` without creating an approved Semantic Core, registering a Wildberries card or inventing category-specific marketplace attributes.

## 2. Input Boundary

Candidate corporate relationships:

- Product ID: `HOLSTORY-PROD-001`;
- Passport ID: `HOLSTORY-PASS-001`;
- SKU ID: `HOLSTORY-SKU-001`;
- Category: `CAT-0002 — Картины`;
- Brand: `BR-0001 — HOLSTORY`;
- Size: `SIZE-0004 — 35 × 44 см`.

All three object identifiers remain Candidate values authorized only for Draft engineering use.

## 3. Candidate Marketplace Title

```text
Картина на холсте Египетская кошка
```

Character count: 34.

Checks:

- describes the product directly;
- contains no brand;
- contains no size;
- contains no evaluative claim;
- contains no repeated synonym list;
- remains below the current Wildberries limit of 60 characters.

## 4. Candidate Marketplace Description

```text
Декоративная картина на печатном холсте с изображением кошки в египетском церемониальном образе. Фронтальная композиция выполнена в темной сине-золотой палитре и дополнена орнаментальными мотивами. Холст натянут на деревянный подрамник галерейным способом. Вертикальный формат подходит для оформления гостиной, спальни или кабинета. Изображение станет выразительным акцентом современного интерьера и подойдет в качестве подарка ценителям кошек и египетской эстетики.
```

Character count: 466.

The description does not claim:

- an established manufacturer;
- included hanging hardware;
- print-production readiness;
- publication readiness;
- an Approved Product Passport or SKU.

## 5. Candidate Semantic Core

### Identity

| Field | Candidate Value | State |
| --- | --- | --- |
| Semantic ID | Not assigned | No approved ID format or registration |
| Product ID | `HOLSTORY-PROD-001` | Candidate relationship |
| Passport ID | `HOLSTORY-PASS-001` | Candidate relationship |
| Category | `CAT-0002 — Картины` | Approved reference value; candidate assignment |
| Version | `0.1` | Engineering Draft only |
| Status | Candidate | Not an HMOS lifecycle status |
| Creation Date | Not assigned | Corporate object not created |
| Modification Date | Not assigned | Corporate object not created |

### Primary Queries

| Code | Query | Approved Frequency | Use |
| --- | --- | --- | --- |
| `KEY-000003` | Картина на холсте | High | Primary query |
| `KEY-000001` | Картина на стену | High | Primary query |
| `KEY-000002` | Картина интерьерная | High | Primary query |

### Additional Queries

| Code | Query | Approved Frequency | Use |
| --- | --- | --- | --- |
| `KEY-000004` | Декоративная картина | Medium | Attribute query |
| `KEY-000009` | Настенная картина | Medium | Category query |
| `KEY-000010` | Картина на подрамнике | Low | Construction-specific query |

### Not Included

- `KEY-000005 — Современная картина`: product style is not approved.
- `KEY-000006 — Картина для гостиной`: room assignment is not approved master data.
- `KEY-000007 — Картина для спальни`: room assignment is not approved master data.
- `KEY-000008 — Подарок для дома`: commercial scenario is not an approved product characteristic.

`Египетская кошка` is used as a factual subject descriptor in the Candidate Title. It is not represented as a registered corporate keyword because no corresponding active entry exists in the approved key-query reference.

### Source of Semantics

```text
HMOS-REF-024 — Справочник ключевых запросов
```

Live Wildberries demand, search frequency and competitor data were not obtained and are not claimed by this package.

## 6. Candidate Search Intent

```text
Primary Intent
Покупка декоративной картины на холсте для оформления стены.

Secondary Intent
Поиск интерьерного изображения с кошкой и египетской тематикой.

Commercial Context
Домашний декор или подарок.
```

Status: Candidate — Not Approved.

## 7. Candidate Characteristics

| Characteristic | Candidate Value | Evidence State |
| --- | --- | --- |
| Brand | HOLSTORY | Approved HMOS reference; WB brand registration not verified |
| HMOS Category | Картины | Approved HMOS reference |
| Product Size | 35 × 44 см | Owner-provided; approved HMOS size value |
| Country of Production | Россия | Owner-provided; approved HMOS country value |
| Image Material | Печатный холст | Owner-provided; exact canvas composition unresolved |
| Base | Деревянный подрамник | Owner-provided |
| Stretch | Галерейная | Owner-provided; required by applicable HOLSTORY rule |
| Shape | `FORM-0001 — Прямоугольная` | Observable geometry; approved HMOS reference |
| Orientation | Вертикальная | Observable from dimensions and artwork |
| Subject | Кошка в египетском церемониальном образе | Artwork observation |
| Candidate Colors | Черный, синий, золотой, коричневый | Artwork observation mapped to approved HMOS colors |

### Missing Characteristics

- exact canvas composition;
- manufacturer;
- package contents;
- hanging hardware;
- product weight;
- packaged weight;
- package length, width and height;
- category-specific Wildberries characteristic IDs and accepted values;
- TН ВЭД code and any required conformity documents.

## 8. Wildberries Requirements Snapshot

Checked current official guidance:

- Product-card creation guidance: `https://seller.wildberries.ru/instructions/ru/kg/material/how-to-create-card?recommended=true`
- Product optimization guidance: `https://seller.wildberries.ru/instructions/ru/am/material/how-to-optimize-the-product-profile`
- Products Content API: `https://dev.wildberries.ru/en/docs/openapi/work-with-products`

Applicable controls:

- title maximum: 60 characters;
- title should contain the product essence rather than a description;
- title should not contain a brand, repeated synonyms or evaluative language;
- description should be natural text rather than a list of SEO tags;
- characteristics should contain structured values instead of repeating them in prose;
- category-specific characteristics must be retrieved for the selected Wildberries subject.

## 9. WB Attributes Boundary

The exact Wildberries subject and its current characteristic list were not retrieved.

Official endpoints:

- `/content/v2/object/all` — subjects and subject IDs;
- `/content/v2/object/charcs/{subjectId}` — characteristics for a selected subject.

The official API requires seller authorization. No token or authenticated seller-session evidence was available to this Draft preparation.

Therefore:

```text
WB Subject ID
Not Established

WB Characteristic IDs
Not Retrieved

Required WB Attributes
Not Demonstrated
```

## 10. QA Result

| Check | Result |
| --- | --- |
| Title length | PASS |
| Title describes the product | PASS |
| Brand excluded from title | PASS |
| Unsupported size excluded from title | PASS |
| Description length | PASS |
| Domains, seller articles and tag lists absent | PASS |
| Unsupported manufacturer claim absent | PASS |
| Corporate keyword traceability | PARTIAL PASS |
| Live demand validation | Not Demonstrated |
| WB subject mapping | Not Demonstrated |
| WB category-specific attribute completeness | Not Testable |

## 11. Current Result

```text
Draft Title
Prepared

Draft Description
Prepared

Candidate Semantic Core
Prepared — Not Registered

Candidate Characteristics
PARTIAL

WB Attributes
Not Prepared

Overall SEO Package
PARTIAL
```

## 12. Use Boundary

This package may be used for controlled Draft review and preparation of future category mapping.

It must not be used as:

- an Approved Semantic Core;
- an Approved Product Passport source;
- an active Wildberries listing payload;
- publication authorization;
- proof of live keyword demand;
- proof of category-specific WB compliance.

