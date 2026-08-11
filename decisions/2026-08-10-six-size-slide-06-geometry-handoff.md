# Decision: six independent exact-geometry plans for slide 06

Date: 2026-08-10<br>
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`

## Decision

Logical slide `06` represents six size-specific Media Masters. The geometry of
the currently selected SKU must not be reused as authority for the other five
outputs. Each accepted physical size therefore receives its own immutable
physical-format plan, exact-centimetre plan, canonical digest, and effective
slide-policy fingerprint.

The active-development contract is:

1. The source is one strictly validated `PhysicalFormatPlan` containing exactly
   the six accepted numeric sizes for one Artwork and format. No seller-article,
   display-size, source-image, path, environment, or config parsing may create a
   physical size.
2. A pure standard-library boundary derives six independent selected-size plans
   and six exact geometry plans. Every plan retains the accepted binding marker,
   exact Artwork/Profile/format routing, one-centimetre source partition,
   separate one-centimetre product depth, and all no-render/no-Release flags.
3. The logical project declares slide `06` as `EXACT_SKU_GEOMETRY`, expands it
   exactly once for each of the six sizes, and uses canonical output identities
   `06-WxH`.
4. Each expanded slide must carry the exact unmodified validated product variant
   for the same numeric size. Size/source-size strings, exact seller identity,
   optional WB pair, format, source marker, verification flag, and Release block
   must match. Missing, duplicate, partial, normalized, or substituted identity
   facts fail closed.
5. Planning, expansion, all six policy checks, and fingerprint creation happen
   before the first output directory. Direct processing rebuilds and compares
   the same set before its execution lock and before image or output I/O.
6. Sequential and fast-worker paths transport the same frozen set. Each
   size-specific cache fingerprint uses that output's exact geometry payload and
   policy fingerprint, never the selected SKU's plan for all six outputs.
7. Errors and summaries remain value-free. The boundary performs no filesystem,
   image, renderer, OCR, network, WB, or Release operation.

The accepted Media Master composition is unchanged: one Artwork-format still
has ten shared masters plus six size-specific slide-`06` masters, while each
SKU package still contains the same ten shared cards plus exactly one slide
`06` for that SKU's size.

## Explicit limits

This is a no-render handoff behind the existing stabilization execution lock.
It does not approve a source image, content, claims, shared-slide neutrality,
Hero projection, corner mapping, OpenCV, visual QA, Release, package emission,
WB upload, or network push. It does not certify the remaining shared slides and
does not make the full project renderable.

## Supersession

The later user-confirmed
`2026-08-11-product-depth-one-cm-correction.md` supersedes only this record's
former `1.7 cm` product-depth value. Source band and product depth remain
separate fields, both with the factual value `1 cm`.

This decision supersedes only the implementation assumption that one selected
SKU geometry plan could represent all six expanded slide-`06` outputs. It does
not supersede the accepted product-data, `10+1`, physical-geometry, raster,
source-locator, asset-byte, or Release decisions.
