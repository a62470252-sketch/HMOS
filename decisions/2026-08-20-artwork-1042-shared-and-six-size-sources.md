# Decision: Accept prepared shared and six-size sources for Artwork 1042

Date: 2026-08-20

Status: `ACCEPTED`

## User authority

The user identified the local source bank, confirmed that no separate rights
clearance is required for these artworks, and explicitly authorized preparation
of the six accepted size variants. This supersedes the earlier statement that
only one usable size source was available for Artwork `1042`.

This authority is limited to local source preparation and no-write validation.
It does not authorize renderer execution, Preview, package emission, WB
activity, publication, Git push, or Release.

## Accepted source and deterministic preparation

One exact RGB8 PNG for Artwork `1042` was selected from the user-designated
source bank. The original is `4000 x 5000` pixels, `26,515,966` bytes, with
SHA-256
`da51831a8d5e7e151d8de2a07662e156d1eeddf17e4948499a184a59482b0fdf`.
It was visually inspected as flat Artwork content rather than a canvas mockup,
frame, rear view, room scene, or product photograph.

The preparation used Pillow `12.3.0` under isolated Python `3.12.13` with
`-I -B`. It performed only deterministic RGB re-encoding, metadata removal,
and centered integer-pixel cropping to each accepted physical aspect. It did
not use generative AI, resampling, stretching, padding, mirroring, edge
repetition, extrapolation, or invented pixels. The original file hash was
verified unchanged after preparation.

| Role / size | Pixel extent | Crop in original pixels | SHA-256 |
|---|---:|---:|---|
| shared master | `4000 x 5000` | full source | `f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09` |
| `28 x 35 cm` | `4000 x 5000` | `[0,0,4000,5000]` | `f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09` |
| `35 x 44 cm` | `3955 x 4972` | `[22,14,3977,4986]` | `cbcfd8e84208e5bf2e4d412f818d8219a92131727c2527ab889611f47df3b637` |
| `44 x 55 cm` | `4000 x 5000` | `[0,0,4000,5000]` | `f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09` |
| `55 x 70 cm` | `3927 x 4998` | `[36,1,3963,4999]` | `c9d52faa8fc8fd299d4b70dddf9d9f41a5396e8fd82a78ec7ab05bd5ac575459` |
| `80 x 100 cm` | `4000 x 5000` | `[0,0,4000,5000]` | `f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09` |
| `100 x 120 cm` | `4000 x 4800` | `[0,100,4000,4900]` | `fd1d1dd4dc4b24fb2fef475906f4e54c11aab04ccbea3068184c28df0daf0b21` |

Every prepared PNG is RGB8 and contains only `IHDR`, `IDAT`, and `IEND` PNG
chunks. The three nontrivial centered crops (`35 x 44`, `55 x 70`, and
`100 x 120`) were visually checked for preserved subject balance and absence
of stretching or crop artifacts. The three `4:5` sizes are byte-identical to
the shared master.

## Local bindings and preflight result

The prepared files reside outside the repository in two dedicated marked
local roots: one shared-master root and one per-size root. Exact ignored local
files bind them to the canonical product data:

- `generator/runtime/shared_artwork_source_locator.local.json`;
- `generator/runtime/source_geometry_locator.local.json`;
- `generator/runtime/product_data.local.json`.

The shared locator returned
`SHARED_ARTWORK_SOURCE_PREFLIGHT_PASS_NO_DECODE_NO_RENDER`. The per-size
locator returned `SOURCE_LOCATOR_PREFLIGHT_PASS_NO_RENDER` with six sources,
four distinct source digests, exact Artwork identity, exact six-size geometry,
and all file hashes and PNG containers validated.

The technical locator fields `source_content_reviewed`,
`source_provenance_approved`, and `visual_qa_passed` remain `false` by design.
The user's direct rights statement is the governing usage authority; it is not
rewritten into a caller-controlled locator boolean. The narrow visual result
above applies only to the source master and deterministic crops, not to any
composed slide or card.

## Combined no-I/O handoff

`generator/runtime/source_routing_handoff.py` now composes the reviewed logical
routing plan, the shared source plan, and the six-size `06-WxH` handoff. The
actual local Artwork `1042` inputs return
`SIXTEEN_OUTPUT_SOURCE_ROUTING_BOUND_NO_IO_NO_DECODE`: seven shared Artwork
outputs, six exact-size geometry-evidence outputs, and three source-independent
outputs. The plan contains only path-free fingerprints and aggregate state.

The tracked `generator/runtime/source_routing_preflight.py` command reproduces
the same result directly from the three ignored local bindings. Its actual
Artwork `1042` run returned
`SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER`; no external evidence-only
script is required for future repetition.

The combined handoff still does not enter `project_generator.py`, read source
bytes at point of use, decode, or render. Geometry-policy revalidation and
point-of-use source revalidation remain explicitly required. Any later real
decode/render requires its own reviewed execution transition and composed
content/mobile/visual QA. Release remains blocked.
