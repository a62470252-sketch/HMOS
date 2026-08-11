# Per-size source geometry local locator

Status: `NO_WRITE_PREFLIGHT_CONNECTED / NO_RENDER`<br>
Release: `BLOCKED`

The tracked example is `examples/source_geometry_locator.example.json`. It is
schema evidence only and is deliberately invalid for real use because it
contains placeholders. Never rename or commit a populated copy.

A real file must use the exact ignored name
`source_geometry_locator.local.json` and be selected explicitly by a trusted
caller or by the single named environment variable
`HOLSTORY_SOURCE_GEOMETRY_LOCATOR`. There is no implicit default and the module
does not enumerate the environment. The integration candidate adds the exact
root `.gitignore` rule `**/source_geometry_locator.local.json`; near-name example
and backup files are not covered by that rule.

The local file maps one already-bound exact Artwork identity to exactly six
size records. It cannot introduce a seventh size or change format, profile,
seller article, WB identity, barcode, or physical dimensions. Each record
contains a relative PNG path, expected SHA-256, pixel extent, exact physical
size, and the fixed role
`FULL_CONTINUOUS_SOURCE_FOR_EXACT_PHYSICAL_SIZE`.

`source_root` must be an absolute dedicated directory outside the tracked
repository. It must contain the exact UTF-8 marker file
`.hmos-controlled-per-size-source-root` with the bytes:

```text
HMOS CONTROLLED PER-SIZE SOURCES ONLY
```

Every source must be a contained, regular, non-reparse PNG file. Phase 11 checks
its full-file SHA-256, PNG chunk CRCs, IHDR dimensions, exact six-size set, and
the Phase 9 exact-aspect geometry/raster contract. Before later consumption,
`read_verified_source_bytes()` reopens and rechecks the file and returns the
verified bytes through a safe-repr payload.

The standard-library command `generator/runtime/source_locator_preflight.py`
selects ignored bound product data by `--product-data` or
`HOLSTORY_PRODUCT_DATA`, selects this locator by `--source-locator` or the named
locator variable, exact-matches the locator Artwork to one already validated
catalog record, and emits only a path-free aggregate JSON result. It never
imports Hero/OpenCV/Pillow, never writes, and never passes source bytes to the
renderer.

The plan intentionally records `source_content_reviewed = false`,
`source_provenance_approved = false`, `visual_qa_passed = false`,
`render_execution_allowed = false`, and `release_execution_allowed = false`.
Passing it proves locator integrity and geometric compatibility only. It does
not prove that the pixels depict the correct Artwork, satisfy visual policy, or
may be rendered or released.

Phase 11 supports PNG only. JPEG/WebP and cloud-placeholder/reparse sources fail
closed until a separately reviewed reader is added; a user may instead place a
hydrated reviewed PNG in the dedicated controlled root.
