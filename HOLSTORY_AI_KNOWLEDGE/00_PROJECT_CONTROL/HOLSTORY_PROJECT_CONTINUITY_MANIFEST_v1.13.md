# HOLSTORY Project Continuity Manifest v1.13

Status: Active canonical control

Date: 2026-07-29

Scope: Continued HOLSTORY/HMOS card production after recovery of the Codex task
`Проверить доступ к чату`.

## Purpose

This manifest preserves:

- the canonical loading order from Manifest v1.13;
- user-approved decisions recovered from 484 turns of the previous task;
- user-approved decisions made during the recovery task on 2026-07-29;
- known differences between current Approved documents and the latest user decisions;
- unfinished work and the exact point from which work must continue.

This version activates the reconciled canonical revisions listed below. The
decisions recovered in v1.12 are now distributed into their owning Production,
Layout, Prompt, SEO and QA documents.

- use only the active versions in the loading order below;
- retain replaced versions as historical evidence;
- do not treat unfinished exact Category Layouts or SEO dictionaries as Approved;
- when wording conflicts, the later explicit Approved revision controls.

Knowledge Index v1.8 points to this Manifest and is active.

## Recovery evidence

The previous task was recovered from its complete local Codex journal.

- recovered user turns: `484`;
- content messages: `1,497`;
- copied attachments: `154 of 154`;
- JSON parse errors: `0`;
- original journal size: `4,317,784,050` bytes;
- source and recovery SHA-256 match:
  `CF1DB89AF5AAAE6D732BA29A513DDBD8C9A83DA3DCF882AC01D0A1A0169CEA3D`.

Primary recovery sources, relative to the workspace root:

- `RECOVERY_Проверить_доступ_к_чату/CODEX_HANDOFF.md`;
- `RECOVERY_Проверить_доступ_к_чату/extracted/user_assistant_turns.md`;
- `RECOVERY_Проверить_доступ_к_чату/extracted/messages.jsonl`;
- `RECOVERY_Проверить_доступ_к_чату/local_session/rollout-full-original.jsonl`.

Decision registry:

- `outputs/019faa63-6c8d-7ce2-89b6-1a0df42da2af/HOLSTORY_HMOS_Реестр_решений_2026-07-29.xlsx`.

For a disputed wording, use the exact chronology. A short summary never cancels a
later explicit user correction.

## Canonical default loading order

### 1. Production Rules

Load:

`01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.8.md`

Use only records whose internal status is `Approved`.

Production Rules remains the canonical published location for new production
rules. Revision 1.8 contains the reconciled approved production content.

### 2. Layout Library

Load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.14.docx`

For Main Category `Цветы` with Portrait orientation, additionally load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Category_Layout_Flowers_v1.1.docx`

This document is the exact Approved authority for:

- `CAT-LAY-FLOWERS-001` Portrait;
- `TECH-FLOWERS-P-001`.

It does not approve Flowers Horizontal or another Main Category.

### 3. Glass Utility Visual Specification

Load for Materials, Size, Package and Support:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Glass_Utility_Visual_Specification_v1.1.md`

### 4. Collection Profile

Load one Approved Collection Profile for the artistic slides of the current
painting variant.

For White Flowers load:

`03_LIB/Approved/HOLSTORY_Collection_Profile_White_Flowers_v1.1.md`

For another approved Collection, use the current Approved profile listed in
Knowledge Index v1.8.

Different variants inside one combined marketplace card may use different
Collections. Technical slides are selected by Main Category and Artwork
Orientation, not by the Collection of the variant.

### 5. Prompt Library and Prompt Objects

Load:

`03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_Library_Standard_v1.4.md`

For White Flowers Portrait Hero also load:

`03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_WF-Q01_Hero_v2.0.md`

A Prompt Object is an executable specification. It does not override Production
Rules, Category Layout, Product Data or Collection Profile.

### 6. Start Context cumulative modules

Load in this order:

1. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_0.docx`
2. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_2_Final.docx`
3. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_3_Final.docx`
4. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_4_Final.docx`
5. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_0_Final.docx`
6. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_1_Final.docx`

These files remain cumulative historical operational memory. Do not rewrite them
retroactively.

### 7. Approved operational standards and QA

Load when the corresponding work is performed:

- SEO: `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.3.md`;
- Card QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.4.md`;
- Size QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.3.md`.

### 8. Product Data on demand

Load when verified product facts, identifiers, Passport data, SKU data or Variant
Codes are required:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`;
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx`;
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md`.

Use only confirmed product facts.

## Governance decisions

The following process is user-approved:

1. Production Rules is the canonical published source for new production rules.
2. Old Start Context modules remain historical memory and are not rewritten
   retroactively.
3. Manifest and Knowledge Index versions are switched only after the related
   changes are approved.
4. `Approved` and `Testing` status must not be changed without factual approval.
5. Before approving a revision, show:
   - what already exists;
   - what is proposed;
   - what remains unchanged;
   - what conflicts with a later decision.
6. When a summary conflicts with exact chronology, the latest explicit user
   decision controls the next revision.
7. Do not apply a decision approved for one Category, orientation, Collection or
   slide to another scope automatically.
8. Preserve earlier versions for traceability.

## Approved production model

### Main Categories

Nine Main Categories are registered:

1. Люди;
2. Животные;
3. Природа;
4. Цветы;
5. Города и архитектура;
6. Транспорт;
7. Еда;
8. Геометрия;
9. Арт.

Each Main Category has its own Category Layout. A unique Layout is not merely a
different color. It covers:

- slide functions and sequence;
- composition;
- Artwork position and scale;
- text zones;
- materials presentation;
- badges;
- icons;
- decorative system;
- overall visual language.

Subgroups inherit the Main Category Layout unless an exact separately approved
specification states otherwise.

### Category Layout development order

Approved on 2026-07-29:

1. develop one Main Category at a time;
2. first develop and visually verify Portrait;
3. then create a separate Horizontal adaptation;
4. preserve the required functions of the 11-slide system;
5. adapt composition, Artwork position and visual language to the Category;
6. keep every new Layout in `Testing` until visual QA and explicit approval;
7. approval of one Layout does not approve another Category or orientation.

Exact Flowers Horizontal and the other eight Main Category Layout specifications
remain development work; they are not yet Approved specifications.

### Artistic and technical separation

Artistic slides are adapted to the Artwork and Collection.

Technical slides use only the controlled technical system:

- `9 Main Categories × Portrait/Horizontal = 18 technical sets`.

The technical set is selected by:

`Main Category + Artwork Orientation`

Size, Materials, Completeness/Package and Support are not redesigned for the mood
of each Artwork. A Collection or Visual Style does not change the technical set.

### Combined marketplace cards

Variants in one combined marketplace card may use different Collections and
visual styles when appropriate to each Artwork. They must not look like one
mechanically repeated beige series.

Technical names with suffix `2` identify the second complete card of the group,
not a minor color variation.

Seller SKU is based on the painting number and size, for example:

`КИ847(35х44)`

## Approved Flowers Portrait sequence

The approved Flowers Portrait sequence contains 11 functions:

1. Hero;
2. Atmosphere;
3. Interior;
4. Palette;
5. Details;
6. Size;
7. Materials;
8. Completeness/Package;
9. Gift;
10. Closing;
11. Support.

Managed sequence changes may be proposed for commercial effectiveness, but every
required function must remain present and the whole set must pass final commercial
QA. A changed sequence requires explicit scoped approval.

## Approved color systems

One card uses three controlled color systems:

1. artistic;
2. emotional;
3. technical.

For the approved Flowers Portrait model:

- artistic: Hero, Interior, Palette, Details and Gift;
- emotional: Atmosphere and Closing;
- technical: Size, Materials, Completeness/Package and Support.

Atmosphere and Closing use one emotional color system and form a visual pair.
They differ in task and composition, not by introducing an unrelated fourth
palette.

Artwork colors are not recolored.

## Hero decisions

Approved Hero priorities:

- Artwork must dominate;
- target visual dominance: approximately `82–85%`;
- use four compact badges when they fit without reducing the Artwork;
- reduce to three badges when four create overload;
- badges remain in one controlled row when possible;
- do not use the current size as a Hero badge;
- show size on the technical Size slide;
- title and subtitle are short and subordinate to the Artwork;
- use only a controlled, factually supported badge vocabulary;
- `Влагостойкая` is not a mandatory Hero badge;
- reduce badges when they consume too much space;
- Artwork must not merge visually with the wall;
- unsupported promises and characteristics are prohibited.

## Gift Slide Standard

### Purpose

Gift shows a natural moment in which a person has received and is holding the
painting as a gift.

Do not create:

- an advertising presentation pose;
- a staged demonstration of a large canvas;
- a poster-like oversized product.

### Real scale

The base demonstrated product is a Portrait painting of `35 × 44 cm`.

Scale must be communicated by the person, hands and environment. Do not display
size numerals or size infographics on Gift.

The painting:

- keeps the real `35:44` proportion;
- remains taller than wide;
- appears approximately from hip-bone level toward shoulder level;
- fits naturally between two adult hands;
- remains close to the body;
- must not look like `50×70`, `60×80`, `70×100` or larger;
- must not be stretched into a square or wider format.

### Person and hands

- the person is secondary;
- Artwork remains the main object;
- show hands, forearms, shoulders and only a partial face when needed;
- do not make the person a portrait subject;
- use two natural supporting hands;
- fingers and anatomy must be correct;
- hands hold the side edges naturally;
- elbows are slightly bent;
- do not hide the face with the painting;
- do not hold it above the head or far in front of the body;
- do not use gloves.

### Clothing

Use only light, plain, neutral natural clothing:

- white;
- ivory/milky;
- cream;
- light beige;
- natural linen;
- light sand.

Do not use:

- black or dark sleeves;
- graphite or dark blue clothing;
- saturated colors;
- prints;
- logos;
- contrast patterns.

### Environment

The Gift scene is warm, calm and premium. Natural materials, wood, stone and soft
light may be used. The interior must not compete with the Artwork.

Do not show:

- a gift box;
- protective packaging;
- a branded package;
- unnecessary connecting lines.

### Historical male figures

For warriors, gladiators, antique heroes or figures with an open torso:

- emphasize history, era, armor, weapons, ornaments and artistic value;
- do not emphasize anatomy, muscles or the body.

### Prompt direction

Gift prompts use natural-holding language and real human scale.

Remove wording such as:

- `presenting the painting`;
- `large canvas`;
- `gallery size`;
- `poster`;
- `oversized artwork`.

Prefer wording such as:

- `naturally holding the painting`;
- `real human scale`;
- `received as a gift`;
- `35×44 cm interior canvas`.

Production prompts are written in English. Prompt execution may proceed without a
separate approval for every next prompt, but each generated visual still requires
QA.

## Visual Diversity Matrix

Approved in recovered turn 462:

1. Prepare a short `Angle Plan` before generating the full artistic set.
2. For Hero, Interior, Atmosphere, Gift and Closing define:
   - camera angle;
   - Artwork position;
   - shot scale;
   - lighting;
   - room type and materials;
   - free text zone.
3. Between any two key artistic slides, at least three of those parameters must
   differ.
4. Use at least three shot scales across the artistic set:
   - close;
   - medium;
   - wide.
5. Use at least two compatible lighting scenarios.
6. Do not repeat one beige room with the same console, vase and plant.
7. Atmosphere sells feeling and may use a stronger perspective.
8. Closing completes the story with more air and a premium final presentation.
9. Do not assign one permanent camera position to every slide type; that would
   create another mechanical template.
10. QA evaluates diversity of the complete set, not only isolated slides.

The rejected proposal to add separate `Presentation / Technical / Trust` color
zones must not be restored. The approved artistic/emotional/technical systems
remain.

## Universal slide-function decisions

### Palette

Palette answers:

> Which interior colors and materials work with this Artwork?

It uses 4–5 large realistic compatible samples such as wood, stone, metal, glass,
plaster, textile or a solid color. It is not a list of paints used by an artist.
Samples must relate to the actual Artwork palette and must not be presented as
materials of the product itself.

### Interior

Interior shows 3–4 realistic placement scenarios as defined by the exact Category
Layout. Rooms differ materially in purpose, architecture, surfaces, furniture,
lighting, Artwork position and camera. Artwork scale remains plausible.

### Atmosphere

Atmosphere sells emotion, not technical characteristics. It uses one expressive
scene, keeps Artwork dominant and may use emotional light or perspective. It must
not repeat Hero or Closing.

### Size

Two modes are approved:

- `Exact Dimensions` — dimensions of the current product;
- `Size Range` — only sizes in which the specific Artwork is factually available.

Before marketplace upload, Size Range shows available sizes without WB article
numbers.

After WB article numbers are assigned, update the Size slide and connect every
available size to its WB article number.

Do not use Seller SKU from Excel as though it were a marketplace-assigned WB
article number.

## Closing and Support decisions

### Closing

Closing:

- completes the story;
- does not repeat earlier technical claims or USP blocks;
- uses a short approved heading/subheading or a new short phrase after QA;
- has more air and a premium final presentation;
- remains compositionally different from Atmosphere and Gift.

### Support

Support remains a controlled technical slide:

- fixed heading;
- `2×2` grid;
- four equal cards;
- packaging;
- quality control;
- trust/care;
- buyer assistance.

Support uses only controlled variants attached to the Category Technical Set. The
generator does not invent arbitrary claims.

Approved corrections:

- replace `Защитная коробка соответствует размеру картины` with
  `Используем защитную транспортную упаковку`;
- replace `Картина подготовлена к размещению` with
  `Внимательно относимся к каждой картине`;
- do not expose internal information about the buyer installing the hanger.

Do not promise:

- delivery times;
- guaranteed absence of damage;
- 24-hour support;
- free return/exchange without confirmed terms.

## Artwork integrity and text QA

### Russian customer-visible text

Every customer-visible text block receives final QA:

- Russian language;
- no accidental English text;
- no meaningless characters;
- no Cyrillic/Latin lookalike substitution;
- correct spelling, punctuation and grammar;
- complete readable words;
- no clipping or overlap;
- consistent badge padding;
- readable in the mobile thumbnail;
- exact match to the approved wording.

Allowed exceptions include HOLSTORY, registered brand names, SKUs, approved
technical designations and measurement units.

### Artwork inside Artwork

A painting, frame, poster, panel, window, screen or image-within-image that already
exists inside the supplied Artwork is part of the original composition.

Do not:

- extract it as a separate product;
- replace it;
- enlarge it as though it were the complete Artwork;
- crop the full Artwork to its boundary;
- delete or repaint it.

Details may show it only as a real contextual fragment of the supplied Artwork.

### External decorative frame

The HOLSTORY product is shown on a wooden stretcher with gallery wrap and without
an invented external decorative frame.

Do not add an unconfirmed:

- baguette;
- external wooden or metal frame;
- passe-partout;
- decorative external border;
- glass covering.

A frame drawn inside the Artwork remains part of the Artwork. The prohibition
applies to a fictional physical frame around the sold product.

## Final commercial QA

Before approving a complete card set, evaluate:

- Hero dominance and badge load;
- presence and logic of required slide functions;
- sequence effectiveness;
- visual diversity;
- factual product accuracy;
- Artwork integrity;
- correct scale and anatomy;
- Russian text accuracy;
- mobile readability;
- commercial coherence of the complete story;
- lack of repeated rooms, compositions and claims.

QA covers the whole set, not only individual attractive slides.

## Approved SEO architecture

Approved on 2026-07-29.

### Product branches

Every product belongs to only one main branch:

1. interior painting;
2. paint-by-numbers;
3. diamond mosaic;
4. modular painting/triptych.

Do not mix the semantics of different branches.

### Individual SEO Passport

SEO is created per Seller SKU, not for the entire folder or WB group. Every
variant receives its own:

- product branch;
- construction and size;
- orientation;
- number of parts;
- Main Category;
- primary and secondary subjects;
- visual style;
- colors;
- mood;
- suitable rooms;
- recipient;
- holiday/occasion;
- confirmed materials and completeness;
- primary and additional search queries;
- prohibited queries;
- analytics source and update date.

### Source priority

1. official Wildberries seller cabinet;
2. matching MPSTATS and MarketGuru data;
3. one external service only as a supplementary signal;
4. manual assumptions never replace analytics.

### Query levels

- A — product-defining;
- B — use and purpose;
- C — subject and style;
- D — precise modifiers.

Low-frequency wording may remain when it accurately describes the Artwork and
brings a more relevant buyer.

### WB field distribution

- Name: product type, main subject and one important factual modifier;
- Characteristics: only existing WB fields and valid closed values;
- Description: natural Russian text with factual product information and relevant
  semantics;
- Internal keyword block: primary, additional, low-frequency and prohibited
  queries with date and source.

Do not turn Name or Description into a repeated keyword list.

### Prohibited SEO mismatches

Do not use:

- `большая картина` for a small product;
- `3 части`, `триптих` or `модульная` for a single painting;
- `на подрамнике` when no stretcher exists;
- `на холсте` when the base is not canvas;
- `по фото` for a ready-made subject;
- `для детей` for an unsuitable adult subject;
- `ручная работа` for a printed image;
- `масляная живопись` when it is only visual imitation;
- a recipient, holiday, subject, material or completeness item that is not
  factually supported;
- competitor brands;
- misspellings added only for frequency.

Exact dictionaries of subjects, styles, rooms, recipients, colors, filters and
query templates remain a separate controlled work stage.

## Verified standard WB characteristics

Current working values for a standard HOLSTORY painting:

- quantity: `1`;
- base materials: `дерево` and `синтетический холст` when the field accepts
  multiple values;
- feature: `с креплением`;
- canvas material: `полиэстер`;
- technique: `цифровая печать`;
- country of manufacture: `Россия`.

Do not select without factual confirmation:

- handmade;
- 3D/5D effect;
- natural canvas;
- cotton or linen;
- acrylic, oil, pastel, texture paste or epoxy as the product technique;
- crystals/rhinestones;
- passe-partout;
- any absent material.

Visual imitation of painting does not make a printed product handmade.

## WB filter model

Buyer filters are dynamic and may differ by section and available assortment.
Absence in one section does not prove removal from the global WB dictionary.

Maintain three levels:

1. global union of confirmed values;
2. values visible in a specific WB section;
3. the single most accurate factual value for a specific HOLSTORY Artwork.

The confirmed global union for `Рисунок картины` currently contains 40 values:

1. абстракция;
2. аниме;
3. арт;
4. архитектура;
5. города и страны;
6. графика;
7. детский;
8. динозавры;
9. еда и напитки;
10. животные;
11. интерьеры;
12. карты;
13. карты игральные;
14. кино;
15. коллаж;
16. комиксы;
17. компьютерные игры;
18. космос;
19. люди;
20. морская тематика;
21. музыка;
22. мультфильмы и сказки;
23. надпись;
24. насекомые;
25. натюрморт;
26. пейзаж;
27. подводный мир;
28. портрет;
29. праздники;
30. птицы;
31. путешествия;
32. религия;
33. рептилии;
34. ретро;
35. спорт;
36. транспорт;
37. фотография;
38. фэнтези;
39. цветы и растения;
40. юмор.

## Unfinished work

### Immediate continuation point

The last unprocessed block is the analysis of 14 Wildberries filter screenshots
for section `Карты`.

Files:

`RECOVERY_Проверить_доступ_к_чату/attachments/LATEST_UNPROCESSED_CARDS`

Required work:

1. visually inspect all 14 screenshots;
2. extract every visible filter and value;
3. compare with the current global union;
4. record only newly confirmed values;
5. identify the most accurate factual values for HOLSTORY;
6. prepare a reviewed next revision if the evidence changes an active standard.

### Remaining controlled work

- exact Flowers Horizontal Layout;
- exact Category Layouts for the other eight Main Categories;
- exact SEO dictionaries and templates;
- continued WB filter research;
- future revisions required by newly confirmed evidence.

## Conflict priority

For currently published production:

1. Approved HOLSTORY Production Rules.
2. Approved Layout Library and exact Approved Category Layout.
3. Approved Product Data and Product Registry.
4. Selected Approved Collection Profile and Glass Utility specification.
5. Approved Prompt Library and applicable Approved Prompt Object.
6. Approved operational standards and QA.
7. Required Start Context modules.
8. supporting HMOS references.
9. historical, Testing, Working, Draft and Proposal material.

For preparation of later revisions:

1. latest explicit user decision in the exact recovered chronology or the current
   task;
2. this active Manifest v1.13;
3. current Approved canonical file;
4. Manifest v1.12 and earlier summaries as recovery evidence only;
5. historical proposals.

Do not treat an unfinished item as Approved or silently alter an active canonical
file without a controlled revision.

## Recommended instruction to a new chat

> Load Manifest v1.13 first. Then load the active canonical sources in its stated
> order. Treat Production Rules v1.8 and the listed Approved revisions as the
> published sources. Do not restore earlier conflicting wording. Use the recovered
> chronology for exact disputed wording and Manifest v1.12 as recovery evidence,
> not as an active overlay. Do not activate unfinished exact Layouts or SEO
> dictionaries without explicit approval.
> Continue from the 14 Wildberries screenshots in
> `RECOVERY_Проверить_доступ_к_чату/attachments/LATEST_UNPROCESSED_CARDS`.

## Historical recovery change in v1.12

- Preserved the canonical loading order then active in Manifest v1.11.
- Added complete recovery evidence and exact source paths.
- Added governance and conflict-resolution decisions.
- Added the nine-Category Layout model and approved development order.
- Added the 18 technical-set model.
- Added the approved Flowers Portrait sequence and three color systems.
- Added Hero, Gift, visual-diversity, universal slide-function, Closing and Support
  decisions.
- Added Artwork integrity, Russian text QA and final commercial QA.
- Added the SEO architecture approved on 2026-07-29.
- Added verified WB characteristics and the three-level filter model.
- Preserved the 40-value confirmed global union for `Рисунок картины`.
- Recorded the exact unfinished screenshot-analysis block.
- Recorded all remaining controlled development and document-reconciliation work.
- Left the then-active underlying canonical documents unchanged.
- Did not switch the then-active Knowledge Index.


## Activation record — version 1.13

- Activated Production Rules v1.8.
- Activated Layout Library v1.14 and Category Layout Flowers v1.1.
- Activated Glass Utility Visual Specification v1.1.
- Activated Prompt Library Standard v1.4.
- Activated SEO Standard v1.3.
- Activated Card QA Checklist v1.4 and Size Layout QA Checklist v1.3.
- Activated Knowledge Index v1.8 and source package v2.8 / master v1.2.
- Preserved all replaced Approved versions as history.
- Kept 14 WB card screenshots, remaining exact Category Layouts and exact SEO
  dictionaries in unfinished controlled work.
