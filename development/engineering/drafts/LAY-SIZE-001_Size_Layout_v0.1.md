# LAY-SIZE-001 — Size Layout

Document Type: Draft Layout Definition

Layout ID: LAY-SIZE-001

Version: 0.1

Status: Testing

Testing Status: Completed — PASS

Authority: Non-binding

Canonical Library: HOLSTORY Layout Library

Library Recording: Not Authorized

Approved: No

## Name

Size

## Purpose

Быстро объяснить покупателю габариты и рабочий размер товара посредством размерной схемы без Artwork и визуального шума.

## Category

Technical

## Slide Type

Size

## Input Parameters

```text
{width}
{height}
{unit}
```

The values must originate from an authoritative product-data source. This Layout does not own the parameter values.

Rendered working-size expression:

```text
{width} × {height} {unit}
```

## Composition

- Vertical canvas with a 3:4 aspect ratio.
- `{width} {unit}` is positioned above the central dimension diagram.
- `{height} {unit}` is positioned along one side of the diagram.
- The central rectangle uses the proportion `{width}:{height}`.
- `{width} × {height} {unit}` is highlighted as the working size.
- All visible elements remain inside the safe margin of the applicable visual specification.
- Artwork and product imagery are absent.

## Visual Hierarchy

1. `{width} × {height} {unit}` and the dimension diagram.
2. Separate width and height values.
3. Working-size label.
4. Dimension lines and technical accents.

No percentage hierarchy values are defined.

## Required Objects

- Dimension diagram.
- Width value.
- Height value.
- Highlighted working-size value.
- Dimension lines or equivalent directional markers.

## Optional Objects

None.

Glass Utility Surface is a visual treatment and is not an additional content object.

## Forbidden Objects

- Artwork.
- Painting.
- Artwork fragment.
- Artistic narrative.
- Interior.
- Product photograph.
- Material photograph.
- Package components.
- Decorative objects.
- Unverified scale comparison.
- Any object that substitutes the dimension diagram.

## Compatible Modules

### Camera

None.

### Lighting

None.

### Interior

None.

### Color

None.

### Typography

None.

### Prompt Components

None.

`None` means that no approved Module ID is referenced. It does not remove applicable visual or QA requirements.

## Production Rules

- PR-20-002.
- PR-20-005.
- PR-30-001.

## QA Reference

HOLSTORY Size Layout QA Checklist v0.1.

Reference path:

```text
../../../knowledge/HOLSTORY_Size_Layout_QA_Checklist_v0.1.md
```

Reference status: Approved.

## External Engineering Dependency

HOLSTORY Glass Utility Visual Specification v0.1.

Dependency path:

```text
../../../knowledge/HOLSTORY_Glass_Utility_Visual_Specification_v0.1.md
```

Dependency status: Testing.

Size-only dependency result: PASS.

This dependency is not a new Layout Object Model field.

## Explicit Responsibility Boundary

The Layout defines:

- purpose;
- Composition;
- Visual Hierarchy;
- required and forbidden objects;
- Production Rule references;
- QA Reference;
- compatible Module references or explicit `None`.

The Layout does not define:

- product dimension values;
- Product Passport data;
- Glass Utility visual tokens;
- Typography or Color Modules;
- Prompt;
- renderer;
- a QA execution result.

## Current Engineering Evidence

- Deterministic Size implementation: `../testing/glass-utility-v0.1/Size_Test_v0.1-R1.html`.
- Size visual QA result: `../testing/glass-utility-v0.1/Size_Test_v0.1-R1_QA.md` — PASS for visual and reproduction checks.
- Checklist Testing result: `../testing/size-layout-qa-checklist-v0.1/Size_Layout_QA_Checklist_v0.1_Test_Report.md` — Checklist PASS; current Size Package B remains PARTIAL PASS.
- Authoritative dimension source for 35 × 44 cm: Not Demonstrated.

The concrete dimension values are evidence inputs and are not part of this universal Layout definition.

## Known Limitations

- Glass Utility Visual Specification v0.1 remains in Testing.
- No approved Typography Module ID is available.
- No approved Prompt Component ID is available.
- The current concrete Size evidence lacks an authoritative product-dimension source.
- The Layout has not entered Testing as an independent Layout object.
- The Layout is not recorded in HOLSTORY Layout Library.

## Lifecycle State

- Draft Definition: Recorded as a temporary engineering artifact.
- Testing Transition: Completed.
- Testing: Completed — PASS.
- Library Recording: Not Authorized.
- Approved: No.
- Mandatory Knowledge: No.

## Version History

| Version | Status | Change |
| --- | --- | --- |
| 0.1 | Draft | Initial parameterized Size Layout definition with Approved Size QA Reference. |
| 0.1 | Testing | Technical status transition authorized for the two-fixture Layout Testing Plan; definition, parameters and dependencies unchanged. |
| 0.1 | Testing | Two-fixture parameterization Testing completed with PASS; see `../testing/lay-size-001-v0.1/LAY-SIZE-001_v0.1_Test_Report.md`. Definition and Library status unchanged. |
