# Пакет знаний проекта HOLSTORY

Эта папка содержит действующий компактный набор корпоративных правил для
продолжения работы с HOLSTORY. README является указателем на существующие
источники, а не отдельным реестром и не заменой их содержания.

## Точка входа и порядок загрузки

Начинать нужно с действующего манифеста:

`00_PROJECT_CONTROL/HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.17.md`

Быстрый указатель действующих и исторических источников:

`00_PROJECT_CONTROL/HOLSTORY_KNOWLEDGE_INDEX_v1.11.md`

Правила загружаются накопительно и именно в указанном порядке:

1. Production Rules:
   `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.8.md` →
   `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.9.md` →
   `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.10.md` →
   `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.11.md`.
2. SEO Standard:
   `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.3.md` →
   `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.4.md` →
   `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.5.md`.
3. Card QA Checklist:
   `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.4.md` →
   `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.5.md` →
   `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.6.md` →
   `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.7.md`.

Последующая версия исправляет только конфликтующие положения предыдущих;
остальные правила базовых версий продолжают действовать.

## Другие действующие документы

- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.14.docx`
- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Category_Layout_Flowers_v1.1.docx`
- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Glass_Utility_Visual_Specification_v1.1.md`
- `03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_Library_Standard_v1.4.md`
- `03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_WF-Q01_Hero_v2.0.md`
- `06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.3.md`

Профиль коллекции загружается только для выбранной коллекции:

- `03_LIB/Approved/HOLSTORY_Collection_Profile_White_Flowers_v1.1.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Soft_Pastel_Blossoms_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Blue_Violets_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Blue_Meadow_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Red_Romance_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Scarlet_Poppies_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Summer_Meadow_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Winter_Botanicals_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Country_Botanical_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Jewel_Flowers_v1.0.md`

Для вертикальных картин категории `Цветы` точную последовательность 11 слайдов
и композицию задаёт `HOLSTORY_Category_Layout_Flowers_v1.1.docx`. Технические
текстовые правила имеют приоритет над запрещёнными элементами, которые могут
встречаться в исторических референсах. Горизонтальная спецификация цветов и
точные спецификации остальных восьми основных категорий пока не утверждены.

## Product Data

Действующие источники Product Data:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx`
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md`

Product Master Registry v1.1 управляет форматом Variant Code, распределением,
разрешением, неизменностью, запретом повторного использования и QA. Применять
Product Data можно только в пределах полномочий действующего манифеста.

## Коммерческие паспорта по размерам

Дополнение проекта от 30.08.2026 не создаёт новый реестр. Оно связывает
действующую цепочку Production Rules, SEO и QA с отдельным коммерческим
паспортом каждого точного Seller SKU. Первичная бизнес-authority сохраняется в
`decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md`, а её
накопительная интеграция — в Production Rules v1.11, Manifest v1.17,
Knowledge Index v1.11 и Card QA v1.7.

Критические правила: одна группа содержит один seller type, один точный
размер/формат и одну ориентацию; `КИ`/`КИД`/`КТ`/`КИП` и
square/vertical/horizontal не смешиваются; каждый eligible SKU входит ровно в
одну группу; Artwork не повторяется; все пары подтверждены без транзитивного
моста; цель равна `28`, максимум — `30`; меньшая группа требует доказанной
причины, no filler и balance review без необоснованных хвостов `1–2`. Поле
`Наименование картины` содержит ровно три разные правдивые поисковые
формулировки для точного Seller SKU; машинная проверка количества не заменяет
ручную проверку поискового обоснования.

Read-only validator размерного пакета
`pipeline/validate_size_specific_commercial_passports_v1.py` имеет версию
`1.6`, ограничен подтверждённой веткой стандартных интерьерных картин `КИ` и
не заявляет whole-catalog PASS. Отдельный
`pipeline/validate_catalog_grouping_v1.py` версии `1.0` проверяет полный
eligible scope по hash-bound manifest и внешнему source-receipt schema
contract, но только на formal hash/schema/internal consistency. Действующий
fail-closed scanner создал доверенный
`pipeline/catalog_source_receipt_selected_90_v1.json` только для принятой
матрицы `15` Artwork / `90` SKU после полной проверки зарегистрированных
upload/WB XLSX. В этом scope допустимы только `90/90` exact joins; любой
symbol-equivalent fallback блокируется. Receipt не является group manifest,
поэтому real catalog PASS остаётся недостигнутым. Validator ничего не назначает
и не заменяет содержательный owner-review.

Orientation exact SKU хранится как отдельное evidence-backed поле. Порядок
чисел non-square размера не определяет vertical/horizontal; только equal-side
размер обязан быть square, а non-square не может быть square.

WB Marketplace Group, Group Profile и Category Layout являются разными
identity. Индивидуальный визуальный стиль вариантов разрешён и не отменяет
коммерческую совместимость по намерению и сюжету.

Восстановленный пакет WB/MPSTATS/MarketGuru и пилот поиска от 29.08.2026
используются как равноправные датированные источники с сохранением периода,
метода, региона и объёма проверки. Они не отменяют требования фактической
релевантности и не превращают фиксированные формулы весов в утверждённое
правило. Веса `40/25/15/15/5`, автоматическая группа `сборник` и единый
визуальный стиль всех вариантов одной карточки не входят в active rules.

## Исторические версии

Предыдущие Approved-версии, Testing-файлы, Working-копии и предложения в
`90_TESTING/Not_Default_Load` сохраняются как история и по умолчанию не
загружаются. Они не могут заменить действующие накопительные цепочки выше.
