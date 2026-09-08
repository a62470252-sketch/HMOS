# DATA SOURCES — authority and identity rules

Updated: 2026-09-09<br>
Status: accepted for the current card-generator scope

## Authority by field

| Data | Authoritative source |
|---|---|
| Product existence and upload scope | Excel files of products prepared for WB cabinet upload |
| Artwork number and seller type | Upload Excel |
| Format and physical size | Upload Excel |
| Seller article | Upload Excel, preserved exactly |
| WB article and barcode | WB cabinet export, after exact full seller-article match |
| Seller category, packed weight, item height, package height/length/width, picture count, package contents, picture size, country and fragility | Owner-approved management source: current registered WB export when the exact header is present; preserve raw values and warnings |
| KIZ and price | Exact registered upload catalogs; price is approved as of its source-workbook date |
| Group, name, brand, description, photo/video, color, base material, gift target, artwork name, features, occasion, picture subject, type, canvas material and execution technique | HMOS-owned fields; never imported as authority from a WB cabinet export |
| Product/Passport/SKU internal chain | Approved corporate registry or a separately approved mapping artifact |
| Full physical width and height | Upload Excel through the pinned Phase 4 binding |
| Continuous source band | Accepted product-geometry decision: exactly 1 cm from each side |
| Source pixels for the accepted 15-Artwork vertical matrix | Updated local photobank at `<USERPROFILE>/Desktop/Все картины/фото банк`; search first in `РЕДАКТИРОВАННЫЕ`, then only if no exact full-key candidate exists in `НЕРЕДАКТИРОВАННЫЕ`, as fixed by `pipeline/photobank_search_priority_v2.json` and `decisions/2026-08-24-photobank-edited-first-search-priority.md`. Current updated files are not yet audited or hash-bound. The R2 preparation and source-use authority remain historical for their old exact byte set. No new pixel decode, Preview, batch render, or Release is approved. |
| Factual product depth | Direct user-confirmed correction `decisions/2026-08-11-product-depth-one-cm-correction.md`: exactly 1 cm |
| Marketplace card canvas | Accepted product-geometry decision: 1200×1600 px |

## Правило размерных коммерческих паспортов

Подтверждённые внешние и производственные факты для каждого артикула продавца
по-прежнему берутся только из источников, перечисленных выше. Одинаковый факт
может повторяться между размерами одной картины, если товар действительно
имеет одинаковые бренд, материал, страну, технику, конструкцию, комплектацию
или другое свойство. Создавать ложное отличие запрещено.

HMOS-поля коммерческого слоя формируются отдельно для каждого точного артикула
продавца. Наименование, описание, SEO-набор, сочетание допустимых адаптивных
характеристик, внутренняя группа и набор соседних картин нельзя механически
копировать из другого размера. Соседи подбираются среди артикулов того же
размера; одинаковый состав соседних картин для размеров одного изображения не
принимается.

Marketplace-copy `v1` пятнадцати картин остаётся разрешённым рабочим и
историческим источником своих точных значений, но не доказывает готовность
отдельных коммерческих паспортов всех `90` размерных SKU. См.
`decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`.

### Действующая связь коммерческих правил

Для каждого размерного коммерческого паспорта сохраняются прямые ссылки на
Manifest `v1.17`, Knowledge Index `v1.11`, накопительные цепочки Production
Rules `v1.8 → v1.9 → v1.10 → v1.11`, SEO Standard
`v1.3 → v1.4 → v1.5`, Card QA Checklist `v1.4 → v1.5 → v1.6 → v1.7`,
размерное решение и оба регистра аналитики:
`pipeline/recovered_seo_documents_v1.json` и
`pipeline/recovered_seo_documents_v2.json`. Старый пакет
WB/MPSTATS/MarketGuru и новый пилот используются равноправно; дата, период,
метод, регион и объём не стираются.

По прямому сообщению владельца от 04.09.2026 платный тариф MPSTATS закончился.
Повторная read-only попытка проверить КИ598(28х35), КИ2008(28х35),
КИ1487(28х35), КИ1488(28х35), КИ2977(28х35) и КИ914(28х35) не дала новых
выгрузок или отчёта. Поэтому зарегистрированный пакет MPSTATS от 29.08.2026
остаётся действующим источником аналитики: проект продолжает использовать все
зафиксированные в нём запросы и показатели наравне с другими источниками, не
занижая их значение из-за даты среза. При этом пакет не подтверждает новую
частотность, позицию или видимость этих шести точных SKU на 04.09.2026.
Отсутствие SKU в сохранённом срезе не приравнивается к его текущему отсутствию
в магазине или поиске.

`Наименование картины`, `Назначение подарка`, `Повод` и `Особенности картины`
заполняются ровно тремя отдельными правдивыми значениями по прямому правилу
владельца. Три наименования должны быть разными поисковыми формулировками для
точного Seller SKU; их релевантность и доступные метрики проверяются вручную.
Подарок и повод проверяются по действующим контролируемым спискам. Для поля
`Особенности картины` значение `с креплением` обязательно во всех позициях и
служит внутренним фильтром HOLSTORY. Ещё два значения выбираются из
утверждённого правдивого словаря по факту конкретного товара. Владелец
подтвердил `Высокая детализация изображения` для всех позиций и разрешил
варианты `на подрамнике` и `на деревянном подрамнике`; смысловые дубли нельзя
ставить вместе. Если трёх истинных значений нет, паспорт блокируется, а не
дополняется приблизительными формулировками.

Одна окончательная группа содержит один seller type, один точный размер/формат
и одну ориентацию. `КИ`/`КИД`/`КТ`/`КИП`, а также квадратные, вертикальные и
горизонтальные пулы не смешиваются. Каждый eligible SKU входит ровно в одну
группу; canonical Artwork не повторяется; каждая пара требует отдельного
подтверждения search intent и visual subject без транзитивного моста. Цель
группы — `28`, максимум — `30`. Меньшая группа требует доказанной причины,
завершённого candidate review, no filler и balance review без необоснованных
хвостов `1–2`.

Машинная проверка размерного пакета контролирует только формальные правила
переданного пакета одной картины.
Уровни запросов `A–D`, фактическая релевантность, естественность описания,
визуальная совместимость соседей и баланс полного каталога проходят отдельную
содержательную проверку. Полный доказательный SEO-пул картины не имеет жёсткого
верхнего ограничения; обычный ориентир — `30–60` релевантных запросов. Активный
набор одного точного размерного артикула содержит `20–30` запросов, резерв —
обычно `10–20`, а запрещённые запросы хранятся отдельно без числовой нормы.
Количество нельзя добивать нерелевантными фразами. Внутренний SEO-блок не
загружается в WB целиком как перечень ключевых слов.

Его версия `1.7` действует только для типа `КИ`.
Он не переносится на `КИД`, `КТ`, `КИП` или другие товарные ветки: до
утверждения их точных категорий и схем характеристик валидатор обязан вернуть
блокировку. Отдельный `pipeline/validate_catalog_grouping_v1.py` версии `1.0`
проверяет whole-catalog manifest и внешний source-receipt schema contract, но
сам не читает Excel, не создаёт receipt/реестр и не назначает группы.
Действующий fail-closed scanner получил отдельный разрешённый режим и создал
`pipeline/catalog_source_receipt_selected_90_v1.json` для точной принятой
матрицы `15` Artwork / `90` SKU. Он проверил закрытые наборы `16` upload-книг /
`26 055` строк и `10` поздних WB-книг / `27 388` строк через прежний безопасный
reader, immutable bytes и повторную сверку источников. Все `90` выбранных SKU
имеют полные exact Seller/WB/barcode identities. Для выбранных `90` SKU
любой symbol-equivalent fallback блокируется до создания receipt. Это
доверенный provenance только указанного scope; generic validator отдельно
подтверждает лишь schema/hash/internal consistency переданного объекта, а не
его происхождение и не реальный catalog PASS.

Создание новой квитанции источников заблокировано до отдельной миграции
закреплённого хэша сканера: `CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED`.
Историческая квитанция сохранена без изменений и остаётся валидной.
Отдельный read-only режим извлечения исходных полей КИ1487(28х35) работает
без создания квитанции и без применения данных; его результат и границы
закреплены в `decisions/2026-09-03-pilot-flowers-vases-and-impasto-separation.md`.

Полные `26 055` upload-позиций остаются product-existence scope, а не
объявленным единым eligible grouping scope. Для них не собрано отдельное
orientation evidence каждого non-square SKU. Поэтому реальный catalog PASS,
группы и соседи не созданы. См.
`decisions/2026-09-02-trusted-catalog-source-receipt-selected-90.md`.

Orientation точного SKU должна поступать отдельным evidence-backed полем. Для
выбранных `90` SKU источником служит только pinned `confirmed_formats` принятой
матрицы; значение `vertical` не выведено из порядка сторон.
Запись сторон physical size не является authority для vertical/horizontal:
один non-square
exact size может иметь обе ориентации в разных SKU. Равные стороны требуют
square; non-square не может быть square.

The cleaned old copy at
`<USERPROFILE>/Downloads/Картины интерьерные (2)` is not an active source root.
Its `9,818` exact same-path/length/SHA-256 duplicates were removed on
2026-08-24, while `115` non-duplicate files were retained for review. See
`pipeline/old_photobank_duplicate_cleanup_manifest_v1.json`.

## Mandatory join rule

Preserve the complete seller article exactly. Match that exact value first.
Only when there is no exact match may the aggregator compare a
symbol-equivalence key in which whitespace, slashes, backslashes, dashes,
underscores, asterisks, brackets, other non-alphanumeric separators and the
`х` / `x` / `×` size signs do not distinguish a row.

The fallback is valid only when both the source and plan key are unique. Any
collision or ambiguity blocks the link and requires an owner warning. The
original source spelling and the exact plan spelling must both remain
traceable; no stored seller article is silently rewritten.

Seller article and WB article are different identifiers. Neither may substitute for the other.

## Meaning of an incomplete WB export

The WB export is a subset of prepared products. If an upload-Excel product is absent from the export, the product, format, and size still exist; its WB article may simply not be assigned yet.

Never use the WB export to create, remove, or redefine product formats or sizes. Never invent a missing WB article or barcode.

## Current registered WB source set

The later owner-supplied ten-file export under
`<USERPROFILE>/Desktop/Все картины/Есть в магазине` is registered as current
closed source set `WB_STORE_EXPORT_2026-08-26_07-50` in
`pipeline/recovered_upload_and_photobank_documents_v3.json`. v3 extends and
preserves the exact v2/v1 chain. The former
`WB_STORE_EXPORT_2026-08-25_05-24` remains historical and is no longer the
current coverage source. Operational use selects the exact directory through
locator contract `2.0`; an extra, missing or changed XLSX blocks the set.

The set contains `27,388` unique complete seller/WB/barcode identities with
zero duplicate or conflict. The seven painting files contain `26,593` rows.
Comparison with the `26,055`-position upload plan finds `25,081` exact and
`974` unique symbol-equivalent matches: `26,055/26,055`, zero missing and
zero ambiguous. The remaining `538` painting rows are `КТ` and stay outside
the current plan. The diamond-mosaic, embroidery and cord files are preserved
inside the closed source set but do not create painting-plan products.

The binding adapter currently consumes only seller article, WB article and
barcode. The owner-approved management fields are registered but not yet
written to Product Data or Approved Registry. `КИЗ` and `Цена` are absent
from the late export and remain sourced from the exact upload catalogs; price
is valid as of its source-file date. The owner-confirmed
`Высота предмета = 1 см` and `Высота упаковки = 2 см` occur in all
`26,055/26,055` original upload-catalog rows. The late export agrees on package
height for every planned row but conflicts on item height in `981` planned
rows (`44` in `976`, `40` in `5`); those conflicting late values are the
mandatory warning and must not be mapped.
The HMOS-owned content, SEO, brand, color, group and classification fields are
not imported from this export.

## Accepted matrix baseline and current extension

The byte-exact accepted matrix baseline remains historical evidence in
`pipeline/selected_15_format_size_wb_matrix_v1.0.json`:

- 15 artworks;
- 90 vertical artwork-size records;
- 14 exact WB matches;
- 76 WB articles not yet assigned.

That matrix stays byte-exact and is not rewritten. The current registered late
source set supplies exact complete WB/barcode pairs for all `90/90` selected
variants. The adapter can therefore build a current in-memory `90/90` view
while retaining the old `14/90` matrix as immutable historical evidence.
Absence from any later export still never erases an accepted historical pair.

The unexecuted Source Vault builder exists only in the external mixed evidence
workspace, outside the canonical worktree. Its presence is non-authoritative and
is not evidence that a complete vault or 15 WB matches currently exist. Until a
vault is actually built and verified, the later matrix above governs this batch.

Legacy Batch 58/60 workbooks are historical evidence. They must not automatically overwrite current upload Excel or WB-export data. Conflicts require explicit reconciliation.

## SEO and analytics sources

The recovered SEO source register begins at unchanged
`pipeline/recovered_seo_documents_v1.json`. It preserves `14` exact local
documents by portable location, byte size and SHA-256 without copying private
sources into Git. The source set includes the Working Package `v0.1`–`v0.4`,
the later Master Batch `v1.13`, SEO reviews/correction records, the recovered
Wildberries field dictionary, research and audit roadmap.

The exact 2026-08-29 fifteen-card search-query pilot is registered by
`pipeline/recovered_seo_documents_v2.json`, which extends the v1 index and
preserves it unchanged. Under the direct 2026-08-29 owner rule, the recovered
Wildberries/MPSTATS/MarketGuru package and the new pilot are active working
analytics sources on an equal footing. Neither silently supersedes the other.
When both apply, retain and compare both results with their dates, periods,
methods, regions and scopes; any disagreement requires explicit
reconciliation. Working Package `v0.4` remains the latest registered package
inside the recovered set; `v0.1`–`v0.3` remain predecessor evidence. The new
pilot is current only for its exact fifteen-card public-search scope and does
not claim that the recovered metrics were re-measured.

The owner-confirmed estimate of approximately `500` ready cards with
photographs, and the statement that Wildberries marks most of those ready
photo cards as illiquid, may be used for aggregate planning only. It is not a
per-article status source. Exact illiquid status for an individual WB article
requires a registered cabinet export or direct card-level evidence.

The original recovered register retains the legacy raw-workspace spelling with
a space between `HMOS` and `SORTED`. Its first relocation overlay re-found the
exact bytes under the sibling spelling with an underscore. The later read-only
retirement audit and preservation run copied every unique non-Git file into the
retained raw workspace and independently reverified it. Current locator
resolution is therefore governed by
`pipeline/legacy_workspace_relocation_overlay_20260825_v1.json`: ten required
external evidence files resolve to the private preservation package and SEO
Working Package `v0.4` resolves to its exact retained repository copy. The old
`pipeline/recovered_seo_documents_relocation_v1.json` remains historical
relocation evidence. Neither overlay changes document content, role, date or
copy authority, and the old underscore workspace has not been deleted.

No registered SEO workbook contains an exact `1042` or `КИ1042` row, so there
is no approved individual SEO Passport or marketplace name for this Artwork.
Analytics, templates and the approved WB value dictionary may support an
owner-review proposal, but they may not manufacture approval for a plot,
recipient, occasion, name or description.

The same exact search was later repeated for Artworks `518`, `510`, `525`,
`512`, `966`, `1101`, `2008`, `1136`, `396`, `598`, `1048`, `1047`, `1050`,
and `1043`: all `84/84` seller-article rows exist in the upload workbooks, but
the registered SEO workbooks contain `0` pre-existing approved individual rows
for those Artworks. Their proposals remain byte-pinned in
`pipeline/remaining_14_marketplace_copy_owner_review_v1.json`. The later direct
2026-08-24 owner decision approves those exact bytes as working version `1`
only through `pipeline/remaining_14_marketplace_copy_approval_v1.json`; the
proposal file alone is still not authority.

## Recovered upload and photobank document register

The durable, machine-readable locator and integrity register is
`pipeline/recovered_upload_and_photobank_documents_v1.json`. It uses portable
aliases rather than a personal Windows path:

- `<USERPROFILE>/Desktop` for recovered Desktop documents;
- `<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS SORTED` for the legacy raw
  workspace containing the preserved upload package.

The preserved `planned_upload_catalogs` set contains `16` Excel files and
`26,055` exact seller-article rows: `16,800` rectangular `КИ`, `8,805` square
`КИ`, and `450` square `КИД` rows. These upload workbooks retain the product
existence and exact-identity authority defined above.

The owner-confirmed current Desktop re-find location for those same exact 16
workbooks is
`<USERPROFILE>/Desktop/Все картины/Шаблон товаров в магазине оригинал`.
Read-only verification on 2026-08-26 found all `16` files / `2,693,658` bytes,
with every filename, byte count and SHA-256 matching the registered
`planned_upload_catalogs.files` identity. The former direct-child locations
under `<USERPROFILE>/Desktop/Все картины` are absent. Exact relocation evidence
is `pipeline/upload_catalog_desktop_relocation_receipt_20260826_v1.json`.

This current Desktop locator does not supersede or invalidate the preserved
legacy-vault package recorded by the accepted v1 register. Do not rewrite old
reports that recorded the path available at their creation time, and do not
replace unrelated paths below `Все картины`, including the photobank, WB export
or artwork subtrees.

The Desktop workbook `заморозка карточек по несоответствию фотобанка.xlsx` is
the full operational freeze audit for the same `26,055` SKU rows and `4,651`
unique Artwork keys. Its exact registered bytes report `393` frozen Artwork
keys affecting `2,235` SKU rows, `4,258` Artwork keys admitted to grouping,
and `261` not-found Artwork keys affecting `1,556` SKU rows. Use the
`Не_найдено` sheet for missing images and `Все конфликты` for the complete
freeze set.

The recovered `HOLSTORY_GROUPS_WORKING` directory contains the fourteen
working upload copies plus the main group-mapping report, three waiting lists,
the visual normalization manifest, and the Batch 29/30 audit workbooks. The
registered main report records `1,903` available images, `8,342` processed
upload rows, `7,307` written rows, `1,035` rows absent from its cluster, and
`2,646` waiting records. Those counts describe that historical working subset;
they are not a replacement for the full `26,055`-row freeze audit.

The report/freeze files are operational evidence, not authority to add or
remove a product or invent a WB identity. Re-find and rehash a local file
against the tracked register before relying on it. Changed bytes require a new
review and do not inherit the recorded counts. No private workbook is stored
in this Git repository.

## Local source locators

`pipeline/source_locator.example.json` defines path fields only. A real
`source_locator.local.json` is local and ignored. It may locate the approved
matrix evidence, canonical generator, registry, and isolated profile staging;
it cannot add, remove, normalize, or override any artwork, format, size, seller
article, WB article, barcode, or Group Profile fact.

The binding validator pins the accepted matrix file, metadata, and SHA-256, then
requires the exact selected-artwork identity sets in the upload and WB sources
to match it. A missing, changed, duplicate, or additional identity blocks the
plan. CLI summaries contain counts and status only, never local paths or values.

## Generator handoff

The generator may obtain physical format, orientation, and numeric dimensions
only from the pinned binding contract produced from this authority chain. It
must not infer them from source-image aspect ratio, project format overrides,
the corporate Registry, the WB export alone, or seller-article parsing.

Source-image aspect ratio may be retained only as composition telemetry. It
does not change the exact product format or physical dimensions. Missing WB
identity still leaves the prepared product and its format/size in the plan, but
Release remains blocked and no value is invented.

## Geometry handoff

The selected full width and height from the pinned binding are the only product
dimensions accepted by the exact-centimetre geometry planner. That planner may
derive the visible front and normalized source regions, but it may not read or
reinterpret seller-article syntax, image aspect ratio, Registry values, project
format overrides, or static renderer defaults as geometry authority.

The accepted continuous-source band and factual product depth are separate
facts with separate roles, but both are exactly `1 cm`. The source band
controls source partitioning; product depth describes the physical side.
Neither field may be substituted for the other merely because their values are
equal. The later user-confirmed decision supersedes the former `1.7 cm`
assertion in `PR-10-004` and its dependent wording. Renderer mapping and
visual QA remain blocked until they are independently proven.

## Raster and slide-policy handoff

Pixel cuts are derived only after the strict physical and centimetre plans have
been revalidated. The source raster must have the exact physical width/height
ratio; aspect tolerance, crop, stretch, padding, mirroring, extrapolation, edge
repetition, and invented completion are not authority-preserving alternatives.

The ten shared Media Masters may be reused only after their exact effective
configuration is independently certified geometry-neutral. Slide `06` remains
exact-size. A public hash, caller-provided digest, renderer name, template name,
or source-image ratio cannot certify a slide.

Logical slide `06` is expanded against the six numeric physical sizes only after
the complete bound product has passed the accepted matrix contract. Each output
uses its own selected-size physical plan and exact-centimetre plan, and its
embedded variant must equal the corresponding validated product variant at the
identity fields. These six geometry plans are derived authority; they are not a
source-image locator, content approval, visual-QA result, or Release permission.

Any later neutral certificate must include the SHA-256 of the exact contained
template bytes and, when present, the exact lighting-template bytes resolved by
the generator after format merge. A config-supplied resolved hash is not
authority. The reviewed map now contains all ten exact current vertical shared
forms `01/02/03/04/05/07/08/09/10/11`; this establishes physical-geometry
independence only and does not approve source content, visual QA, render, or
Release.

Slide `08` uses no baked package-content statement. Its dynamic text is
Registry-only: six exact bound SKU rows must each link by exact Product ID,
canonical Size, and Passport ID to unique strictly verified records, and all
six effective `Package Contents` strings must be identical. The current
Approved Registry now supplies that master-data chain for `КИ1042` through
`PROD-000002`, `PASS-000002`, and `SKU-000001`–`SKU-000006`, with one identical
confirmed Package Contents value. The later user-confirmed R2 stage binding
carries those exact identities plus `VAR-0001`–`VAR-0006`; the no-render
verifier confirms exact Product, Passport, SKU, Variant Code, full seller
article and readable-size matches at `6/6`. The current readiness result is
`pipeline/artwork_1042_production_registry_readiness_v3.json`; v1 and v2 are
historical pre-Create and pre-binding observations. No slide render or
placeholder change occurred.

The local `КИ1042` Registry Create package uses those six authoritative Upload
Excel records directly. Each exact seller article is present once at
`Товары!B556`, and the user-confirmed Package Contents is carried into the
Passport application row and all six SKU application rows. The later official
Registry Create decision consumes that package as traceable source evidence and
registers the current corporate IDs and Variant Codes in the Approved Registry.
The local workbook itself remains a non-authoritative handoff and does not
become a second Registry.

The accepted matrix is also the exact seller-article source for the other `14`
Registry chains. The historical no-write preparation record
`pipeline/unregistered_14_registry_preparation_v1.json` binds its exact hash,
the current R2 source/stage order, the pre-transaction Approved Registry hash
and completed `КИ1042` readiness evidence. It verifies `84/84` seller articles,
`13` existing WB article/barcode pairs and `71` unassigned WB identities.
Seller articles and WB articles are traceability data, not corporate
identifiers; missing WB values may not be invented. This record itself is
preparation only. The later user-confirmed transaction allocates only the exact
prechecked `PROD`, `PASS`, `SKU` and Product-local `VAR` ranges.
Production Rules and the direct depth correction already provide common
authority for gallery wrap, moisture resistance, exact `1 cm` depth and rear
construction. The direct 2026-08-23 scope decision separately confirms the
brand/category assignment, internal naming, material, country and Package
Contents for the other `14`, while keeping Collection empty.

The earlier read-only Registry inspection narrowed that decision boundary.
Registration Definition v1.1 requires Brand, Category,
Internal Name and Base Description, while Collection, Material, Package
Contents, Country, Storage Conditions, Manufacturer, Color and Execution may
remain empty when unavailable. The exact historical candidate mapping is
`pipeline/remaining_14_registry_create_request_v1.json`; it binds the current
Registry bytes and becomes invalid after any Registry change. Its `PROD`,
`PASS`, `SKU` and Product-local `VAR` values are calculated `NOT_RESERVED`
candidates only. They are not allocations and cannot enter the Approved
Registry without the later direct Registry Create decision. That decision and
the successful result now supersede only the request's no-write state.

The separate historical transaction projection
`pipeline/remaining_14_registry_transaction_projection_v1.json` is derived
only from that request, the byte-pinned Approved Registry and Registration
Definition. It is arithmetic and append-range preparation, not a Registry data
source and not write authority. It fixes the expected one-transaction row and
event totals so the authorized writer could fail closed before replacing the
local workbook. The projection is retained as immutable prewrite evidence.

`pipeline/remaining_14_registry_transaction_draft_v1.py` is the historical
derived in-memory row planner, not a new authority and not a workbook writer. It
may copy only
the exact candidate relationships and seller/WB facts already bound by the
request and matrix. Dates, change basis, source evidence and authorization
references were empty before the direct Registry Create decision. The official
allocated result is now `pipeline/remaining_14_registry_create_result_v1.json`;
the Approved Registry hash is `bc398436...d816ba`, all `14/14` workbook checks
pass, and no Artwork Preview/render, WB action, Release, publication or push ran.

The subsequent exact Registry-to-stage configuration is derived only from that
official Approved Registry, the accepted matrix and the direct
`USER_CONFIRMED` binding decision. Its current evidence is
`pipeline/remaining_14_registry_to_stage_binding_result_v1.json`. It may copy
only the already allocated `Product ID`, `Passport ID`, `SKU ID` and
Product-local `Variant Code` into the matching Artwork/size records. The exact
seller article and readable Registry size must match literally for every one of
the `90` SKU rows; missing WB fields remain empty. It is not a new Product,
seller-article, WB, source-image or licensing authority. The current Product
Data hash is `4058c3f4...bd2089` and the stage-manifest hash is
`93db38b3...c4dd`; the Approved Registry remains unchanged at
`bc398436...d816ba`. The separate current configuration record is
`pipeline/all_15_registry_bound_stage_configuration_v1.json`. The frozen
standard preflight still selects the older immutable receipt and therefore
blocks with `BSP004_STAGE_MANIFEST_INVALID` until a separately authorized
narrow repin. This fail-closed state does not invalidate the exact `15/15`
identity binding, and it does not permit pixel access, Preview, render, WB,
Release, publication or push.

Negative geometry findings use a separate map and never act as approval. The
historical `01/02/03/04/07/08/09/10` vertical effective configs are bound to
actual template hashes and rejected as product geometry or by the stronger
legacy-override boundary. Their later exact assets/configs have separate
neutral certificates; only the exact historical bytes remain negative.
Any byte or config change
returns to unproven. The hashes do not establish product claims, exact-SKU
suitability, content approval, visual QA, render, or Release authority.

Preflight asset hashes are internal results, not configuration authority. At
point of use, the loader must require the recorded hash before path access,
recheck the contained regular file, and give the decoder the same verified
bytes. Reopening a path after verification or selecting an artwork-dependent
template variant is not allowed by the current contract.

The current generator still exposes one logical shared Artwork input while the
six sizes have different exact visible-front ratios. For Artwork `1042`, one
reviewed shared master and six deterministic exact-aspect sources now populate
the ignored shared/per-size locators and pass standalone no-write validation.
The generator must consume only the reviewed mapping and must not infer or
synthesize any replacement source.

The path-free Phase 9 contract may prove only that six proposed SHA-256/pixel
records are geometrically compatible with the six bound sizes. It cannot prove
that a digest belongs to the correct Artwork, that a local file is approved, or
that visual content is suitable. Those facts require a later reviewed locator
and content/visual QA; no boolean supplied by local config can replace them.

Phase 11 defines that separate generator-local locator boundary. The exact file
name is `source_geometry_locator.local.json`; it is distinct from the pipeline
workbook/profile locator and must be ignored. It may only map the already bound
Artwork and six sizes to contained files under a dedicated external source root.
Actual hashes, PNG dimensions and geometry compatibility are revalidated, but
the result still records content review and provenance approval as false. Its
opaque plan now also carries private commitments to the exact Artwork identity
and ordered six-handle set created under one validated source root; cross-
Artwork rebinding and mixed-root handle substitution fail closed without
exposing identities or paths in public output.

`generator/runtime/size_slide_source_handoff.py` is a later standalone no-I/O
preparation layer over this accepted boundary. It binds the six opaque handles
to exactly six `06-WxH` output/geometry/raster records and rejects shared-slide
fallback. It does not select a locator, open a file, read source bytes, decode,
render, or authorize content/provenance/visual QA. The active render generator
remains disconnected pending a separate accepted integration decision.

`generator/runtime/slide_source_routing.py` is a held no-I/O partition plan,
not source authority. It records shared Artwork pixels for
`01/02/03/04/05/09/10`,
geometry evidence only for `06`, and no Artwork source for `07/08/11`. The
locked renderer preparation keeps Artwork-derived accent/composition out of the
latter four post-processing paths, and their fast fingerprints omit Artwork
filename/hash. Output directories/reports still use Artwork identity. Batch
preflight remains source-reading, so end-to-end source-free execution is still
unproven and blocked.

The integrated Phase 16 implementation adds the exact root ignore rule and a
standalone no-write preflight. The preflight selects ignored bound product data,
uses the locator's exact Artwork identity only to select the matching validated
catalog record, and emits aggregate status without paths, identities, source
hashes, or bytes. No default/fallback Artwork and no renderer connection exist.
The later one-exact-SKU pilot uses a separate exact selector and one-record
locator without changing this six-size contract. Its private locator was
migrated to the final schema with the singular `record` member. The actual
no-write preflight returned `PASS_NO_RENDER`: one size selected, five sizes
blocked, source integrity and exact geometry passed, and aggregate WB state was
zero assigned / one unassigned. A later direct user confirmation establishes
usage rights for Artwork `1042` in HOLSTORY cards and supersedes only the prior
rights/provenance-pending state for that exact Artwork. Source content review
and visual QA remain false; rendering, package emission, WB activity,
publication, push, and Release remain blocked.

The later exact local-source preparation is recorded in
`decisions/2026-08-20-artwork-1042-shared-and-six-size-sources.md`. It adds one
shared master plus six byte-pinned size sources and passing no-write preflights
without changing the technical locator flags. The user-rights authority is
separate from those flags; composed-card QA and renderer execution are still
unapproved.

The later all-15 source-preparation decision supersedes the remaining
missing-source statement for the other 14 selected Artworks. Its path-free
receipt `pipeline/all_15_local_source_preparation_receipt_v1.json` binds the
complete accepted order, source/shared/locator hashes, `90` exact-size records,
and `45/45` passing no-render preflights. The `1 -> 5 -> 15` scopes are local
preparation gates, not execution gates. No all-15 source-use authority is
inferred from technical preparation alone. The later direct user decision
supplies that authority for the exact byte-pinned set without claiming a
digital signature or external license audit.

The later full-key/search-priority decision narrows how a source is selected.
The operational Artwork key is `seller type + shape family + Artwork number`,
not the number alone. For this batch, vertical and horizontal forms belong to
the `RECT` family and square forms belong to `SQUARE`; a same-number record in
another family or seller type is a different Artwork. The exact source order
under the selected `фото банк` is:

1. `ки по горизонтали`, `КИ прямоуг. 1 - 1000`,
   `КИ прямоуг. 1000 - 2000`, `КИ прямоуг. 2000 - 3000`,
   `КИ прямоуг. 3000-4000`, `КИ прямоуг. 4000-5000 (1)`;
2. `РЕДАКТИРОВАННЫЕ`, only if the full key has no exact first-tier source;
3. `НЕРЕДАКТИРОВАННЫЕ`, only if the first two tiers have no exact source.

The path-free audit
`pipeline/selected_15_photobank_priority_audit_v1.json` binds this rule to the
current selected matrix and exact freeze-workbook identity. All `15` full keys
are unfrozen and have one first-tier candidate. Six historical source hashes
match; nine do not. The earlier preparation/provenance receipts remain valid
only for the bytes they recorded and must not be relabelled as first-tier
evidence. Those nine records and every dependent shared/size locator hash must
be rebuilt under a separate exact decode/preparation authorization.

That exact one-shot rebuild is now complete. The nine mismatched Artworks were
decoded from their exact first-tier files into a new controlled root, producing
nine shared masters and `54` deterministic size variants without modifying any
source or older controlled root. The current path-free receipt
`pipeline/all_15_local_source_preparation_receipt_v2.json` now binds `15/15`
exact first-tier source hashes, `15` shared masters, `90` six-size records, and
`45/45` passing no-render preflights. The former receipt remains historical.
The old source-use authority is receipt/hash-bound and therefore still covers
only the six unchanged source records; the exact nine-hash rebind request in
`pipeline/all_15_source_use_authority_rebind_request_v1.json` grants nothing by
itself. The earlier Artwork `1042` Preview used the former source bytes and is
historical rather than current-source visual QA. No card render, Preview, fast
worker, WB, Release, publication, or push was part of the rebuild.

The later direct rebind decision accepts the exact nine key/hash records in
that immutable request. The current combined path-free authority
`pipeline/all_15_source_use_authority_v2.json` now binds the v2 preparation
receipt: the six unchanged records plus nine accepted rebinds make source-use
authority current for `15/15`. The old v1 authority and the blocked request
remain historical evidence of the transition. Missing C2PA/JUMBF manifests do
not independently block source use, but this is not signature verification or
an external license audit. Point-of-use revalidation, Registry, current-source
visual QA, execution, Preview, render, fast workers, WB, Release, publication,
and push remain separate gates.

The separate path-redacted observation
`pipeline/all_15_source_provenance_observation_v1.json` re-found every exact
source hash from the prior preparation receipt and structurally inspected the
JPEG/PNG containers without decoding pixels. No source in that prior set
contained an embedded C2PA/JUMBF manifest. The observation is historical for
the nine changed hashes and is not relabelled as current technical provenance;
signature validation remains unavailable and technical provenance approval
remains false. Artwork `2008` is PNG data under a `.jpg` filename; the original
is retained unchanged and the prepared shared master is a correctly named PNG.

The separate path-free record
`pipeline/all_15_source_use_authority_v1.json` binds the exact preparation and
observation files. It permits use of the exact 15 sources on direct user
authority while retaining `0/15` technical signature verification and a false
external-license-audit flag. Changed source bytes do not inherit that authority.
It is historical for the nine changed records. The current v2 authority record
described above is the active authority for the complete first-tier R2 set.

`generator/runtime/generator_source_integration.py` now defines the next
path-free boundary: it binds each of the fixed 16 source routes to the matching
transported geometry-policy fingerprint and can reverify the shared payload
without decode. It does not independently approve those policy hashes, select
local source paths, or connect to the ordinary execution entry. The later
user-authorized core change lets `process_artwork` purely revalidate one exact
plan before its closed execution lock, without calling this payload reader. The
later stage-to-process connection constructs and passes that plan only for
Artwork `1042` inside the accepted no-render validation envelope. This
preserves the current data authorities without turning a prepared locator into
execution permission.

`generator/runtime/batch_source_stage_preflight.py` now exact-selects the
ignored all-15 stage index and revalidates every accepted locator pair into one
sealed `240`-route batch plan. Its path-free result is pinned in
`pipeline/all_15_batch_source_stage_preflight_v1.json`. It reads only the
already authorized local preparation inputs and performs no pixel decode or
render. The core `--source-stage-index` flag may now invoke this exact
validation only together with `--validate-config-only`; it passes no source
bytes. The separate pure process-boundary validator is now exercised by this
stage entry with one in-memory Artwork `1042` plan and returns before payload
access. This does not approve provenance, composed
visual quality, Preview, WB, Release, publication, or push.
The frozen runtime now forwards only this exact validation envelope after
re-verifying both frozen trees and dependency origins. Its observed aggregate
result is `15` Artworks / `240` routes with `PASS_NO_DECODE_NO_RENDER`; no
source plan is handed to the renderer.

That immutable parent plan now also passes exact path-free projections for
`SOURCE_PREP_1`, `PROFILE_PREP_5`, and `MATRIX_PREP_15`. Their counts are
`1/5/15` Artworks and `16/80/240` Media Master routes. The tracked result is
`pipeline/all_15_batch_stage_projection_v1.json`; it exposes no locator and
keeps provenance approval, composed visual QA, decode, render, Preview, WB,
Release, and push false.

The later user-authorized controlled Stage-1 execution consumed the exact
Artwork `1042` portion of that projection. Its frozen local receipt is pinned
by tracked result
`pipeline/artwork_1042_controlled_stage_1_execution_result_v1.json`: point-of-use
source SHA-256 was reverified, source pixels were decoded, and exactly `16`
watermarked RGB PNG Media Masters were created at `1200 x 1600`. The result
contains no desktop/mobile derivative, report or cache and records zero WB,
Release, publication and push actions. Full-resolution review is tracked in
`pipeline/artwork_1042_controlled_stage_1_visual_qa_v1.json`. It confirms all
ten shared layouts and six selected-size states. Those historical PNG bytes
show only the already approved `06-28x35` seller-article line. A later direct
decision activates the other five exact Product Data/Approved Registry
articles in current no-render configuration without changing those PNGs.
Visual acceptance therefore remains open until that current configuration is
separately rendered and inspected.

The later direct one-run Preview authority is recorded in
`decisions/2026-08-21-artwork-1042-one-local-preview.md`. The exact source was
rehashed at point of use and staged only inside the ignored one-shot runtime
root. Seven shared-pixel cards consumed that shared master; `06-28x35` used
exact-size geometry evidence without Artwork pixels; `07/08/11` remained
source-independent. This completed local Preview does not convert the locator
technical review/QA booleans, does not authorize another decode/render, and
adds no WB, publication, push, or Release authority.

A later direct one-run exception is recorded in
`decisions/2026-08-21-artwork-1042-second-local-preview.md`, with its completed
result in
`decisions/2026-08-21-artwork-1042-second-local-preview-result.md`. That exact
run revalidated the all-15 stage and Artwork `1042` integration plan, rehashed
the shared source at point of use, and supplied the verified bytes directly to
the in-memory decoder without reopening the source path. It produced the same
exact `10+1` set with zero fast-worker, WB, Release, and push actions. Both
historical one-run Preview capabilities are consumed. A later third one-run
authority was also consumed; its path-free manual result is
`pipeline/artwork_1042_third_preview_visual_qa_v1.json`. The exact text-free
slide-`06` correction is now active without rendering. One exact fourth
corrected Preview subsequently completed once and is consumed; its path-free
QA closes the slide-`06` visual-layout finding. Any later/different run remains
prohibited, while batch visual QA and Registry/content/Release gates remain
blocked.

The historical pilot preflight's aggregate provenance-approval count remains
zero by design because that technical check cannot establish rights. The later
direct user confirmation is the separate rights authority; it does not rewrite
the preflight result or approve content and visual quality.

The accepted Phase 24 preparation boundary does not add a new data authority.
It can form only a strict metadata-free `900 x 1125`, 8-bit PNG ticket while
all real-decode and content flags remain false. Its path/open checks are partial
TOCTOU defense, not final Win32 handle/AppContainer proof. Before exact
real/private bytes may reach a native decoder, a new one-shot `USER_CONFIRMED`
permission and successful review/completion of the now-authorized Phase 25
AppContainer profile, self-contained Python/NumPy/OpenCV bundle, external
manifest/SBOM, and synthetic tests are required. The current isolated OpenCV
target is compatibility evidence, not a trust anchor or source authority.

The direct Phase 25 authorization also adds no product, source, content, or
visual authority. It authorizes only local sandbox/bundle construction and
fully synthetic security tests. Its one permitted decoder sanity input is a
fixed compile-time synthetic PNG sent without a path over an anonymous pipe;
it is not an Artwork source and cannot establish content review. At the current
`PREPARATION_ONLY_NO_NATIVE_EXECUTION` checkpoint, even that synthetic native
decode has not run. Phase 25 explicitly forbids opening, statting, resolving,
hashing, copying, or reading any real artwork, locator, source file, source
byte, or pixel. The existing exact-SKU private-source authority and every
content, visual-QA, renderer, WB, publication, push, and Release gate remain
unchanged.

R4 differs from the fully verified R3 integration baseline only by removal of
one nonsemantic EOF blank byte. A later canonical-status review found a P1 in
R4's stale isolated/noncanonical-candidate and pending-commit wording. R5
corrects only `generator/runtime/phase25_sandbox/AGENTS.md`, that runtime
directory's `README.md`, and continuity status wording; preparation logic,
tests, security semantics, data boundaries, and hard locks are unchanged. R5
is integrated by this atomic local commit; no push. Every acquisition, builder,
native-binding, and launcher entry point remains hard-locked. The R3 `420/420`
safe-suite baseline and R4 `42/42` focused result used no real/private source
and cannot convert the fixed synthetic fixture into product or content
authority.

The reviewed Phase 19 v2r1 cumulative selective-integration package contained
code, tests, rules, and continuity records only. Its exact 68-file payload was
integrated into the local canonical branch at commit
`4198196f0c54cf42827e7075eed98650c9a76d9e`; no real data was read and no push
was performed. The package and commit cannot create, validate, reinterpret, or
supersede any product, seller/WB, artwork-source, content, provenance, visual-QA,
profile-apply, or Release fact described in this document.

The integrated Phase 18 v1 validator and the current compatibility-corrected v2
validator check that accepted current-scope facts remain consistently stated
across active memory. Neither is a data source, and neither can establish,
change, normalize, or supersede any field authority in this document.

For exact Artwork `1042`, selected size `28×35`, the later direct
`USER_CONFIRMED` decision is the authority for the individual marketplace copy:
`Городская улица`, the exact 51-character WB name, WB `Рисунок картины`
`города и страны`, the exact seller-article line on `06-28x35`, and the neutral
title `Подарок`. The Approved Registry remains the authority for the Product,
Passport, six SKU identities, exact seller article and Package Contents. No WB
article exists for the selected size in the current evidence, so none may be
invented. The active binding is recorded in
`pipeline/artwork_1042_marketplace_copy_application_v1.json`.

For exact Artworks `518`, `510`, `525`, `512`, `966`, `1101`, `2008`, `1136`,
`396`, `598`, `1048`, `1047`, `1050`, and `1043`, the direct 2026-08-24
`USER_CONFIRMED` decision and
`pipeline/remaining_14_marketplace_copy_approval_v1.json` are the current
working-v1 authority for the exact pinned titles, plots, categories, WB
`Рисунок картины` values, SEO phrases and descriptions. Artworks `518` and
`525` use category `Животные`; this supersedes only their older analytical
grouping. The application is recorded in
`pipeline/remaining_14_marketplace_copy_application_v1.json`. A later version
may replace working v1 only after a new explicit owner confirmation. None of
these records grants pixel read, render, WB action, publication or identifier
creation authority.

Более позднее прямое решение владельца от 2026-08-30 сохраняет все эти точные
значения как рабочий базис, но отменяет трактовку `v1` как готовых паспортов
всех размеров. Для каждого Seller SKU требуется отдельный коммерческий
профиль с независимо выбранными SEO, адаптивными характеристиками, группой и
соседями. До такого заполнения текущий счётчик завершённых размерных
коммерческих паспортов для генераторной матрицы равен `0/90`.

The later direct `USER_CONFIRMED` five-size decision is the authority only for
the remaining slide-`06` seller-article lines. It binds `35×44`, `44×55`,
`55×70`, `80×100`, and `100×120` one-to-one to their existing exact Registry
articles and combines them with the unchanged `28×35` line. It creates no WB
article or other identifier and grants no pixel read or output capability. The
active no-render binding is recorded in
`pipeline/artwork_1042_five_size_slide_seller_articles_application_v1.json`.

The later exact one-shot visual-check decision authorizes only the pinned
text-free slide-`06` template as pixel input. The Approved Registry, Product
Data and both copy approvals are hash-bound metadata inputs. The successful
result verifies all six selected-size/article presentations and is recorded in
`pipeline/artwork_1042_six_size_slide06_visual_qa_v1.json`. It is not an
Artwork source, rights audit, WB authority, publication authority, or Release
approval.

The Phase 26 preparation record adds no product, source, content, visual, or
identity authority. Its integrated scope contains only pure preparation contracts
and fixed-fail operational shells. Historical R1/R2 tests used synthetic in-
memory values and inert source-byte validation; this draft claims no R3 test
result. No real/private artwork, locator, source path, source digest, source
byte, pixel, product/WB identity, credential, or project asset was read or
supplied.

The Phase 26 status is
`PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`. Exact CPython SPDX and archive-
topology observations remain `UNSET`, and Phase 25 remains
`AUTHORIZED_NOT_YET_EXECUTED`. The integrated R4 preparation (an EOF-hygiene
successor to R3 with no semantic change) cannot convert publication pins, a proposed
resource policy, a raw-ZIP observation parser, an ABI declaration, mocked/pure
tests, or an aggregate evidence schema into data authority, sandbox proof,
content approval, decoder permission, renderer input, WB permission, or Release
authority. A future real/private decode still requires the later exact one-shot
direct user permission after reviewed synthetic sandbox evidence.

`pipeline/matrix_prep_15_execution_readiness_v2.json` and
`pipeline/matrix_prep_15_controlled_execution_request_v1.json` are immutable
pre-execution evidence, not new data sources and no longer the current state.
The later direct user authority was consumed by the exact controlled executor.
Current execution and visual evidence is
`pipeline/matrix_prep_15_execution_result_v1.json` and
`pipeline/matrix_prep_15_visual_qa_v1.json`: the 15 approved source identities
were reverified at point of use and exactly 240 watermarked PNG outputs were
independently checked. These records do not extend source-use authority to
changed bytes and do not authorize WB, Release, publication, network upload or
push.

## Historical Preview-7 code and Registry binding

The completed Preview-7 generator reference is historical evidence only. No
independently retained original generator file was found. The exact bytes were
reconstructed after the event under direct user authority and accepted only
because SHA-256 equals the previously recorded generator digest
`36433c77...fd822a8`. The classification and reconstruction method are recorded
in `pipeline/reconstructed_preview_7_generator_binding_v1.json`; the bytes are
stored under an explicit `RECONSTRUCTED_BYTE_IDENTICAL` filename. This record
is not an active code or product-data authority.

The historical Preview uses the retained pre-remaining-14 Registry hash
`5d10b6ef...f10d2`. The active generator separately uses current Approved
Registry hash `bc398436...d816ba`. Neither historical artifact may override the
current Registry or grant Preview, render, WB, Release, publication or push
authority.
