# Решение: доверенная квитанция источников для выбранных 90 SKU

Статус: `USER_CONFIRMED`<br>
Дата решения: 2026-09-02

## Основание

Владелец прямо разрешил расширить только действующий fail-closed workbook
scanner `pipeline/profile_size_wb_binding_applier_v1.py`, чтобы он мог
сформировать source receipt точной схемы, принимаемой read-only каталоговым
валидатором. Разрешение не включает назначение групп, соседей, SEO,
характеристик, паспортов, Release или WB upload.

Настоящее решение не изменяет бизнес-правила решений от 30.08.2026 и
01.09.2026. Оно заменяет только прежний фактический статус, согласно которому
действующий scanner ещё не умел формировать proposed receipt schema.

## Реализованная граница

В существующий scanner добавлен отдельный режим
`--catalog-source-receipt-selected-90`. Он:

1. принимает только два уже зарегистрированных закрытых каталога источников;
2. проверяет неизменную цепочку индексов v3 → v2 → v1;
3. захватывает все XLSX как immutable bytes до разбора;
4. читает все 16 upload-книг и 10 поздних WB-книг тем же существующим
   `_scan_workbook_identity_records`, но для receipt только в
   full-workbook режиме;
5. проверяет exact sheet/header/instruction/first-data rows, точные
   per-file/global row counts, filename, byte size и SHA-256;
6. сохраняет Seller Article, WB Article и barcode как текстовые identity,
   проверяет глобальные дубли и incomplete WB pairs до фильтрации scope;
7. для общего сопоставления полного upload/WB scope сохраняет прежний
   exact-first join и уникальный symbol-equivalent fallback без переписывания
   исходной identity, но канонический receipt выбранных `90` SKU требует
   строго `90/90` exact и блокируется при любом fallback;
8. повторно читает исходные файлы после сканирования и блокируется при любом
   изменении file set или bytes;
9. создаёт только канонический path-free receipt и никогда не перезаписывает
   отличающиеся существующие bytes.

## Точный scope receipt

Receipt относится только к уже принятой матрице
`pipeline/selected_15_format_size_wb_matrix_v1.0.json`:

- 15 Artwork;
- 90 точных Seller SKU;
- seller type `КИ`;
- шесть точных размеров на Artwork;
- orientation `vertical` взята только из отдельного pinned поля
  `confirmed_formats` матрицы с точной evidence-ссылкой на каждый Artwork.

Порядок сторон размера не используется для выбора vertical/horizontal.
Равенство сторон используется только как fail-closed проверка square против
non-square.

## Реальный результат

Создан
`pipeline/catalog_source_receipt_selected_90_v1.json` со схемой `1.0`.
Receipt содержит 26 файлов, 53 443 проверенные строки источников и 90
eligible SKU. Все 90 SKU имеют полные Seller/WB/barcode identity; текущий
зарегистрированный индекс подтверждает 90 exact joins и ноль fallback для
этого выбранного scope. Fail-closed builder дополнительно проверяет для каждой
позиции `match_method = EXACT` и совпадение исходного Seller Article с целевым
до сериализации receipt.

После формирования все 26 source-файлов повторно совпали с захваченными
bytes; отдельная post-run проверка дала 0 расхождений byte size/SHA-256.
Исходные XLSX не изменялись и не пересохранялись.

## Честная граница результата

Receipt является доверенным артефактом фактически выполненного scanner
pipeline для выбранных 90 SKU. Сам generic catalog validator по-прежнему не
запускает scanner и не может отличить этот артефакт от произвольно переданного
объекта только по утверждениям внутри объекта; он проверяет schema/hash/internal
consistency.

Полные 26 055 upload-позиций не объявлены единым eligible grouping scope.
Зарегистрированные источники доказывают их существование и identity, но не
дают отдельного orientation evidence для каждого non-square SKU и не решают,
какие frozen/photo-missing/other-type позиции сейчас входят в группировку.
`КИ`, `КИД`, `КТ` и другие ветки не смешиваются.

Реальные группы и соседи не созданы. Для catalog PASS всё ещё отсутствуют
group manifest, complete pairwise evidence, small-group/balance records и
содержательный owner-review. Поэтому `real_catalog_pass_achieved=false`, а
Release и WB upload остаются `BLOCKED`.
