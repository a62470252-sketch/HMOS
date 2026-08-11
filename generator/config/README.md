# Generator configuration examples

All JSON files in `examples/` contain synthetic values or placeholders only.
They document shape and types; they are not selected by the application and
must not be renamed into production base files without a separate review.

Real controlled product data belongs in ignored local files. Never commit API
keys, tokens, passwords, cookies, connection strings, real `.env` files, WB
exports, upload workbooks, seller articles, barcodes, or local source paths.

The active stabilization split is:

- reviewed tracked `../runtime/config.base.json`: deterministic renderer defaults,
  explicitly not all-SKU geometry authority;
- reviewed tracked `../runtime/project.base.json`: card layouts and current
  safety contract, with
  `size_variant_sources: []`;
- ignored `project.local.json`: operational paths only;
- ignored `product_data.local.json`: controlled local product facts;
- ignored `.runtime/`: inputs, caches, approvals, diagnostics and outputs.

A non-empty local product catalog is not a free-form override. It must contain
the exact pinned binding marker and bound physical-format records produced by
the reviewed, pinned no-write contract derived from the accepted matrix.
Missing or changed provenance, format, orientation, numeric size, or selected
identity blocks validation. A partial WB article/barcode pair also blocks;
having both fields absent is valid prepared-product state, but keeps Release
blocked. An empty synthetic example remains valid for schema-only configuration
checks.

The review and provenance boundary is recorded in `BASE_CONFIG_REVIEW.md`.
These base files make no claim of render, visual-QA, or Release approval.

All visual, project, overlay, and product JSON inputs reject duplicate keys.
The validation error never includes the duplicate key or its value.

Static physical-front dimensions, `wrap_thickness`, legacy wrap modes, rounded
bleed fractions, and format-variant visual geometry in these inherited files
are renderer defaults only. They cannot override the Phase 4 physical-format
plan or the Phase 5 exact-centimetre geometry plan and remain blocked from
renderer execution until replaced by a reviewed adapter.
Examples never authorize Release or real-data execution.

No config or local overlay may certify a shared slide as geometry-neutral or
select a legacy wrap mode. Neutral certification is an exact reviewed digest
pinned in source code and bound to generator-verified template and optional
lighting-template hashes; a config-provided resolved hash is overwritten and
has no authority. The current pin set contains only `05/vertical` and
`11/vertical`, and only for physical-geometry independence; any config or asset
change blocks them again. Likewise, a path alone is not a per-size source
authority. Any future selected-SKU or six-size source locator must be ignored
locally, contained, hash-checked, and bound to the exact Artwork + physical-size
record before raster planning.

The exact current `07/vertical` and `08/vertical` configs and template hashes
are pinned only as negative findings. Their reviewed pixels visibly encode
product form, so they fail the accepted shared-slide contract with
`GEOMETRY_SHARED_ASSET_CONFLICT`. This is not an exact-SKU approval. Any changed
config or asset becomes unproven and stays blocked until a separate review.

Resolved slide-asset hash fields are internal preflight results, not accepted
config or overlay inputs. The point-of-use loader requires them before path
access, rechecks the current bytes, and passes only those bytes to the image
decoder. Configured artwork-selected `template_variants` remain blocked because
their selection would occur after the certified effective-slide boundary.

Logical slide `06` is explicitly declared `EXACT_SKU_GEOMETRY` in the reviewed
base project. Config and overlays may not downgrade that declaration or supply a
geometry digest. The generator derives six separate plans from the accepted
numeric size records, expands `06` once per exact size, and requires each
expanded variant to match the already validated product variant byte-for-value
at the identity fields. The declaration and derived plans grant no render or
Release permission.

The Phase 11 schema-only locator example is
`examples/source_geometry_locator.example.json`; operating rules are in
`SOURCE_GEOMETRY_LOCATOR.md`. A populated file must use the exact name
`source_geometry_locator.local.json`, remain ignored, and be selected
explicitly. The root ignore contract now contains the exact filename pattern.
The tracked example is never a runtime default. The standalone
`runtime/source_locator_preflight.py` may validate a selected local locator
against selected ignored product data without renderer imports or writes; its
aggregate PASS is not content, provenance, visual-QA, render, or Release
approval.

The separately user-authorized one-SKU pilot uses the tracked placeholder
`examples/single_sku_source_geometry_locator.example.json`, schema
`single_sku_source_geometry_locator.schema.json`, and operating rules in
`SINGLE_SKU_SOURCE_GEOMETRY_LOCATOR.md`. A populated locator must use the exact
ignored name `single_sku_source_geometry_locator.local.json` and explicit
selection or `HOLSTORY_SINGLE_SKU_SOURCE_LOCATOR`; it has no default. Its one
Artwork/size request is checked against the pinned tracked accepted matrix by a
no-write pipeline selector before source bytes are opened. It does not use
`product_data.local.json`, Upload/WB workbooks, profiles, Registry, image ratio,
or filename parsing as pilot authority. The current six-size locator and
preflight remain unchanged.

The one-SKU schema and runtime also pin the exact user-confirmed technical
extent. Another extent fails even when it has the same `4:5` ratio. The current
bound state must remain `WB_NOT_ASSIGNED`, and the public API cannot replace its
module-fixed repository boundary.

Passing the single-SKU preflight reports one source and five blocked sizes. It
does not approve content, provenance, visual QA, OpenCV/Pillow, OCR, Hero,
rendering, package emission, WB action, push, publication, or Release.
