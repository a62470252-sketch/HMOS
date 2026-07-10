# HOLSTORY Production Rules

Version: 1.2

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
