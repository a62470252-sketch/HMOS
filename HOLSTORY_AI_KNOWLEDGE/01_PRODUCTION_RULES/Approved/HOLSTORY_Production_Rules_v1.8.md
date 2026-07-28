# HOLSTORY Production Rules

Version: 1.8

Status: Approved

Active: Yes

Baseline: HOLSTORY Production Rules v1.6 preserved unchanged in Approved history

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

### PR-10-006

- ID: PR-10-006
- Status: Approved
- Section / Layout: Product / Wildberries Seller Article
- Rule:
  1. The number of the source painting is the basis of the Wildberries seller article for the marketplace variant.
  2. The seller article uses the format:

     ```text
     КИ<Artwork Number>(<Width>х<Height>)
     ```

  3. Examples:
     - `КИ847(35х44)`;
     - `КИ1424(120х96)`.
  4. The prefix `КИ` is mandatory.
  5. The Artwork Number is taken from the controlled source-painting number.
  6. The physical size is taken from Approved Product Data for the corresponding Root Size Folder.
  7. Parentheses are mandatory, spaces are not used, and the size separator is the Cyrillic `х`.
  8. The same Artwork in different physical sizes receives different seller articles through the size suffix.
  9. An assigned seller article does not change when the SEO Group, Main Category, Category Layout or Visual Style changes.
  10. Seller Article is an external marketplace identifier and does not replace the internal non-semantic Variant Code defined by PR-10-002.
- Forbidden:
  - deriving the physical size only from image proportions, pixel dimensions or an unverified folder name;
  - omitting the `КИ` prefix or the physical-size suffix;
  - using spaces inside the seller article;
  - changing the seller article because the painting was moved to another SEO group or assigned another Visual Style;
  - treating Seller Article and Variant Code as the same field.
- Reason: A stable seller article must identify both the source painting and its physical-size marketplace variant while preserving the separate internal Variant Code model.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - SKU
  - Wildberries
  - Product Master Registry
  - SEO
  - QA
- Related Rules:
  - PR-10-002
  - PR-10-007
- Version Introduced: 1.6
- User approval date: 2026-07-26

### PR-10-007

- ID: PR-10-007
- Status: Approved
- Section / Layout: Product / Root Size Isolation
- Rule:
  - Each Root Size Folder represents a separate controlled physical-size or format context.
  - Artwork and marketplace variants from different Root Size Folders must not be mixed in one size-specific assortment operation.
  - Moving Artwork between Root Size Folders is prohibited.
  - Identically named groups in different Root Size Folders are separate size-specific card groups and are not duplicates.
  - Size, Materials, Package and protective-box data are selected only from the Approved Product Data of the corresponding Root Size Folder.
  - If a group exceeds the permitted number of variants, redistribution is allowed only within the same Root Size Folder and only after SEO and product-logic review.
- Forbidden:
  - merging identically named groups across Root Size Folders;
  - moving Artwork to another Root Size Folder to complete or reduce a card group;
  - using Size, Package or protective-box data from another physical size;
  - inferring the physical size only from source-image proportions or pixel dimensions.
- Reason: Root Size isolation prevents incorrect seller articles, sizes, packaging, technical slides and marketplace variant grouping.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - SKU
  - Wildberries
  - Product Master Registry
  - Size
  - Materials
  - Package
  - QA
- Related Rules:
  - PR-10-005
  - PR-10-006
  - PR-20-002
  - PR-20-003
- Version Introduced: 1.6
- User approval date: 2026-07-26

### PR-10-008

- ID: PR-10-008
- Status: Approved
- Section / Layout: Product / Moisture Resistance
- Rule:
  - All HOLSTORY paintings have a moisture-resistant surface.
  - The following short statements are permitted on product-card slides:
    - `Влагостойкая поверхность`;
    - `Устойчива к влаге`.
  - Moisture resistance may be used as one of the confirmed product-benefit badges when it is relevant to the selected Layout.
- Forbidden:
  - stating or implying that the painting is washable;
  - stating or implying that the painting is suitable for outdoor use;
  - stating or implying resistance to direct water exposure;
  - expanding the confirmed moisture-resistance fact into an unverified durability or care claim.
- Reason: Moisture resistance is a confirmed characteristic of all HOLSTORY paintings, but it must not be expanded into stronger unverified claims.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - Hero
  - Copy
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.7
- User approval date: 2026-07-27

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

  Надёжная упаковка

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
  - Text placement is defined by the assigned Approved Category Layout.
  - The Hero heading contains two words and immediately identifies the painting type, for example `Интерьерная картина`, `Декоративная картина`, `Современная картина` or another accurate two-word type.
  - The Hero subtitle identifies the Artwork subject, for example `Белый цветок`, `Нежные розы` or `Вечерний Париж`.
  - Emotional positioning text belongs to Atmosphere or another assigned emotional slide and is not used as the Hero subtitle.
  - The standard Hero uses three information badges.
  - Four badges are permitted only when all four remain in one row, stay readable and do not reduce the Artwork.
  - A 2 x 2 badge grid is prohibited.
  - The current product size is not shown as a Hero badge.
  - All badges in one group use identical width, height, corner radius, internal padding and visual style.
  - Badges do not overlap the Artwork.
  - A three-badge group combines:
    - one confirmed construction fact;
    - one visually evident Artwork feature;
    - one confirmed buyer benefit.
  - Badge text may vary by Artwork and Collection, but only confirmed Product Data or visually evident Artwork features may be used.
  - Artwork colors, proportions and content remain unchanged.
  - The rule applies to all new and reworked cards.
  - Previously Approved cards do not require mandatory rework until they are opened for an update.
- Forbidden:
  - reducing the Artwork to a secondary visual role;
  - allowing the Interior, text or décor to dominate the Artwork;
  - placing the current size on Hero;
  - using a 2 x 2 badge grid;
  - using more than four badges;
  - placing badges over the Artwork;
  - using differently sized badges within one group;
  - using an unconfirmed product claim;
  - cropping, recoloring, redrawing or distorting the Artwork.
- Reason: Hero must immediately show the product, explain its type and subject without overload, retain the Artwork as the commercial focus and present a compact one-row information group.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Hero
  - Layout
  - Prompt
  - Image Generator
  - QA
- Version Introduced: 1.7
- User approval date: 2026-07-27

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

### PR-20-011

- ID: PR-20-011
- Status: Approved
- Section / Layout: Category Layout Assignment
- Rule:
  - Every Artwork variant is assigned exactly one Main Category before card production:
    1. Люди;
    2. Животные;
    3. Природа;
    4. Цветы;
    5. Города и архитектура;
    6. Транспорт;
    7. Еда;
    8. Геометрия;
    9. Арт.
  - Each Main Category uses its own Category Layout master.
  - The Category Layout fixes:
    - slide roles and sequence;
    - Composition grid;
    - Artwork zones, scale logic and permitted angles;
    - text zones;
    - Details logic;
    - Materials, Size, Package and Support placement logic;
    - icon and badge roles and positions;
    - mobile and QA requirements.
  - Category Layout is assigned to the individual Artwork variant, not to the combined Wildberries card as a whole.
  - Different variants inside one combined Wildberries card may use different Category Layouts.
  - Portrait and horizontal adaptations may change geometry but must preserve the same Category Layout purpose and information structure.
- Forbidden:
  - assigning one Category Layout to all variants solely because they are combined in one Wildberries card;
  - selecting Category Layout from Visual Style, background color or Collection name instead of Main Category;
  - changing the fixed information structure without an Approved Category Layout revision;
  - omitting Main Category or Category Layout before prompt production.
- Reason: Category Layouts provide repeatable structure while allowing different subjects and visual styles to coexist inside one combined marketplace card.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Product
  - Layout
  - Prompt
  - Image Generator
  - Wildberries
  - QA
- Related Rules:
  - PR-20-005
  - PR-30-002
  - PR-30-003
- Version Introduced: 1.6
- User approval date: 2026-07-26

### PR-20-012

- ID: PR-20-012
- Status: Approved
- Section / Layout: Category Technical Sets
- Rule:
  - Technical slides are produced only through 18 controlled Category Technical Sets:
    - nine Main Categories;
    - Portrait and Horizontal versions for each Main Category.
  - Each Category Technical Set includes:
    - Size;
    - Materials;
    - Package;
    - Support;
    - any other slide explicitly classified as Technical.
  - The applicable Technical Set is selected by:

    ```text
    Main Category + Artwork Orientation
    ```

  - Composition, block placement, background, typography, text color, icons, badges, panels, Glass Utility treatment and technical-slide structure are fixed by the selected Technical Set.
  - The individual Design Theme, Collection or Visual Style of the Artwork variant does not restyle the Technical Set.
  - Only confirmed Product Data may be parameterized:
    - physical size;
    - dimensional-diagram proportions;
    - protective-box dimensions and proportions;
    - other approved size-specific facts.
  - Technical slides remain subject to the no-Artwork rules in PR-20-001 through PR-20-005.
- Forbidden:
  - generating a new technical visual system for each Artwork;
  - applying the individual Collection or Visual Style of the Artwork to Technical slides;
  - changing technical Composition, icons, badges, typography or background outside an Approved Technical Set revision;
  - using a Portrait Technical Set for Horizontal Artwork or vice versa;
  - changing factual product data to fit the Technical Set;
  - using Artwork or Artwork fragments on Technical slides.
- Reason: Eighteen controlled, parameterized Technical Sets reduce production errors while preserving category structure, orientation fit, Glass Utility consistency and correct size-specific Product Data.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Technical Slides
  - Size
  - Materials
  - Package
  - Support
  - Prompt
  - Image Generator
  - QA
- Related Rules:
  - PR-20-001
  - PR-20-002
  - PR-20-003
  - PR-20-004
  - PR-20-005
  - PR-20-011
  - PR-30-001
  - PR-30-002
- Version Introduced: 1.6
- User approval date: 2026-07-26

### PR-20-013

- ID: PR-20-013
- Status: Approved
- Section / Layout: Card Color Systems
- Rule:
  - Every complete Artwork variant set uses three coordinated color systems:
    1. Artistic Color System for Hero, Interior, Palette, Details and Gift.
    2. Emotional Color System for Atmosphere and Closing.
    3. Technical Color System for Size, Materials, Package and Support.
  - Atmosphere and Closing use the same emotional color system and form a visual pair.
  - Atmosphere and Closing differ in purpose, content and Composition, not in color-system identity.
  - The Artistic Color System follows the selected Approved Collection and Artwork.
  - The Technical Color System is fixed by the selected Category Technical Set and does not inherit the individual Collection or Visual Style.
  - The three systems must remain mutually compatible across the complete card set.
- Forbidden:
  - assigning separate unrelated colors to Atmosphere and Closing;
  - restyling Technical slides to match the individual Artwork Collection;
  - using color variation to break readability or Artwork integrity;
  - treating Atmosphere and Closing as technical slides.
- Reason: Three coordinated systems separate artistic presentation, emotional storytelling and technical information while preserving one coherent card.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Layout
  - Collection
  - Color
  - Prompt
  - Image Generator
  - QA
- Related Rules:
  - PR-20-005
  - PR-20-012
  - PR-30-001
  - PR-30-002
- Version Introduced: 1.7
- User approval date: 2026-07-27

### PR-20-014

- ID: PR-20-014
- Status: Approved
- Section / Layout: Gift / Dark Artwork Presentation
- Rule:
  - When the Artwork is dark, the Gift slide must not be entirely dark.
  - The background or other large surrounding elements use light or medium tones.
  - Warm, sufficiently bright lighting and light supporting elements preserve a celebratory gift impression.
  - Suitable light elements may include the wall, table, textile, clothing of the person holding the painting and small Collection-consistent décor.
  - The dark Artwork remains clearly separated from the background and remains the main visual object.
  - Bows and ribbons remain permitted only as small secondary decorative accents under PR-20-006.
  - The final Gift slide must clearly read as a gift scenario and must not create a funeral, memorial or mourning association.
- Forbidden:
  - a nearly black Interior surrounding a dark Artwork;
  - black clothing combined with a dark Interior and dim lighting;
  - candles as the main decorative or lighting accent;
  - a dark empty Composition that creates a mourning impression;
  - gift boxes, packaged gifts, gift bags or wrapping around the painting under PR-20-006.
- Reason: A dark Artwork requires a lighter celebratory environment so that the Gift slide communicates a desirable present rather than a mourning scenario.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Gift
  - Layout
  - Collection
  - Prompt
  - Image Generator
  - QA
- Related Rules:
  - PR-20-006
  - PR-20-010
  - PR-20-013
- Version Introduced: 1.7
- User approval date: 2026-07-27

### PR-20-015

- ID: PR-20-015
- Status: Approved
- Section / Layout: Size / Available Sizes and Seller Articles
- Rule:
  - A Size slide may show the current size together with other actually available sizes for the same Artwork.
  - Only sizes confirmed by Approved Product Data or another authorized assortment source are shown.
  - The current size is visually distinguished from the other available sizes.
  - A seller article for another size is shown only after that marketplace variant has been created and the seller article is available in the authorized Wildberries Excel file or another Approved marketplace source.
  - The exact seller article from the authorized source is used without normalization, prediction or substitution.
  - If an article is not yet known, it is omitted until marketplace confirmation.
- Forbidden:
  - inventing or predicting an article before marketplace creation;
  - deriving an article only from the Artwork number or displayed size;
  - using an internal Variant Code instead of the marketplace seller article;
  - showing a size that is not actually available;
  - presenting an unknown article as a placeholder value.
- Reason: The Size slide may help the buyer find other available sizes, but marketplace articles become authoritative only after the corresponding variants exist.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Size
  - Product
  - SKU
  - Wildberries
  - Product Master Registry
  - Prompt
  - Image Generator
  - QA
- Related Rules:
  - PR-10-002
  - PR-10-006
  - PR-10-007
  - PR-20-002
- Version Introduced: 1.7
- User approval date: 2026-07-27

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
  - One Artwork variant set uses one Collection.
  - Artistic slides in the set preserve the same Design Theme, Collection and Style.
  - Technical slides use the applicable Category Technical Set under PR-20-012 and do not inherit the individual Collection or Visual Style of the Artwork.
  - Technical slides remain structurally compatible with the complete variant set through the assigned Main Category, orientation and HOLSTORY Glass Utility system.
  - Layout-specific Composition may change, but the Collection identity must remain recognizable.
  - When the user assigns an existing Approved Collection, that Collection must be reused and must not be replaced by a newly invented Collection.
  - A new Collection is created only after a direct user instruction or approval.
  - Before providing card prompts, state the selected values in this order:
    - Design Theme;
    - Collection;
    - Style.
  - If one of these values is not yet Approved or known, identify it as unresolved instead of inventing it.
- Forbidden:
  - mixing several Collections within the Artistic slides of one Artwork variant set;
  - restyling Technical slides to imitate the individual Collection of the Artwork;
  - changing Collection between slide parts;
  - silently replacing an assigned Collection;
  - inventing a new Collection without direct authorization;
  - providing prompts without identifying Design Theme, Collection and Style.
- Reason: One Collection keeps the Artistic slides of one Artwork variant coherent, while controlled Category Technical Sets keep technical information accurate and repeatable.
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

### PR-30-003

- ID: PR-30-003
- Status: Approved
- Section / Layout: Combined Card Variant Visual Independence
- Rule:
  - The term `Artwork variant set` in PR-30-002 means the complete slide set of one selected Artwork variant, not all variants combined under one Wildberries card.
  - Artistic slides of one Artwork variant set preserve one Design Theme, Collection and Style according to PR-30-002.
  - Technical slides use one of the 18 controlled Category Technical Sets under PR-20-012 and do not inherit the individual Visual Style of the Artwork.
  - Different Artwork variants inside one combined Wildberries card are intentionally allowed to use different:
    - Design Themes;
    - Collections;
    - Visual Styles;
    - backgrounds;
    - palettes;
    - fonts;
    - text colors;
    - icon treatments;
    - badges and panels;
    - lines and separators;
    - décor;
    - lighting;
    - Interior atmosphere.
  - Visual treatment is selected for the individual Artwork and must support its subject, mood, palette and commercial positioning.
  - Visual variation does not change the fixed structure of the assigned Category Layout.
  - The Hero of each variant must remain clearly distinguishable in the combined-card variant gallery.
- Forbidden:
  - forcing all variants of one combined Wildberries card into one visual series;
  - copying the Collection or Visual Style of a neighboring variant without evaluating the selected Artwork;
  - mixing several Collections inside the slide set of one selected Artwork variant;
  - changing Artwork, Product Data or Category Layout structure to create visual difference;
  - using visual diversity as a reason to reduce readability, factual accuracy or HOLSTORY quality.
- Reason: Each painting must receive the most commercially appropriate visual treatment, while Category Layout, Product Data and QA keep production controlled.
- Knowledge: Required
- Owner: HOLSTORY Project
- Applies To:
  - Design
  - Collection
  - Layout
  - Prompt
  - Image Generator
  - Wildberries
  - QA
- Related Rules:
  - PR-20-011
  - PR-20-012
  - PR-30-002
- Version Introduced: 1.6
- User approval date: 2026-07-26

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

### Version 1.7

2026-07-27

- Полностью сохранены все правила Production Rules v1.6.
- Обновлено PR-20-008: Hero использует двухсловный тип картины, сюжетный подзаголовок, 3–4 плашки в один ряд и не содержит размерную плашку.
- Добавлено PR-10-008: влагостойкость подтверждена для всех картин без расширения до неподтверждённых заявлений о мытье, улице или прямом воздействии воды.
- Добавлено PR-20-013: утверждены художественная, эмоциональная и техническая цветовые системы карточки.
- Добавлено PR-20-014: для тёмных картин Gift оформляется светлее и не должен создавать траурное впечатление; запрет подарочных коробок сохранён.
- Добавлено PR-20-015: другие размеры и их артикулы показываются только по подтверждённым данным, а артикулы — только после появления в авторизованном файле Wildberries.
- В PR-20-007 закреплено утверждённое написание `Надёжная упаковка`.
- Версия утверждена и активирована Project Continuity Manifest v1.10 после завершения связанных документов.

### Version 1.6

2026-07-26

- Полностью сохранены все правила Production Rules v1.5.
- Добавлено PR-10-006: артикул продавца формируется из номера картины и подтверждённого физического размера.
- Добавлено PR-10-007: корневые папки размеров являются жёсткими границами и не смешиваются.
- Добавлено PR-20-011: каждой картине назначается одна из девяти основных категорий и соответствующий Category Layout.
- Добавлено PR-20-012: технические слайды создаются только через 18 Category Technical Sets — девять категорий в Portrait и Horizontal.
- Добавлено PR-30-003: варианты одной объединённой карточки Wildberries могут и должны получать индивидуальное визуальное оформление.
- Уточнена область PR-30-002: единая Collection относится к художественным слайдам одного выбранного варианта, а технические слайды используют фиксированный Category Technical Set.
- Версия утверждена; Active остаётся `No` до отдельного переключения Manifest после завершения связанных документов.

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

## Approved revision 1.8 — consolidated decisions of 2026-07-29

Status: Approved

These rules are authoritative additions to all earlier Approved records in this
document. If an earlier statement conflicts with this section, this later explicit
revision controls.

### PR-00-005 — Controlled Category Layout development and activation

- Develop one Main Category at a time.
- Develop and approve Portrait first.
- Begin Horizontal adaptation only after Portrait is approved.
- Keep each orientation in Testing until visual QA is complete and the user gives
  explicit approval.
- Approval of one category or orientation never automatically approves another.
- Manifest and Knowledge Index may activate only published Approved revisions.

### PR-10-009 — Product and marketplace identifiers

- The nine Main Categories are: Люди; Животные; Природа; Цветы; Города и
  архитектура; Транспорт; Еда; Геометрия; Арт.
- A suffix `2` identifies the second complete card, not a partial slide set.
- A Seller SKU such as `КИ847(35х44)` is distinct from a Wildberries article.
- One combined Wildberries card may contain variants using different approved
  Collections and visual styles.

### PR-20-016 — Category Technical Set selection

- Maintain 18 Category Technical Sets: nine Main Categories multiplied by
  Portrait and Horizontal orientation.
- Select the Technical Set only by Main Category and Artwork orientation.
- Collection selection does not change the Technical Set.
- A Unique Layout includes structure, composition, Artwork placement, materials,
  icons and badges; a color-only change is not a unique Layout.

### PR-20-017 — Flowers Portrait sequence

The exact sequence for `CAT-LAY-FLOWERS-001` Portrait is:

1. Hero;
2. Atmosphere;
3. Interior;
4. Palette;
5. Details;
6. Size;
7. Materials;
8. Completeness / Package;
9. Gift;
10. Closing;
11. Support.

### PR-20-018 — Three color systems

- Artistic: Hero, Interior, Palette, Details and Gift.
- Emotional: Atmosphere and Closing use one emotional system but different
  functions and compositions.
- Technical: Size, Materials, Completeness / Package and Support.
- Do not invent separate Presentation, Trust or additional Technical color zones.

### PR-20-019 — Hero

- Artwork dominance: 82–85% of the main visual field.
- Normally use four compact badges; use three when four overload the composition.
- Keep badges in one row when feasible.
- Do not place the current-size badge on Hero.
- Use a short title and subtitle with controlled factual wording.
- `Влагостойкая` is optional, not mandatory.
- Never visually merge the Artwork with the wall.

### PR-20-020 — Gift

- Show a natural receiving moment, not an advertising presentation.
- Preserve the real 35:44 ratio and realistic 35×44 scale through hands and body;
  do not use a size infographic.
- The person is secondary; a partial face is preferred. Hands and anatomy must be
  correct.
- Clothing is light and neutral, without black, dark or saturated colors, prints,
  logos or gloves.
- Use a warm premium interior without gift wrapping, protective packaging or
  connecting lines.
- For historical male figures, emphasize era, armor and weapons rather than body
  or anatomy.

### PR-20-021 — Slide functions and visual diversity

- Create an Angle Plan before generation.
- Key slides must differ by at least three parameters.
- A complete set uses at least three shot scales and two lighting scenarios.
- Do not repeat the same beige room or composition.
- Palette shows four or five compatible interior colors/material samples, not
  artist paints or product construction materials.
- Interior shows three or four distinct realistic scenarios at actual scale.
- Atmosphere is one expressive emotional scene without technical data and must not
  repeat Hero or Closing.
- Size supports two controlled modes: Exact Dimensions and Size Range. Before WB
  assigns marketplace articles, show only confirmed sizes. After assignment, add
  the correct WB article for each size. Never substitute Seller SKU for WB article.

### PR-20-022 — Closing and Support

- Closing is the final emotional slide, does not repeat USPs and does not repeat
  Gift.
- Support uses a fixed technical 2×2 structure with four meanings.
- Exact required Support corrections:
  - `Используем защитную транспортную упаковку`;
  - `Внимательно относимся к каждой картине`.
- Do not expose internal hanger-installation information.
- Do not add unconfirmed service promises.

### PR-30-004 — Artwork integrity and customer-visible text

- Russian customer-visible text must contain no accidental English, garbage
  characters, Cyrillic/Latin lookalikes, spelling errors, clipping or overlap.
- Text must match approved wording and remain readable in the mobile thumbnail.
- An image, painting, frame, panel, screen or window already inside the supplied
  Artwork remains part of the original Artwork. Do not extract, replace, enlarge,
  delete or crop the full Artwork to it.
- Do not invent an external baguette, physical frame, passe-partout, decorative
  border or glass covering.

### PR-30-005 — Final commercial QA

Approve the complete set only after checking Hero dominance, required sequence,
visual diversity, factual product data, Artwork integrity, scale and anatomy,
Russian text, mobile readability, commercial coherence and absence of repeated
rooms, compositions and claims.

### PR-40-003 — Individual SEO architecture

- Assign every product to one exclusive branch: interior painting;
  paint-by-numbers; diamond mosaic; modular painting/triptych.
- Create one SEO Passport per Seller SKU.
- Source priority: official Wildberries seller cabinet; matching MPSTATS and
  MarketGuru; one supplementary external service; never manual assumptions in
  place of analytics.
- Classify queries as A product-defining, B use/purpose, C subject/style and D
  precise modifiers.
- Keep Name, Characteristics, Description and the internal keyword block as
  separate controlled fields.
- Prohibit branch mixing, unsupported facts, competitor brands, artificial
  misspellings and keyword stuffing.
- Exact SEO dictionaries remain controlled unfinished work and are not implied by
  this revision.

### Version 1.8

2026-07-29

- Consolidated all user-approved decisions recovered in Manifest v1.12.
- Activated the Category Layout development protocol, Flowers Portrait rules,
  visual diversity, Gift, text, Artwork-integrity and final commercial QA rules.
- Activated the individual SEO Passport architecture without fabricating pending
  exact dictionaries.
