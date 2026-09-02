# HOLSTORY Knowledge Index v1.11

Статус: Active

Дата: 2026-09-01<br>
Коррекция реализации: 2026-09-02

Управляющий manifest: HOLSTORY Project Continuity Manifest v1.17

## Назначение

Этот индекс добавляет активный группировочный блок к полному baseline Knowledge
Index v1.10. Предыдущие документы загружаются накопительно и не
перезаписываются.

## Активное ядро

### Production Rules

Загружать по порядку:

1. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.8.md`
2. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.9.md`
3. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.10.md`
4. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.11.md`

### Layout, Prompt, Product Data и SEO

Сохраняется полный активный набор Knowledge Index v1.10:

- Layout Library v1.14 и применимые Approved Category Layout;
- Glass Utility Visual Specification v1.1;
- Front Gallery-Wrap Corner Reference v1.0;
- Prompt Library Standard v1.4 → v1.5 и применимые Prompt Objects;
- Approved Product Data и Registry controls;
- SEO Standard v1.3 → v1.4 → v1.5.

### Card QA

Загружать по порядку:

1. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.4.md`
2. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.5.md`
3. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.6.md`
4. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.7.md`
5. `06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.3.md`

## Активный пакет решений

- полный пакет Knowledge Index v1.10;
- `decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`;
- `decisions/2026-09-01-grouping-rules-continuity-and-catalog-validator.md`.

Решение 01.09.2026 интегрирует, но не изменяет бизнес-смысл первичного решения
30.08.2026.

## Активные validators

- `pipeline/validate_size_specific_commercial_passports_v1.py` — один пакет
  размеров одной картины;
- `pipeline/validate_catalog_grouping_v1.py` — полный eligible catalog по
  hash-bound manifest и внешнему source-receipt schema contract; только formal
  internal consistency, без доказательства provenance;
- `pipeline/profile_size_wb_binding_applier_v1.py` — доверенное формирование
  `pipeline/catalog_source_receipt_selected_90_v1.json` только для принятой
  матрицы `15` Artwork / `90` SKU после полной проверки зарегистрированных
  upload/WB XLSX; внутри этого scope допускаются только `90/90` exact
  Seller/WB/barcode identities, любой symbol-equivalent fallback блокируется;
- `stabilization/verify_continuity_memory_v2.py` — защита активной памяти.

Ни один validator не создаёт группы, не назначает соседей и не разрешает WB
upload или Release.

## Обязательные правила группировки

Полный норматив находится в Production Rules v1.11 и Card QA v1.7. Критические
инварианты: exact Seller SKU; one type/size/orientation per group; раздельные
`КИ`/`КИД`/`КТ`/`КИП`; square/vertical/horizontal не смешиваются; один eligible
SKU ровно в одной группе; no repeated Artwork; полный pairwise review без
транзитивного моста; target `28`, max `30`; доказанная малая группа; no filler;
balance/no unjustified tails; exact source identity; отдельные WB Group, Group
Profile и Category Layout; orientation является отдельным evidence-backed
полем и не выводится из порядка сторон; local PASS не равен catalog readiness.

## Исторические материалы

Веса `40/25/15/15/5`, автоматическая группа `сборник`, старые 72 назначения и
единый визуальный стиль всех вариантов карточки не являются active rules.

## Незавершённая работа

- реальные size-specific commercial passports: `0/90`;
- реальные WB Marketplace Group и neighbor assignments не созданы;
- реальный whole-catalog manifest/trusted receipt не утверждён, действующий
  scanner pipeline не создаёт proposed receipt schema, поэтому provenance
  generation и catalog PASS не выполнены;
- отдельные схемы коммерческих паспортов `КИД`, `КТ`, `КИП` не утверждены;
- Release и WB upload остаются blocked.

## Изменения v1.11

- Управление переключено на Manifest v1.17.
- Добавлены Production Rules v1.11 и Card QA v1.7.
- Добавлена двухуровневая read-only validation boundary.
- Первичное решение 30.08.2026 связано с active Knowledge Pack без создания
  второго реестра.
