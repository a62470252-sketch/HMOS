# Generator runtime source

Status: `STABILIZATION_CANDIDATE`

Execution: `BLOCKED_STABILIZATION_NO_RENDER`

This directory contains source and static templates only. Do not place real
product data, credentials, input images, output, approvals, caches, or local
configuration here. Those values belong in an ignored runtime directory and
must never be committed.

The active render command currently permits configuration validation only. A
separate standard-library `source_locator_preflight.py` command may read one
explicitly selected ignored product catalog, exact locator, and its six PNG
files to validate identity/hash/geometry without decoding or writing. The exact
upload-Excel/WB binding, physical-format plan, exact-centimetre geometry, six
size-specific slide-`06` plans, and point-of-use asset checks otherwise remain
inside no-write boundaries. `size_slide_source_handoff.py` can bind six already
validated opaque handles to six exact `06-WxH` outputs in memory, but it cannot
select or read a path, decode, render, or enter a worker job, and the active
generator does not consume it. `source_routing_handoff.py` additionally binds
one verified shared-source plan, those six exact-size evidence records, and the
three source-independent slides into 16 path-free output fingerprints. The
actual local Artwork `1042` plans pass this no-I/O/no-decode mapping. Rendering,
Preview, Release, OCR, uploads, and
mass generation remain blocked pending approved source content, composed-slide
content/visual QA, and an explicit execution unlock. All ten exact replacement
vertical shared forms `01/02/03/04/05/07/08/09/10/11` now have narrow
geometry-neutral pins; the historical product-bearing forms of
`01/02/03/04/07/08/09/10` remain negative evidence. Changed forms block rather
than inheriting either result.

The exact text-free slide-`06` follow-up is active at no-render scope. It uses
the reviewed six-card `4 + 2` layout, consumes only exact size geometry
evidence, and displays no seller/WB/SKU/Variant Code/barcode/lifecycle fallback
identity. The ordinary execution lock remains closed. The separately authorized
corrected Preview later completed once; its capability is consumed.

The reproducible aggregate command is `source_routing_preflight.py`. It accepts
the ignored product catalog, shared locator, and per-size locator explicitly or
through their named environment variables, revalidates all seven local PNG
records, and emits only the `7 + 6 + 3` mapping state. It performs no image
decode, no render, and no write.

`batch_source_stage_preflight.py` applies that exact boundary to the accepted
ignored all-15 stage index. It binds `15` opaque per-Artwork plans into `240`
path-free output routes and emits only aggregate state. It does not decode,
render, or write outputs. The core may select it only through
`--source-stage-index --validate-config-only`; the execution lock stays first,
fast workers are rejected, and the full returned batch plan is not passed to
`process_artwork`.
Its standalone optional `--scope` argument accepts only `SOURCE_PREP_1`,
`PROFILE_PREP_5`, or `MATRIX_PREP_15`. Those projections bind exact
`16/80/240` route subsets of the same parent plan and do not grant execution.
`process_artwork` separately accepts one already-built integration plan for
pure exact-16 validation before its still-closed execution lock. The ordinary
entry does not build or pass it, the payload reader is not called, and fast
workers receive no new field.
The accepted source-stage validation is the single exception to the first
clause: it builds and passes one exact Artwork `1042` plan with the internal
no-render flag, then returns before payload access. It does not enter the
ordinary render branch or supply a fast worker.
The frozen `runtime_bundle_entry.py` launcher accepts that request only in the
exact order `--validate-config-only --source-stage-index ABSOLUTE_LOCAL_PATH`.
It verifies both frozen trees before child creation and re-verifies them inside
the isolated child. Missing, relative, UNC, reordered, duplicated, and extra
arguments fail closed.

That frozen no-write result now keeps three independent states visible: the
all-15 source stage passes without decode/render, production Registry readiness
for Artwork `1042` is blocked, and the corrected `1042` pilot passes visual
layout inspection. Batch visual QA remains blocked because one pilot does not
approve all `15` Artworks. The visual-QA module is pure and path-free; it cannot
read the Preview, change a slide certificate, or unlock execution.

The same locked request additionally composes those accepted facts into a pure
controlled-stage readiness plan. It reports exact `1/5/15` Artwork scopes and
`16/80/240` route scopes, while keeping ready stages at `0/3`: source
preparation and direct source-use authority are `15/15`, technical signature
verification is `0/15`, and production Registry readiness plus manual visual
QA are each `0/15`. `controlled_stage_readiness.py` is a
path-free no-effect traffic light; it cannot read a source, change a slide, or
start Preview/render/WB/Release/push.

`registry_registration_request.py` turns the current Artwork `1042` Registry
gaps into a precise non-registering request: one Product, one Passport, and six
SKU rows for the exact accepted sizes. It intentionally keeps corporate IDs at
`0/8`, Variant Codes at `0/6`, and the Create-event flag false. The Approved
Registration Definition does not authorize the generator to allocate those
values, so this module can describe the missing official work but cannot edit
the Registry or make the readiness gate pass.

The exact Artwork `1042` visual correction request is now applied under direct
user authority. It binds the active slide `01/03/05` certificate digests, the
flat editorial slide `03` R2 template, and the claim-free larger slide `06`
semantic profile. The application receipt is
`pipeline/artwork_1042_visual_corrections_applied_v1.json`. A later third
one-shot Preview tested those changes: the Hero, Interior, Details, and
watermark findings are closed, while slide `06` remains blocked by stale baked
copy and overlapping missing-SKU status.

A later sequence of three exact one-shot entries is the only consumed render exception to the
ordinary rules above. It selected Artwork `1042` from the verified stage,
revalidated the 16-output plan and point-of-use shared bytes, and passed those
bytes directly to the in-memory decoder for one local `28 x 35 cm` Preview.
Fast workers stayed disabled and WB, Release, publication, and push stayed at
zero. The ordinary entry and frozen validation launcher remain no-write; all
three historical Artwork `1042` Preview capabilities are consumed. The exact
text-free slide-`06` background and non-overlapping layout are now active. One
fourth corrected Preview completed once through a separate R4 capability that
bound the active project, generator, template, and activation evidence. All
four capabilities are consumed; any later/different Preview remains prohibited.

See `../README.md` and the repository-root `CURRENT_STATE.md` for the current
safe workflow. Retained historical filenames are `EVIDENCE_ONLY` under this
directory's `AGENTS.md` and `LEGACY_FILES_QUARANTINE.md`; their byte-exact
originals remain in immutable rescue evidence under `stabilization/rescue/`.
