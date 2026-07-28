# HOLSTORY Prompt Library Standard

Version: 1.4

Status: Approved

Active: Yes

Baseline: HOLSTORY Prompt Library Standard v1.2 remains unchanged and Approved

Authority: Approved companion standard for Production Rules v1.8. Active only when selected by the current Project Continuity Manifest.

## Operational Rules

These additions define prompt-delivery and executable-prompt behavior. They do not duplicate or replace Production Rules, Layout definitions, Product Data or Collection Profiles.

## 1. Collection Identification

- One artistic card set for one selected variant uses one Collection.
- Before Part 1, state the selected values in this order:
  - Design Theme;
  - Collection;
  - Style;
  - Template ID, when an Approved Prompt Object exists.
- Use the applicable Approved Collection Profile.
- If an assigned value is unknown or unresolved, identify it as unresolved instead of inventing it.
- Do not replace an assigned Approved Collection with a newly invented Collection.

Source: Production Rules v1.8, PR-30-002 and PR-30-003.

## 2. Staged Prompt Delivery

After the command `карточки`, deliver the result in four parts:

- Part 1: slides 1–4.
- Part 2: slides 5–8.
- Part 3: slides 9–11.
- Part 4: SEO, marketplace characteristics and a separate final key-query block.

Deliver each subsequent part after the user's instruction so the preceding part can be reviewed and corrected separately.

Source: Production Rules v1.8, PR-00-004.

## 3. Image-Generation Authorization

- A request for analysis, correction or prompt text does not authorize image generation.
- Generate an image only after a direct instruction such as `нарисуй`, `сгенерируй` or an equivalent explicit command.
- When the user explicitly says not to draw or generate, provide only the requested analysis, correction or prompt text.

Source: Production Rules v1.8, PR-00-004.

## 4. Required Prompt Dependencies

Prompts use the applicable Approved or user-approved sources without reproducing them as new prompt-owned rules:

- active Approved Production Rules;
- Approved Layout definition;
- exact Approved Category Layout, when available;
- Approved Product Data;
- selected Approved Collection Profile;
- HOLSTORY Glass Utility Visual Specification v1.0 for Materials, Size, Package and Support;
- supplied Artwork;
- applicable Approved Prompt Components;
- applicable Approved Prompt Object.

## 5. Mandatory Architecture of a Full Hero Prompt

A full Hero Prompt must contain explicit blocks for:

1. Design Theme, Collection, Style and Template ID.
2. Required input data and unresolved-value handling.
3. `ARTWORK INTEGRITY — ABSOLUTE`.
4. `ARTWORK FORMAT PRESERVATION — ABSOLUTE`.
5. Actual canvas construction and confirmed thickness.
6. Approved Composition and Artwork dominance.
7. Collection-dependent contrast, palette and materials.
8. Camera, light, shadows and realism.
9. Exact title, subtitle and badge content.
10. Negative Prompt / Forbidden.
11. Expected result and application limits.

The instruction `Generate only the surrounding composition` is mandatory whenever a supplied finished Artwork is placed into a generated scene.

The prompt must explicitly prohibit repainting, recoloring, cropping, stretching, compressing, completing or otherwise altering the supplied Artwork.

## 6. Prompt Object Control

Every reusable full prompt is stored as a separate Prompt Object and contains:

- unique Template ID;
- version;
- status;
- owner;
- applicable Design Theme, Collection, Layout, slide and orientation;
- required inputs;
- complete executable prompt;
- expected result;
- restrictions;
- source dependencies.

An Approved Prompt Object may be used only inside its stated scope. It does not automatically approve another Collection, category, orientation or slide.

## 7. Reference and Rule Conflict

- Approved text rules override prohibited or superseded details visible in an older image reference.
- Image references control approved spatial structure only within their stated scope.
- Historical size badges, old wording or oversized badges are not restored when newer Production Rules prohibit them.
- Artwork contrast is achieved through the surrounding composition, light and shadow, never through recoloring the Artwork.

## 8. Rule Coverage

Prompt construction must apply, without redefining:

- PR-10-004: rear stretcher corner master reference;
- PR-10-005: protective brown kraft packaging;
- PR-10-008: confirmed moisture resistance;
- PR-20-008: Hero dominance, title, subject subtitle and badge consistency;
- PR-20-009: Collection-dependent Details and optional connector lines;
- PR-20-010: artistic Layout and Interior variation;
- PR-20-013: artistic, emotional and technical color systems;
- PR-20-014: lightened Gift treatment for dark Artwork;
- PR-30-002 and PR-30-003: Collection assignment and variant-level visual independence;
- PR-40-001: closed marketplace attribute lists;
- PR-40-002: canvas-material terminology and separate key-query block.

## 9. Active Approved Prompt Objects

### WF-Q01 Hero v2.0

- File: `HOLSTORY_Prompt_WF-Q01_Hero_v2.0.md`
- Design Theme: Floral Elegance
- Collection: White Flowers
- Style: Quiet Luxury / Premium Editorial
- Layout: Hero
- Category Layout: CAT-LAY-FLOWERS-001
- Orientation: Portrait
- Status: Approved
- Validation: PASS on Artwork КИ2999
- Control reference: `References/WF-Q01/Hero/KI2999_Hero_WF-Q01_v2.0_APPROVED.png`


## Changelog

### Version 1.3

2026-07-27

- Added mandatory full Hero Prompt architecture.
- Added separate absolute Artwork integrity and format-preservation blocks.
- Added Prompt Object control and conflict handling.
- Registered Approved `WF-Q01 Hero v2.0`.
- Updated dependencies to Production Rules v1.8.
- Preserved Prompt Library Standard v1.2 unchanged as Approved history.

## 10. Approved revision 1.4 — generation controls

Date: 2026-07-29

### Angle Plan and diversity

Before generating a complete card, define an Angle Plan. Key slides must differ
by at least three parameters. Use at least three shot scales and two lighting
scenarios; do not repeat one beige room or composition.

### Gift prompt direction

Gift prompts are written in English and express: natural holding, real human
scale, received as a gift and a 35×44 interior canvas. Remove wording that implies
presenting, large canvas, gallery size, poster or oversized product.

Required controls:

- natural receiving moment rather than advertising presentation;
- exact 35:44 Artwork ratio and realistic 35×44 scale;
- secondary person, partial face when appropriate, correct hands and anatomy;
- light neutral clothing without black, dark/saturated color, print, logo or
  gloves;
- warm premium interior;
- no gift/protective packaging and no connecting lines;
- historical male figure described through era, armor and weapons, not anatomy.

Separate approval is not required for every English prompt draft, but every
generated visual still requires applicable QA and explicit Layout approval.

### Text and Artwork integrity

Prompt Objects must explicitly prohibit invented Russian/English text, corrupted
characters, Cyrillic/Latin lookalikes, clipping, an external frame, passe-partout
or glass. An image already inside the supplied Artwork remains part of the original
composition and may not be extracted, replaced or treated as the complete Artwork.

### Version 1.4

- Added Angle Plan, diversity, Gift prompt direction and strengthened text and
  Artwork-integrity controls.
