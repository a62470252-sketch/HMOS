# HOLSTORY Glass Utility Visual Specification

Version: 0.1

Status: Testing

Canonical Scope: Glass Utility

Authority: Non-binding until Approved

Testing Status: Completed — PASS (Size-only corrected retest)

Approved: No

## 1. Purpose

Define the minimum reproducible visual system for the technical Layouts Materials, Size, Package and Support without changing their content or Composition responsibilities.

## 2. Scope

This Draft applies only to:

- Materials;
- Size;
- Package;
- Support.

Applicable Production Rules:

- PR-20-001;
- PR-20-002;
- PR-20-003;
- PR-20-004;
- PR-20-005;
- PR-30-001.

Artwork is forbidden in these technical Layouts.

## 3. Canvas and Grid

- Aspect Ratio: 3:4.
- Reference Size: 900 × 1200 px.
- Recorded Size reference asset: 1086 × 1448 px (same 3:4 aspect ratio).
- Safe Margin: 64 px.
- Grid: 12 columns.
- Gutter: 24 px.
- Base Spacing Unit: 8 px.

The reference size is a candidate production value, not a general marketplace requirement.

## 4. Background

- Base Color: `#F4F2EE`.
- Texture: None.
- Permitted Variation: Low-contrast neutral tonal depth only.
- Forbidden: Interior, scenery, decorative pattern and Artwork.

## 5. Glass Surface

- Fill: `rgba(255, 255, 255, 0.72)`.
- Border: `1 px solid rgba(255, 255, 255, 0.70)`.
- Corner Radius: `28 px`.
- Backdrop Blur: `24 px` equivalent.
- Shadow: `0 12 px 32 px rgba(31, 36, 40, 0.08)`.

The Glass Surface is an information container only. Neon, strong glow, chrome surfaces and decorative futurism are forbidden.

For raster generators these values are target visual parameters. If a required value cannot be controlled or measured within an established tolerance, conformance is Not Testable rather than automatically Failed.

## 6. Color

- Primary Text: `#1F2428`.
- Secondary Text: `#677078`.
- Candidate Accent: `#667A68`.
- Glass Surface: Translucent white.

Only one accent color is permitted. The accent remains a candidate value.

## 7. Typography

- Candidate Typeface: Inter.
- Fallback: Arial.
- Weights: 400, 600 and 700.

| Role | Size | Weight | Line Height |
| --- | ---: | ---: | ---: |
| Primary Numeric Value | 64 px | 700 | 70 px |
| Section Label | 28 px | 600 | 36 px |
| Body Text | 24 px | 400 or 600 | 32 px |
| Explanation | 20 px | 400 | 28 px |

The candidate minimum contrast ratio for primary text is 4.5:1.

Inter is not an approved Typography Module or Typography ID.

## 8. Iconography

- Form: Outline.
- Stroke: 2 px.
- Line Caps: Rounded.
- Fill: None unless functionally required.
- Color: Primary Text or Candidate Accent.

Mixing incompatible icon styles within one Layout is forbidden. Icons without an information function are forbidden.

No approved Icon source or Icon ID is defined by this Draft.

## 9. Glass Utility Card Boundary

Glass Utility is the shared visual system.

A Glass Utility Card is a visual container instance that:

- inherits Glass Surface, Color, Typography and Spacing;
- does not own the data it contains;
- does not define Layout Composition;
- is not mandatory for every technical Layout.

Applicability:

- Materials: Permitted or required according to PR-20-001.
- Support: Permitted or required according to PR-20-004.
- Size: Not required.
- Package: Not required.

## 10. Layout Content Compatibility

| Layout | Permitted Content |
| --- | --- |
| Materials | Real materials, macro photography and Glass Utility Cards |
| Size | Dimension diagram and highlighted working size |
| Package | Real components and real package-content photography |
| Support | Glass Utility Cards, large icons and short text |

This Draft does not change these Production Rule constraints.

## 11. Explicit Exclusions

This Draft does not define:

- Composition of a specific Layout;
- product facts or measurements;
- text content;
- Camera, Lighting, Interior or Color Modules;
- Prompt Components;
- Hero Prompt;
- generative model rules;
- acceptable token reproduction tolerances;
- approved Typography or Icon Libraries.

## 12. Candidate Conformance

Candidate PASS requires all of the following:

- compliance with the applicable Production Rule;
- absence of Artwork;
- use of all defined visual values;
- correct text hierarchy;
- absence of forbidden effects;
- readable technical information;
- preservation of the boundary between Style, Card and Layout Content.

Results:

- PASS or FAIL when all required criteria are observable;
- Not Testable when a required parameter cannot be controlled or measured;
- PARTIAL PASS when only part of the contract is demonstrated.

## 13. Current Evidence

- Reference: `assets/glass-utility/Glass_Utility_Size_Reference_v0.1.png`.
- Reference Role: Candidate visual reference.
- Reference Authority: Non-binding.
- Reference Scope: Size only.
- Size Compatibility: Demonstrated in a limited engineering evaluation.
- Materials Compatibility: Not Tested.
- Package Compatibility: Not Tested.
- Support Compatibility: Not Tested.
- Deterministic Reproduction: Not Demonstrated.

## 14. Known Limitations

- Approved Typography ID is absent.
- Approved Icon source is absent.
- Token reproduction tolerances are not defined.
- Only Size has been evaluated.
- The reference image is not an approved visual standard.
- Brand suitability is not confirmed.

## 15. Lifecycle State

- Draft Definition: Recorded.
- Testing Transition: Completed.
- Testing: Completed — PASS (Size-only corrected retest); first test FAIL preserved.
- Approved: No.
- Mandatory Knowledge: No.

## 16. Version History

| Version | Status | Change |
| --- | --- | --- |
| 0.1 | Draft | Initial non-binding Glass Utility visual specification and Size-only candidate reference. |
| 0.1 | Testing | Technical status transition authorized for execution of the Size-only Testing Plan; visual values and Scope unchanged. |
| 0.1 | Testing | Size-only deterministic Testing completed with FAIL; see `../development/engineering/testing/glass-utility-v0.1/Size_Test_v0.1_QA.md`. Visual values and Scope unchanged. |
| 0.1 | Testing | Corrected Size-only retest completed with PASS; first FAIL preserved; see `../development/engineering/testing/glass-utility-v0.1/Size_Test_v0.1-R1_QA.md`. Visual values and Scope unchanged. |
