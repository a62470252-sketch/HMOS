# TPL-0001 — Hero-Compatible Controlled Fixture

Document Type: Controlled Testing Fixture Definition

Fixture Revision: 0.2

Fixture Status: Testing — Completed, FAIL

Knowledge Status: Not Approved

Production Use: Not Authorized

## 1. Objective

Provide a minimum observable fixture for testing whether the existing `TPL-0001 — Универсальный` identity can support the two Hero Required Outcomes that were not demonstrated during the first Hero Slide Type review cycle:

1. Artwork is the primary visual object.
2. Artwork visual integrity is preserved.

The fixture does not modify `TPL-0001`, create a new Layout, define a Hero Prompt or become HOLSTORY knowledge.

## 2. Authority Separation

### Approved Identity Source

- Layout ID: `TPL-0001`.
- Name: `Универсальный`.
- Category: `Базовый`.
- Registry Status: `Активен`.

These values are reproduced without change from the approved HMOS infographic-template reference.

### Testing Requirement Source

- Hero Slide Type Definition — `Testing`.
- Required Outcomes under retest:
  - Artwork is the primary visual object.
  - Artwork visual integrity is preserved.

### Controlled Product Inputs

- Product ID: `PROD-000001`.
- Product Passport ID: `PASS-000001` — `Утверждён`, version `v1.2`.
- SKU ID: `SKU-000001`.
- Product Name: `Египетская кошка` — sourced from registered Product `PROD-000001`.
- Commercial Size: `35 × 44 см`.

Material and commercial size are sourced from approved Product Passport `PASS-000001`.

### Controlled Artwork Input

- Filename: `525.jpeg`.
- SHA-256: `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E`.
- Format: JPEG.
- Pixel Dimensions: `800 × 1000 px`.
- Color Mode: RGB.
- Media Authority: Controlled Testing Input only; no approved Media ID or source-Artwork Media Type exists.

## 3. Fixture Boundary

- `TPL-0001` identity remains unchanged.
- `Slide Type: Hero` is a test-only assignment from the Hero Slide Type Definition in `Testing`.
- Composition belongs only to the controlled Layout fixture.
- The Artwork file is used only to make the two missing Required Outcomes observable.
- Product facts originate from `PASS-000001`; the fixture does not redefine them.
- No fixture statement is approved Layout Library content.

## 4. Layout Object Model Representation

### Layout ID

`TPL-0001`

### Name

`Универсальный`

### Purpose

Present the Artwork as the dominant first-card visual while preserving the complete source image and keeping factual product identification secondary.

### Category

`Базовый`

### Slide Type

`Hero` — test-only value from the Hero Slide Type Definition in `Testing`; not an approved Slide Type value.

### Composition

- One complete Artwork rectangle is placed inside the slide safe area.
- The Artwork is centred on the primary visual axis and receives the largest uninterrupted visual region.
- The complete Artwork boundary remains visible on all four sides.
- Product identification is placed outside the Artwork boundary and cannot overlap it.
- No other visual object may equal or exceed the Artwork in perceived prominence.
- Background treatment may occupy only the area outside the Artwork boundary and must remain visually subordinate.

### Visual Hierarchy

1. Complete Artwork.
2. Product name `Египетская кошка`.
3. Factual product line `Картина на синтетическом холсте · 35 × 44 см`.

The hierarchy is a controlled fixture condition. It does not establish an approved percentage or production standard.

### Required Objects

- Complete Artwork sourced from `525.jpeg`.
- Product name sourced from registered Product `PROD-000001`.
- Factual material and size line sourced from `PASS-000001`.
- Clear separation between Artwork and all text.

### Optional Objects

- `BR-0001 — HOLSTORY`, provided it remains secondary and outside the Artwork boundary.

### Forbidden Objects

- Cropped Artwork.
- Non-uniform scaling or stretching of Artwork.
- Rotation, mirroring or perspective deformation of Artwork.
- Generative fill, content replacement or removal inside Artwork.
- Recolouring, style transfer or intentional colour grading of Artwork.
- Text, badges, icons or decorative objects overlapping Artwork.
- Interior, scenery or unrelated product imagery.
- Price, discount, rating, urgency, unsupported benefit or comparative claim.
- QR code, external contact or external-site reference.

### Compatible Modules

#### Camera

`None`

#### Lighting

`None`

#### Interior

`None`

#### Color

`None`

#### Typography

`None`

#### Prompt Components

`None`

### Production Rules

- `PR-00-003` — Testing requirement source only; not treated as Approved knowledge.

### QA Reference

`None` — no approved Hero QA checklist has been demonstrated.

### Version

Not applicable. `0.2` identifies only this controlled Fixture Revision and is not a Layout Library version.

## 5. Observable Conformance Conditions

| ID | Condition | Required Evidence |
|---|---|---|
| HERO-FIX-01 | `TPL-0001` ID, Name, Category and Registry Status are unchanged | Identity comparison with approved HMOS reference |
| HERO-FIX-02 | Artwork is the first and dominant visual object | Render inspection and object-order record |
| HERO-FIX-03 | Complete Artwork boundary is visible | Four-side boundary inspection |
| HERO-FIX-04 | Source aspect ratio is preserved | Rendered Artwork width/height ratio equals `800/1000` within declared renderer tolerance |
| HERO-FIX-05 | No crop is applied | Source-to-render framing comparison |
| HERO-FIX-06 | No non-uniform scaling, rotation, mirroring or perspective deformation is applied | Transform-property inspection |
| HERO-FIX-07 | No generative or semantic change is applied inside Artwork | Source and render content comparison |
| HERO-FIX-08 | No text or object overlaps Artwork | Bounding-box inspection |
| HERO-FIX-09 | Product name matches `PROD-000001`; material and size match `PASS-000001` | Text-to-Product and Text-to-Passport comparison |
| HERO-FIX-10 | Product text remains secondary | Render inspection and hierarchy record |
| HERO-FIX-11 | Composition remains owned by the fixture, not Hero Slide Type | Responsibility-assignment inspection |
| HERO-FIX-12 | Output may remain independently classifiable as `IMG-0001` | Media-role boundary inspection; no Media registration performed |

## 6. Completion Criteria for Fixture Preparation

Fixture preparation is complete when:

- all Layout Object Model fields are explicit;
- the two previously missing Hero Required Outcomes are observable;
- identity, requirement, product and Artwork sources remain separated;
- no new Layout ID, Media ID, Prompt object or approved knowledge is introduced.

## 7. Explicit Exclusions

This fixture does not:

- authorize Testing execution;
- authorize image generation;
- approve `Hero` as a Slide Type;
- approve `TPL-0001` as a Hero Layout;
- create or approve a Hero Prompt;
- register or approve `525.jpeg` as Media;
- modify the Layout Library, Prompt Library, Production Rules or HMOS references;
- authorize marketplace publication.

## 8. Current State

```text
Hero Fixture Definition
Testing — Completed, FAIL

Testing Plan
Executed — FAIL

Testing Authorization
Completed — Authorized

Testing
Completed — FAIL
```
