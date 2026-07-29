# HOLSTORY Card QA Checklist

Version: 1.6

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.16

Date: 2026-07-29

Baseline: HOLSTORY Card QA Checklist v1.4 and corrective revision v1.5

## Revision precedence

Load Card QA Checklist v1.4, then v1.5, then v1.6. All non-conflicting checks
remain active.

## VIS-QA-006 — Artwork color fidelity

**Blocked** if supplied Artwork brightness, contrast, saturation, color
temperature, texture or details changed, or if a LUT, filter, color grading or
image-wide treatment affected it. Repainting, recoloring, cropping, stretching,
compressing and completing remain blocking failures.

## VIS-QA-007 — Brand safety

**Blocked** if a scene object contains a logo, trademark, readable label,
accidental text, pseudotext, commercial branding or watermark. Approved Russian
card text is allowed.

## VIS-QA-008 — Local correction scope

Confirm `EDIT TARGET`, `REQUIRED CHANGE`, `LOCKED ELEMENTS`,
`FORBIDDEN CHANGES` and `EXPECTED RESULT` are present. **Blocked** if a local
correction changes any locked Artwork, text, typography, grid, background,
dimensions, positions, neighbouring objects or Approved elements.

## VIS-QA-009 — Gift hands and anatomy

**Blocked** if hands cover Artwork, do not naturally support the stretcher side
edges, or contain anatomically implausible, extra, missing, merged or deformed
fingers/hands/wrists.

## VIS-QA-010 — Whole-set diversity

Confirm the Angle Plan, required shot-scale and lighting diversity, and
non-monotonous set. Do not fail a card merely because Dark Luxury or four rooms
are absent. **Revise** when Artwork merges with the wall or the set repeats one
palette, room and composition without Layout justification.

## VIS-QA-011 — Front gallery-wrap corner

Against `HOLSTORY_Front_Gallery_Wrap_Corner_Reference_v1.0.md`, **block** if:

- wood, staples, seams, loose fabric or front folds are visible;
- canvas does not cover the front and visible sides;
- the corner is rounded, swollen, uneven or physically implausible;
- the 90-degree geometry or visible side thickness is inconsistent.

## VIS-QA-012 — Child Artwork Details

**Blocked** for isolated close-ups of a child's eyes, lips or body parts,
extraction from the source composition, a generated new pose, or a fragment
that does not exactly correspond to the source. A safe unchanged face fragment
passes only inside original context.

## VIS-QA-013 — Technical realism

**Blocked** when technical facts conflict with Product Data/reference evidence.
**Revise** obvious illustration, decorative 3D, plastic CGI, implausible
materials, construction, proportions, light or shadows. Use an Approved real
photo or neutral factual diagram when generation is unreliable.

## WB-QA-001 — Name and public text

- **Blocked:** Name exceeds 60 characters including spaces.
- Confirm the Name is brief, factual, front-loads important product/subject
  words, excludes brand-field duplication, stuffing, repetition, irrelevant
  detail, evaluative claims, contacts, links, emoji and prohibited symbols.
- Confirm Description is concise, truthful, natural and not a tag/keyword list.

## WB-QA-002 — Category and characteristics

Confirm exact category and currently available category fields, factual values,
separate entry of multiple values, no contradictions, duplication, irrelevant
values, `нет`, `не указано` or filler dashes.

## WB-QA-003 — Colors, purpose and completeness

- One to five factual basic colors; preferably one primary; each entered
  separately; no interior-palette colors.
- `Назначение`: no more than three factual values where available.
- `Комплектация`: no more than twelve received objects/quantities, with no
  properties or advertising text.

## WB-QA-004 — Images, logistics and monitoring

- JPG/PNG/WEBP; at least 700 × 933 px; quality at least 65%; at most 10 MB.
- Product present; no prices, discounts, QR, contacts/sites, review rewards,
  sold quantities, calls to buy or unsupported `хит`, `лучший`,
  `лидер продаж`, `топ`.
- Package dimensions and weight are confirmed factual integer values entered
  under the current WB measurement rule.
- Record the card rating and `Что можно улучшить` after publication/revision.

## SEO-QA-006 — methodology

**Blocked** if unvalidated fixed weights choose a query, relevance is bypassed,
metrics from different sources/periods are treated as equivalent, or Google
Trends alone selects the primary WB query. SEO Passport records source, region,
period and date for Google Trends.

## Release outcome

- **Pass:** all applicable v1.4, v1.5 and v1.6 checks pass.
- **Revise:** a correctable visual, text, evidence or monitoring issue exists.
- **Blocked:** any blocking check fails or required factual data is unresolved.

## Changelog

- Activated blocking QA for HMOS-DEC-006–HMOS-DEC-013.
- Added official WB Name, field, color, image, logistics and monitoring checks.
- Added SEO methodology and Google Trends boundary checks.
