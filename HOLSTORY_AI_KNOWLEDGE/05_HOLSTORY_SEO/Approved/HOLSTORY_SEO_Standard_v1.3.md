# HOLSTORY SEO Standard

Version: 1.3

Status: Approved

Active: Yes

Baseline: HOLSTORY SEO Standard v1.0 remains unchanged and Approved

Authority: Approved companion standard for Production Rules v1.8. Active only when selected by the current Project Continuity Manifest.

## Назначение дополнений

Эти дополнения уточняют подготовку SEO, характеристик маркетплейса и ключевых запросов. Они не заменяют правила SEO Standard v1.0, не создают новые значения характеристик и не заменяют подтверждённые данные товара.

## 1. Часть 4 результата

SEO-результат формируется после согласования частей карточки 1–3 и включает:

- SEO-текст;
- характеристики маркетплейса;
- отдельный финальный блок ключевых запросов.

Источник: Production Rules v1.8, PR-00-004.

## 2. Закрытые списки характеристик

Для структурированных полей `Рисунок картины`, `Праздники` и `Назначение подарка` используются только значения из закрытых списков Production Rules v1.8, PR-40-001.

- Не добавлять в структурированные поля новые формулировки, синонимы или варианты написания.
- Подходящее значение, которого нет в закрытом списке, естественно включать в SEO-описание.
- Не подменять отсутствующее значение приблизительным значением из списка, если оно меняет смысл.

### 2.1. Рисунок картины

Допустимые значения:

Абстракция; Аниме; Арт; Архитектура; Города и страны; Графика; Детский; Еда и напитки; Животные; Интерьеры; Карты; Кино; Коллаж; Комиксы; Космос; Люди; Морская тематика; Музыка; Мультфильмы и сказки; Надпись; Насекомые; Натюрморт; Пейзаж; Подводный мир; Портрет; Праздники; Птицы; Путешествия; Религия; Рептилии; Ретро; Спорт; Транспорт; Фотография; Фэнтези; Цветы; Растения.

### 2.2. Праздники

Допустимые значения:

1 апреля; 1 сентября; 23 февраля; 8 марта; 9 мая; Ураза-байрам; Выпускной; Киндер пати; День святого Валентина; День матери; День рождения; День учителя; Именины; Крещение; Масленица; Новоселье; Новый год; Пасха; Просто так; Рождение ребёнка; Свадьба; Юбилей.

### 2.3. Назначение подарка

Допустимые значения:

Бабушке; Брату; Дедушке; Для ребёнка; Другу; Коллеге для него; Коллеге для неё; Любимой; Любимому; Маме; Папе; Подруге; Преподавателю; Сестре.

Источник: Production Rules v1.8, PR-40-001.

## 3. Материалы

- В поле `Материал холста` первым значением указывать `Полиэстер`.
- Значение `Синтетический холст` использовать только в поле `Материал основы`.
- Не использовать `Синтетический холст` в поле `Материал холста`.
- Остальные сведения о материалах добавлять только при наличии подтверждения в Approved Product Data.

Источник: Production Rules v1.8, PR-40-002.

## 4. Ключевые запросы

- Выводить ключевые запросы отдельным финальным блоком после SEO-текста и характеристик.
- Подбирать запросы по конкретному сюжету картины, товару, аудитории и сценарию покупки.
- Не добавлять общие нерелевантные запросы для расширения списка.
- Не считать запрос утверждённым только потому, что он присутствует в рабочем примере.
- Не превращать SEO-описание в перечень ключей.

Источник: Production Rules v1.8, PR-40-002; HOLSTORY SEO Standard v1.0.

## 5. Проверка перед выдачей части 4

Проверить:

- структурированные значения выбраны только из закрытых списков;
- подходящие отсутствующие значения перенесены в естественный SEO-текст;
- `Интерьеры` используется как допустимое значение, а `Интересы` не используется;
- `Полиэстер` стоит первым в поле `Материал холста`;
- `Синтетический холст` находится только в поле `Материал основы`;
- ключевые запросы вынесены в отдельный финальный блок;
- ключевые запросы соответствуют конкретному сюжету;
- сохранены все требования SEO Standard v1.0 к релевантности, естественности и подтверждённости данных.

## Контролируемые пробелы

Без отдельного согласования по-прежнему не определены:

- утверждённая общая база ключевых запросов;
- данные о частотности;
- правила выбора между похожими запросами;
- лимиты символов для полей;
- утверждённые шаблоны названий и описаний;
- правила обновления SEO после изменения требований Wildberries.

## Changelog

### Version 1.1

2026-07-25

- Добавлена структура части 4.
- Добавлены закрытые списки трёх характеристик.
- Зафиксировано правило переноса отсутствующих значений в SEO-описание.
- Добавлены правила для полей материалов.
- Добавлен отдельный финальный блок ключевых запросов.
- Approved SEO Standard v1.0 не изменён.

## 6. Approved SEO architecture

Approved: 2026-07-29

### 6.1 Exclusive product branches

Each product belongs to exactly one branch:

1. interior painting;
2. paint-by-numbers;
3. diamond mosaic;
4. modular painting / triptych.

Semantics from different branches must not be mixed.

### 6.2 Individual SEO Passport

Create a separate SEO Passport per Seller SKU containing the branch, construction,
size, orientation, number of parts, Main Category, subjects, visual style, colors,
mood, suitable rooms, recipient, occasion, confirmed materials/completeness,
primary and additional queries, prohibited queries, analytics source and update
date.

### 6.3 Source priority

1. Official Wildberries seller cabinet.
2. Matching MPSTATS and MarketGuru data.
3. One external service as a supplementary signal only.
4. Manual assumptions never replace analytics.

### 6.4 Query levels

- A — product-defining;
- B — use and purpose;
- C — subject and style;
- D — precise modifiers.

Accurate low-frequency wording may be retained when it brings a relevant buyer.

### 6.5 WB field distribution

- Name: product type, main subject and one important factual modifier.
- Characteristics: existing WB fields and valid closed values only.
- Description: natural Russian factual text with relevant semantics.
- Internal keyword block: primary, additional, low-frequency and prohibited
  queries, with date and source.

### 6.6 Prohibited mismatches

Do not use unsupported size, construction, number of parts, subject, recipient,
holiday, material, completeness, handmade/painting-technique claims, competitor
brands, artificial misspellings or keyword stuffing.

## 7. Verified standard WB characteristics

- quantity: `1`;
- base: `дерево` and `синтетический холст` where multiple values are allowed;
- feature: `с креплением`;
- canvas material: `полиэстер`;
- technique: `цифровая печать`;
- country: `Россия`.

Without factual confirmation, do not select handmade, 3D/5D, natural canvas,
cotton/linen, painting media, crystals/rhinestones or passe-partout.

## 8. WB filter model

Maintain:

1. a global union of confirmed values;
2. values visible in each WB section;
3. one exact factual value for the specific Artwork.

The confirmed global union for `Рисунок картины` contains:

абстракция; аниме; арт; архитектура; города и страны; графика; детский;
динозавры; еда и напитки; животные; интерьеры; карты; карты игральные; кино;
коллаж; комиксы; компьютерные игры; космос; люди; морская тематика; музыка;
мультфильмы и сказки; надпись; насекомые; натюрморт; пейзаж; подводный мир;
портрет; праздники; птицы; путешествия; религия; рептилии; ретро; спорт;
транспорт; фотография; фэнтези; цветы и растения; юмор.

Exact dictionaries of subjects, styles, rooms, recipients, colors, filters and
query templates remain a separate controlled stage.

## Changelog — Version 1.3

2026-07-29

- Activated the exclusive-branch model and individual SEO Passport.
- Added analytics priority, A–D query levels, field distribution, prohibited
  mismatches, verified standard characteristics and the three-level filter model.
- Preserved exact dictionaries as unfinished controlled work.
