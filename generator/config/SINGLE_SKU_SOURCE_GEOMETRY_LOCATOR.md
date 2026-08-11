# One exact-SKU source geometry local locator

Status: `CANDIDATE / USER-AUTHORIZED PILOT ONLY / NO_WRITE / NO_RENDER`
Release: `BLOCKED`

The tracked example is
`examples/single_sku_source_geometry_locator.example.json`. It contains
placeholders and is deliberately invalid for runtime use. The tracked schema is
`single_sku_source_geometry_locator.schema.json`; runtime validation remains
pure standard library and does not depend on a JSON-Schema package.

A populated file must use the exact ignored filename
`single_sku_source_geometry_locator.local.json`. It can be selected only by
`--source-locator` or the single named variable
`HOLSTORY_SINGLE_SKU_SOURCE_LOCATOR`. There is no implicit default, environment
enumeration, or recursive source discovery. The exact root ignore rule is:

```gitignore
**/single_sku_source_geometry_locator.local.json
```

The runtime and schema pin the exact user-confirmed Artwork, physical size, and
`900 x 1125` technical source extent recorded by
`decisions/2026-08-11-one-exact-sku-pilot.md`. The private locator remains the
sole authority for the contained path and full-file digest; neither value is
copied into tracked code or public output. The operational selector reads only
the pinned tracked accepted matrix and rebuilds its binding in memory through
the existing no-write matrix chain. No Upload/WB workbook, profile,
`product_data.local.json`, Registry, network, or WB cabinet access is used. The
returned binding object has a safe identity-free representation; public
summaries contain only counts.

The matrix-bound product record, not the image, establishes the exact SKU and
numeric dimensions. Filename text, seller-article parsing, pixels, aspect, or
metadata cannot select or redefine a size. In particular, one `4:5` raster
cannot distinguish between accepted physical sizes that share that ratio. The
other five exact sizes remain explicitly blocked.

`source_root` reuses the six-size controlled-root boundary. It is a dedicated
absolute directory outside the tracked repository, is not a filesystem root or
reparse point, and contains the regular non-reparse UTF-8 marker
`.hmos-controlled-per-size-source-root` with the exact bytes:

```text
HMOS CONTROLLED PER-SIZE SOURCES ONLY
```

The repository boundary is fixed by the runtime module. The public preflight
API has no caller-supplied repository-root override.

The record uses a contained relative path to a regular, hydrated, non-reparse
PNG. Validation first requires the locator extent to equal the pinned
`900 x 1125` extent, then reuses the current size limits and checks path
containment, PNG chunk ordering and CRC, IHDR dimensions, full-file SHA-256,
exact physical aspect, and deterministic one-centimetre raster partition. A
different extent is rejected even when it is also exactly `4:5`. Crop,
stretch, padding, mirror, outpainting, extrapolation, edge repeat, JPEG/WebP,
and cloud placeholders remain invalid alternatives.

The successful result contains fixed status plus counts only. It never contains
a path, filename, Artwork/SKU/seller/WB identity, barcode, digest, metadata, or
source bytes. The current authority is exactly `WB_NOT_ASSIGNED`: the bound
record must report zero assigned and one unassigned. An assigned WB identity is
rejected rather than generalized. The successful unassigned state still keeps
content review, provenance approval, visual QA, rendering, package emission, WB
action, publication, push, and Release at zero.

Direct user authorization for the one-SKU pilot is mandatory before this
preflight may inspect a populated locator. That authorization does not permit
OpenCV/Pillow installation, OCR, Hero, rendering, file creation/copy, package
emission, WB action, network access, push, publication, or Release.

This separate locator does not relax or replace
`source_geometry_locator.local.json`; the existing six-size locator and its
preflight retain their exact six-record behavior unchanged.
