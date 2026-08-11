# Decision: factual product depth is one centimetre

Date: 2026-08-11<br>
Status: `USER_CONFIRMED`<br>
Release effect: none; Release remains `BLOCKED`

## Direct user correction

The factual physical depth/thickness of the HOLSTORY product is exactly
`1 cm`. A `1.7 cm` product depth does not exist in the current project
scope and must not be used as geometry, copy, QA, prompt, renderer, or Release
authority.

The continuous source band and the physical product depth remain separate
semantic fields:

- `source_band_cm_each_side = 1` controls the source partition and raster
  cuts;
- `product_depth_cm = 1` describes the factual physical side depth.

Their equal numeric value does not allow one field to substitute for the other.
The visible-front calculation remains based only on the source band:
`35×44 cm` full becomes `33×42 cm` visible.

## Implementation boundary

The exact-geometry plan, provenance envelope, and canonical payload must move
to version `1.1`. Version `1.0` plans and fingerprints carry the superseded
depth fact and must fail closed.

The raster partition continues to use only the source band. Product depth must
not enter crop or pixel-cut mathematics. A later side-surface projection may
use the factual one-centimetre depth only after its corner topology, scene
projection, source-byte provenance, and visual QA are separately reviewed.

## Supersession

This decision supersedes only the `1.7 cm` thickness/depth assertion in:

- Production Rules `PR-10-004` and dependent Approved prompt/QA wording;
- `decisions/2026-08-10-six-size-slide-06-geometry-handoff.md`;
- active generator geometry/provenance assertions and project-memory
  statements derived from those records.

Those documents retain authority for their other stated scopes. Historical
evidence may retain the old text, but it is not current depth authority.

## Explicit limits

This correction does not approve source files, content, provenance, Hero
projection, corner optics, OpenCV, rendering, visual QA, profile apply, package
emission, WB upload, publication, push, or Release.
