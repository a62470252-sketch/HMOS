# HOLSTORY Prompt Library Standard

Version: 1.5

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.16

Date: 2026-07-29

Baseline: HOLSTORY Prompt Library Standard v1.4

## Revision precedence

Load Prompt Library Standard v1.4, then v1.5. All non-conflicting v1.4 rules
remain active. This revision activates HMOS-DEC-006–HMOS-DEC-013.

## 11. Mandatory expanded Artwork block

Every applicable full prompt and Prompt Object states:

- generate only the surrounding composition;
- do not change Artwork brightness, contrast, saturation, color temperature,
  texture or details;
- do not apply a LUT, filter, color grading or image-wide treatment to Artwork;
- do not repaint, recolor, crop, stretch, compress or complete Artwork.

## 12. Brand-safe scene block

Prohibit logos, trademarks, readable labels, accidental text, pseudotext,
branding and watermarks on scene objects. Request generic equivalents and
explicitly check books, packages, devices, bottles and decor. Approved Russian
card text is exempt from this scene-object prohibition.

## 13. Local correction template

Use exactly these blocks:

```text
EDIT TARGET
REQUIRED CHANGE
LOCKED ELEMENTS
FORBIDDEN CHANGES
EXPECTED RESULT
```

Only the target may change. Lock Artwork, non-target text, typography, grid,
background, block dimensions and positions, neighbouring objects and all
already Approved elements.

## 14. Gift anatomy result

Require natural support of the stretcher side edges without covering Artwork,
plausible hands, fingers and wrists, and no extra, missing, merged or deformed
fingers. Do not prescribe a rigid position for every finger.

## 15. Diversity and technical realism

- Select palette from the actual Artwork and Approved Collection.
- Premium Neutral, Dark Luxury and Artwork Inspired are optional directions.
- Do not impose Dark Luxury or four rooms on every card.
- Keep the Angle Plan and whole-set diversity requirements.
- For technical slides request photorealistic catalogue presentation,
  physically plausible construction/materials/proportions/light/shadows, and
  exact Product Data.
- If generation is unreliable, request an Approved real photograph or neutral
  factual diagram.

## 16. Front corner and child Details

- Front-corner prompts depend on
  `HOLSTORY_Front_Gallery_Wrap_Corner_Reference_v1.0.md`; they prohibit visible
  wood, staples, seams, loose fabric, front folds, rounded/swollen corners and
  inconsistent thickness.
- Child Artwork Details prompts prohibit isolated eyes, lips or body parts,
  extraction of the child and a new pose. Prefer factual source fragments of
  objects, clothing without body emphasis, toys, flowers, decor, texture or
  surroundings. A face fragment is allowed only unchanged in source context.

## Changelog

- Added executable prompt controls for HMOS-DEC-006–HMOS-DEC-013.
- Added locked local-correction architecture and expanded brand safety.
- Preserved Prompt Library Standard v1.4 as the baseline.
