# HOLSTORY Production Rules

Version: 1.5

Status: Approved

Active: Yes

Baseline: HOLSTORY Production Rules v1.4 preserved unchanged in Approved history

## Назначение

Документ содержит только утвержденные производственные решения HOLSTORY.

Не является частью HMOS.

Не является корпоративным стандартом.

Не является библиотекой.

Используется для сохранения проектных решений, подтвержденных практикой.

## Статусы

- Draft
- Testing
- Approved
- Deprecated

## Жизненный цикл Production Rule

Любое правило проходит стадии:

- Draft
- Testing
- Approved
- Deprecated

Правило не считается обязательным до получения статуса Approved.

## 00. Knowledge Management

### PR-00-001

- ID: PR-00-001
- Status: Approved
- Section / Layout: Knowledge Management
- Rule:
  Новое производственное правило считается частью проекта только после:
  - утверждения;
  - добавления в Production Rules;
  - включения в следующий Knowledge Pack.
- Forbidden: Использовать правило в проекте до утверждения, добавления в Production Rules и включения в следующий Knowledge Pack.
- Reason: Правило фиксирует порядок сохранения утвержденных проектных решений и предотвращает потерю знаний при обновлении Knowledge Pack.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Project
  - Knowledge Pack
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-00-002

- ID: PR-00-002
- Status: Approved
- Section / Layout: Knowledge Management
- Rule:
  Любое новое производственное решение сначала фиксируется в Production Rules.

  Только после накопления практического опыта принимается решение:
  - оставить правило только в Production Rules;
  - перенести правило в соответствующую библиотеку;
  - включить правило в HMOS.
- Forbidden:
  Запрещено сразу изменять HMOS или библиотеку без предварительной фиксации решения в Production Rules.
- Reason:
  Production Rules является единым журналом накопления практического опыта проекта HOLSTORY.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Project
  - Libraries
  - Knowledge Pack
- Version Introduced: 1.2
- Approved date: 2026-07-10

### PR-00-003

- ID: PR-00-003
- Status: Approved
- Section / Layout: Knowledge Management
- Rule:

  Для генерации Hero действуют следующие границы ответственности:

  1. **Layout Library** является авторитетным источником назначения Layout, Composition, Visual Hierarchy, Required/Optional/Forbidden Objects и ссылок на совместимые модули.

     Layout Library не содержит формулировки prompt и не дублирует параметры Prompt Components.

  2. **Prompt Component** является утверждённой повторно используемой единицей prompt с явно установленной ответственностью.

     Prompt Component выражает только инструкцию, необходимую для этой ответственности, и не:

     - определяет Composition;
     - выбирает Layout;
     - является полным Hero Prompt;
     - становится каноническим источником реализуемого им правила.

  3. **Hero Prompt** является полной спецификацией prompt, используемой для генерации Hero.

     Hero Prompt использует:

     - утверждённое определение Hero Layout;
     - применимые утверждённые Prompt Components;
     - необходимые данные продукта и Artwork;
     - применимые Production Rules.

     Hero Prompt объединяет эти входы для генерации, но не переопределяет ответственности Layout, Prompt Components или Production Rules.

  4. **Prompt Library** управляет объектами prompt посредством их идентификации, классификации, назначения владельца, версионирования, статуса, хранения, повторного использования, тестирования и контроля жизненного цикла.

     Prompt Library не определяет Composition и не заменяет ответственность, установленную для Prompt Component или Hero Prompt.

  5. Каждый Hero Prompt и Prompt Component, управляемый как объект prompt, должен иметь владельца, версию, статус, входные данные, ожидаемый результат и ограничения применения, зафиксированные в соответствии с требованиями Prompt Library.

- Forbidden:

  - Дублировать Composition в Prompt Components.
  - Рассматривать Hero Prompt как канонический источник повторно используемых определений Layout, Prompt Components или Production Rules.
  - Рассматривать управление со стороны Prompt Library как создание Composition или параметров модулей.
  - Использовать неутверждённый Prompt Component как утверждённую зависимость.
  - Назначать одну производственную ответственность более чем одному из четырёх объектов.

- Reason:

  Устранить подтверждённый Documentation Gap в границах ответственности между Layout Library, Prompt Library, Prompt Components и Hero Prompt и предотвратить дублирование производственных обязанностей между ними.

- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:

  - Project
  - Layout Library
  - Prompt Library
  - Prompt Components
  - Hero Prompt
  - Knowledge Pack

- Version Introduced: 1.4
- Approved date: 2026-07-25

### PR-00-004

- ID: PR-00-004
- Status: Approved
- Section / Layout: Product Card Output Workflow
- Rule:
  - After the command "карточки", the result is delivered in four parts:
    - Part 1: slides 1–4;
    - Part 2: slides 5–8;
    - Part 3: slides 9–11;
    - Part 4: SEO, marketplace characteristics and a separate final key-query block.
  - Before Part 1, state the selected Design Theme, Collection and Style according to PR-30-002.
  - Each subsequent part is delivered after the user's instruction so the preceding part can be reviewed and corrected separately.
  - A request for analysis, correction or prompts does not authorize image generation.
  - Image generation is performed only after a direct instruction such as "нарисуй", "сгенерируй" or an equivalent explicit command.
- Forbidden:
  - delivering all four parts automatically when the user is reviewing them one part at a time;
  - skipping the Design Theme, Collection and Style identification;
  - generating an image in response to a request for analysis, correction or prompt text;
  - mixing SEO and marketplace characteristics into the visual-prompt parts.
- Reason: Staged delivery allows every group of slides to be reviewed before the next group and prevents unintended image generation.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Workflow
  - Prompt
  - Image Generator
  - SEO
  - Copy
- Related Rule: PR-30-002
- Version Introduced: 1.5
- Approved date: 2026-07-25

## 10. Product

### PR-10-001

- ID: PR-10-001
- Status: Approved
- Section / Layout: Product
- Rule:
  Все картины HOLSTORY показываются только с галерейной натяжкой.
- Forbidden:
  - открытый деревянный торец;
  - незакрытый холст;
  - отсутствие галерейной натяжки.
- Reason: Галерейная натяжка является обязательным визуальным признаком продукта HOLSTORY и влияет на доверие к карточке.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-10-002

- ID: PR-10-002
- Status: Approved
- Section / Layout: Product / SKU Variant Code
- Rule:

  1. Every HOLSTORY SKU must have one internal Variant Code in the format:

     ```text
     VAR-NNNN
     ```

     where `NNNN` is a zero-padded four-digit sequence.

  2. The sequence is allocated within one Product, beginning with `VAR-0001`.

  3. The controlled uniqueness key is:

     ```text
     Product ID + Variant Code
     ```

  4. Variant Code is non-semantic. Size, Color, Package Contents, Execution and other variant-forming characteristics are stored only in their existing SKU fields and are not encoded in Variant Code.

  5. Variant Code is assigned only through an authorized SKU creation event after checking all existing Variant Codes for the Product.

  6. After assignment, Variant Code does not change and is not reused within the Product.

  7. Variant Code does not replace SKU ID and does not serve as an external marketplace identifier.

- Forbidden:

  - Use a Size ID, Color ID or other reference identifier as Variant Code.
  - Encode Size, Color, Package Contents, Execution or marketplace data in Variant Code.
  - Assign the same Variant Code to more than one SKU within one Product.
  - Change or reuse an assigned Variant Code within the Product.
  - Treat Variant Code as SKU ID, Wildberries vendor code, barcode or external SKU.
  - Assign a Variant Code without an authorized SKU creation event.

- Reason:

  Provide a stable internal modification code for the mandatory `Код варианта` field while keeping corporate SKU identity and variant-forming characteristics separate and preserving Product-level uniqueness and traceability.

- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:

  - Product
  - SKU
  - Product Master Registry
  - SKU creation process

- Version Introduced: 1.3
- Approved date: 2026-07-13

### PR-10-003

- ID: PR-10-003
- Status: Approved
- Section / Layout: Product / Rear Side Construction

- Rule:
  При показе обратной стороны картины используется реалистичная конструкция серийного холста HOLSTORY:

  - подрамник из натуральной сосны;
  - аккуратные соединения под 45°;
  - металлическое крепление расположено по центру;
  - скобы равномерно расположены по периметру;
  - торцы закрыты галерейной натяжкой;
  - конструкция соответствует фактическому размеру изделия.

- Forbidden:
  - угловые клинья;
  - натяжные ключи;
  - деревянные усиливающие вставки;
  - угловые распорки;
  - раздвижная конструкция подрамника;
  - вымышленные крепления;
  - нереалистичные столярные детали.

- Reason:
  AI часто добавляет несуществующие клинья и элементы конструкции. Технические слайды должны показывать фактическое устройство товара.

- Knowledge: Required
- Owner: HOLSTORY Project

- Applies To:
  - Product
  - Materials
  - Package
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.4
- Approved date: 2026-07-25

### PR-10-004

- ID: PR-10-004
- Status: Approved
- Section / Layout: Stretcher Rear Corner Reference
- Rule:
  - Cards titled "Картина на подрамнике" and technical blocks that show product construction use one Approved master reference of the rear stretcher corner.
  - Show only the rear corner of the finished painting in the Approved three-quarter view.
  - Permitted changes are limited to:
    - image scale;
    - lighting;
    - neutral background;
    - cropping that keeps the complete required corner visible.
  - The master-reference construction must not be regenerated or reinterpreted.
  - Preserve:
    - actual product thickness of `1.7 cm`;
    - wooden-rail profile and proportions;
    - `45°` corner joint;
    - staple position and spacing;
    - canvas tension and fold;
    - position of the wooden construction elements.
  - In small cards, including "Контроль качества", show only the recognizable stretcher corner rather than attempting to fit the complete rear side of the painting.
- Forbidden:
  - replacing the stretcher with a thick wooden block;
  - changing the rail profile or thickness;
  - moving staples or changing their spacing;
  - cutaways, sections and exploded diagrams;
  - generating a new corner construction;
  - exposing wood on the front or external side surface;
  - loose, wrinkled, torn or damaged canvas.
- Reason: Reusing one Approved construction reference prevents repeated geometric errors and preserves a consistent, physically accurate product representation across the catalogue.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - Materials
  - Package
  - Support
  - Prompt
  - Image Generator
  - QA
- Related Rule: PR-10-003
- Version Introduced: 1.5
- Approved date: 2026-07-25

### PR-10-005

- ID: PR-10-005
- Status: Approved
- Section / Layout: Protective Packaging
- Rule:
  - The protective box is shown as natural brown kraft cardboard.
  - The surface is matte and the box construction is realistic for protective transport packaging.
  - The box dimensions and proportions must correspond to the actual size of the current painting.
  - The box must not appear significantly smaller or larger than the product it protects.
  - The same natural brown kraft color is used consistently for the box in Package and Support.
  - When a packaging icon represents the same box, its color treatment must remain visually consistent with the brown kraft packaging.
  - The box is protective shipping packaging, not gift packaging.
- Forbidden:
  - white decorative boxes;
  - gift boxes or gift wrapping;
  - logos;
  - labels;
  - visible adhesive tape;
  - decorative printing;
  - glossy or luxury presentation-box surfaces;
  - a box size or proportion that does not correspond to the current painting.
- Reason: The packaging image must accurately represent the real protective box and must not be confused with decorative or gift packaging.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - Package
  - Support
  - Prompt
  - Image Generator
  - QA
- Related Rules:
  - PR-20-003
  - PR-20-004
  - PR-20-006
- Version Introduced: 1.5
- Approved date: 2026-07-25

## 20. Layout

### PR-20-001

- ID: PR-20-001
- Status: Approved
- Section / Layout: Materials
- Rule:
  Layout: Materials

  Artwork: NO painting.

  Используются только:
  - реальные материалы;
  - макрофотографии;
  - Glass Utility Cards.
- Forbidden:
  - картина;
  - фрагменты картины;
  - художественный сюжет.
- Reason: Materials должен объяснять качество материалов, а не повторять изображение картины или художественный сюжет.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-20-002

- ID: PR-20-002
- Status: Approved
- Section / Layout: Size
- Rule:
  Layout: Size

  Artwork: NO painting.

  Используются только:
  - схема размеров;
  - выделение рабочего размера.
- Forbidden: Запрещено использование картины.
- Reason: Size должен быстро объяснять габариты и рабочий размер без визуального шума и без подмены схемы изображением товара.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-20-003

- ID: PR-20-003
- Status: Approved
- Section / Layout: Package
- Rule:
  Layout: Package

  Artwork: NO painting.

  Используются только:
  - реальные комплектующие;
  - реальные фотографии комплектации.
- Forbidden: Запрещено использование картины.
- Reason: Package должен подтверждать комплектацию реальными предметами, чтобы снять вопрос покупателя о составе набора.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-20-004

- ID: PR-20-004
- Status: Approved
- Section / Layout: Support
- Rule:
  Layout: Support

  Artwork: NO painting.

  Используются только:
  - Glass Utility Cards;
  - большие иконки;
  - короткие тексты.
- Forbidden: Запрещено использование картины.
- Reason: Support должен быстро передавать сервисные преимущества через утилитарные карточки, иконки и короткий текст.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-20-005

- ID: PR-20-005
- Status: Approved
- Section / Layout: Layout Classification
- Rule:
  Технические Layout не используют изображение картины.

  Художественные Layout используют картину как главный объект.
- Forbidden: Смешивать техническую и художественную роль Layout без явного назначения.
- Reason: Разделение предотвращает повтор картины в технических слайдах и сохраняет сильную визуальную роль картины в художественных Layout.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-20-006

- ID: PR-20-006
- Status: Approved
- Section / Layout: Gift

- Rule:
  Gift является художественным Layout.

  Картина сама является подарком и остаётся главным визуальным объектом слайда.

  Подарочный сценарий должен соответствовать сюжету, эмоциональному позиционированию и целевой аудитории картины.

  Банты и ленты разрешены только как вторичные декоративные элементы, если они не закрывают картину и не конкурируют с ней.

- Forbidden:
  - подарочные коробки;
  - упаковочные и открытые коробки;
  - упакованные подарки;
  - подарочные пакеты;
  - декоративная упаковка, закрывающая картину или конкурирующая с ней;
  - любой объект, становящийся главным вместо картины.

- Reason:
  Уточнить существующую художественную и коммерческую роль Gift: покупатель выбирает картину как подарок, а не подарочную упаковку.

- Knowledge: Required
- Owner: HOLSTORY Project

- Applies To:
  - Gift
  - Layout
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.4
- Approved date: 2026-07-25

### PR-20-007

- ID: PR-20-007
- Status: Approved
- Section / Layout: Support

- Rule:
  Для Layout Support используется заголовок:

  Мы всегда рядом

  Обязательные текстовые блоки:

  Надежная упаковка

  Картина защищена
  во время доставки.

  Контроль качества

  Проверяем каждую
  картину перед
  отправкой.

  Мы ценим доверие

  Стремимся,
  чтобы покупка
  радовала.

  Возник вопрос?

  Поможем подобрать
  размер, комплектацию
  и ответим на вопросы.

  Утверждённые формулировки и их смысл должны сохраняться.

- Forbidden:
  - заменять утверждённые формулировки без отдельного согласования;
  - обещать быструю доставку;
  - обещать конкретные сроки доставки;
  - делать заявления о скорости или качестве логистики Wildberries;
  - использовать неподтверждённые гарантии;
  - прямо упоминать плохие или отрицательные отзывы.

- Reason:
  Support должен снижать сомнения покупателя, показывать контроль качества и доступность помощи, не создавая неподтверждённых ожиданий относительно доставки и логистики Wildberries.

- Knowledge: Required
- Owner: HOLSTORY Project

- Applies To:
  - Support
  - Layout
  - Prompt
  - Copy
  - Image Generator
  - QA
- Version Introduced: 1.4
- Approved date: 2026-07-25

### PR-20-008

- ID: PR-20-008
- Status: Approved
- Section / Layout: Hero
- Rule:
  - The Artwork is always the largest and primary visual object on Hero.
  - The target visual dominance of the Artwork is 80–90%.
  - The Artwork must be immediately visible and must not be secondary to the Interior, text or decorative objects.
  - Primary text is positioned at the top or bottom and centered.
  - The size badge is placed next to the other information badges.
  - All badges in one group use identical width, height, corner radius, internal padding and visual style.
  - The size badge contains only the actual size of the current product.
  - Artwork colors, proportions and content remain unchanged.
  - The rule applies to all new and reworked cards.
  - Previously Approved cards do not require mandatory rework until they are opened for an update.
- Forbidden:
  - reducing the Artwork to a secondary visual role;
  - allowing the Interior, text or décor to dominate the Artwork;
  - separating the size badge from the information-badge group;
  - using differently sized badges within one group;
  - placing additional sizes or characteristics in the size badge;
  - cropping, recoloring, redrawing or distorting the Artwork.
- Reason: Hero must immediately show the product, retain the Artwork as the commercial focus and present product badges as one coherent information group.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Hero
  - Layout
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

### PR-20-009

- ID: PR-20-009
- Status: Approved
- Section / Layout: Details
- Rule:
  - Details shows real details, elements and textures from the supplied Artwork.
  - The visual form of Details is selected according to the active Collection.
  - Two presentation modes are permitted:
    - Editorial Collage: several rectangular, square, circular or mixed fragment panels arranged as a Collection-consistent Composition without connector lines.
    - Referenced Magnification: the complete Artwork or its main view is accompanied by enlarged fragments; connector lines are optional.
  - Connector lines are not mandatory.
  - When connector lines are used, each line must begin inside or at the boundary of the source area and point to the corresponding enlarged fragment.
  - One fragment panel or magnification shows one clearly identifiable Artwork detail.
  - When connector lines are omitted, the crop, arrangement and visual hierarchy must make every detail understandable without an ambiguous relationship.
  - Fragment shape, borders, spacing, typography and Composition follow the active Collection.
  - Size, gallery wrap, material and other facts already presented on Hero, Size or Materials are not repeated on Details.
  - Fragment colors, content and texture must correspond to the supplied Artwork.
- Forbidden:
  - inventing, repainting or replacing Artwork details;
  - using unrelated thematic images as if they were Artwork fragments;
  - showing an enlarged fragment that does not exist in the supplied Artwork;
  - using an approximate or incorrectly targeted connector line;
  - allowing connector lines to cross neighboring significant elements when this creates ambiguity;
  - repeating product facts already explained by another Layout.
- Reason: Details may adapt its visual Composition to the Collection while preserving factual correspondence with the Artwork and avoiding redundant product information.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Details
  - Layout
  - Collection
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

### PR-20-010

- ID: PR-20-010
- Status: Approved
- Section / Layout: Artistic Layout Variation
- Rule:
  - Artistic Layouts within one product card set must differ in purpose and Composition.
  - Gift and Closing must not use a nearly identical Interior, Artwork placement, camera angle or text Composition.
  - If Gift and Closing are visually repetitive, one of them must be replaced.
  - When Closing shows multiple rooms, the rooms must differ noticeably across several characteristics:
    - room type;
    - light or dark tonality;
    - light temperature and direction;
    - materials and textures;
    - camera angle;
    - Artwork scale;
    - furniture and decorative-object placement.
  - All rooms must still preserve the palette and overall character of the active Collection.
  - Closing must have sufficient contrast, depth and distinguishable material textures such as stone, wood, textile or plaster.
- Forbidden:
  - repeating nearly identical artistic slides;
  - presenting Gift and Closing as visual duplicates;
  - showing several nearly identical beige rooms with the same daylight and materials;
  - creating variation by changing or distorting the Artwork;
  - breaking the active Collection style in order to create difference.
- Reason: Artistic slides must demonstrate different commercial and Interior scenarios while remaining one coherent Collection.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Artistic Layouts
  - Gift
  - Closing
  - Interior
  - Collection
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

## 30. Design

### PR-30-001

- ID: PR-30-001
- Status: Approved
- Section / Layout: Design
- Rule:
  Glass Utility является обязательным стилем для:
  - Materials
  - Size
  - Package
  - Support
- Forbidden: Использовать для этих Layout стиль, который не соответствует Glass Utility.
- Reason: Единый Glass Utility стиль сохраняет узнаваемость HOLSTORY и делает технические Layout визуально согласованными.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Design
  - Layout
  - Image Generator
  - QA
- Version Introduced: 1.1
- Approved date: 2026-07-10

### PR-30-002

- ID: PR-30-002
- Status: Approved
- Section / Layout: Collection Consistency
- Rule:
  - One product card set uses one Collection.
  - All slides in the set preserve the same Design Theme, Collection and Style.
  - Layout-specific Composition may change, but the Collection identity must remain recognizable.
  - When the user assigns an existing Approved Collection, that Collection must be reused and must not be replaced by a newly invented Collection.
  - A new Collection is created only after a direct user instruction or approval.
  - Before providing card prompts, state the selected values in this order:
    - Design Theme;
    - Collection;
    - Style.
  - If one of these values is not yet Approved or known, identify it as unresolved instead of inventing it.
- Forbidden:
  - mixing several Collections within one product card set;
  - changing Collection between slide parts;
  - silently replacing an assigned Collection;
  - inventing a new Collection without direct authorization;
  - providing prompts without identifying Design Theme, Collection and Style.
- Reason: One Collection keeps the complete product card visually coherent and makes the selected design system explicit before generation.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Design
  - Collection
  - Layout
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

## 40. SEO and Marketplace Attributes

### PR-40-001

- ID: PR-40-001
- Status: Approved
- Section / Layout: Closed Marketplace Attribute Values
- Rule:
  - The structured fields "Рисунок картины", "Праздники" and "Назначение подарка" use only values from their Approved closed lists.
  - Select only values that factually correspond to the Artwork, product and intended scenario.
  - Relevant concepts, holidays and recipients that are not present in the closed lists are expressed naturally in the SEO description instead of being invented as structured-field values.
  - No synonym, grammatical variation or new value may be added to a structured field unless the Approved list is formally updated.

#### Рисунок картины

Permitted values:

- Абстракция
- Аниме
- Арт
- Архитектура
- Города и страны
- Графика
- Детский
- Еда и напитки
- Животные
- Интерьеры
- Карты
- Кино
- Коллаж
- Комиксы
- Космос
- Люди
- Морская тематика
- Музыка
- Мультфильмы и сказки
- Надпись
- Насекомые
- Натюрморт
- Пейзаж
- Подводный мир
- Портрет
- Праздники
- Птицы
- Путешествия
- Религия
- Рептилии
- Ретро
- Спорт
- Транспорт
- Фотография
- Фэнтези
- Цветы
- Растения

#### Праздники

Permitted values:

- 1 апреля
- 1 сентября
- 23 февраля
- 8 марта
- 9 мая
- Ураза-байрам
- Выпускной
- Киндер пати
- День святого Валентина
- День матери
- День рождения
- День учителя
- Именины
- Крещение
- Масленица
- Новоселье
- Новый год
- Пасха
- Просто так
- Рождение ребёнка
- Свадьба
- Юбилей

#### Назначение подарка

Permitted values:

- Бабушке
- Брату
- Дедушке
- Для ребёнка
- Другу
- Коллеге для него
- Коллеге для неё
- Любимой
- Любимому
- Маме
- Папе
- Подруге
- Преподавателю
- Сестре

#### Forbidden

- entering a value outside the Approved list into any of the three structured fields;
- inventing a close synonym or alternative spelling for a missing structured value;
- using an inaccurate permitted value only to increase search coverage;
- omitting a relevant unlisted concept from the SEO description when it is commercially useful and factually correct.
- Reason: Closed marketplace values must remain valid and consistent, while additional relevant semantics are preserved through the SEO description.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Marketplace Attributes
  - SEO
  - Copy
  - Product Card
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

### PR-40-002

- ID: PR-40-002
- Status: Approved
- Section / Layout: Canvas Material and Key Queries
- Rule:
  - In the structured field "Материал холста", the first value is "Полиэстер".
  - "Синтетический холст" is used only in the structured field "Материал основы".
  - "Синтетический холст" must not be used as a value in "Материал холста".
  - Additional material values must be factually correct and supported by Approved Product Data.
  - Key queries are delivered as a separate final block.
  - Key queries are selected individually for the actual Artwork subject and must remain factually relevant.
- Forbidden:
  - placing "Синтетический холст" in "Материал холста";
  - replacing the first "Материал холста" value "Полиэстер" with a different term;
  - mixing key queries into the SEO-description paragraph or structured-field list;
  - using generic or unrelated key queries only to expand search coverage;
  - adding an unsupported material value.
- Reason: Stable material terminology prevents field inconsistency, while a separate subject-specific query block keeps SEO output clear and relevant.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Marketplace Attributes
  - SEO
  - Copy
  - Product Data
  - QA
- Version Introduced: 1.5
- Approved date: 2026-07-25

## Changelog

### Version 1.5

2026-07-25

- Полностью сохранены все правила Production Rules v1.4.
- Добавлено PR-00-004: поэтапная выдача карточки и граница разрешения генерации.
- Добавлены PR-10-004 и PR-10-005: эталон заднего угла подрамника и защитная крафтовая коробка фактического размера.
- Добавлены PR-20-008, PR-20-009 и PR-20-010: Hero, Details и различие художественных Layout.
- Добавлено PR-30-002: единая Collection и обязательное указание Design Theme, Collection и Style.
- Добавлены PR-40-001 и PR-40-002: закрытые значения характеристик, терминология материалов и отдельный блок ключевых запросов.
- Документ собран как полная версия v1.5, утверждён и пока не выбран как Active.
### Version 1.4

2026-07-25

- добавлено PR-20-006: на слайде Gift картина является подарком;
- запрещены подарочные коробки, подарочные пакеты и упаковка, конкурирующая с картиной;
- банты и ленты разрешены только как вторичные элементы, если они не закрывают картину и не конкурируют с ней.
- добавлено PR-20-007: для Support утверждены четыре сервисных блока;
- запрещены обещания скорости и конкретных сроков доставки, не находящиеся под контролем HOLSTORY.
- добавлено PR-10-003: утверждена реалистичная конструкция обратной стороны холста;
- запрещены угловые клинья, натяжные ключи, усиливающие вставки и вымышленные крепления.
- PR-00-003 переведено из Testing в Approved без изменения содержания правила.
- добавлено PR-20-007: утверждён заголовок и четыре обязательных текстовых блока Support;
- для Support запрещены обещания скорости и сроков доставки, не зависящих от HOLSTORY.

### Testing

2026-07-13

- статус PR-10-002 изменён с Draft на Testing.

2026-07-11

- статус PR-00-003 изменён с Draft на Testing.

### Draft

2026-07-13

- записано правило PR-10-002 со статусом Draft.

2026-07-11

- записано правило PR-00-003 со статусом Draft.

### Version 1.3

2026-07-13

- PR-10-002 переведено из Testing в Approved после завершённого Retest с результатом PASS;
- содержание Rule и Forbidden не изменялось.

### Version 1.2

2026-07-10

- добавлено правило PR-00-002;
- добавлен жизненный цикл Production Rules;
- добавлены поля Owner, Applies To и Version Introduced;
- структура документа зафиксирована как постоянная.

### Version 1.1

2026-07-10

- введена система статусов;
- введен единый шаблон записи правил;
- сохранены и структурированы 8 утвержденных Production Rules;
- добавлена история изменений.
