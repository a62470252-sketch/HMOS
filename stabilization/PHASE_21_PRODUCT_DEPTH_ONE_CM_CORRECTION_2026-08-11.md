# Phase 21 — product-depth correction to one centimetre

Date: 2026-08-11<br>
Status: `PASS_REVIEWED_LOCAL_NO_PUSH`<br>
Release: `BLOCKED`

## User-confirmed correction

The factual physical depth/thickness of the HOLSTORY product is exactly
`1 cm`. The former `1.7 cm` assertion is false for the current project
scope.

The source band and product depth remain separate semantic fields, but both
have the exact value `1 cm`:

- source band controls the non-overlapping source/raster partition;
- product depth describes the factual physical side.

For a `35×44 cm` full source, the visible front remains `33×42 cm`.

## No-render implementation

- `PRODUCT_DEPTH_CM` is corrected to exact `Decimal("1")`.
- Product-depth provenance now points to the direct user-confirmed decision.
- Exact-geometry plan, provenance, and canonical payload versions are `1.1`.
- Old version-`1.0` plans and noncanonical depth values fail closed.
- Raster partitioning still reads only the source band and does not use product
  depth in pixel-cut mathematics.
- Source band and product depth remain separately named and validated despite
  their equal value.

## Supersession boundary

The governing decision supersedes only the numerical `1.7 cm` depth claim in
Production Rules `PR-10-004`, dependent prompt/QA wording, the previous
slide-`06` handoff wording, and active generator/project memory. Historical
versioned files remain evidence and are not current authority for depth.

All other product geometry, content, identity, Media Master, and safety
decisions remain unchanged.

## Verification

- Focused geometry/raster/downstream suites: `104/104 PASS`.
- Full generator suite: `251/251 PASS`.
- Full safe suites: `251` generator + `77` pipeline + `19` stabilization =
  `347/347 PASS`.
- Independent read-only review: `APPROVE`; `P0/P1/P2 = 0/0/0`.
- No source image, real locator, renderer, OCR, network, profile, WB, or
  Release operation was executed.

## Remaining boundary

The numeric Hero mismatch is removed: one centimetre of source return
corresponds to one centimetre of factual side depth. Corner folding,
destination projection, camera perspective, source provenance, shared-slide
architecture, redesigned assets, and visual QA remain unresolved.

Renderer execution, real-data use, profile apply, package emission, WB upload,
publication, push, and Release remain blocked.

The governing decision is
`decisions/2026-08-11-product-depth-one-cm-correction.md`.
