# HOLSTORY Card QA Checklist v1.7

Статус: Approved

Активность: да, при выборе Project Continuity Manifest v1.17

Дата: 2026-09-01<br>
Коррекция реализации: 2026-09-02

Базовая цепочка: HOLSTORY Card QA Checklist v1.4, v1.5 и v1.6

## Порядок применения

Загружать Card QA Checklist v1.4, затем v1.5, v1.6 и v1.7. Версия v1.7
добавляет каталоговый QA группировки и не отменяет непротиворечащие проверки
карточек, SEO, изображений и Product Data.

## CAT-QA-001 — Source receipt и точная identity

Receipt schema остаётся внешним контрактом для catalog validator. Действующий
fail-closed scanner создал доверенный
`pipeline/catalog_source_receipt_selected_90_v1.json` только для принятой
матрицы `15` Artwork / `90` SKU после полной проверки зарегистрированных
upload/WB XLSX. Все выбранные joins должны быть exact; любой symbol-equivalent
fallback блокируется до сериализации. Сам catalog validator проверяет только
hash/schema/internal consistency receipt и не доказывает его происхождение из
XLSX.

**Блокировать реальный catalog PASS**, если trusted receipt выбранного scope
отсутствует, declared identity/SHA-256 intended source pipeline не совпадают,
receipt содержит fallback либо не содержит согласованные декларации:

- immutable bytes до разбора;
- закрытый source set и full-workbook mode;
- filename, byte size и SHA-256 каждого файла;
- exact product sheet, header row, instruction row и first data row;
- required headers и совпадение expected/actual row counts;
- текстовую сохранность Seller Article, WB Article и barcode;
- глобальную уникальность seller/WB/barcode identities;
- точное различие Seller Article и WB Article.
- отдельное orientation каждого SKU и непустую orientation evidence reference.

Symbol-equivalent fallback не заменяет exact source identity и допускается
только после exact-first проверки при уникальности обеих сторон.

## CAT-QA-002 — Полнота и однозначность membership

**Блокировать**, если:

- eligible scope manifest не совпадает с exact source receipt;
- хотя бы один eligible SKU пропущен;
- SKU входит более чем в одну WB Marketplace Group;
- manifest содержит неeligible SKU;
- один canonical Artwork повторяется внутри группы;
- group identity или полный neighbor set механически скопированы между
  размерами одной картины без отдельного подтверждённого подбора.

## CAT-QA-003 — Однородность группы и ориентация

Каждая группа обязана содержать один seller type, один точный размер/формат и
одну ориентацию.

**Блокировать** любое смешение:

- `КИ`, `КИД`, `КТ`, `КИП`;
- разных точных размеров/форматов;
- квадратных, вертикальных и горизонтальных пулов;
- `vertical` и `horizontal` внутри одной группы даже при одинаковом exact size;
- `square` для non-square размера или не-`square` для размера с равными
  сторонами.

Порядок чисел exact size не определяет `vertical`/`horizontal`. Формат `28х35`
может быть как vertical, так и horizontal при отдельном подтверждённом
orientation evidence.

## CAT-QA-004 — Вместимость и баланс

- Цель `28` учитывается как метрика, не как обязательный минимум.
- **Блокировать** группу больше `30` с учётом всех точных SKU.
- Для группы меньше `28` требуются причина, завершённый candidate review и
  подтверждение отсутствия чужих filler-сюжетов.
- Хвост по `1–2` позиции блокируется без отдельной доказанной причины и
  owner-review reference.
- Общий balance review обязателен для полного eligible scope.

## CAT-QA-005 — Попарная совместимость

Для группы из `n` участников требуется ровно `n × (n − 1) / 2` уникальных
неупорядоченных pairwise records.

Каждая пара отдельно подтверждает:

- совместимость поискового намерения;
- совместимость визуального сюжета;
- непустую evidence/review reference.

**Блокировать** пропущенную пару, дублированную пару, self-pair, ложное
подтверждение любого критерия или попытку заменить полный pairwise review
транзитивной цепочкой.

## CAT-QA-006 — Разделение сущностей и визуальная независимость

Проверить отдельные поля `wb_group_id`, `group_profile_id` и
`category_layout_id`. Ни одно не подменяет другое.

Не блокировать индивидуальный Visual Style Artwork только из-за отличия от
других вариантов одной WB-карточки. Наоборот, **блокировать** принудительное
сведение всех вариантов к одной визуальной серии. При этом коммерческая
совместимость по CAT-QA-005 остаётся обязательной.

## CAT-QA-007 — Граница результата

- PASS валидатора одного размерного пакета не является catalog PASS.
- PASS catalog validator подтверждает только формальную внутреннюю
  согласованность переданных manifest/receipt и не является catalog PASS.
- Результат обязан явно сообщать, что provenance receipt не проверен, его
  доверенное формирование ещё требуется и `real_catalog_pass_achieved=false`.
- До доверенного receipt и отдельного содержательного owner-review нельзя
  заявлять готовность группировки или разрешать WB upload/Release.

## Неактивные исторические правила

Веса `40/25/15/15/5`, автоматическая группа `сборник` и единый визуальный стиль
всех вариантов одной карточки не являются критериями приёмки.
