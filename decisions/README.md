# Accepted decision index

Read these records before changing the related area:

- `2026-08-09-product-data-authority.md`
- `2026-08-09-media-master-and-sku-package.md`
- `2026-08-09-group-profile-system.md`
- `2026-08-09-product-geometry-and-gallery-wrap.md`
- `2026-08-09-delegated-stabilization-autonomy.md`
- `2026-08-10-no-render-raster-and-slide-geometry-preflight.md`
- `2026-08-10-template-asset-hash-boundary.md`
- `2026-08-10-per-size-source-locator-boundary.md`
- `2026-08-10-vertical-neutral-slide-certifications.md`
- `2026-08-10-slide-asset-point-of-use-bytes.md`
- `2026-08-10-six-size-slide-06-geometry-handoff.md`
- `2026-08-10-vertical-shared-slide-asset-conflicts.md`
- `2026-08-10-no-write-source-locator-preflight.md`
- `2026-08-10-selective-integration-gate.md`
- `2026-08-10-continuity-memory-validator.md`
- `2026-08-10-cumulative-selective-integration-gate-v2.md`
- `2026-08-11-vertical-shared-slide-neutral-redesign-treatment.md`
- `2026-08-11-product-depth-one-cm-correction.md`
- `2026-08-11-one-exact-sku-pilot.md`
- `2026-08-11-artwork-1042-rights-and-isolated-opencv-smoke.md`
- `2026-08-11-single-sku-content-inspection-preparation-boundary.md`
- `2026-08-11-phase-25-appcontainer-worker-bundle.md`
- `2026-08-12-phase-26-hard-locked-operational-preparation.md`
- `2026-08-12-phase-27-supervisor-wal-preparation.md`
- `2026-08-13-phase-28-synthetic-operational-authorization.md`
- `2026-08-13-phase-28-practical-current-windows-build.md`
- `2026-08-13-practical-generator-runtime-binding.md`
- `2026-08-13-vertical-slide-07-neutral-materials.md`
- `2026-08-14-vertical-slide-08-neutral-completeness.md`
- `2026-08-14-vertical-slide-09-neutral-gift.md`
- `2026-08-14-vertical-slide-10-neutral-closing.md`
- `2026-08-20-vertical-slides-01-to-04-neutral-shells.md`
- `2026-08-20-artwork-1042-shared-and-six-size-sources.md`
- `2026-08-21-artwork-1042-one-local-preview.md`
- `2026-08-21-all-15-local-source-preparation.md`
- `2026-08-21-all-15-source-provenance-observation.md`
- `2026-08-21-generator-source-integration-preparation.md`
- `2026-08-21-all-15-batch-source-stage-preflight.md`
- `2026-08-21-closed-1-5-15-stage-projections.md`
- `2026-08-21-core-source-stage-validation-connection.md`
- `2026-08-21-frozen-runtime-source-stage-validation.md`
- `2026-08-21-locked-process-source-integration.md`
- `2026-08-21-artwork-1042-locked-stage-to-process-validation.md`
- `2026-08-21-artwork-1042-second-local-preview.md`
- `2026-08-21-artwork-1042-second-local-preview-result.md`
- `2026-08-21-artwork-1042-production-registry-readiness.md`
- `2026-08-21-artwork-1042-second-preview-visual-qa.md`
- `2026-08-21-locked-manual-visual-qa-readiness.md`
- `2026-08-21-controlled-1-5-15-readiness-gate.md`
- `2026-08-21-artwork-1042-registry-registration-request.md`
- `2026-08-21-artwork-1042-visual-correction-request.md`
- `2026-08-21-all-15-source-use-authority.md`
- `2026-08-21-artwork-1042-visual-corrections-applied.md`
- `2026-08-21-artwork-1042-third-local-preview.md`
- `2026-08-21-artwork-1042-third-preview-visual-qa.md`
- `2026-08-22-artwork-1042-slide-06-activation.md`
- `2026-08-22-artwork-1042-corrected-slide-06-local-preview.md`
- `2026-08-22-artwork-1042-corrected-preview-result-and-visual-qa.md`

Accepted records may be superseded only by a later explicit user decision that identifies the old record and the replacement. Chat summaries, candidates, previews, backups, and old assistant recommendations do not supersede them.

Implementation note, 2026-08-11: the cumulative v2 contract passed independent
review and its corrected v2r1 68-file payload was integrated in local canonical
commit `4198196f0c54cf42827e7075eed98650c9a76d9e`. This completes canonical
stabilization integration only. The Phase 17 payload is historical evidence;
no accepted authority changed, and push, profile apply, rendering, data access,
OCR, publication, WB action, and Release remain outside that integration.

Phase 20 accepts only a neutral-redesign treatment for the eight blocked
vertical shared IDs while the current `10+1` architecture remains unchanged.
Its reviewed two-file implementation was integrated locally at commit
`80711852f96a5066d2a0497361b64ffeca9c32a7` with no push. No redesign or
execution unlock has been completed.

The direct 2026-08-11 product-depth correction is the later authority for that
single field: factual product depth is exactly `1 cm`; `1.7 cm` is invalid
for the current project scope. It does not unlock rendering or Release.

The direct one-exact-SKU pilot decision records the user's delegated selection
of Artwork `1042` at `28 x 35 cm`. It leaves the six-size locator contract and
the other five sizes unchanged and records the selected source as a technically
validated content candidate.

The later Artwork-rights and OpenCV-smoke decision supersedes only the prior
rights/provenance-pending state for exact Artwork `1042` and the statement that
no OpenCV installation had been authorized. It authorizes only an isolated
local `opencv-python-headless==4.14.0.94` install outside the repository from
official PyPI plus import/API and synthetic no-render smoke. The exact isolated
install and four synthetic API checks passed; the base Python remained
unchanged and `cv2`-absent. Content review, visual QA, real-image decode,
render, OCR, WB, push, publication, and Release remain blocked.

The 2026-08-20 Artwork-source decision supersedes the earlier absence of a
complete six-size source set for exact Artwork `1042`. It accepts one reviewed
shared master plus six deterministic exact-aspect PNGs and records passing
no-write locator preflights. It does not connect a renderer, approve composed
cards, or authorize Preview, WB, publication, push, or Release.

The direct 2026-08-21 decision authorizes exactly one local Preview for
Artwork `1042` at `28 x 35 cm`: the ten shared cards plus `06-28x35`. It is a
consumable one-run exception through a separate exact entry; the ordinary
generator entry remains locked. At that point WB, publication, Release, push,
other sizes, other Artworks, and any second attempt remained unauthorized; a
later exact decision below superseded only that second-attempt prohibition.

The later all-15 local-source decision extends only authorized local source
preparation to the complete accepted matrix. It records 15
shared masters, 90 exact-size records, and `45/45` passing no-render
preflights, plus pure `1 -> 5 -> 15` preparation scopes. Technical provenance
and all-15 usage-rights approval remain false, as do every new Preview, render,
WB, publication, Release, and push permission; by itself it did not revive the
consumed Artwork `1042` Preview.

The later all-15 provenance observation accepts only the exact-hash/container
inspection result. All 15 source hashes were re-found, but none contains an
embedded C2PA/JUMBF manifest, so signature validation and provenance approval
remain false. It grants no new decode, Preview, render, WB, Release, or push
permission.

The later direct all-15 source-use decision binds the exact prepared source
receipt and accepts the user's authority to use those exact bytes. Missing
C2PA/JUMBF manifests are no longer an independent source-use blocker. Digital
signature verification and external license-audit evidence remain explicitly
absent, and the decision grants no Preview, render, WB, Release, or push.

The later Artwork `1042` correction decision applies the exact prepared
slide `01/03/05/06` changes without rendering. It replaces three shared-slide
certificate pins, copies the byte-pinned flat slide `03` template, and updates
slide `06` text while leaving exact-SKU geometry unchanged. A separately
authorized Preview is still required to verify the composed result and wrapped
watermark.

The later direct 2026-08-22 slide-`06` decision supersedes only the inactive
state and old active implementation of that exact card. The byte-pinned
text-free template and reviewed six-card layout are active without rendering;
seller/WB/SKU/Variant Code/barcode/lifecycle fallback copy is removed. The
historical R3 Preview remains failed evidence, and a new corrected Preview,
Registry Create result, controlled stages, WB, Release, publication, and push
all remain separately blocked.

The later direct 2026-08-22 corrected-slide-`06` Preview decision authorizes
exactly one fourth local Preview for Artwork `1042` at `28 x 35 cm`. Its
one-shot capability must bind the active text-free slide-`06` configuration,
generator, template, and activation evidence by exact hash, be consumed before
rendering, run without fast workers, and produce only local Preview outputs.
WB, Release, publication, network upload, push, another Artwork or size, and a
second run remain prohibited.

The accepted corrected-Preview result records that the exact fourth capability
was consumed once and produced `11` desktop, `11` master, and `33` mobile
cards. Manual inspection of all desktop and all `320 px` cards closes the
historical slide-`06` visual-layout failure. Slides `07/08` remain correct
Registry placeholders and slide `09` retains a content/Release limitation.
This closes the pilot visual-layout requirement only; batch visual QA,
Registry creation, controlled stages, another Preview, WB, Release,
publication, and push remain blocked.

The later generator-source integration record accepts only an isolated,
path-free `16`-output source/geometry-policy binding and shared-byte revalidation
reader. Policy fingerprints are transport-bound, not independently approved by
that module. It remains disconnected from `project_generator.py` and the ordinary
entry. Core runtime connection, decode, Preview, rendering, WB, Release, and
push are not authorized by that record.

The later all-15 batch source-stage record accepts the exact standalone
selection of all fifteen ignored local locator pairs into `240` path-free
routes. Its tracked result is no-decode/no-render and remains disconnected from
`project_generator.py`. It adds no new Preview, WB, Release, publication, or
push authority; core connection still requires a separate explicit user
decision and compatibility review.

The follow-on closed-stage projection record exact-selects `1`, `5`, and `15`
Artwork scopes from that same immutable parent plan. The actual path-free
projections contain `16/80/240` Media Master routes and have independent
commitment digests. This closes no-I/O stage selection only; composed visual
QA and every decode, render, Preview, WB, Release, publication, and push flag
remain false.

The later direct core-source-stage decision supersedes only the statement that
the core parser cannot select the exact batch stage. It adds
`--source-stage-index` under `--validate-config-only`, after the execution
lock, and rejects fast workers and every render-like option. It does not import
the renderer integration or connect `process_artwork`; Preview, WB, Release,
publication, and push remain unauthorized.

The later frozen-runtime source-stage decision supersedes only the prior
launcher incompatibility. It allows exactly the accepted no-write stage
envelope after full frozen-tree verification and records one successful
`15`-Artwork / `240`-route `PASS_NO_DECODE_NO_RENDER` run. The batch plan still
does not reach `process_artwork`; Preview, render, WB, Release, publication,
and push remain unauthorized.

The later locked-process source-integration decision supersedes only the
statement that the reviewed integration module must remain entirely unimported
by the core. `process_artwork` now accepts and purely revalidates an exact
in-memory 16-output plan before the still-closed execution lock. The ordinary
entry does not construct or pass that plan, its shared-byte reader is not
called, fast workers receive nothing new, and decode, Preview, render, WB,
Release, publication, and push remain unauthorized.

The later Artwork `1042` stage-to-process decision supersedes only the
statement that the locked stage-validation entry cannot construct or pass any
integration plan. That exact entry now selects Artwork `1042`, recomputes its
logical 11-slide and expanded 16-output contracts, and passes the resulting
plan through `process_artwork`'s no-render validation branch. It returns before
source-byte access, decode, output creation, or render. The other fourteen
Artworks, fast workers, the ordinary render entry, Preview, WB, Release,
publication, and push remain disconnected or unauthorized.

The later direct second-Preview decision supersedes only the earlier ban on a
second attempt for exact Artwork `1042` at `28 x 35 cm`. Its separate
decision-hash-bound one-shot entry revalidated the frozen runtime, exact stage,
source integration, policy fingerprints, and point-of-use bytes; then it
supplied those verified bytes directly to the in-memory decoder. The result
record confirms `11` desktop, `11` master, and `33` mobile cards, with no fast
worker, WB, Release, publication, or push action. Both exact Preview
capabilities are consumed; no third Preview is authorized. Product readiness,
OCR/brand safety, and final composed/mobile visual QA remain blocked.

Phase 24 accepts only the integrated preparation boundary for a future
one-source content inspection. Its production CLI reads no private input and
reports
`SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK` with zero
decoded sources. The preparation includes a strict metadata-free PNG ticket,
opaque serialization denial, and partial path/open identity hardening; it is
not final Win32 handle or AppContainer proof. A new exact one-shot
`USER_CONFIRMED` permission plus successful review/completion of the
now-authorized Phase 25 AppContainer profile, self-contained
Python/NumPy/OpenCV bundle, external dependency manifest/SBOM, and synthetic
tests remain mandatory before real decode.
Content review, visual QA, render, OCR, WB, publication, push, and Release stay
false or blocked.

The later direct Phase 25 decision authorizes construction of one transient
zero-capability AppContainer profile, one separately located bundle from exact
official CPython `3.13.15`, NumPy `2.3.5`, and headless OpenCV `4.14.0.94`
artifacts, one fixed pathless synthetic PNG decode, and seven synthetic
negative-test families. Its current execution state is
`AUTHORIZED_NOT_YET_EXECUTED`: only the official artifact selection is
verified. No acquisition, bundle, manifest/SBOM, profile, ACL, native decoder,
or negative-test result is yet accepted. Phase 25 does not authorize any
real/private image access, content review, visual QA, transform, render, OCR,
WB activity, publication, push, or Release.

The implementation attached to this authority is preparation-only. R3 fixed
all `4/4` findings from superseded R1/R2 and established the exact-copy
integration baseline: generator `324/324`, pipeline `77/77`, and stabilization
`19/19`, for a unique `420/420` total. A staged diff-check later found one
nonsemantic extra EOF blank byte, so R3 is superseded solely for exact payload
hygiene. Immutable R4 removes that byte, keeps the other 15 files byte-identical,
contains exactly `16` files / `191076` bytes, passes `42/42` focused mocked tests
and `14/14` AST parsing, and receives final independent prep review
`P0/P1/P2 = 0/0/0`. Generator suite cardinality remains expected/unchanged at
`324`; no fresh R4 full-suite run is claimed. A later canonical-status review
found one P1 in R4's stale isolated/noncanonical-candidate and pending-commit
wording. R4 is superseded for that wording defect. R5 corrects only
`generator/runtime/phase25_sandbox/AGENTS.md`, that runtime directory's
`README.md`, and continuity status wording; preparation logic, tests, security
semantics, and hard locks are unchanged. R5 is integrated by this atomic local
commit; no push. It has no operational native backend and does not alter the
decision's `AUTHORIZED_NOT_YET_EXECUTED` native state or any real/private,
render, OCR, WB, publication, push, or Release block.

The Phase 26 decision accepts frozen R3 as immutable preparation-only evidence.
R3 is superseded solely for a staged nonsemantic extra final LF in
`native_backend.py`. R4 removes exactly that LF (`1958` bytes; SHA-256
`f59a202...`), keeps the other `16/17` payload files unchanged, and is integrated
locally by this atomic commit; its status remains
`PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`.
R1 is rejected historical evidence after `P0/P1/P2 = 0/0/3`. R2 fixed those
isolated-package findings but is superseded by a later canonical-integration
pre-audit for isolated-root marker metadata, overly broad AST discovery, an
incorrect post-integration worker-lock root, and stale R1/noncanonical
instructions. Independent R3 review passed `P0/P1/P2 = 0/0/0`; R3 canonical
suites passed `370/370 + 77/77 + 19/19 = 466/466`, and its official continuity
validator returned `PASS_NO_WRITE`. Immutable R4 contains `17` marker-bound
files / `73853` bytes; content marker `9fc...`, manifest `8905...`, freeze
`d23e...`; focused tests passed `46/46`, AST `15/15`, independent review
`P0/P1/P2 = 0/0/0`, and staged code mapping is exact `17/17`. The current
official validator returns `PASS_NO_WRITE`; fresh R4 canonical suites pass
`370/370 + 77/77 + 19/19 = 466/466`. Phase 25 remains
`AUTHORIZED_NOT_YET_EXECUTED`; no native,
network, extraction, profile, ACL, process, worker, real/private data, decode,
render, OCR, WB, publication, push, or Release authority is added.

The Phase 27 decision accepts frozen R5 as canonical preparation-only evidence.
R1/R2/R3 are rejected; R4 is superseded solely for canonical mapping, while
all 16 runtime Python files remain byte-identical. Frozen R5 contains `23`
marker-bound files / `81292` bytes and `25` package files / `85157` bytes;
focused `42/42`, AST `21/21`, independent `P0/P1/P2 = 0/0/0`, conflict-free
mapping, and full safe suites `412/412 + 77/77 + 19/19 = 508/508` pass. Status
remains `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`; Phase 25 remains
`AUTHORIZED_NOT_YET_EXECUTED`. The former missing-authority gate is superseded
only by the direct Phase 28 authorization; technical readiness and execution
remain blocked. Real/private decode still needs a later exact one-shot
confirmation. No push or Release authority is added.

The direct Phase 28 decision records
`USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED` and
`TECHNICAL_PREREQUISITES_BLOCKED`. It authorizes only exact pinned official
artifact acquisition, isolated bundle construction, a transient
zero-capability AppContainer and scoped ACLs, the fixed synthetic no-real-image
batch, and cleanup/residual proof. It closes permission only. Stage A
observation, Stage B operational backend/calibration, and the final synthetic
run remain separately reviewed fail-closed gates. Real/private images, WB,
publication, Release, and push are excluded.

The later direct Phase 28 practical-current-Windows decision separates the
ordinary dependency-build outcome from the optional strict clean-room track.
The practical external bundle is now complete: four official files observed,
three published archive hashes matched, the CPython SPDX digest observed,
`1047` bundle files bound by a full manifest, and the isolated
Python/NumPy/OpenCV synthetic `3 x 2` decode passed. It makes no AppContainer,
closed-module, real-image, render, WB, publication, push, or Release claim.

The practical generator-runtime binding decision adds a separate ignored
local binding and a standard-library verifier/launcher for the frozen base and
application-site trees. It permits only no-write canonical configuration
validation under the exact isolated interpreter flags. It does not unlock
source use, rendering, WB, publication, push, or Release.

The vertical slide `07` decision accepts one exact AI-generated/C2PA-retaining
flat materials asset and its exact vertical neutral certificate. The bitmap is
visible only when all baked material statements have matching registry-derived
fact flags; otherwise the existing placeholder remains. This closes only the
old slide `07` geometry conflict and grants no render, WB, push, or Release
authority.

The vertical slide `08` decision accepts one exact AI-generated flat
geometry-neutral completeness shell while retaining the historical negative
pin. It contains no package-content claim; dynamic contents are allowed only
after exact identical six-SKU Product/Size/Passport Registry reconciliation.
Current Registry data cannot satisfy that boundary, so the placeholder remains.
No render, WB, push, publication, or Release authority is added.

The vertical slide `09` decision accepts one exact claim-free ImageGen gift
shell with a circular dynamic Artwork crop and only the neutral title
`Подарок`. It retains the old woman-and-canvas bytes/config as negative
geometry evidence. The pin establishes physical-geometry independence only;
composed Gift content/visual QA, render, WB, publication, push, and Release
remain blocked.

The vertical slide `10` decision accepts one exact claim-free ImageGen closing
shell with a large dynamic Artwork crop and only the approved brand headline
`HOLSTORY`. It retains the old rectangular canvas/side-plane bytes and legacy
override as negative evidence. Physical-geometry neutrality does not approve
the composed Closing content, visual QA, render, WB, publication, push, or
Release.

The later vertical slides `01`–`04` decision accepts four exact ImageGen
geometry-neutral vertical shells and their byte-bound certificates. It removes
the final shared-slide redesign requirement while preserving all historical
negative pins, the accepted `10+1` architecture, and every source, content,
visual-QA, render, WB, publication, push, and Release lock.
