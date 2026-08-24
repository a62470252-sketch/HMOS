# HeroGenerator active source candidate

Status: `STABILIZATION_CANDIDATE`<br>
Release use: `BLOCKED`

This directory is the reviewed source-only promotion of the rescued
HeroGenerator 9.2.9 candidate. The immutable byte-for-byte evidence remains in
`stabilization/rescue/herogenerator-9.2.9-source/`; never run or edit that
evidence directory.

The active copy deliberately has no real project, visual, product, input, or
output data. Its only enabled command is configuration validation; every render,
Preview, Release, OCR, upload, and mass-generation path fails before reading
local configuration or creating output. Non-empty legacy `size_variant_sources`
are also blocked, so Batch 58/60 data cannot override the accepted
upload-Excel/WB authority.

## Safe configuration contract

The runtime accepts these explicit options:

- `--visual-config PATH` / `HOLSTORY_VISUAL_CONFIG`
- `--project-config PATH` / `HOLSTORY_PROJECT_CONFIG`
- `--project-overlay PATH` / `HOLSTORY_PROJECT_OVERLAY`
- `--product-data PATH` / `HOLSTORY_PRODUCT_DATA`
- `--runtime-root PATH` / `HOLSTORY_RUNTIME_ROOT`

For every setting, CLI takes precedence over the named environment variable,
then the documented default. The application reads only those named variables;
it never enumerates or prints the environment. Reports retain file hashes and
safe source labels, not config contents or local config paths.

Defaults are the reviewed `runtime/config.base.json` and
`runtime/project.base.json`, optional `runtime/project.local.json`,
`runtime/product_data.local.json`, and `runtime/.runtime/`. The base files are
safe deterministic stabilization inputs, not production or all-SKU geometry
authority. Their review boundary is recorded in
`config/BASE_CONFIG_REVIEW.md`. Examples in `config/examples/` remain synthetic
schema examples and are never selected automatically.

The project overlay may change only operational paths: repository root, input,
preview output, and release output. It cannot change slides, geometry,
registries, data authority, release controls, or legacy source adapters.
Input and output paths must stay inside the selected runtime root; the runtime
root itself cannot be the tracked source directory.

## Binding and physical-format contract

Non-empty product data must carry the pinned Phase 4 binding contract produced
from the accepted upload-Excel/WB matrix. The standard-library authority layer
validates every bound artwork and builds an immutable physical-format plan with
the exact Group Profile, format, orientation, six numeric sizes, and selected
size before runtime output can be created.

The physical scene key comes only from that plan. Source-image aspect ratio is
composition telemetry and cannot select or override product format. Project
`artwork_format_overrides` are blocked. A missing exact square or horizontal
scene variant fails closed instead of falling back to a vertical scene.

The standard-library geometry layer derives an immutable no-render plan from
that physical-format plan. It allocates exactly 1 cm from every side, so
35×44 cm full becomes 33×42 cm visible, and derives nine non-overlapping
source regions: centre, four returns, and four corners. The former 1.7 cm
product-depth assertion is superseded. Factual product depth is exactly 1 cm.
It stays a separate semantic field from the equal 1 cm source band and is not
used as a crop value.

This handoff does not unlock Hero geometry. Exact rational raster rounding is
now proven in a pure no-render adapter, but projection onto the factual depth,
corner realism, per-size source selection, and visual QA remain separate
unresolved gates. Legacy mirror, edge-repeat, extrapolated, flat, invented, and
full-face duplication modes are not accepted aliases for the exact source
partition.

The physical-format and geometry objects transported to a worker are strictly
type-validated, rederived from the bound product, and compared before image
loading or output creation. Runtime routing uses only the rederived plan. The
canonical geometry payload participates in every fast-cache fingerprint, so a
size or geometry change cannot reuse a stale shared-slide cache entry.

## Raster and `10+1` slide policy

`runtime/raster_geometry.py` requires exact physical source aspect and creates
nine positive half-open source-pixel rectangles with deterministic rational
half-up rounding. The rectangles cover the source once without overlap or gaps.
The module performs no I/O or rendering and does not carry product identities.

`runtime/size_slide_geometry.py` prevents logical slide `06` from reusing the
selected SKU's geometry for all six outputs. It derives one strictly validated
physical-format and exact-centimetre plan for each of the six accepted sizes,
then binds every expanded `06-WxH` slide to the matching unmodified product
variant. The six policy fingerprints and fast-cache geometry payloads are
therefore size-specific. Planning, expansion, and comparison happen before the
first output directory; sequential and fast-worker paths transport the same
frozen set. This is still a no-render, no-Release handoff.

`runtime/slide_geometry_policy.py` preserves the accepted ten shared slide IDs
plus exact-size slide `06`. Shared slides can pass only when an independently
reviewed digest of their exact effective configuration is pinned in source. A
future digest also includes the actual SHA-256 of the contained template and
optional lighting-template bytes resolved after format merge. Supplied resolved
hash fields are overwritten. The exact current vertical configurations of all
ten shared slides `01/02/03/04/05/07/08/09/10/11` are narrowly pinned for
physical-geometry independence. Historical `01/02/03/04/07/08/09/10` forms
remain separately bound as negative product-geometry or stronger
legacy-override evidence. A changed byte or config does not inherit either
finding and blocks again. Callers cannot submit a digest, turn a negative
finding into approval, or extend either scope; every square/horizontal form
remains blocked. These pins approve neither content nor rendering.

The full logical policy and all six expanded slide-`06` policies are checked
before the first output directory, and direct artwork processing rebuilds the
same six-size set before its execution lock and image I/O. Future cache
fingerprints include the raster-contract version, the exact per-output geometry
payload, and the exact slide-policy fingerprint. This is pre-render enforcement,
not a renderer unlock.

`runtime/slide_asset_runtime.py` closes the point-of-use byte boundary without
unlocking the renderer. No-write preflight produces an internal project copy
with actual asset hashes. A future execution path must present those hashes,
re-resolve the contained regular file, read and hash it again, and decode those
same verified bytes rather than reopening a path. Missing/changed bytes and
artwork-selected template variants fail before artwork or output I/O. The
decoder path retains its own stabilization lock.

The active rendering entry point still supplies one artwork source for six
sizes whose exact ratios differ. Phase 16 adds a separate standard-library,
no-write locator preflight; it does not connect source bytes to the renderer.
The standalone `runtime/size_slide_source_handoff.py` now proves the exact
one-to-one in-memory mapping from six validated opaque handles to six
`06-WxH` geometry/output bindings, while performing no path selection, byte
read, decode, or render. It is deliberately not imported by the rendering
entry point and grants no execution permission.
For all `15` selected Artworks, ignored shared/per-size locator pairs are now
populated with one reviewed master and six deterministic exact-aspect PNGs per
Artwork. All `45/45` standalone shared, six-size, and routing preflights pass.
`runtime/source_routing_handoff.py` composes each pair into the fixed 16-output
partition without decode or render. The path-free receipt is
`pipeline/all_15_local_source_preparation_receipt_v1.json`; it is not a
raster/render adapter and does not unlock the rendering entry point.
The later user-confirmed full-key/search rule keeps this receipt as historical
evidence only: exact identity is `seller type + shape family + number`, and
photobank lookup must use the six selected primary folders before
`РЕДАКТИРОВАННЫЕ` and `НЕРЕДАКТИРОВАННЫЕ`. The path-free audit
`pipeline/selected_15_photobank_priority_audit_v1.json` found only `6/15`
historical hashes matching their unique first-tier candidates. The other `9`
were subsequently rebuilt under exact one-shot user authority into a new
controlled root. The current
`pipeline/all_15_local_source_preparation_receipt_v2.json` binds all `15`
first-tier source hashes, `15` shared masters, `90` size variants, and `45/45`
passing no-render preflights. The originals and old controlled roots were not
modified. Source-use authority remained bound to the old receipt and therefore
matched only the six unchanged hashes at that checkpoint. The later exact
direct rebind now binds the v2 receipt and nine-key/hash request in
`pipeline/all_15_source_use_authority_v2.json`, so current source-use authority
is ready for `15/15`. Technical signatures remain `0/15`, external license
audit remains false, and every execution/output flag remains false. Changed
bytes still fail closed. The later configuration-only repin is recorded in
`pipeline/all_15_local_source_preparation_receipt_v3.json`: it preserves the
v2 source-authority hashes and binds the current Product Data workbook and
all-15 source-stage index without changing any source bytes.
`runtime/photobank_identity_policy.py` exposes the pure identity and exact tier
constants; it performs no filesystem access, decode, transform, or render.
The separate standard-library `runtime/source_provenance_preflight.py`
historically re-found the prior receipt's exact source hashes and inspected
only JPEG/PNG structure and embedded provenance containers. That accepted
path-free observation found no embedded C2PA/JUMBF manifest in the prior set;
it is not silently relabelled as a current observation for the nine changed
hashes. Direct current source-use authority does not depend on that manifest,
while signature validation and provenance approval remain false. The module
performs no pixel decode, write, render, or publication action.
`runtime/generator_source_integration.py` is the next isolated preparation
boundary. It binds all `16` path-free source fingerprints to the exact
transported geometry-policy fingerprints and can reverify shared bytes without
decoding them. Independent policy recomputation remains required. The plan is
immutable and non-serializable. It truthfully reports that
its reader is prepared while ordinary-entry source selection and execution are
not connected. The later user-authorized core boundary imports the module and
lets `process_artwork` purely revalidate one exact already-built plan before
the closed execution lock; it does not call the reader or decode source bytes.
The tracked `runtime/source_routing_preflight.py` command reproduces this
combined validation from the three ignored local bindings and prints only
aggregate state; it performs no decode, render, or write.
The companion `runtime/batch_source_stage_preflight.py` exact-hash binds the
accepted ignored all-15 stage index and revalidates all fifteen locator pairs
into `240` path-free routes. `project_generator.py` may invoke it only through
the explicit `--source-stage-index --validate-config-only` envelope, after its
execution lock. Fast workers and every render-like option are rejected; the
full 240-route batch plan is not passed to `process_artwork` and grants no decode, render,
Preview, WB, Release, or push authority. A separate in-memory process argument
now exists only for pure validation before the lock; the ordinary entry does
not construct it and fast workers do not receive it. The accepted locked
source-stage validation now constructs that plan for Artwork `1042` only and
passes it through `process_artwork` with the exact internal no-render flag; it
returns before source-byte access or output creation.
The frozen runtime launcher now permits exactly that same no-write source-stage
envelope after complete dependency-tree and module-origin verification. One
local run passed for all `15` Artworks / `240` routes; no plan reaches the
renderer and no output is created. The later run also passed the exact
Artwork `1042` plan through the locked process validator without decode.
The standalone preflight also accepts one exact optional `--scope` value:
`SOURCE_PREP_1`, `PROFILE_PREP_5`, or `MATRIX_PREP_15`. It projects the same
sealed parent plan into `16/80/240` path-free routes and keeps every execution
flag false; the current tracked results are
`pipeline/all_15_batch_source_stage_preflight_v4.json` and
`pipeline/all_15_batch_stage_projection_v4.json`.

Seven later decision-hash-bound one-shot entries were exact exceptions to those
ordinary no-decode rules for Artwork `1042` / `28 x 35 cm` local Previews only.
Each revalidated the stage-selected plan and point-of-use source bytes, passed
those bytes directly to the in-memory decoder, and kept fast workers disabled.
Every run completed with zero WB, Release, publication, and push actions. All
seven capabilities are consumed; the ordinary generator remains locked and no
new Preview is authorized. Preview `R7` visually confirms the current source,
marketplace copy, corrected slide `06`, slides `02` through `11`, and the
corrected mobile slide `01`. All four feature labels are readable above the
Preview watermark at `320/375/430 px`; the pilot visual-QA blocker is closed.
This does not complete visual QA for the other fourteen Artworks.

The completed Preview retains its exact historical code and Registry binding.
Because no separately stored old generator file existed, the bound code is an
explicitly labelled after-the-event reconstruction accepted only by exact
SHA-256 in `pipeline/reconstructed_preview_7_generator_binding_v1.json`; it is
not an active execution candidate. The active `project_generator.py` remains
bound to the current Approved Registry.

The current no-effect readiness integration is recorded in
`pipeline/controlled_1_5_15_readiness_v13.json`. The runtime now consumes the
exact all-15 Registry-to-stage result and the accepted Preview `R7` pilot review,
so it reports Registry `15/15` and manual visual QA `1/15` without reading
pixels or producing output. All controlled stages remain blocked: stage `1`
still needs point-of-use source revalidation and separate exact execution
authority, while stages `5` and `15` also need batch visual QA.

`runtime/slide_source_routing.py` separately records the held logical source
partition: seven shared Artwork-pixel slides, logical `06` as exact-size
geometry evidence only, and `07/08/11` as source-independent. It grants no I/O
or execution authority. The locked generator preparation now keeps Artwork
accent and fast-cache source identity out of `06/07/08/11`, but batch preflight
still inspects candidate Artwork before the future locator/routing integration;
there is no end-to-end no-read claim yet.

For a directly user-authorized one-exact-SKU pilot only,
`runtime/single_sku_source_preflight.py` is a second, narrower no-write command.
Its explicitly selected ignored
`single_sku_source_geometry_locator.local.json` contains one Artwork and one
size record. Before opening PNG bytes, the public pipeline selector reads only
the pinned tracked accepted matrix, rebuilds the exact six-variant product in
memory, and selects that exact numeric size. It never infers the SKU from a
`4:5` raster or filename. It additionally requires the exact user-confirmed
technical source extent and `WB_NOT_ASSIGNED`; a different same-ratio extent or
assigned WB identity fails closed. Its public API has no repository-root
override. The summary contains counts only: one selected source, five blocked
sizes, and zero content/provenance/visual/render/package/WB/push/publication/
Release permissions. This does not modify or weaken the existing six-size
source locator.

`runtime/source_geometry_authority.py` defines the preceding path-free gate. It
accepts exactly six frozen size/SHA-256/pixel-extent records and derives all six
exact geometry and raster plans. It omits paths and raw business identities and
always leaves locator validation, content review, visual QA, render, and Release
false. Passing this gate proves compatibility only, not source provenance.

`runtime/source_locator_runtime.py` is the next no-render boundary. It validates
one explicitly selected ignored locator against the exact bound Artwork and six
sizes, a dedicated source-root marker, contained regular PNG files, actual
SHA-256 values, PNG container dimensions, and the path-free geometry contract.
Paths and source bytes are hidden from repr and aggregate summaries; a
point-of-use reader rechecks bytes before returning them. The separate
`runtime/source_locator_preflight.py` command now validates the locator against
the exact ignored bound-product catalog and prints only aggregate status. It
imports no renderer or image library, performs no writes, and still records
content review, provenance approval, visual QA, render, and Release as false.
The render generator does not import or consume this plan.

Select paths explicitly or through the two named path variables; never place
values in tracked files:

```powershell
$env:HOLSTORY_PRODUCT_DATA='<LOCAL_PATH_TO_PRODUCT_DATA>'
$env:HOLSTORY_SOURCE_GEOMETRY_LOCATOR='<LOCAL_PATH_TO_SOURCE_GEOMETRY_LOCATOR>'
python generator/runtime/source_locator_preflight.py
```

After a recorded direct user authorization, the separate one-SKU integrity
preflight uses only its one named locator variable:

```powershell
$env:HOLSTORY_SINGLE_SKU_SOURCE_LOCATOR='<LOCAL_SINGLE_SKU_LOCATOR>'
python generator/runtime/single_sku_source_preflight.py
```

This command does not install OpenCV/Pillow, decode, render, write a package, or
perform a WB/network action. A passing result is not an execution unlock.

`runtime/single_sku_content_inspection.py` is the locked Phase 24 coordinator.
Its public library function `prepare_single_sku_content_inspection` is
technically callable, but Phase 24 permits and tests ticket preparation only
with synthetic fixtures. Runtime policy prohibits real or private input until
all later gates and the new exact one-shot `USER_CONFIRMED` unlock are complete.
The production CLI has no ticket-preparation path, accepts no locator, loader,
OpenCV, GUI, or output argument, reads no private input, and returns only
value-free aggregate counters. Its status is
`SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK`, with one
recorded usage-rights confirmation but zero source, prepared-ticket,
strict-ticket-pass, real-decode, decoded-source, content-review, visual-QA,
render, package, WB, publication, push, and Release counts.

The synthetic tests prepare an opaque ticket for a metadata-free,
noninterlaced `900 x 1125`, 8-bit `GRAY`/`RGB`/`RGBA` PNG whose allowed chunk
sequence is `IHDR`, contiguous `IDAT`, `IEND`. Container CRC, bounded zlib
completion, exact inflated length, and row-filter bytes are checked without
pixel reconstruction or native decode. All eight of eight (`8/8 PASS`)
source-bearing opaque types fail closed under pickle and generic serialization.
The surrounding path/open identity checks are partial TOCTOU hardening, not
final Win32 handle or
AppContainer proof, and `run_restricted_decode_worker` remains unconditionally
locked with `SCI006_RESTRICTED_WORKER_LOCKED`.

The existing isolated OpenCV target is compatibility evidence, not a trust
anchor. A future one-shot real decode requires a new exact `USER_CONFIRMED`
unlock and separately authorized Windows AppContainer/no-capability worker,
self-contained Python + NumPy + OpenCV bundle, external pinned dependency
manifest, isolated `-I -S -B` launch, negative tests, and stronger handle and
isolation proof. No content or visual result has been reviewed.

## Current test boundary

Run the standard-library checks without rendering:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s generator/tests -v
```

The current suite contains `732` tests. `717` ordinary tests pass under the
standard runner; the `15` runtime-binding tests pass under their required
isolated frozen interpreter. The exact controlled Stage-15 run is complete and
verified at `240/240` PNG outputs, but it grants no general render, WB, Release,
publication, upload or push capability.

Legacy `.bat` launchers were not promoted because they can install dependencies,
create files, open windows, or invoke OCR. Retained historical operator/version
filenames are governed by `runtime/AGENTS.md` and
`runtime/LEGACY_FILES_QUARANTINE.md`; they are searchable evidence only and
their commands must not be followed. Byte-exact originals remain in immutable
rescue evidence. The exact accepted upload-Excel/WB binding-to-format handoff is
connected only inside the no-write authority boundary. A renderer smoke test
remains blocked until continuous source-wrap is proven, an approved one-shot
worker and trust anchor exist, and a separate execution unlock is reviewed. The
no-write
binding planner and exact SKU `10+1` planner do not unlock rendering or package
writes.

Publication, Release rendering, WB upload, and mass generation remain blocked.

The exact owner-confirmed KИ1042 marketplace-copy package remains active in the
locked path with its six size-specific seller articles. A separate 2026-08-24
Approval now connects working copy v1 for the remaining 14 Artworks without
render. It adds approved titles, plots, categories, WB picture values, SEO,
descriptions and `84` deterministic six-size marketplace names; `518` and `525`
use category `Животные`. Individual copy is therefore configured for `15/15`
Artworks. No WB article, barcode or corporate identifier is invented. This is
configuration authority only: batch visual QA, Stage-15 execution, WB,
Release, publication and push remain blocked.
