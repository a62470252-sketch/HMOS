# DATA SOURCES — authority and identity rules

Updated: 2026-08-21<br>
Status: accepted for the current card-generator scope

## Authority by field

| Data | Authoritative source |
|---|---|
| Product existence and upload scope | Excel files of products prepared for WB cabinet upload |
| Artwork number and seller type | Upload Excel |
| Format and physical size | Upload Excel |
| Seller article | Upload Excel, preserved exactly |
| WB article and barcode | WB cabinet export, after exact full seller-article match |
| Product/Passport/SKU internal chain | Approved corporate registry or a separately approved mapping artifact |
| Full physical width and height | Upload Excel through the pinned Phase 4 binding |
| Continuous source band | Accepted product-geometry decision: exactly 1 cm from each side |
| Source pixels for the accepted 15-Artwork vertical matrix | User-selected local artwork bank plus exact ignored shared and six-size locators for all 15 selected Artworks; local preparation is accepted under `decisions/2026-08-21-all-15-local-source-preparation.md`, and direct source-use authority for those exact bytes is accepted under `decisions/2026-08-21-all-15-source-use-authority.md`; technical digital signatures and external license audit remain unverified; four exact one-run Preview authorities for Artwork `1042` were consumed, and the fourth closes the corrected slide-`06` visual-layout finding; every later/different Preview, batch render, and Release remain unapproved |
| Factual product depth | Direct user-confirmed correction `decisions/2026-08-11-product-depth-one-cm-correction.md`: exactly 1 cm |
| Marketplace card canvas | Accepted product-geometry decision: 1200×1600 px |

## Mandatory join rule

Join only by the full, exact seller article. Do not trim, normalize, fuzzy-match, reconstruct, or replace characters.

In particular, the Cyrillic `х` (`U+0445`) inside an article such as `35х44` must remain unchanged. Latin `x`, Cyrillic `х`, and the multiplication sign `×` are different identifiers for matching purposes. Changing the article can create a duplicate product in the marketplace cabinet.

Seller article and WB article are different identifiers. Neither may substitute for the other.

## Meaning of an incomplete WB export

The WB export is a subset of prepared products. If an upload-Excel product is absent from the export, the product, format, and size still exist; its WB article may simply not be assigned yet.

Never use the WB export to create, remove, or redefine product formats or sizes. Never invent a missing WB article or barcode.

## Current verified snapshot

The current operational evidence is `pipeline/selected_15_format_size_wb_matrix_v1.0.json`:

- 15 artworks;
- 90 vertical artwork-size records;
- 14 exact WB matches;
- 76 WB articles not yet assigned.

The unexecuted Source Vault builder exists only in the external mixed evidence
workspace, outside the canonical worktree. Its presence is non-authoritative and
is not evidence that a complete vault or 15 WB matches currently exist. Until a
vault is actually built and verified, the later matrix above governs this batch.

Legacy Batch 58/60 workbooks are historical evidence. They must not automatically overwrite current upload Excel or WB-export data. Conflicts require explicit reconciliation.

## Local source locators

`pipeline/source_locator.example.json` defines path fields only. A real
`source_locator.local.json` is local and ignored. It may locate the approved
matrix evidence, canonical generator, registry, and isolated profile staging;
it cannot add, remove, normalize, or override any artwork, format, size, seller
article, WB article, barcode, or Group Profile fact.

The binding validator pins the accepted matrix file, metadata, and SHA-256, then
requires the exact selected-artwork identity sets in the upload and WB sources
to match it. A missing, changed, duplicate, or additional identity blocks the
plan. CLI summaries contain counts and status only, never local paths or values.

## Generator handoff

The generator may obtain physical format, orientation, and numeric dimensions
only from the pinned binding contract produced from this authority chain. It
must not infer them from source-image aspect ratio, project format overrides,
the corporate Registry, the WB export alone, or seller-article parsing.

Source-image aspect ratio may be retained only as composition telemetry. It
does not change the exact product format or physical dimensions. Missing WB
identity still leaves the prepared product and its format/size in the plan, but
Release remains blocked and no value is invented.

## Geometry handoff

The selected full width and height from the pinned binding are the only product
dimensions accepted by the exact-centimetre geometry planner. That planner may
derive the visible front and normalized source regions, but it may not read or
reinterpret seller-article syntax, image aspect ratio, Registry values, project
format overrides, or static renderer defaults as geometry authority.

The accepted continuous-source band and factual product depth are separate
facts with separate roles, but both are exactly `1 cm`. The source band
controls source partitioning; product depth describes the physical side.
Neither field may be substituted for the other merely because their values are
equal. The later user-confirmed decision supersedes the former `1.7 cm`
assertion in `PR-10-004` and its dependent wording. Renderer mapping and
visual QA remain blocked until they are independently proven.

## Raster and slide-policy handoff

Pixel cuts are derived only after the strict physical and centimetre plans have
been revalidated. The source raster must have the exact physical width/height
ratio; aspect tolerance, crop, stretch, padding, mirroring, extrapolation, edge
repetition, and invented completion are not authority-preserving alternatives.

The ten shared Media Masters may be reused only after their exact effective
configuration is independently certified geometry-neutral. Slide `06` remains
exact-size. A public hash, caller-provided digest, renderer name, template name,
or source-image ratio cannot certify a slide.

Logical slide `06` is expanded against the six numeric physical sizes only after
the complete bound product has passed the accepted matrix contract. Each output
uses its own selected-size physical plan and exact-centimetre plan, and its
embedded variant must equal the corresponding validated product variant at the
identity fields. These six geometry plans are derived authority; they are not a
source-image locator, content approval, visual-QA result, or Release permission.

Any later neutral certificate must include the SHA-256 of the exact contained
template bytes and, when present, the exact lighting-template bytes resolved by
the generator after format merge. A config-supplied resolved hash is not
authority. The reviewed map now contains all ten exact current vertical shared
forms `01/02/03/04/05/07/08/09/10/11`; this establishes physical-geometry
independence only and does not approve source content, visual QA, render, or
Release.

Slide `08` uses no baked package-content statement. Its dynamic text is
Registry-only: six exact bound SKU rows must each link by exact Product ID,
canonical Size, and Passport ID to unique strictly verified records, and all
six effective `Package Contents` strings must be identical. The current
Approved Registry contains zero SKU rows and no populated Package Contents, so
the authorized dynamic value is currently absent and the placeholder remains.
The locked Artwork `1042` production-readiness diagnostic additionally proves
that its accepted local product record has all six size variants but no exact
corporate Product ID and no SKU IDs. Therefore none of the existing unrelated
Registry rows may be inferred or reused for it. The exact path-free result is
`pipeline/artwork_1042_production_registry_readiness_v1.json`; it is a blocker
report, not authority to edit the Registry.

Negative geometry findings use a separate map and never act as approval. The
historical `01/02/03/04/07/08/09/10` vertical effective configs are bound to
actual template hashes and rejected as product geometry or by the stronger
legacy-override boundary. Their later exact assets/configs have separate
neutral certificates; only the exact historical bytes remain negative.
Any byte or config change
returns to unproven. The hashes do not establish product claims, exact-SKU
suitability, content approval, visual QA, render, or Release authority.

Preflight asset hashes are internal results, not configuration authority. At
point of use, the loader must require the recorded hash before path access,
recheck the contained regular file, and give the decoder the same verified
bytes. Reopening a path after verification or selecting an artwork-dependent
template variant is not allowed by the current contract.

The current generator still exposes one logical shared Artwork input while the
six sizes have different exact visible-front ratios. For Artwork `1042`, one
reviewed shared master and six deterministic exact-aspect sources now populate
the ignored shared/per-size locators and pass standalone no-write validation.
The generator must consume only the reviewed mapping and must not infer or
synthesize any replacement source.

The path-free Phase 9 contract may prove only that six proposed SHA-256/pixel
records are geometrically compatible with the six bound sizes. It cannot prove
that a digest belongs to the correct Artwork, that a local file is approved, or
that visual content is suitable. Those facts require a later reviewed locator
and content/visual QA; no boolean supplied by local config can replace them.

Phase 11 defines that separate generator-local locator boundary. The exact file
name is `source_geometry_locator.local.json`; it is distinct from the pipeline
workbook/profile locator and must be ignored. It may only map the already bound
Artwork and six sizes to contained files under a dedicated external source root.
Actual hashes, PNG dimensions and geometry compatibility are revalidated, but
the result still records content review and provenance approval as false. Its
opaque plan now also carries private commitments to the exact Artwork identity
and ordered six-handle set created under one validated source root; cross-
Artwork rebinding and mixed-root handle substitution fail closed without
exposing identities or paths in public output.

`generator/runtime/size_slide_source_handoff.py` is a later standalone no-I/O
preparation layer over this accepted boundary. It binds the six opaque handles
to exactly six `06-WxH` output/geometry/raster records and rejects shared-slide
fallback. It does not select a locator, open a file, read source bytes, decode,
render, or authorize content/provenance/visual QA. The active render generator
remains disconnected pending a separate accepted integration decision.

`generator/runtime/slide_source_routing.py` is a held no-I/O partition plan,
not source authority. It records shared Artwork pixels for
`01/02/03/04/05/09/10`,
geometry evidence only for `06`, and no Artwork source for `07/08/11`. The
locked renderer preparation keeps Artwork-derived accent/composition out of the
latter four post-processing paths, and their fast fingerprints omit Artwork
filename/hash. Output directories/reports still use Artwork identity. Batch
preflight remains source-reading, so end-to-end source-free execution is still
unproven and blocked.

The integrated Phase 16 implementation adds the exact root ignore rule and a
standalone no-write preflight. The preflight selects ignored bound product data,
uses the locator's exact Artwork identity only to select the matching validated
catalog record, and emits aggregate status without paths, identities, source
hashes, or bytes. No default/fallback Artwork and no renderer connection exist.
The later one-exact-SKU pilot uses a separate exact selector and one-record
locator without changing this six-size contract. Its private locator was
migrated to the final schema with the singular `record` member. The actual
no-write preflight returned `PASS_NO_RENDER`: one size selected, five sizes
blocked, source integrity and exact geometry passed, and aggregate WB state was
zero assigned / one unassigned. A later direct user confirmation establishes
usage rights for Artwork `1042` in HOLSTORY cards and supersedes only the prior
rights/provenance-pending state for that exact Artwork. Source content review
and visual QA remain false; rendering, package emission, WB activity,
publication, push, and Release remain blocked.

The later exact local-source preparation is recorded in
`decisions/2026-08-20-artwork-1042-shared-and-six-size-sources.md`. It adds one
shared master plus six byte-pinned size sources and passing no-write preflights
without changing the technical locator flags. The user-rights authority is
separate from those flags; composed-card QA and renderer execution are still
unapproved.

The later all-15 source-preparation decision supersedes the remaining
missing-source statement for the other 14 selected Artworks. Its path-free
receipt `pipeline/all_15_local_source_preparation_receipt_v1.json` binds the
complete accepted order, source/shared/locator hashes, `90` exact-size records,
and `45/45` passing no-render preflights. The `1 -> 5 -> 15` scopes are local
preparation gates, not execution gates. No all-15 source-use authority is
inferred from technical preparation alone. The later direct user decision
supplies that authority for the exact byte-pinned set without claiming a
digital signature or external license audit.

The separate path-redacted observation
`pipeline/all_15_source_provenance_observation_v1.json` re-found every exact
source hash in the selected bank and structurally inspected the JPEG/PNG
containers without decoding pixels. No selected source contains an embedded
C2PA/JUMBF manifest, so signature validation was unavailable and technical
provenance approval remains false. Artwork `2008` is PNG data under a `.jpg`
filename; the original is retained unchanged and the prepared shared master is
a correctly named PNG.

The separate path-free record
`pipeline/all_15_source_use_authority_v1.json` binds the exact preparation and
observation files. It permits use of the exact 15 sources on direct user
authority while retaining `0/15` technical signature verification and a false
external-license-audit flag. Changed source bytes do not inherit that authority.

`generator/runtime/generator_source_integration.py` now defines the next
path-free boundary: it binds each of the fixed 16 source routes to the matching
transported geometry-policy fingerprint and can reverify the shared payload
without decode. It does not independently approve those policy hashes, select
local source paths, or connect to the ordinary execution entry. The later
user-authorized core change lets `process_artwork` purely revalidate one exact
plan before its closed execution lock, without calling this payload reader. The
later stage-to-process connection constructs and passes that plan only for
Artwork `1042` inside the accepted no-render validation envelope. This
preserves the current data authorities without turning a prepared locator into
execution permission.

`generator/runtime/batch_source_stage_preflight.py` now exact-selects the
ignored all-15 stage index and revalidates every accepted locator pair into one
sealed `240`-route batch plan. Its path-free result is pinned in
`pipeline/all_15_batch_source_stage_preflight_v1.json`. It reads only the
already authorized local preparation inputs and performs no pixel decode or
render. The core `--source-stage-index` flag may now invoke this exact
validation only together with `--validate-config-only`; it passes no source
bytes. The separate pure process-boundary validator is now exercised by this
stage entry with one in-memory Artwork `1042` plan and returns before payload
access. This does not approve provenance, composed
visual quality, Preview, WB, Release, publication, or push.
The frozen runtime now forwards only this exact validation envelope after
re-verifying both frozen trees and dependency origins. Its observed aggregate
result is `15` Artworks / `240` routes with `PASS_NO_DECODE_NO_RENDER`; no
source plan is handed to the renderer.

That immutable parent plan now also passes exact path-free projections for
`SOURCE_PREP_1`, `PROFILE_PREP_5`, and `MATRIX_PREP_15`. Their counts are
`1/5/15` Artworks and `16/80/240` Media Master routes. The tracked result is
`pipeline/all_15_batch_stage_projection_v1.json`; it exposes no locator and
keeps provenance approval, composed visual QA, decode, render, Preview, WB,
Release, and push false.

The later direct one-run Preview authority is recorded in
`decisions/2026-08-21-artwork-1042-one-local-preview.md`. The exact source was
rehashed at point of use and staged only inside the ignored one-shot runtime
root. Seven shared-pixel cards consumed that shared master; `06-28x35` used
exact-size geometry evidence without Artwork pixels; `07/08/11` remained
source-independent. This completed local Preview does not convert the locator
technical review/QA booleans, does not authorize another decode/render, and
adds no WB, publication, push, or Release authority.

A later direct one-run exception is recorded in
`decisions/2026-08-21-artwork-1042-second-local-preview.md`, with its completed
result in
`decisions/2026-08-21-artwork-1042-second-local-preview-result.md`. That exact
run revalidated the all-15 stage and Artwork `1042` integration plan, rehashed
the shared source at point of use, and supplied the verified bytes directly to
the in-memory decoder without reopening the source path. It produced the same
exact `10+1` set with zero fast-worker, WB, Release, and push actions. Both
historical one-run Preview capabilities are consumed. A later third one-run
authority was also consumed; its path-free manual result is
`pipeline/artwork_1042_third_preview_visual_qa_v1.json`. The exact text-free
slide-`06` correction is now active without rendering. One exact fourth
corrected Preview subsequently completed once and is consumed; its path-free
QA closes the slide-`06` visual-layout finding. Any later/different run remains
prohibited, while batch visual QA and Registry/content/Release gates remain
blocked.

The historical pilot preflight's aggregate provenance-approval count remains
zero by design because that technical check cannot establish rights. The later
direct user confirmation is the separate rights authority; it does not rewrite
the preflight result or approve content and visual quality.

The accepted Phase 24 preparation boundary does not add a new data authority.
It can form only a strict metadata-free `900 x 1125`, 8-bit PNG ticket while
all real-decode and content flags remain false. Its path/open checks are partial
TOCTOU defense, not final Win32 handle/AppContainer proof. Before exact
real/private bytes may reach a native decoder, a new one-shot `USER_CONFIRMED`
permission and successful review/completion of the now-authorized Phase 25
AppContainer profile, self-contained Python/NumPy/OpenCV bundle, external
manifest/SBOM, and synthetic tests are required. The current isolated OpenCV
target is compatibility evidence, not a trust anchor or source authority.

The direct Phase 25 authorization also adds no product, source, content, or
visual authority. It authorizes only local sandbox/bundle construction and
fully synthetic security tests. Its one permitted decoder sanity input is a
fixed compile-time synthetic PNG sent without a path over an anonymous pipe;
it is not an Artwork source and cannot establish content review. At the current
`PREPARATION_ONLY_NO_NATIVE_EXECUTION` checkpoint, even that synthetic native
decode has not run. Phase 25 explicitly forbids opening, statting, resolving,
hashing, copying, or reading any real artwork, locator, source file, source
byte, or pixel. The existing exact-SKU private-source authority and every
content, visual-QA, renderer, WB, publication, push, and Release gate remain
unchanged.

R4 differs from the fully verified R3 integration baseline only by removal of
one nonsemantic EOF blank byte. A later canonical-status review found a P1 in
R4's stale isolated/noncanonical-candidate and pending-commit wording. R5
corrects only `generator/runtime/phase25_sandbox/AGENTS.md`, that runtime
directory's `README.md`, and continuity status wording; preparation logic,
tests, security semantics, data boundaries, and hard locks are unchanged. R5
is integrated by this atomic local commit; no push. Every acquisition, builder,
native-binding, and launcher entry point remains hard-locked. The R3 `420/420`
safe-suite baseline and R4 `42/42` focused result used no real/private source
and cannot convert the fixed synthetic fixture into product or content
authority.

The reviewed Phase 19 v2r1 cumulative selective-integration package contained
code, tests, rules, and continuity records only. Its exact 68-file payload was
integrated into the local canonical branch at commit
`4198196f0c54cf42827e7075eed98650c9a76d9e`; no real data was read and no push
was performed. The package and commit cannot create, validate, reinterpret, or
supersede any product, seller/WB, artwork-source, content, provenance, visual-QA,
profile-apply, or Release fact described in this document.

The integrated Phase 18 continuity validator checks that the accepted current-scope facts
remain consistently stated across active memory. It is not a data source and
cannot establish, change, normalize, or supersede any field authority in this
document.

The Phase 26 preparation record adds no product, source, content, visual, or
identity authority. Its integrated scope contains only pure preparation contracts
and fixed-fail operational shells. Historical R1/R2 tests used synthetic in-
memory values and inert source-byte validation; this draft claims no R3 test
result. No real/private artwork, locator, source path, source digest, source
byte, pixel, product/WB identity, credential, or project asset was read or
supplied.

The Phase 26 status is
`PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`. Exact CPython SPDX and archive-
topology observations remain `UNSET`, and Phase 25 remains
`AUTHORIZED_NOT_YET_EXECUTED`. The integrated R4 preparation (an EOF-hygiene
successor to R3 with no semantic change) cannot convert publication pins, a proposed
resource policy, a raw-ZIP observation parser, an ABI declaration, mocked/pure
tests, or an aggregate evidence schema into data authority, sandbox proof,
content approval, decoder permission, renderer input, WB permission, or Release
authority. A future real/private decode still requires the later exact one-shot
direct user permission after reviewed synthetic sandbox evidence.
