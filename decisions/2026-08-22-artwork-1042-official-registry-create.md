# Decision: official Registry Create completed for КИ1042

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Authority

The user directly authorized the official Registry Create event for `КИ1042`
in the Approved Product Master Registry, confirmed `BR-0001 — HOLSTORY`, and
authorized the previously reviewed Product, Passport, SKU and Variant Code
allocation. Exact full seller articles must remain in the SKU records and the
six physical sizes must be stored without inventing new `SIZE-ID` values.

Preview, render, fast workers, WB, Release, publication and push remained
prohibited.

## Registered corporate objects

- Product: `PROD-000002`, internal name `Интерьерная картина КИ1042`, status
  `Создан`.
- Product Passport: `PASS-000002`, linked to `PROD-000002`, brand
  `BR-0001 — HOLSTORY`, category `CAT-0002 — Картины`, status `Проверен`.
- Six Product-local size variants:
  - `SKU-000001` / `VAR-0001` / `КИ1042(28х35)` / `28 × 35 см`;
  - `SKU-000002` / `VAR-0002` / `КИ1042(35х44)` / `35 × 44 см`;
  - `SKU-000003` / `VAR-0003` / `КИ1042(44х55)` / `44 × 55 см`;
  - `SKU-000004` / `VAR-0004` / `КИ1042(55х70)` / `55 × 70 см`;
  - `SKU-000005` / `VAR-0005` / `КИ1042(80х100)` / `80 × 100 см`;
  - `SKU-000006` / `VAR-0006` / `КИ1042(100х120)` / `100 × 120 см`.

The exact seller article is stored in the existing SKU `Engineering Alias`
field as traceability metadata. No seller article is treated as a corporate
identifier or WB article. Size is stored as exact readable text and no new
Size reference identifier was created.

The identical Passport/SKU Package Contents value is:

`Картина на подрамнике; комплект для крепления; защитная упаковка`.

## Registration evidence

- Identifier ledger entries: `LED-000003` through `LED-000010`.
- Change events: `CHG-000004` through `CHG-000012`, including six exact SKU
  `Create` events with empty Previous Variant Code and their assigned New
  Variant Code.
- Date: `2026-08-22`.
- Data Owner: `Company`.
- Product and SKU versions: `v1.0`; verified Passport version: `v1.1`.
- All populated Product, Passport, SKU and ledger rows pass their controls.
- Workbook validation: `14/14 PASS`, `0 FAIL`, overall `PASS`, with no formula
  error tokens.

The Variant Code highest-history formula was changed from the prior unsupported
array `AGGREGATE` form to an equivalent append-only `LOOKUP` calculation, and
the SKU authority check now uses equivalent `SUMPRODUCT` blank-event matching.
This preserves the approved identifier/history contract while making the
control evaluate correctly for registered SKU events. The next unreserved
candidates are `PROD-000003`, `PASS-000003`, `SKU-000007`, and for
`PROD-000002`, `VAR-0007`.

## Approved Registry result

Registry implementation:

`HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx`

Previous SHA-256:

`1674501347df754746d3b54ea1450fe265b6dd5ba2bf1dcc99eed4ffb286d9ca`

Registered SHA-256:

`5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2`

The separately prepared local application workbook remains traceable evidence,
but its prior statement that corporate identifiers were blank is superseded for
the current `КИ1042` Registry state. The earlier production-readiness JSON is a
historical blocked observation and was not rerun in this Registry-only action.

## Boundaries

No source pixel was read, and no Artwork/card Preview or render, fast worker,
WB action, Release, publication, network upload or push ran. Registry creation
does not itself authorize those later operations.
