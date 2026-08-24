# Decision: authorize official Registry Create for the remaining 14 Artworks

Date: 2026-08-23

Status: `USER_CONFIRMED`

## Direct authority

The user directly confirms the exact remaining-14 common fields and authorizes
one official Registry Create transaction in the Approved Product Master
Registry.

- Brand: `BR-0001 — HOLSTORY`.
- Category: `CAT-0002 — Картины`.
- Internal-name pattern: `Интерьерная картина КИ<номер>`.
- Base description: the exact six-size common description from
  `pipeline/remaining_14_registry_create_request_v1.json`.
- Material: `MAT-0001 — Холст синтетический`, with polyester canvas and digital
  printing confirmed as product facts.
- Country: `CTR-0001 — Россия`.
- Package Contents: `Картина на подрамнике; комплект для крепления; защитная
  упаковка`.
- Collection remains empty.

The exact order is `1048, 1047, 1050, 1043, 518, 510, 525, 512, 966, 1101,
2008, 1136, 396, 598`. The authorized scope is `14` Products, `14` verified
Product Passports, `84` exact six-size SKUs and Product-local
`VAR-0001`–`VAR-0006` for each new Product.

## Identity rules

The writer must recheck the current Registry bytes and then allocate only the
exact candidate ranges from the approved request. All exact seller articles
must be copied unchanged from the accepted matrix. The `13` existing WB
article/barcode pairs must be preserved in their separate marketplace evidence;
the other `71` missing pairs remain empty. No WB identity and no `SIZE-ID` may
be invented.

## Transaction boundary

The operation must use one staged append-only workbook transaction. The
Approved Registry may be replaced only after every populated row, relationship,
identifier-history control, Variant Code control and all `14` workbook-level
checks pass. Partial commit is forbidden and any failure must leave the current
Approved Registry unchanged.

This decision supersedes only the awaiting-confirmation/no-write state of
`pipeline/remaining_14_registry_create_request_v1.json` and the corresponding
write-authority-false state in the transaction preparation artifacts. Those
artifacts remain immutable evidence of the exact pre-Create state.

## Prohibited actions

No source pixel read, Preview, card render, fast worker, WB action, Release,
publication, network upload or Git push is authorized by this decision.
