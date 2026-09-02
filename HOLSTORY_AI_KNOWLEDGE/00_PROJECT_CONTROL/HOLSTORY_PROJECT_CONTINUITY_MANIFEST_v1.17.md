# HOLSTORY Project Continuity Manifest v1.17

Статус: Active canonical control

Дата: 2026-09-01<br>
Коррекция реализации: 2026-09-02

Базовая версия: HOLSTORY Project Continuity Manifest v1.16

## 1. Назначение и приоритет

Manifest v1.17 активирует накопительную интеграцию подтверждённых владельцем
правил группировки и соседства. Первичная бизнес-authority остаётся в
`decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`.
Интеграционное разрешение записано в
`decisions/2026-09-01-grouping-rules-continuity-and-catalog-validator.md`.

Загружать предыдущие manifest до v1.16 как полный baseline, затем v1.17 как
активную корректирующую карту. Версия v1.17 управляет только конфликтующими
положениями своего scope.

## 2. Активный порядок загрузки

1. Project Continuity Manifest v1.17.
2. Knowledge Index v1.11.
3. Production Rules v1.8, v1.9, v1.10, затем v1.11.
4. Layout Library v1.14 и применимый Approved Category Layout.
5. Glass Utility Visual Specification v1.1.
6. Front Gallery-Wrap Corner Reference v1.0, когда показан передний угол.
7. Prompt Library Standard v1.4, затем v1.5.
8. Применимые Approved Product Data, Collection Profile и Prompt Object.
9. SEO Standard v1.3, v1.4, затем v1.5.
10. Card QA Checklist v1.4, v1.5, v1.6, затем v1.7.
11. Size Layout QA Checklist v1.3.
12. Решение 30.08.2026 и read-only validators, перечисленные в разделе 4.

## 3. Активированные документы

- `00_PROJECT_CONTROL/HOLSTORY_KNOWLEDGE_INDEX_v1.11.md`
- `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.11.md`
- `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.7.md`
- root `HOLSTORY_AI_KNOWLEDGE/README_HOLSTORY_PROJECT_KNOWLEDGE.md`
- root `START_HERE.md`, `CURRENT_STATE.md` и `DATA_SOURCES.md`

Корневой `HOLSTORY_AI_KNOWLEDGE_INDEX.xlsx` сохраняется как исторически
синхронизированный индекс состава v1.10 и не является authority нового
группировочного блока. Новый реестр или второй main index не создаётся.

## 4. Два уровня read-only validation

1. `pipeline/validate_size_specific_commercial_passports_v1.py` проверяет
   пакет размеров одной картины и сохраняет узкую границу.
2. `pipeline/validate_catalog_grouping_v1.py` проверяет whole-catalog manifest
   и внешний source-receipt schema contract только на formal
   hash/schema/internal consistency, ничего не записывает и не назначает.
   Действующий fail-closed scanner создал доверенный receipt только для
   принятой матрицы `15` Artwork / `90` SKU после полной проверки
   зарегистрированных upload/WB XLSX. Для выбранных `90` SKU разрешены только
   exact joins; symbol-equivalent fallback блокируется. Это не создаёт group
   manifest и не означает реальный catalog PASS.
3. `stabilization/verify_continuity_memory_v2.py` защищает активные версии и
   критические формулировки от потери.

## 5. Обязательные каталоговые инварианты

Активны все правила Production Rules v1.11 и Card QA v1.7, включая:

- один seller type + один точный размер/формат + одна ориентация на группу;
- раздельность `КИ`/`КИД`/`КТ`/`КИП`;
- запрет смешивать square/vertical/horizontal;
- orientation как отдельное evidence-backed поле без вывода
  vertical/horizontal из порядка сторон; только equal-side требует square;
- one eligible SKU exactly one group;
- no repeated canonical Artwork;
- полное pairwise evidence без транзитивного моста;
- цель `28`, максимум `30`, доказанная причина меньшей группы;
- no filler, balance review и отсутствие необоснованных хвостов `1–2`;
- exact source identity и различие Seller Article/WB Article;
- разделение WB Marketplace Group, Group Profile и Category Layout;
- запрет считать локальный PASS готовностью каталога.

## 6. Неактивная история

Не активируются веса `40/25/15/15/5`, автоматическая группа `сборник`, старые
72 назначения и требование единого визуального стиля всех вариантов одной
WB-карточки.

## 7. Текущее состояние

Реальные группы и соседи не назначены; принятых размерных коммерческих
паспортов остаётся `0/90`. Новый catalog validator не имеет утверждённого
реального manifest/trusted receipt для catalog PASS. Предложенная receipt
schema пока не формируется действующим scanner pipeline, поэтому provenance
generation является явным следующим блокером. Release и WB upload остаются
`BLOCKED`.

## 8. Журнал изменений

- Активированы Production Rules v1.11 и Card QA v1.7.
- Активирован Knowledge Index v1.11.
- Добавлена честная двухуровневая validation boundary.
- Полный группировочный блок связан с active memory без изменения первичного
  решения владельца и без создания параллельного реестра.
