# HOLSTORY Production Rules

Version: 1.5 Working

Status: Working Candidate

Active: No

Baseline: HOLSTORY Production Rules v1.4 remains unchanged and Active

Authority: Non-active until v1.5 is completed, Approved and selected in the manifest

## Candidate Additions

This Working Candidate records only user-approved additions to the unchanged v1.4 baseline. The complete consolidated v1.5 document will be assembled after all additions are agreed.

## 00. Knowledge Management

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

## Working Changelog

### Version 1.5 Working

2026-07-25

- Added user-approved Hero rule PR-20-008.
- Added user-approved Details rule PR-20-009 with optional connector lines and Collection-dependent presentation modes.
- Added user-approved rear stretcher corner master-reference rule PR-10-004.
- Added user-approved artistic Layout variation rule PR-20-010.
- Added user-approved protective brown kraft packaging rule PR-10-005.
- Added user-approved Collection consistency and prompt-identification rule PR-30-002.
- Added user-approved closed marketplace attribute lists in PR-40-001.
- Added user-approved staged product-card output workflow PR-00-004.
- Added user-approved canvas-material and key-query rule PR-40-002.
- Active Production Rules v1.4 was not modified.
