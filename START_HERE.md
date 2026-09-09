# START HERE — HMOS / HOLSTORY

Updated: 2026-09-09<br>
Status: active project entry point

## Purpose

HMOS/HOLSTORY is a controlled production system for marketplace product cards. It connects approved product truth, visual rules, the HeroGenerator, QA, human approval, and per-SKU release packages for Wildberries.

The current production objective is not merely to create attractive images. It is to reproducibly turn an artwork plus verified product data into a checked package that is bound to the exact seller article, physical size, WB article, and barcode.

## Main coordination task

Codex thread `01a0338b-a48c-7de1-8fc4-4d84b2f46ac1` is the active main
coordination task for HMOS / Holstory. It collects and verifies results from
other tasks, maintains the consolidated current truth, explains decisions to
the owner, assigns owner-approved bounded work and brings confirmed results
back into this existing memory system. Heavy research, mass audits,
development and render work belong in separate worker tasks; this main task
integrates their evidence, updates the existing control files and makes
reviewed exact-scope commits to the private stabilization branch. It must not
be archived or replaced
without a later direct owner instruction naming this exact task. See
`decisions/2026-08-26-main-coordination-task-role-and-goal.md`.

## Текущая архитектура паспортов по размерам

Одна картина хранит общую корпоративную идентичность, но каждый её точный
размерный артикул продавца получает отдельный коммерческий паспорт. Для
каждого размера самостоятельно подбираются наименование, описание, SEO,
правдивое сочетание адаптивных характеристик, группа и состав соседних картин
того же размера. Механическое копирование этих блоков между размерами
запрещено.

Одинаковые подтверждённые факты не искажаются ради искусственного различия:
бренд, материал, страна, техника, конструкция и другие действительно общие
значения могут повторяться. Исторические `15` Product, `15` Passport, `90` SKU
и marketplace-copy `v1` сохраняются, но `v1` является базисом на уровне
картины, а не готовым комплектом размерных коммерческих паспортов. Сейчас
полностью приняты `0/90` таких размерных профилей.

До передачи нового размерного пакета в агрегатор, генератор или загрузку он
должен пройти read-only проверку
`pipeline/validate_size_specific_commercial_passports_v1.py`. См.
`decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`.

Для этой проверки обязательно загружается существующая накопительная цепочка:
Manifest `v1.17`, Knowledge Index `v1.11`, Production Rules
`v1.8 → v1.9 → v1.10 → v1.11`, SEO Standard `v1.3 → v1.4 → v1.5` и Card QA
Checklist `v1.4 → v1.5 → v1.6 → v1.7`. Один точный Seller SKU относится к
одной товарной ветке и получает один SEO-паспорт. Название ограничено `60`
символами; поле называется `Повод`; `Рисунок картины` содержит одно значение
из действующего 40-значного доказательного словаря. Поле `Наименование
картины` содержит ровно три разные правдивые поисковые формулировки; их
релевантность и доступная аналитика проверяются вручную, поэтому три строки
без поискового обоснования не означают готовность паспорта.

Окончательная группа содержит один seller type, один точный размер/формат и
одну ориентацию. `КИ`/`КИД`/`КТ`/`КИП`, а также квадратные, вертикальные и
горизонтальные пулы не смешиваются. Каждый eligible SKU входит ровно в одну
группу; Artwork не повторяется; совместимость подтверждается для каждой пары
без транзитивного моста. Цель группы — `28`, максимум — `30`; меньший размер
требует доказанной причины, no filler и balance review без необоснованных
хвостов `1–2`.

`pipeline/validate_size_specific_commercial_passports_v1.py` версии `1.8`
проверяет только пакет размеров одной картины. Отдельный read-only
`pipeline/validate_catalog_grouping_v1.py` версии `1.0` проверяет полный
eligible scope по hash-bound manifest и внешнему source-receipt schema
contract. Ранее fail-closed scanner создал доверенный receipt
`pipeline/catalog_source_receipt_selected_90_v1.json` только для уже принятой
матрицы `15` Artwork / `90` SKU: он проверил закрытые наборы из `16` upload и
`10` поздних WB-книг, их `53 443` строки и повторное совпадение исходных bytes.
Создание новой квитанции источников заблокировано до отдельной миграции
закреплённого хэша сканера: `CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED`.
Историческая квитанция сохранена без изменений и остаётся валидной.
Это не блокирует отдельный read-only режим извлечения товарных полей,
добавленный 04.09.2026; он ничего не применяет и не создаёт новую квитанцию.
Generic catalog validator по-прежнему проверяет только formal
hash/schema/internal consistency переданного объекта. Реальный catalog PASS не
выполнялся: group manifest, pairwise evidence и owner-review отсутствуют, а
полные `26 055` upload-позиций не объявлены единым eligible grouping scope. Ни
один validator не назначает группы или соседей.

Orientation точного SKU приходит отдельным evidence-backed полем. Для
выбранных `90` SKU она взята только из pinned `confirmed_formats` принятой
матрицы и равна `vertical`. Порядок чисел размера не определяет
vertical/horizontal: `28х35` может иметь любую из этих ориентаций. Только равные
стороны требуют square, а non-square запрещает square. Для SKU вне выбранных
90 требуется отдельное подтверждение ориентации. Новые точечные подтверждения
владельца перечислены ниже в разделе цветочного пилота; они не расширяют
квитанцию 90 SKU автоматически. Содержательный owner-review остаётся
обязательным. См.
`decisions/2026-09-02-trusted-catalog-source-receipt-selected-90.md`.

По прямому решению владельца поля `Наименование картины`, `Назначение подарка`,
`Повод` и `Особенности картины` должны содержать ровно по `3` правдивых
значения. Три наименования картины должны быть разными поисковыми
формулировками и требуют отдельной ручной проверки релевантности и доступной
аналитики. При этом `Наименование картины` описывает изображённый сюжет и не
подменяется общими товарными фразами. Главный поисковый смысл передаётся полным
`Наименованием`. Фраза `картина на стену` используется в полном наименовании,
внутреннем SEO и естественном описании. Фраза `картина на холсте` используется
в полном наименовании и внутреннем SEO, а фактический материал хранится в
собственных полях. Точные значения `Тип картины` проверяются по действующему
полю категории WB. Для КИ1487(28х35) прежняя формулировка `интерьерная картина`
заменена утверждённым значением `интерьерная` в составе тройки ниже.
Три сюжетные строки без поискового обоснования не означают
готовность паспорта и не добиваются ради количества.
Для особенностей `с креплением` обязательно во всех позициях КИ как внутренний
фильтр HOLSTORY. Ещё два значения выбираются из утверждённого расширенного
правдивого словаря по факту конкретного товара. `Высокая детализация изображения`
подтверждена владельцем для всех позиций. Смысловые дубли нельзя ставить вместе:
`Галерейная натяжка` / `Изображение продолжается по бокам` и
`на подрамнике` / `на деревянном подрамнике`. Полный словарь закреплён в
`decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`.
Если трёх подтверждённых правдивых значений нет, паспорт остаётся заблокированным.

Восстановленный пакет WB/MPSTATS/MarketGuru и пилот поиска от 29.08.2026
используются равноправно с сохранением даты, периода, метода, региона и объёма.
Платный тариф MPSTATS, по прямому сообщению владельца от 04.09.2026, закончился;
повторная read-only проверка шести SKU не получила новых данных. Пакет
от 29.08.2026 остаётся действующей аналитической основой проекта и продолжает
использоваться для решений в границах своего периода и охвата. Он не заменяет
несостоявшийся новый срез и не подтверждает показатели этих шести SKU именно
на 04.09.2026.
Полный доказательный SEO-пул картины не имеет жёсткого верхнего ограничения;
обычный ориентир — `30–60` релевантных запросов. Активный набор каждого точного
размерного артикула содержит `20–30` запросов; обычный ориентир резерва —
`10–20`, а запрещённые запросы хранятся отдельно без числовой нормы.
Количество нельзя добивать нерелевантными фразами; внутренний SEO-блок нельзя
целиком загружать в WB как список ключей. Релевантность, уровни `A–D`,
естественность описания и каталоговая совместимость соседей требуют отдельной
содержательной проверки даже после машинного PASS.

Для `КИ1487(28х35)` отдельно действует прямое решение от 04.09.2026: поле
`Тип картины` должно содержать ровно три различных значения.
09.09.2026 владелец подтвердил для этого SKU точную тройку: `интерьерная`,
`настенная`, `декоративная`. Она заменяет прежнюю формулировку
`интерьерная картина` и ожидание двух значений только для КИ1487(28х35).
Скриншоты показывают другую карточку, КИ1486 размером 35×44, и не доказывают
проверку или сохранение КИ1487 в WB. Перед загрузкой остаётся обязательной
техническая проверка актуального поля и значений точной карточки КИ1487.
Это точечное требование не переносится на другие картины или
размеры. См. `decisions/2026-09-03-pilot-flowers-vases-and-impasto-separation.md`.

Версия валидатора размерного пакета `1.8` ограничена стандартными интерьерными
картинами `КИ`.
Для `КИД`, `КТ`, `КИП` и других товарных веток она работает fail-closed до
утверждения отдельных категорий и схем характеристик; наличие префикса не
считается доказательством поддержки ветки.

### Текущее решение по цветочному пилоту

Владелец подтвердил отдельный отбор цветов в вазах и отдельную подборку с
эффектом импасто. Действующий состав только для 28х35: **КИ598, КИ2008,
КИ1487, КИ1488, КИ2977, КИ914, КИ1101, КИ1136, КИ935, КИ936** — десять картин.
КИ1101 и КИ1136 добавлены прежним прямым ответом владельца «да» от 09.09.2026
после разрешённого просмотра только КИ396, КИ1101 и КИ1136.
Прежним ответом «да» владелец включил КИ935(28х35) и КИ936(28х35)
в рабочий отбор и подтвердил вертикальную ориентацию обоих товаров.
КИ396 в ядро не добавлена.
Исправленный состав, последовательность дополнений,
а также прямое подтверждение вертикальных товаров КИ1487(28х35), КИ1488(28х35)
и КИ2977(28х35) сохранены в
`decisions/2026-09-03-pilot-flowers-vases-and-impasto-separation.md`.
Это рабочий отбор, а не назначенные группы WB; остальные цветы не объединяются
автоматически в одну остаточную группу. Визуальный эффект не меняет
подтверждённую технику изготовления — цифровую печать.
Точные размерные связи КИ914 с WB дополнительно сверены. Владелец отдельно
подтвердил вертикальный КИ914(28х35). Для всех десяти товаров пилота 28х35
ориентация подтверждена; у КИ1101 и КИ1136 она есть в принятой матрице и
квитанции выбранных 90 SKU, которые не расширялись. Для КИ935/КИ936 источник —
прямой ответ владельца о включении и ориентации, не вывод из пикселей или порядка сторон.
Окончательная содержательная приёмка группы ещё не выполнена: к прежней
таблице 15 пар добавлены 13 текстовых обоснований для восьмёрки, всего 28 пар
без пропусков и повторов. Это полнота перечня предложений, а не приёмка
совместимости. Позднее разрешённый совместный просмотр восьми завершён:
основная и независимая проверки 8/8. Затем по прямому ответу «да» просмотрены
12 подготовленных кандидатов и разрешена фиксация результатов в памяти.
Обе проверки 12/12 завершены, точные исходники обоих этапов до/после неизменны.
Наблюдения, пути и SHA-256 сохранены в разделе «Разрешённый просмотр восьмёрки
и 12 дополнительных кандидатов» того же решения. Затем отдельным ответом
владелец включил КИ935/КИ936; актуальные решения и точная десятка находятся
в разделе «Подтверждённое дополнение: КИ935 и КИ936, только 28х35».
КИ1088 требует отдельного решения, КИ2951 ближе к цветочной абстракции;
эти две картины не включены. Из исходных 28 теперь 9 в рабочем ядре,
6 вазовых кандидатов и 13 нераспределённых; КИ914 по-прежнему вне этих 28.
По совместному просмотру прежней восьмёрки наиболее неоднородными отмечены
пары КИ914 — КИ2977 и КИ914 — КИ1488; это не сравнительный вывод о всей десятке.
Ориентация КИ935(28х35)/КИ936(28х35) подтверждена. По сохранённым наблюдениям
подготовлены 17 новых текстовых сравнений; вместе с прежними 28 они
перечисляют все 45 пар десятки. См. раздел «Предварительное сравнение
17 новых пар десятки — 09.09.2026» того же решения. У КИ935 — КИ936
конкретная общность белых цветов, зелени и фактуры. Последним ответом
«спорно, если других вариантов нет, то да» владелец условно допустил
соседство каждой из них с КИ1488/КИ2977 только как запасной вариант.
Условие отсутствия более подходящих альтернатив пока не доказано;
сначала продолжается поиск, а не безусловная приёмка этих четырёх пар.
См. «Условное согласие на четыре спорные пары — 09.09.2026» того же решения.
Это не утверждение остальных 41 пары, финальной группы или других размеров.
Никто не исключён, потребности покупателя в таблице — гипотезы, не утверждённое
SEO. Полная приёмка каждой пары и полнота поиска кандидатов остаются
неподтверждёнными; прежние 80 работ были выборкой. Просмотры 8/8 и 12/12
не считаются новым совместным просмотром десяти.
Новые паспорта, SEO и окончательная группа этим просмотром не утверждены.
Ранее владелец разрешил подготовку шести черновиков паспортов 28х35 в отдельной
задаче `01a06616-d477-7602-b427-7d908fad411b` (`xhigh`). Границы и место
результатов сохранены в том же решении. Markdown и XLSX получены и проверены
главной задачей как черновики: 6/6 точных связей WB, по 24 активных и 10
резервных запросов, 54 проверенные формулы. Позднее ответом «принято» владелец
утвердил четыре названия для пилота 28х35: КИ1487 — «Цветы на мятном фоне»,
КИ1488 — «Розовый пион», КИ2977 — «Фантазийный цветок», КИ914 — «Подсолнухи».
Полные наименования карточек WB, описания, SEO, остальные предлагаемые поля и
окончательная группа этим ответом не утверждены. Точная область подтверждения
записана в том же решении; неизвлечённые исходные поля оставлены пустыми.
Применения к товарным данным или WB не было.

## Current WB source-set status

The later ten-workbook export under
`<USERPROFILE>/Desktop/Все картины/Есть в магазине` is the current closed,
hash-pinned WB source set `WB_STORE_EXPORT_2026-08-26_07-50`. It is registered
in `pipeline/recovered_upload_and_photobank_documents_v3.json`, which extends
the unchanged v2/v1 chain rather than creating a parallel registry. No private
XLSX is copied into Git.

Matching is exact first. Only when no exact article exists may the aggregator
use one unique symbol-equivalent match; every ambiguity fails closed and both
exact source spelling and match method remain traceable. The current selected
matrix matches exactly at `90/90`.

The owner-confirmed user-facing brand spelling for future files is `Holstory`,
with only the first letter uppercase. This spelling does not by itself approve
any WB field mapping. The accepted template-handling lesson and the historical
eight-position WB acceptance are recorded in
`decisions/2026-08-26-holstory-brand-and-wb-template-handling.md`.

The complete export contains `27,388` unique seller/WB/barcode identities.
Its seven painting files contain `26,593` rows and cover all
`26,055/26,055` planned upload positions: `25,081` exact plus `974`
unique symbol-equivalent matches, with zero missing or ambiguous positions.
The other `538` painting rows are `КТ` and remain outside this upload plan.

Management-source fields are registered under the owner's approved boundary,
but only seller article, WB article and barcode are currently consumed by the
binding adapter. `КИЗ` and `Цена` remain in the exact upload catalogs;
price is dated to its source workbook. New nonidentity fields are not yet
written to Product Data or Approved Registry. The owner confirmed
`Высота предмета = 1 см` and `Высота упаковки = 2 см`; both values occur in
all `26,055/26,055` original upload-catalog rows. The late export agrees on
package height for all planned rows but conflicts on item height in `981`
planned rows (`976` contain `44`, `5` contain `40`), so those conflicting late
values must not be bound.
See `decisions/2026-08-27-late-wb-store-export-source-set.md`.

## Current analytics source parity

The recovered Wildberries/MPSTATS/MarketGuru package and the dated 2026-08-29
search-query pilot for fifteen photo-confirmed cards are both active working
analytics sources. The owner directly requires them to be used on an equal
footing. Neither source silently replaces the other; date, method, region and
scope remain visible, and conflicts require explicit reconciliation.

The pilot is registered as an extension of the existing SEO-document chain in
`pipeline/recovered_seo_documents_v2.json`; the v1 index and its exact source
files remain unchanged. The pilot found ten of fifteen selected cards outside
the first forty results for one exact query in the Moscow result set on
2026-08-29. This is not a claim of global search absence and does not approve
SEO changes. The owner also confirms approximately 500 ready cards with
photographs and that Wildberries marks most of those ready photo cards as
illiquid; without a per-article export this remains aggregate truth only.
See `decisions/2026-08-29-search-query-pilot-and-analytics-parity.md`.

## Current handoff and visual status

For the next task, first read
`NEXT_CHAT_VISUAL_REDESIGN_HANDOFF_2026-08-24.md`. It explains the complete
plain-language process, current data authorities, preserved outputs and the
controlled redesign plan.

The owner rejected the visual design of the completed local `v3` candidate:
the artwork must be presented as a complete rectangular painting, not through
circles, ovals or placeholder-like apertures. The `240/240` technical
verification remains valid, but neither `v3` nor the equivalent Stage-15
compositions are visually approved for marketplace use. The later authority is
`decisions/2026-08-24-local-release-candidate-v3-visual-design-rejected.md`.
Do not render the complete matrix again before an owner-approved three-slide
prototype for `КИ1042(28х35)`.

The later owner-confirmed working principle is that beauty and infographic are
essential together with product truth: `beauty attracts -> infographic
explains -> the real painting creates trust`. The read-only Holstory storefront
and competitor customer-voice findings, first-prototype requirements and
photobank/grouping sequence are recorded in
`decisions/2026-08-26-marketplace-visual-customer-voice-working-principles.md`.
This adds no render or publication authority.

The owner has also replaced artwork files and superseded the old photobank
search order. The active root is
`<USERPROFILE>/Desktop/Все картины/фото банк`; search first in
`РЕДАКТИРОВАННЫЕ`, then in `НЕРЕДАКТИРОВАННЫЕ` only when the first folder has
no exact full-key match. The old six-folder first tier is inactive. Existing
R2 source hashes are historical until the updated files receive a new audit and
binding. See `decisions/2026-08-24-photobank-edited-first-search-priority.md`.

## Required reading order

1. `AGENTS.md` — security and working rules.
2. `CURRENT_STATE.md` — what works, what is blocked, and the next safe step.
3. `DATA_SOURCES.md` — which source may supply each type of product data.
4. `decisions/README.md` and the accepted decision records relevant to the task.
5. The existing HMOS continuity manifest for broader project knowledge:
   `HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.17.md`

The 2026-08-09 `USER_CONFIRMED` records in `pipeline/` are later authorities for the mass-card-generator scope. They do not silently replace unrelated Approved HMOS knowledge.

## Active component map

- Stabilization control and current decisions: this workspace, especially `pipeline/`, `decisions/`, `stabilization/`, and these root memory files.
- Selected canonical Git target and broader HMOS knowledge: the local
  `HMOS_REPOSITORY` checkout. Existing legacy worktrees are not clean; use the
  reviewed stabilization worktree for controlled changes.
- Clean reviewed migration worktree: the local `HMOS_STABILIZATION` checkout,
  branch `codex/stabilization-20260809`. The reviewed Phase 5–18 payload is
  integrated there at local commit
  `4198196f0c54cf42827e7075eed98650c9a76d9e`, whose parent is
  `38f7601dd4563154b632ca5b2651653e043f6006`; the worktree is clean and no
  push was performed.
- Canonical active-development generator source: `generator/`. Execution is
  fail-closed and limited to no-write configuration validation. The exact
  upload-Excel/WB binding-to-format, exact-cm plan, pure raster partition, and
  `10+1` slide guard are implemented inside that no-write boundary. Logical
  slide `06` now has six independent exact-size geometry plans; per-size source
  allocation, Hero projection, controlled OpenCV, visual QA, and a separate
  reviewed execution unlock are still required.
- Reviewed base configuration and its boundary: `generator/runtime/config.base.json`,
  `generator/runtime/project.base.json`, and `generator/config/BASE_CONFIG_REVIEW.md`.
  These files are safe validation inputs, not Release approval.
- Local-path binding contract and no-write all-profile planner:
  `pipeline/PROFILE_BINDING_LOCATOR.md` and
  `pipeline/profile_size_wb_binding_applier_v1.py`. Real locators remain local
  and untracked; binding mutation remains locked.
- Binding-to-generator physical-format contract:
  `generator/runtime/data_authority.py`. A non-empty product catalog must carry
  the pinned accepted-matrix marker and numeric dimensions produced by the
  pipeline. Its immutable physical-format plan controls the scene key; source
  image ratio is telemetry only. Hero geometry and rendering remain locked.
- Exact-centimetre geometry authority: `generator/runtime/geometry_authority.py`.
  It derives the visible front and one non-overlapping 3×3 continuous-source
  partition from the selected physical size before output creation. The same
  strictly validated frozen plan reaches sequential and fast paths and their
  cache identity. It is a no-render plan: visual QA, Hero, and Release remain
  locked.
- Six-size slide-`06` authority: `generator/runtime/size_slide_geometry.py`.
  It derives and strictly validates one physical/exact plan for each accepted
  size, binds the six expanded `06-WxH` records to the unmodified product
  variants, and gives each output its own policy/cache identity before any
  output directory. It performs no I/O and grants no render or Release access.
- Six-size source/output handoff preparation:
  `generator/runtime/size_slide_source_handoff.py`. It binds six already
  validated opaque source handles one-to-one to those six `06-WxH` records and
  exact geometry/raster commitments without selecting paths or reading bytes.
  Shared-slide fallback, decoding, worker serialization, render, and Release
  remain forbidden; `project_generator.py` does not consume this module.
- Held logical source-routing preparation:
  `generator/runtime/slide_source_routing.py`. It fixes the partition at seven
  shared-Artwork pixel consumers, one exact-size geometry-evidence slide, and
  three source-independent slides, with every execution flag false. The locked
  generator now prevents Artwork accent and fast-cache identity from leaking
  into `06/07/08/11`, but the earlier batch preflight can still inspect Artwork;
  this is not an end-to-end no-read or renderer-integration claim.
- Combined source-routing handoff:
  `generator/runtime/source_routing_handoff.py`. It composes the logical route,
  one verified shared-source plan, and the six verified `06-WxH` evidence
  bindings into 16 path-free output fingerprints. The actual Artwork `1042`
  local inputs pass this no-I/O/no-decode boundary. The module remains outside
  renderer execution and grants no content, visual-QA, Preview, or Release
  permission.
- Exact raster boundary: `generator/runtime/raster_geometry.py`. It converts the
  accepted centimetre plan into nine half-open source-pixel rectangles only
  when the source has the exact physical aspect. It performs no I/O or render
  and does not use product depth in crop mathematics.
- Accepted `10+1` slide guard: `generator/runtime/slide_geometry_policy.py`.
  Shared slides pass only with a reviewed pinned geometry-neutral digest;
  callers cannot supply one. Each digest must include the exact effective
  configuration plus hashes of the contained template and optional lighting
  template resolved by the generator. All ten exact current vertical shared
  forms `01/02/03/04/05/07/08/09/10/11` are narrowly pinned as
  physical-geometry-neutral. The historical slide-`01`, slide-`02`,
  slide-`03`, slide-`04`, slide-`07`, slide-`08`, slide-`09`, and slide-`10`
  bytes/configs remain pinned separately as
  geometry-bearing or stronger legacy-override evidence. Changed forms revert to unproven;
  square/horizontal forms, source provenance, composed content, and visual QA
  stay unapproved. All six current vertical slide-`06` outputs require their
  own strict no-render exact-SKU geometry handoff; execution remains locked.
- Accepted vertical shared-slide treatment: retain all ten exact shared
  vertical neutral pins and logical slide `06` as six exact-size variants.
  No vertical shared redesign remains, while the ten-shared architecture stays
  unchanged. The pure-standard-library
  `generator/runtime/shared_slide_treatment.py` contract passed independent
  review and was integrated locally at commit
  `80711852f96a5066d2a0497361b64ffeca9c32a7` without push. It creates no
  redesign and grants no render or Release permission.
- Point-of-use slide-asset boundary:
  `generator/runtime/slide_asset_runtime.py`. Preflight hashes actual contained
  PNG bytes into an internal project copy; any future decoder path must require
  that hash, reread and reverify the same regular non-reparse file, and consume
  those exact bytes. Missing/changed bytes and `template_variants` block before
  artwork/output I/O. Decoder and renderer locks remain active.
- Path-free per-size source geometry contract:
  `generator/runtime/source_geometry_authority.py`. It validates six proposed
  SHA-256/pixel-extent records against the six exact sizes without reading files
  or carrying business identities. Compatibility is not source approval;
  locator, content review, visual QA, render, and Release remain false.
- Local per-size source boundary: `generator/runtime/source_locator_runtime.py`
  and `generator/config/SOURCE_GEOMETRY_LOCATOR.md`. It validates an explicitly
  selected ignored local locator, dedicated external root, exact Artwork/sizes,
  contained PNG bytes, hashes and dimensions. The integrated Phase 16
  implementation adds `generator/runtime/source_locator_preflight.py`: a standard-library,
  aggregate-only, no-write CLI that exact-selects the bound product record. It
  is not imported by the render generator and grants no content, QA, render, or
  Release approval. The in-memory plan includes private exact-Artwork and
  ordered six-handle-set commitments, so it cannot be rebound to another
  Artwork with the same matrix or assembled from multiple locator roots; those
  commitments are omitted from repr and safe summaries.
- User-confirmed one-exact-SKU pilot:
  `decisions/2026-08-11-one-exact-sku-pilot.md`. The exact Artwork `1042` / `28
  x 35 cm` selector and dedicated standard-library source preflight are
  integrated locally at commit `0448d7ca99fa169b25b4b0e9f295bbd126d8c5f9`
  without push. The actual private-locator run returned `PASS_NO_RENDER`: one
  selected size, five blocked sizes, source integrity and exact geometry passed,
  and WB counts were zero assigned / one unassigned. The locator uses the final
  singular `record` schema. A later direct user confirmation establishes usage
  rights for this exact Artwork only. Content review, visual QA, rendering,
  package emission, WB action, publication, push, and Release remain false or
  blocked.
- Phase 24 content-inspection preparation:
  `generator/runtime/single_sku_content_inspection.py` is integrated locally at
  commit `ce20243d53241c0bddf44862dba55ab82c84d558`, parent
  `b6c9344f53c425b13d6dfd51061385e215c9b201`, without push. Its safe CLI reads
  no private input and reports
  `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK` with
  decoded count zero. The strict PNG ticket and partial path/open identity
  defense prepare no decoder and grant no content, visual, render, or Release
  authority.
- Phase 25 AppContainer/worker-bundle authority and preparation:
  `decisions/2026-08-11-phase-25-appcontainer-worker-bundle.md` directly
  authorizes a transient zero-capability AppContainer, a separately located
  bundle from exact official CPython `3.13.15`, NumPy `2.3.5`, and headless
  OpenCV `4.14.0.94` artifacts, one fixed pathless synthetic PNG decode, and
  seven synthetic negative-test families. Current state is
  `PREPARATION_ONLY_NO_NATIVE_EXECUTION` /
  `AUTHORIZED_NOT_YET_EXECUTED`: official artifact pins are verified, but no
  acquisition, extracted tree, final external manifest/SBOM, profile, native
  decoder, or negative-test result is accepted. No real/private source or
  production execution is authorized. R3 fixed all `4/4` findings from
  superseded R1/R2 and established the exact-copy `420/420` integration
  baseline. A staged diff-check later found one nonsemantic extra EOF blank
  byte, so R3 is superseded solely for exact payload hygiene. Immutable R4
  removes that byte, keeps the other 15 files byte-identical, contains `16`
  files / `191076` bytes, passes `42/42` focused mocked tests plus `14/14` AST
  parsing, and receives final review `P0/P1/P2 = 0/0/0`. Generator suite
  cardinality remains expected/unchanged at `324`; no fresh R4 full-suite run
  is claimed. A later canonical-status review found a P1 in R4's stale
  isolated/noncanonical-candidate and pending-commit wording. R4 is superseded
  for that wording defect. R5 corrects only the Phase 25 runtime `AGENTS.md`,
  runtime `README.md`, and continuity status wording; preparation logic, tests,
  security semantics, and hard locks are unchanged. R5 is integrated by this
  atomic local commit; no push, and it grants no native execution authority.
- Phase 26 hard-locked operational-contract preparation:
  `decisions/2026-08-12-phase-26-hard-locked-operational-preparation.md` and
  `stabilization/PHASE_26_HARD_LOCKED_OPERATIONAL_PREPARATION_2026-08-12.md`.
  R1 is rejected superseded evidence
  after `P0/P1/P2 = 0/0/3`; R2 is superseded for four later canonical-
  integration blockers. Frozen R3 contains `19` package files / `77137` bytes
  and `17` marker-bound content files / `73854` bytes; its package reports
  `46/46` focused tests and `15/15` AST parsing. Exact marker/manifest/freeze
  hashes are recorded in the Phase 26 report. Independent review passed
  `P0/P1/P2 = 0/0/0`. A staged diff-check found one nonsemantic extra final LF
  in R3 `native_backend.py`; R3 is superseded solely for that EOF hygiene.
  R4 removes exactly that LF (`1958` bytes; SHA-256 `f59a202...`), keeps the
  other `16/17` payload files unchanged, and is integrated locally by this
  atomic commit. Immutable R4 contains `17` marker-bound files / `73853` bytes;
  content marker `9fc...`, manifest `8905...`, freeze `d23e...`; focused tests
  passed `46/46`, AST `15/15`, independent review `P0/P1/P2 = 0/0/0`, and staged
  code mapping is exact `17/17`. Fresh R4 canonical suites pass
  `370/370 + 77/77 + 19/19 = 466/466`, and the current official validator
  returns `PASS_NO_WRITE`. Status remains
  `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`; no native/network/profile/
  ACL/process/extraction/worker operation or real/private input is available.
- Phase 27 supervisor/WAL preparation:
  `decisions/2026-08-12-phase-27-supervisor-wal-preparation.md` and
  `stabilization/PHASE_27_SUPERVISOR_WAL_PREPARATION_2026-08-12.md`. R1/R2/R3
  are rejected historical evidence; R4 passed semantic/security review but is
  superseded solely for canonical mapping. Frozen R5 keeps all 16 reviewed
  runtime Python files byte-identical, contains `23` marker-bound files /
  `81292` bytes and `25` package files / `85157` bytes, and passes focused
  `42/42`, AST `21/21`, independent review `P0/P1/P2 = 0/0/0`, and canonical
  safe suites `412/412 + 77/77 + 19/19 = 508/508`. Its state is
  `INTEGRATED_LOCAL_NO_PUSH` and
  `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`; it grants no execution,
  real/private-input, push, or Release authority.
- Phase 28 synthetic operational authorization:
  `decisions/2026-08-13-phase-28-synthetic-operational-authorization.md` and
  `stabilization/PHASE_28_SYNTHETIC_OPERATIONAL_AUTHORIZATION_2026-08-13.md`.
  The user directly authorized only the exact pinned official artifact
  acquisitions, isolated bundle, transient zero-capability AppContainer and
  scoped ACLs, fixed synthetic no-real-image batch, and cleanup/residual proof.
  State is `USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED` /
  `TECHNICAL_PREREQUISITES_BLOCKED`: permission is present, but no operation has
  run. Stage A observation, Stage B operational backend/calibration, and the
  final synthetic run remain separate fail-closed gates. Real/private input,
  WB, publication, Release, and push are not authorized.
- Completed one-time integration evidence: the local Phase 19 v2r1 package
  `.codex_work/phase19-selective-integration-v2r1-20260811/`. Independent
  review passed, and its exact 68-file Phase 5–18 payload was integrated in the
  local canonical commit recorded above. The package remains no-write evidence,
  not a continuity manifest, registry, authority, mutation tool, or Release
  package. The Phase 17 package is historical handoff evidence only.
- Current read-only memory consistency check:
  `stabilization/verify_continuity_memory_v2.py`. It validates this existing
  reading chain, all current decisions, the report index, current scope facts
  and safety markers without repairing files or becoming another authority.
  Historical v1 remains byte-exact and intentionally returns `CM004` on the
  later decision formats. Neither validator is a source of business truth or a
  Release gate bypass. See
  `decisions/2026-08-29-continuity-memory-validator-v2.md`.
- Exact per-SKU composition planner:
  `pipeline/exact_sku_10_plus_1_planner_v1.py`. It proves an in-memory plan only;
  package copying and manifest emission remain locked.
- The former external `HeroGenerator_v0.6.1_candidate` path is superseded local
  evidence only. New tasks must not execute, edit, or treat it as authority.
- Protected immutable source-only generator evidence:
  `stabilization/rescue/herogenerator-9.2.9-source/`.
- Protected archived-chat pipeline state: `stabilization/rescue/wt-pipeline-20260809/`.
- Generator provenance version is recorded in source and rescue manifests. Old
  `VERSION.json` and version launch notes remain evidence only and are not an
  execution or release authority.
- Raw/private inputs and WB exports: local sources governed by `DATA_SOURCES.md`; never publish or commit them automatically.
- Recovered mass-upload and photobank evidence: use
  `pipeline/recovered_upload_and_photobank_documents_v1.json` for portable
  locations, exact file identities, roles, and control counts. The governing
  boundary is
  `decisions/2026-08-22-recovered-upload-and-photobank-documents.md`; source
  Excel files remain local and must not be copied into Git automatically. The
  current owner-confirmed Desktop re-find location of the same exact 16
  upload-catalog workbooks is
  `<USERPROFILE>/Desktop/Все картины/Шаблон товаров в магазине оригинал`;
  verify it through
  `pipeline/upload_catalog_desktop_relocation_receipt_20260826_v1.json` and
  do not rewrite historical reports or unrelated `Все картины` subpaths.

## Start-of-task rule

Before creating anything new, search for the same function, decision, layout, prompt, registry, or generator component. If an existing solution is found, report it and determine whether it is active, superseded, candidate, or archive material.

Do not run destructive Git commands, bulk staging, release generation, WB upload, or mass file moves while the project is in stabilization status.

Safe internal stabilization phases continue automatically under
`decisions/2026-08-09-delegated-stabilization-autonomy.md`; its explicit safety
and external-action boundaries still apply.

The no-render raster and slide-policy guard is recorded in
`decisions/2026-08-10-no-render-raster-and-slide-geometry-preflight.md`. It does
not authorize renderer execution or change the accepted `10+1` composition.

The direct product-depth correction is recorded in
`decisions/2026-08-11-product-depth-one-cm-correction.md`. Factual product
depth is exactly `1 cm`; the former `1.7 cm` assertion in Production Rules,
dependent prompt/QA wording, and generator memory is superseded for that field
only. Source band and product depth remain separate semantic fields. This
correction grants no render or Release permission.

The template-byte boundary for any later neutral-slide certificate is recorded
in `decisions/2026-08-10-template-asset-hash-boundary.md`. It certifies no
current slide and grants no renderer permission.

The separate local-file boundary for exact per-size source PNGs is recorded in
`decisions/2026-08-10-per-size-source-locator-boundary.md`. Phase 11 used no real
data and remains disconnected from rendering; the integrated Phase 16
implementation adds only the separate no-write integrity preflight described
below.

The exact ignore rule and separate no-write operational preflight are recorded
in `decisions/2026-08-10-no-write-source-locator-preflight.md`. The Phase 16
integration used no real locator or source files and remains disconnected from
rendering.

The later one-exact-SKU pilot is governed by
`decisions/2026-08-11-one-exact-sku-pilot.md`. Its exact selector and separate
no-write preflight are `INTEGRATED_LOCAL_NO_PUSH`; the actual private-locator
run is `PASS_NO_RENDER`. The locator was migrated to the final singular
`record` schema and validated exactly one selected source while keeping the
other five sizes blocked. This does not shorten or replace the six-size locator
contract. The later
`decisions/2026-08-11-artwork-1042-rights-and-isolated-opencv-smoke.md`
supersedes only the rights-pending state for Artwork `1042` and authorizes a
strictly isolated `opencv-python-headless==4.14.0.94` install plus import/API
and synthetic no-render smoke. That exact operation passed in a versioned
isolated local target: OpenCV `4.14.0` imported and four synthetic API checks
passed, while the base Python remained `cv2`-absent. Content review, visual QA,
real-image decode, rendering, package emission, WB activity, publication,
push, and Release remain unapproved or blocked.

The later
`decisions/2026-08-20-artwork-1042-shared-and-six-size-sources.md`
supersedes the earlier missing-six-size-source statement for exact Artwork
`1042`. One accepted shared master and six deterministic exact-aspect PNGs now
exist under dedicated local roots, and both ignored locator preflights pass.
The ordinary generator remains disconnected from these locators.

The later direct
`decisions/2026-08-21-artwork-1042-one-local-preview.md` authorizes and records
one consumed local Preview exception for Artwork `1042` at `28 x 35 cm`. The
exact `10+1` set completed with `11` desktop, `11` master, and `33` mobile
files, all under the ignored runtime root. It grants no second run and no WB,
publication, push, or Release under that decision. A later decision below
supersedes only the second-run prohibition. Composed/mobile visual QA remains
pending.

The later
`decisions/2026-08-21-all-15-local-source-preparation.md` authorizes local
source preparation for the complete accepted 15-Artwork matrix. The path-free
receipt pins `15` reviewed source images, `15` clean shared masters, `90`
exact-size records, and `45/45` passing no-render preflights. Its pure
`1 -> 5 -> 15` chain is preparation only; it establishes no all-15
rights/provenance certificate and by itself does not revive the consumed
Artwork `1042` Preview or authorize any new Preview, batch render, WB action,
publication, Release, or push.

The later user-confirmed
`decisions/2026-08-22-photobank-full-key-and-search-priority.md` restores the
full Artwork identity `seller type + shape family + number` and the exact
photobank order: the six selected primary folders, then `РЕДАКТИРОВАННЫЕ`, then
`НЕРЕДАКТИРОВАННЫЕ`. The comparison in
`pipeline/selected_15_photobank_priority_audit_v1.json` proves that none of the
15 selected `КИ|RECT|<number>` keys is frozen, but only `6/15` historical source
hashes match their unique first-tier candidates. The other `9` must be prepared
again before the old all-15 receipt can support execution. The comparison read
metadata and hashes only; it did not decode, transform, render, Preview, write
WB, publish, Release, or push.

The follow-on direct
`decisions/2026-08-22-nine-tier-one-source-repreparation.md` has now completed
that exact technical rebuild. Artworks `518`, `525`, `2008`, `396`, `598`,
`1048`, `1042`, `1050`, and `1043` were read from their exact first-priority
files and written to a new controlled root as nine clean shared masters and
`54` deterministic six-size PNGs. The originals and older controlled roots
were not changed. The current receipt is
`pipeline/all_15_local_source_preparation_receipt_v2.json`; current source
preparation and routing pass for `15/15` Artworks. The earlier source-use
authority remained bound to the old receipt at that checkpoint. The later
direct nine-hash rebind decision now combines those six unchanged records with
the nine exact new hashes, so current source-use authority is ready for
`15/15`. The earlier Artwork `1042` Preview is still historical because its
pixels came from the old source. No card Preview/render, fast worker, WB,
Release, publication, or push is authorized by the rebind.

The follow-on
`decisions/2026-08-21-all-15-source-provenance-observation.md` records a
path-redacted exact-hash/container observation for the prior receipt's 15
source bytes. All 15 exact hashes were found, but no embedded C2PA/JUMBF
manifest was present. The observation is historical for the nine changed
hashes and is not signature-backed provenance approval for the current set.
This does not authorize decode, Preview, rendering, WB activity, publication,
Release, or push.

The later direct
`decisions/2026-08-21-all-15-source-use-authority.md` accepts the user's
source-use authority for those exact 15 byte-pinned records. Missing
C2PA/JUMBF manifests no longer block source use by themselves. This is not a
digital-signature or external-license-audit claim; both remain explicitly
unverified, and all execution/output permissions remain false.

The current direct
`decisions/2026-08-22-nine-source-use-authority-rebind.md` extends that exact
authority to the nine new first-tier hashes in the v2 preparation receipt. The
combined path-free record is `pipeline/all_15_source_use_authority_v2.json`;
source-use authority is now current for `15/15`. Missing C2PA/JUMBF manifests
are not an independent source-use blocker, while technical signatures remain
`0/15` and external license audit remains false. The corporate Registry and
exact Registry-to-stage identity binding are now complete for `15/15`;
standard stage-hash repinning, point-of-use revalidation, batch visual QA, and
execution authority remain required.

The current direct
`decisions/2026-08-22-artwork-1042-official-registry-create.md` records the
completed official Registry Create for `КИ1042`. The Approved Registry now
contains `PROD-000002`, verified `PASS-000002`, six exact SKU rows
`SKU-000001`–`SKU-000006`, and Product-local `VAR-0001`–`VAR-0006`. Exact
seller articles remain in the SKU Engineering Alias field, sizes are readable
text without invented `SIZE-ID`, and confirmed Package Contents is identical
across Passport and SKU rows. Validation is `14/14 PASS`. The earlier local
application package remains source evidence; its blank-ID state is superseded.
No Preview, render, fast-worker, WB, Release, publication or push permission is
created by the registration.

The follow-on direct
`decisions/2026-08-22-artwork-1042-post-registry-no-render-readiness.md` records
the completed safe recheck. The current R2 source stage passes at `15` Artworks
and `240` routes with no decode/render, but generator Registry readiness remains
blocked because the ignored R2 stage product still contains no bound
`PROD-000002` or six SKU IDs. The Approved Registry itself is populated and
verified; the remaining work is an exact Registry-to-stage identity binding,
not another Registry Create. The path-free current result is
`pipeline/artwork_1042_production_registry_readiness_v2.json`.

The later direct
`decisions/2026-08-22-artwork-1042-stage-registry-binding.md` closes that exact
missing link. The current R2 stage product now carries `PROD-000002`,
`PASS-000002`, six exact SKU IDs and six exact Variant Codes. The frozen
no-render validation reports Registry readiness `READY`, registration
`COMPLETED`, and Registry-ready Artworks `1/15`; the current result is
`pipeline/artwork_1042_production_registry_readiness_v3.json`. Preview, render,
WB, Release, publication, push and execution remain locked.

The later direct
`decisions/2026-08-23-remaining-14-official-registry-create.md` authorizes and
the result `pipeline/remaining_14_registry_create_result_v1.json` proves the
official Create for the other `14` Artworks. The Approved Registry now has
`15/15` complete Product/Passport chains and `90` exact six-size SKU records.
The transaction added `PROD-000003`–`PROD-000016`, `PASS-000003`–
`PASS-000016`, `SKU-000007`–`SKU-000090` and Product-local
`VAR-0001`–`VAR-0006`; all workbook checks pass `14/14`. All `13` existing
WB/barcode pairs remain in the bound matrix and all `71` absent pairs remain
empty. No WB identity, barcode or `SIZE-ID` was invented. The earlier
preparation, request, projection and draft remain immutable prewrite evidence.
This Create grants no execution, Preview, WB, Release, publication or push
authority.

The follow-on direct
`decisions/2026-08-23-remaining-14-registry-to-stage-binding.md` authorizes the
configuration-only link for those exact `14` chains. The result
`pipeline/remaining_14_registry_to_stage_binding_result_v1.json` proves both
current Product Data copies contain the exact `15` Product, `15` Passport and
`90` SKU/Variant relationships and that non-Registry product facts stayed
unchanged. Only `product_data_sha256` changed in the stage manifest; all
execution locks remain false. The independent verifier and runtime Product
Data schema pass. The standard frozen source-stage preflight is intentionally
still blocked with `BSP004_STAGE_MANIFEST_INVALID` because its selected
immutable v2 receipt pins the previous hashes. Updating that receipt selection
or code requires a separate narrow authorization. No pixels, Preview, render,
WB, Release, publication or push ran.

The later
`decisions/2026-08-21-generator-source-integration-preparation.md` accepts only
the isolated path-free source plus geometry-policy integration plan. Its
policy hashes are transport-bound but still require independent recomputation;
its point-of-use reader is prepared and tested, but neither `process_artwork` nor
the ordinary execution entry consumes it. All execution and Release flags
remain false.

The follow-on
`decisions/2026-08-21-all-15-batch-source-stage-preflight.md` accepts the exact
all-15 local stage preflight. It revalidates all `15` locator pairs into `240`
path-free output routes and pins aggregate plan digest `7113f9dc...db534`.
This closes batch source selection only at the standalone no-decode/no-render
boundary. The core generator remains disconnected and no new Preview, WB,
Release, publication, or push permission is added.

The follow-on
`decisions/2026-08-21-closed-1-5-15-stage-projections.md` closes the missing
path-free stage-selection handoff. The actual parent plan now projects exactly
to `1/5/15` Artworks and `16/80/240` Media Master routes with independent
commitment hashes. All three projections still report composed visual QA,
decode, render, Preview, WB, Release, and push false.

The later direct
`decisions/2026-08-21-core-source-stage-validation-connection.md` permits the
core parser to select that exact batch stage only under
`--validate-config-only`. The execution lock is checked first, fast workers and
all render-like options are rejected, and the result remains an aggregate
no-write validation. `process_artwork`, shared-byte decode, Preview, WB,
Release, publication, and push remain disconnected or forbidden.

The follow-on
`decisions/2026-08-21-frozen-runtime-source-stage-validation.md` permits only
that same exact envelope through the frozen dependency launcher. All bundle,
tree, manifest, isolated-interpreter, and module-origin checks remain active.
One complete local no-write run passed for `15` Artworks and `240` routes with
no decode, render, output, or execution unlock.

The later
`decisions/2026-08-21-locked-process-source-integration.md` accepts the narrow
core validation connection requested by the user. `process_artwork` can now
revalidate one exact in-memory 16-output integration plan against its freshly
derived geometry and policy map before the still-closed execution lock. It
does not read source bytes, call the prepared payload reader, decode, render,
create outputs, or pass the plan to fast workers. The ordinary entry still does
not construct or supply this plan; Preview, WB, Release, publication, and push
remain blocked.

The follow-on
`decisions/2026-08-21-artwork-1042-locked-stage-to-process-validation.md`
permits the exact locked source-stage validation entry to construct and pass
one integration plan for Artwork `1042` only. It independently proves the
logical 11-slide route and expanded 16-output policy map, calls
`process_artwork` with its internal no-render validation flag, and returns zero
before source-byte access, decode, output creation, or rendering. One frozen
runtime run passed with execution and output flags false. The other fourteen
Artworks, fast workers, ordinary rendering, Preview, WB, Release, publication,
and push remain blocked.

The later direct
`decisions/2026-08-21-artwork-1042-second-local-preview.md` authorizes exactly
one new Artwork `1042` / `28 x 35 cm` Preview after the first capability was
consumed. The result record
`decisions/2026-08-21-artwork-1042-second-local-preview-result.md` confirms the
new run completed with `11` desktop, `11` master, and `33` mobile cards. The
exact source-stage plan reached `process_artwork`, its point-of-use reader
returned the verified shared bytes to the in-memory decoder, and fast workers,
WB, Release, and push remained zero. A later third one-run Preview tested the
accepted correction package and is also consumed. Its manual review closes
the earlier Hero, Interior, Details, and watermark findings but leaves slide
`06-28x35` was blocked by stale baked copy and overlapping status text in those
immutable bytes. The exact text-free correction is now active under the later
2026-08-22 decision, without rendering. One exact fourth corrected Preview is
now complete through a separate consumed-before-render capability. It produced
the exact `10+1` set, and manual inspection closes the slide-`06` layout
failure. Any further/different Preview remains prohibited. Product readiness,
batch visual QA, and Release/content approval remain blocked.

The last pre-execution full-objective audit is
`pipeline/hmos_mass_generator_completion_audit_v12.json`. It proves source
preparation and authority `15/15`, corporate Registry readiness `15/15`, exact
Registry-to-stage binding `15/15`, and current pilot visual QA `1/15`.
The current standard and frozen no-render validations pass at `15` Artworks /
`240` routes, and the generator suite passes `675/675`. The completed Preview
is bound to an explicitly marked reconstructed generator whose SHA-256 exactly
matches the recorded historical bytes and to the retained historical Registry;
the active generator remains bound to the current Registry. At its capture,
controlled `1 -> 5 -> 15` execution was `0/3`. That frozen traffic light
correctly consumes Registry `15/15` and manual visual QA `1/15`; its stale-count
blocker is closed. The later exact one-shot Stage-1 run for Artwork `1042`
completed point-of-use source revalidation, decoded the current source and
created exactly `16` local Media Master PNGs with no fast worker or external
action. All files were inspected. Those immutable bytes show the article only
on `06-28x35`. The later direct five-size decision and no-render application
now connect the other five exact Registry-backed articles to their own
`06-WxH` variants. The separately authorized source-independent visual check
then created and inspected all six current variants: every selected size and
matching seller article passes, with no clipping or overlap. It decoded only
the slide-`06` template and did not access Artwork/photobank bytes. Exact
current results are
`pipeline/artwork_1042_controlled_stage_1_execution_result_v1.json` and
`pipeline/artwork_1042_controlled_stage_1_visual_qa_v1.json`; the later
configuration evidence is
`pipeline/artwork_1042_five_size_slide_seller_articles_application_v1.json`,
and the new visual result is
`pipeline/artwork_1042_six_size_slide06_visual_qa_v1.json`.
Stages `5` and
`15` additionally require separately authorized batch visual QA for the other
`14` Artworks. The exact executable bytes used for Stage 1 pass the generator
suite `684/684`. The audit does not unlock any further rendering or output
action.

The later direct 2026-08-24 decision activates working marketplace copy v1 for
the remaining 14 Artworks through the exact byte-pinned Approval and pure
no-render authority. It includes the approved titles, plots, categories, WB
picture values, SEO phrases, descriptions and `84` six-size marketplace names;
Artworks `518` and `525` use category `Животные`. Together with the separate
KИ1042 approval, individual marketplace copy is now configured for `15/15`.
The current verifier passes with outputs unwritten and execution locked. A
later text version needs new owner confirmation; no visual QA, Stage-15
execution, WB, Release, publication or push is authorized by this activation.

The exact one-shot Stage-15 request has now been user-authorized, consumed and
completed. The executor reverified the `15` approved sources at the point of
use and sequentially created exactly `240` new watermarked RGB PNG Media
Masters at `1200 x 1600` without overwriting earlier results. Independent
technical verification reopened all `240/240` files, and complete visual QA
found no blocking defect. Four Artworks (`518`, `525`, `396`, `598`) retain a
nonblocking source-resolution warning because their source width is `800 px`,
below the recommended `900 px` minimum. Current truth is recorded in
`pipeline/matrix_prep_15_execution_result_v1.json`,
`pipeline/matrix_prep_15_visual_qa_v1.json` and
`pipeline/hmos_mass_generator_completion_audit_v13.json`. The earlier
readiness v2 and inert request remain immutable pre-execution history. WB,
Release, publication, network upload and push remain separately prohibited.

The later preparation-only boundary is recorded in
`decisions/2026-08-11-single-sku-content-inspection-preparation-boundary.md`.
Real decode still requires a new exact one-shot `USER_CONFIRMED` permission and
successful review/completion of the now-authorized Phase 25 no-capability
Windows AppContainer profile, self-contained Python/NumPy/OpenCV bundle,
external dependency manifest/SBOM, and synthetic tests. The existing isolated
OpenCV target is compatibility evidence, not a trust anchor. Every content,
visual, render, OCR, WB, publication, push, and Release gate remains closed.

The direct Phase 25 authority is recorded in
`decisions/2026-08-11-phase-25-appcontainer-worker-bundle.md`. It supersedes
only the Phase 24 statement that the named AppContainer/bundle construction and
synthetic test batch lacked permission. Its official publication pins are
verified, but execution remains `AUTHORIZED_NOT_YET_EXECUTED` and the current
implementation checkpoint is `PREPARATION_ONLY_NO_NATIVE_EXECUTION`. It does
not authorize real/private image access, the later one-shot content inspection,
render, OCR, WB activity, publication, push, or Release.

The Phase 26 preparation decision is recorded in
`decisions/2026-08-12-phase-26-hard-locked-operational-preparation.md`. It
accepts R3 as immutable preparation-only evidence and records the
pure/declarative fixed-fail boundary. R3 is superseded solely for a staged
nonsemantic extra final LF in `native_backend.py`; R4 removes exactly that LF,
keeps `16/17` payload files unchanged, and is integrated locally by this atomic
commit. R4 passed focused `46/46`, AST `15/15`, independent review
`P0/P1/P2 = 0/0/0`, and fresh canonical suites `466/466`. This does not establish operational readiness or widen
Phase 25 or mark its authorized synthetic operation executed.
The CPython SPDX SHA-256 and all exact archive topologies remain `UNSET`;
external supervisor/Job lifetime, crash-consistent WAL/recovery, measured
limits, operational workers, native backend, module closure, causal listener,
cleanup evidence, a new immutable package, and explicit operational unlock
remain Phase 27 blockers. Real/private decode still needs the later separately
worded one-shot direct user permission.

The Phase 27 preparation decision is recorded in
`decisions/2026-08-12-phase-27-supervisor-wal-preparation.md`. It accepts only
frozen R5 pure-contract preparation. Protected persistence/authentication,
live recovery and native supervisor/Job ownership, topology/license closure,
measured limits, operational workers and module/DLL closure, causal evidence,
and the full operational matrix remain blocked. Phase 25 stays
`AUTHORIZED_NOT_YET_EXECUTED`. Its former missing-authority gate is superseded
only by the narrow Phase 28 direct authorization; all technical prerequisites
remain blocked, and real/private decode still requires the later exact
one-shot direct user confirmation.

The Phase 28 operational authorization is recorded in
`decisions/2026-08-13-phase-28-synthetic-operational-authorization.md`. It
closes only the permission gate for the bounded synthetic operation. It does
not establish readiness or a passing result. Execution must remain staged as
A) exact official-artifact observation, B) operational backend and calibration,
and C) final synthetic no-real-image run with cleanup/residual proof.

The historical Phase 17 no-write integration-gate contract is recorded in
`decisions/2026-08-10-selective-integration-gate.md`. Its local payload preserves
the earlier Phase 5–16 handoff bytes only; it does not authorize a recursive
copy, staging, commit, push, render, data access, or Release.

The completed cumulative v2r1 handoff is recorded in
`decisions/2026-08-10-cumulative-selective-integration-gate-v2.md`. It extends
the same no-write contract through Phase 18. Its exact payload is now integrated
locally, while the package still supersedes only the older payload, not its
safety rules or any project authority. It grants no push, render, data, OCR,
profile-apply, or Release permission.

The read-only continuity-memory validation contract is recorded in
`decisions/2026-08-10-continuity-memory-validator.md`. It detects drift in the
existing memory chain; it does not supersede decisions, resolve conflicts,
mutate files, or grant execution or Release permission.

The initial two narrow vertical physical-geometry certificates are recorded in
`decisions/2026-08-10-vertical-neutral-slide-certifications.md`. They apply only
to the exact pinned bytes/configuration of slides `05` and `11`; the later
slide-`07` certificate is recorded in
`decisions/2026-08-13-vertical-slide-07-neutral-materials.md`; the slide-`08`
  certificate and Registry-only dynamic-contents boundary are recorded in
  `decisions/2026-08-14-vertical-slide-08-neutral-completeness.md`; the
  slide-`09` claim-free Gift shell is recorded in
  `decisions/2026-08-14-vertical-slide-09-neutral-gift.md`; the slide-`10`
  claim-free Closing shell is recorded in
  `decisions/2026-08-14-vertical-slide-10-neutral-closing.md`; and the four
  slide-`01`–`04` shells are recorded in
  `decisions/2026-08-20-vertical-slides-01-to-04-neutral-shells.md`. They do not
  authorize rendering or publication.

The historical exact vertical shared-slide conflicts for
`01/02/03/04/07/08/09/10` are retained as negative byte-pinned evidence. The
later decisions supersede them only for their respective new exact
bytes/configurations; all historical negative pins remain active evidence.

The original fixed neutral-redesign treatment for eight blocked vertical shared IDs
is recorded in
`decisions/2026-08-11-vertical-shared-slide-neutral-redesign-treatment.md`.
The later slide-`07`, slide-`08`, slide-`09`, slide-`10`, and combined
slide-`01`–`04` decisions reduce the remaining redesign set to zero.
All six later records preserve the accepted `10+1`; none promotes a shared ID
to exact-SKU or unlocks rendering.

The exact byte handoff from slide-asset preflight to any future decoder is
recorded in `decisions/2026-08-10-slide-asset-point-of-use-bytes.md`. It closes
the file-change race but grants no render or Release permission.

The six independent exact-size plans for logical slide `06` are recorded in
`decisions/2026-08-10-six-size-slide-06-geometry-handoff.md`. They replace the
unsafe selected-SKU-for-all-sizes implementation assumption without changing
the accepted `10+1` package composition or unlocking the renderer.
