# Phases 6-8 — no-render raster and slide-geometry preflight

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE_AWAITING_CANONICAL_INTEGRATION`<br>
Release: `BLOCKED`

## Implemented candidate

- `generator/runtime/raster_geometry.py` converts the accepted exact-centimetre
  plan to an immutable 3x3 half-open pixel partition without OpenCV, Pillow,
  paths, environment variables, files, or rendering.
- `generator/runtime/slide_geometry_policy.py` independently derives whether an
  effective slide is geometry-bearing, geometry-neutral, or unproven. Neutral
  authority cannot be supplied by a caller; the reviewed pin set is empty.
- `generator/runtime/project_generator.py` prevalidates the complete accepted
  10+1 slide policy before the first output directory, locks direct artwork
  processing before image I/O, prepares the raster boundary after a future
  deliberate unlock, and includes policy/raster contract versions in fast-cache
  identity.
- The global execution lock explicitly retains per-size source allocation,
  slide certification, exact geometry, and independent visual QA as separate
  prerequisites.

## Verified invariants

- exact physical source aspect only; no tolerance, crop, stretch, or padding;
- deterministic rational half-up rounding with no `max(1)` correction;
- nine positive rectangles cover the complete source exactly once;
- the four corner regions have unique real-source ownership;
- product depth `1.7 cm` is not used in crop mathematics;
- accepted shared IDs remain `01/02/03/04/05/07/08/09/10/11` and exact-size
  slide remains `06`;
- disabled slides, normalized renderer aliases, legacy geometry keys/modes,
  arbitrary mappings, forged plans, and untrusted fingerprints fail closed;
- current shared-slide candidates cannot self-certify.

## Isolated verification

- 134 standard-library/synthetic generator tests passed;
- 26 Python files passed AST parsing;
- 25 JSON files parsed successfully;
- candidate differs from the Phase 4 canonical generator in 13 files, with no
  deletion;
- added-line scans found zero secret-like values, zero user/machine paths, and
  zero trailing-whitespace findings;
- no renderer, OpenCV, OCR, real product data, real source locator, network,
  package writer, Release path, or WB operation ran.

These counts describe the isolated candidate. Canonical test and staged-gate
counts must be recorded only after the exact reviewed file set is integrated.

## Remaining pre-unlock blockers

1. No shared slide has a pinned geometry-neutral certification.
2. Six size-specific outputs cannot use one source file as exact geometry
   authority; the selected-SKU or reviewed per-size source contract is absent.
3. The raster partition is not connected to an accepted Hero projection, and
   corner optics remain visual-QA pending.
4. The controlled Python runtime still has no reviewed OpenCV installation.

No blocker permits fallback to legacy wrap modes or changes the accepted
`10+1` package composition.
