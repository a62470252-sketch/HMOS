# HOLSTORY Production Rules

Version: 1.4

Status: Active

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

## Changelog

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
