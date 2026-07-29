# HOLSTORY Production Rules v1.10

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.16

Date: 2026-07-29

Baseline: HOLSTORY Production Rules v1.8 and corrective revision v1.9

Authority: Approved corrective companion revision activating
HMOS-DEC-006–HMOS-DEC-013 and the official Wildberries card requirements
approved in Manifest v1.15.

## Revision precedence

Load Production Rules v1.8, then v1.9, then v1.10. All non-conflicting rules
remain active. Where wording conflicts, v1.10 controls.

## PR-10-009 — Front gallery-wrap corner

- Use the separate Approved front-corner reference
  `HOLSTORY_Front_Gallery_Wrap_Corner_Reference_v1.0.md`.
- The canvas covers the front face and visible side edges completely.
- No wood, staples, seams, loose fabric or front-facing folds are visible.
- The corner is even, physically plausible at 90 degrees and not rounded or
  swollen; visible sides have consistent thickness.
- Rear folds and staples are allowed only where factually correct on a rear
  construction view.
- A violation blocks release.

## PR-10-010 — Technical visual realism

- Technical visuals use photorealistic catalogue-style object presentation.
- Avoid illustration, decorative 3D and plastic CGI appearance.
- Materials, construction, proportions, light and shadows must be physically
  plausible and match Approved Product Data and reference evidence.
- If generation cannot represent a fact reliably, use an Approved real
  photograph or a neutral factual diagram.

## PR-20-015 — Expanded Artwork fidelity

When supplied finished Artwork is used, generate only the surrounding
composition. Do not change brightness, contrast, saturation, color temperature,
texture or details of the Artwork. Do not apply a LUT, filter, color grading or
image-wide treatment to it. Existing prohibitions on repainting, recoloring,
cropping, stretching, compressing or completing the Artwork remain active.
Violation is a blocking QA failure.

## PR-20-016 — Brand-safe scene objects

Scene objects contain no logos, trademarks, readable labels, accidental text,
pseudotext, commercial branding or watermarks. Use neutral generic equivalents
and inspect books, packages, devices, bottles and decor. Approved Russian card
text remains allowed.

## PR-20-017 — Controlled visual diversity

- Do not make the complete card set visually monotonous.
- Select palette and treatment from the actual Artwork and Approved Collection.
- Premium Neutral, Dark Luxury and Artwork Inspired are optional directions.
- Dark Luxury and four rooms are not mandatory.
- Keep Artwork distinguishable from the wall by surrounding color, light,
  shadow, material or texture without modifying the Artwork.
- The applicable Layout controls the number and type of spaces; the Angle Plan
  and whole-set diversity requirements remain active.

## PR-20-018 — Gift anatomy

Hands naturally support the stretcher side edges without covering the Artwork.
Hands, fingers and wrists must be anatomically plausible. Extra, missing,
merged or deformed fingers are prohibited. Do not prescribe one rigid position
for every finger. An anatomy defect blocks release.

## PR-20-019 — Details for child Artwork

Do not isolate a child's eyes, lips or body parts, extract the child from the
source composition or generate a new pose. Prefer exact source fragments with
objects, clothing without body emphasis, toys, flowers, decor, texture or
surroundings. An unchanged face fragment is allowed only in the context of the
original composition.

## PR-30-004 — Local correction protocol

Every local correction instruction contains:

1. `EDIT TARGET`;
2. `REQUIRED CHANGE`;
3. `LOCKED ELEMENTS`;
4. `FORBIDDEN CHANGES`;
5. `EXPECTED RESULT`.

Only the identified target may change. Artwork, non-target text, typography,
grid, background, block dimensions and positions, neighbouring objects and
already Approved elements remain locked.

## PR-40-005 — Official WB card-filling controls

Primary source:
`https://seller.wildberries.ru/instructions/ru/am/material/how-to-create-card`
(observed update 2026-07-28). Recheck before a major release and after a new WB
validation warning. Category-specific WB requirements override a universal
internal template.

### Name

- Maximum 60 characters including spaces; overflow blocks release.
- State the product briefly and accurately, with the most important factual
  product and subject words first.
- No synonyms for stuffing, repetitions, irrelevant detail, alternative names,
  evaluative claims, contacts, links, emoji or prohibited symbols.
- Keep HOLSTORY in the dedicated brand field rather than the Name.
- Final universal or branch-specific Name formulas remain deferred.

### Category, characteristics and description

- Use the exact category and only factual fields available for it.
- Fill meaningful characteristics without contradictions, duplication,
  irrelevant values or placeholders such as `нет`, `не указано` or a dash.
- Enter multiple values separately.
- Description is concise, truthful, natural and relevant; it is not a tag or
  keyword list and does not mechanically repeat all characteristics.
- The SEO Passport keyword block remains internal.

### Colors, purpose and completeness

- Use one to five factual basic WB colors; prefer one primary color and add a
  secondary color only when materially present and useful.
- The legacy requirement for exactly five colors is cancelled.
- Enter colors separately and do not mix Artwork colors with interior palette.
- `Назначение`: no more than three factual values where the field exists.
- `Комплектация`: no more than twelve separate received objects/quantities;
  no product properties or advertising claims.

### Images and logistics data

- JPG, PNG or WEBP; minimum 700 × 933 px; compression quality at least 65%;
  maximum 10 MB.
- Product is present. No prices, discounts, QR codes, external contacts or
  sites, review rewards, sold-quantity claims, calls to purchase, or unsupported
  `хит`, `лучший`, `лидер продаж`, `топ`.
- Package dimensions and weight come from confirmed evidence, use factual
  integer values and follow the current WB measurement rule.
- After publication or revision, record the WB card rating and current
  `Что можно улучшить` recommendations as monitoring evidence.

## Controlled unfinished work

Final Name formulas, exact dictionaries for all four product branches and
unvalidated weighted SEO formulas remain outside Approved production control.

## Changelog

- Activated HMOS-DEC-006–HMOS-DEC-013 in production rules.
- Added the front gallery-wrap corner, technical realism and child Details
  controls.
- Added official WB card-filling constraints and cancelled exactly five colors.
- Preserved v1.8 and v1.9 as required baselines.
