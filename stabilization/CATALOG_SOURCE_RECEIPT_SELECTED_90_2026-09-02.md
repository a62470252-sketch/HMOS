# Отчёт о доверенной квитанции источников выбранных 90 SKU

Дата: 2026-09-02<br>
Статус: `TRUSTED_SOURCE_RECEIPT_CREATED_NO_CATALOG_PASS`

## Что прочитано

| Отдельный scope | Файлы | Строки | Результат |
|---|---:|---:|---|
| Зарегистрированные upload-каталоги | 16 | 26 055 | Все filename/bytes/SHA-256 и per-file row counts совпали |
| Зарегистрированный поздний WB export | 10 | 27 388 | Все filename/bytes/SHA-256 и per-file row counts совпали |
| Выбранная матрица 15 Artwork | 7 из 16 upload-файлов содержат её SKU | 90 SKU | 90/90 точных Seller Article, полные WB Article и barcode |

Upload scope состоит из 16 800 прямоугольных `КИ`, 8 805 квадратных `КИ` и
450 квадратных `КИД`. Он является точным product-existence scope, но не
объявлен единым eligible grouping scope.

Поздний WB export содержит 26 593 строки картин и 795 строк других товарных
веток. Внутри картин 26 055 строк сопоставляются с upload-планом: 25 081 exact
и 974 unique symbol-equivalent; ещё 538 строк имеют тип `КТ` и остаются вне
upload-плана. Для выбранных 90 SKU все 90 joins являются exact.

## Подтверждённые поля выбранного scope

- точный Seller Article и его исходное написание;
- точный Seller Type `КИ`;
- exact size и upload source row;
- WB Article;
- barcode;
- canonical Artwork key;
- orientation `vertical` с evidence reference на pinned
  `confirmed_formats` принятой матрицы.

Orientation не выводилась из порядка сторон размера. Для полного
26 055-позиционного плана отдельного evidence vertical/horizontal для каждого
non-square SKU пока нет.

## Fail-closed проверки

- закрытый набор из 26 XLSX подтверждён до разбора;
- каждый workbook прочитан из immutable bytes в full-workbook режиме;
- лист `Товары`, header row 3, instruction row 4 и first data row 5 проверены;
- instruction row исключена из товаров;
- ожидаемые и фактические row counts совпали по каждому файлу;
- небезопасные numeric/scientific/formatted identities блокируются;
- глобальные Seller/WB/barcode дубли и incomplete WB pairs отсутствуют;
- любой symbol-equivalent fallback внутри выбранных `90` SKU блокируется до
  сериализации receipt;
- после сканирования все 26 XLSX повторно совпали побайтно;
- независимая post-run сверка показала 26/26 совпадений byte size/SHA-256.

## Созданный артефакт

`pipeline/catalog_source_receipt_selected_90_v1.json`

- schema version: `1.0`;
- source files: `26`;
- source rows: `53 443`;
- eligible SKU: `90`;
- receipt SHA-256:
  `a2fe728686b6500123d08689e9c16891498a08ffb735a34fb44b5e25114dd7c6`;
- exact schema validation текущим catalog validator: PASS;
- source XLSX writes: `0`;
- real catalog PASS: `false`.

## Проверка реализации

- `137/137` тестов scanner, receipt integration, catalog validator, exact
  identity, locator transaction и size-specific passports прошли;
- `22/22` теста continuity memory v2 прошли;
- штатный continuity-validator v2.5 вернул `PASS_NO_WRITE`;
- Python syntax compile прошёл;
- SHA-256 scanner совпадает с hash, закреплённым в receipt contract;
- канонический receipt повторно принят текущим `_validate_receipt`.

## Что остаётся заблокированным

Receipt не создаёт группы и соседей. Для реального catalog PASS нужны
отдельный group manifest на тот же exact scope, полное pairwise evidence,
small-group и balance review, а также содержательный owner-review.

Для расширения с выбранных 90 SKU до всего upload-плана требуется отдельное
решение владельца о точном eligible scope и отдельное orientation evidence для
каждого non-square SKU. Типы `КИ`, `КИД`, `КТ`, `КИП` нельзя объединять
молча.
