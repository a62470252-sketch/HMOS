# HOLSTORY Size Layout QA Checklist v1.2

Version: 1.3  
Status: Approved  
Date: 2026-07-27  
Scope: Size Layout only  
Authority: Required Approved QA Reference for Size Layout.

## 1. Purpose

Определить обязательную проверку Size Layout на основании Approved Production Rules, Approved Layout Library и подтверждённых данных товара.

Чек-лист не создаёт новые Production Rules, параметры Layout или значения Glass Utility.

## 2. Approved Sources

- HOLSTORY Production Rules v1.8:
  - PR-20-002;
  - PR-20-005;
  - PR-20-012;
  - PR-20-015;
  - PR-30-001.
- HOLSTORY Layout Library v1.14:
  - LAY-SIZE-001.
- HOLSTORY Category Layout «Цветы» v1.0:
  - CAT-LAY-FLOWERS-001;
  - TECH-FLOWERS-P-001.
- Approved Product Data или другой утверждённый источник размеров товара.
- Авторизованный Excel Wildberries или другой Approved marketplace source, если на слайде показываются артикулы других размеров.

## 3. Mandatory Inputs

- Layout ID.
- Layout Version.
- Category Layout ID и Category Technical Set ID, если используется точная категория.
- Product ID.
- Утверждённый источник размеров товара.
- Width.
- Height.
- Unit.
- Список фактически доступных размеров, если показывается размерный ряд.
- Подтверждённые артикулы других размеров, если они уже созданы в магазине и показываются на слайде.
- Rendered output.
- Ссылки на применимые Production Rules.
- Ссылка на Approved Glass Utility Visual Specification, если такая спецификация существует.

## 4. Required Checks

| ID | Check | Requirement Source | Mandatory Evidence |
| --- | --- | --- | --- |
| QA-SIZE-01 | Указаны Layout ID и Layout Version. | Layout Object Model | Layout definition |
| QA-SIZE-02 | Используется LAY-SIZE-001 или точная Approved Size-композиция назначенного Category Technical Set. | Layout Library v1.14 | Layout definition |
| QA-SIZE-03 | Указаны Product ID и утверждённый источник размеров. | Product data responsibility | Approved Product Data |
| QA-SIZE-04 | Width, Height и Unit совпадают с утверждённым источником. | Product data responsibility | Сравнение источника и слайда |
| QA-SIZE-05 | Размеры не округлены и не изменены без документированного преобразования. | Data integrity | Сравнение источника и слайда |
| QA-SIZE-06 | Слайд имеет вертикальный формат 3:4. | LAY-SIZE-001 | Rendered output |
| QA-SIZE-07 | Для базовой LAY-SIZE-001 Width расположен над центральной размерной схемой; для точного Category Technical Set применяется его Approved-композиция. | LAY-SIZE-001; Category Technical Set | Rendered output |
| QA-SIZE-08 | Для базовой LAY-SIZE-001 Height расположен сбоку от центральной размерной схемы; для точного Category Technical Set применяется его Approved-композиция. | LAY-SIZE-001; Category Technical Set | Rendered output |
| QA-SIZE-09 | Каждая размерная схема или силуэт соответствует фактической пропорции Width:Height. | LAY-SIZE-001; Category Technical Set | Схема и подтверждённые размеры |
| QA-SIZE-10 | Рабочий размер Width × Height Unit визуально выделен. | PR-20-002; LAY-SIZE-001 | Rendered output |
| QA-SIZE-11 | Присутствуют размерная схема, Width, Height, рабочий размер и размерные линии или эквивалентные направляющие. | LAY-SIZE-001 | Rendered output |
| QA-SIZE-12 | Artwork, Painting, Artwork fragment и Product photograph отсутствуют. | PR-20-002; PR-20-005; LAY-SIZE-001 | Visual inspection |
| QA-SIZE-13 | Interior, Material photograph, Package components и Decorative objects отсутствуют. | LAY-SIZE-001 | Visual inspection |
| QA-SIZE-14 | Неподтверждённое сравнение масштаба отсутствует. | LAY-SIZE-001 | Visual inspection |
| QA-SIZE-15 | Compatible Modules и Prompt Components содержат Approved ID или явное значение None. | Layout Object Model; LAY-SIZE-001 | Layout definition |
| QA-SIZE-16 | Указаны PR-20-002, PR-20-005 и PR-30-001. | LAY-SIZE-001 | Production Rules field |
| QA-SIZE-17 | Результат ограничен проверенной версией Size Layout и не переносится на другие Slide Types. | Scope control | QA result |
| QA-SIZE-18 | Если показаны другие размеры, каждый из них фактически доступен для той же картины. | PR-20-015 | Approved assortment source |
| QA-SIZE-19 | Текущий размер визуально отличается от остальных доступных размеров. | PR-20-015 | Rendered output |
| QA-SIZE-20 | Артикул другого размера показан только после создания соответствующего варианта в магазине. | PR-20-015 | Authorized Wildberries source |
| QA-SIZE-21 | Каждый показанный артикул полностью совпадает с авторизованным Excel Wildberries и не нормализован. | PR-20-015 | Excel-to-slide comparison |
| QA-SIZE-22 | Неизвестный артикул отсутствует; placeholder, внутренний Variant Code и предсказанный артикул не используются. | PR-20-015 | Visual inspection; data comparison |
| QA-SIZE-23 | Для CAT-LAY-FLOWERS-001 Portrait используется TECH-FLOWERS-P-001: четыре размерные карточки в один ряд. | Category Layout «Цветы» v1.0 | Rendered output |
| QA-SIZE-24 | В TECH-FLOWERS-P-001 силуэты соответствуют пропорциям размеров, а Artwork и Artwork fragments отсутствуют. | Category Layout «Цветы» v1.0; PR-20-002 | Rendered output |

## 5. Glass Utility Dependency

PR-30-001 требует использовать Glass Utility для Size Layout.

Если существует применимая Approved Glass Utility Visual Specification:

- она должна быть указана;
- соответствие проверяется по её утверждённым значениям.

Если применимая Approved Glass Utility Visual Specification отсутствует:

```text
Result: Blocked
Reason: отсутствует обязательная Approved-зависимость для объективной проверки Glass Utility.
```

Чек-лист не устанавливает самостоятельно:

- числовой safe margin;
- параметры grid и gutter;
- интервалы;
- параметры Glass Surface;
- числовые нормы контраста.

## 6. Result Semantics

- Pass: все обязательные проверки выполнены и обязательные Approved-зависимости доступны.
- Rework: обнаружено исправимое несоответствие.
- Blocked: отсутствует утверждённый источник данных или обязательная Approved-зависимость.

Результат проверки не изменяет статус Layout, Production Rule или другого документа.

## 7. Evidence Boundary

Чек-лист:

- определяет, что требуется проверить;
- определяет минимальные доказательства;
- не хранит результат конкретного исполнения;
- не утверждает конкретный Size Layout автоматически.

Отдельный QA Report:

- фиксирует один результат проверки;
- указывает версию чек-листа;
- указывает проверенную версию Layout;
- не изменяет настоящий чек-лист.

## 8. Explicit Exclusions

Настоящий документ не определяет:

- Product Passport data;
- конкретные размеры товара;
- Layout Composition;
- значения Glass Utility;
- обязательный renderer;
- требования к другим Slide Types;
- решение об утверждении Layout.

## 9. Superseded Testing Material

`HOLSTORY Size Layout QA Checklist v0.1` сохраняется в Testing без изменений как исторический документ.

Его внутренние статусы, кандидатный допуск `≤ 1%`, требования двух рендеров, SHA-256 и конкретного renderer не переносятся в настоящий Approved-чек-лист.

## 10. Version History

| Version | Status | Change |
| --- | --- | --- |
| 1.2 | Approved | Added Category Technical Set branching, the exact TECH-FLOWERS-P-001 Portrait size row, actual available-size checks and marketplace-confirmed seller-article checks. |
| 1.1 | Approved | Source references updated to Production Rules v1.5 and Layout Library v1.11; QA requirements unchanged. |
| 1.0 | Approved | Создан непротиворечивый Approved-чек-лист на основании Production Rules v1.4 и Layout Library v1.1; неподтверждённые значения Glass Utility исключены. |

## 11. Approved identifier and mode checks — revision 1.3

Date: 2026-07-29

- Determine whether the Layout uses Exact Dimensions or Size Range mode.
- Before Wildberries assigns marketplace articles, show confirmed sizes only.
- After assignment, show the correct confirmed WB article for each size.
- Never use Seller SKU as though it were the WB article.
- Preserve real product proportions and readable mobile text.
- Do not infer unavailable sizes or marketplace articles.

## 12. Version History addition

| Version | Status | Change |
| --- | --- | --- |
| 1.3 | Approved | Added Exact Dimensions / Size Range modes and the Seller SKU versus WB article control. |
