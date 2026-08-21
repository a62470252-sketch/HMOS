# START HERE — HMOS / HOLSTORY

Updated: 2026-08-22<br>
Status: active project entry point

## Purpose

HMOS/HOLSTORY is a controlled production system for marketplace product cards. It connects approved product truth, visual rules, the HeroGenerator, QA, human approval, and per-SKU release packages for Wildberries.

The current production objective is not merely to create attractive images. It is to reproducibly turn an artwork plus verified product data into a checked package that is bound to the exact seller article, physical size, WB article, and barcode.

## Required reading order

1. `AGENTS.md` — security and working rules.
2. `CURRENT_STATE.md` — what works, what is blocked, and the next safe step.
3. `DATA_SOURCES.md` — which source may supply each type of product data.
4. `decisions/README.md` and the accepted decision records relevant to the task.
5. The existing HMOS continuity manifest for broader project knowledge:
   `HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md`

The 2026-08-09 `USER_CONFIRMED` records in `pipeline/` are later authorities for the mass-card-generator scope. They do not silently replace unrelated Approved HMOS knowledge.

## Active component map

- Stabilization control and current decisions: this workspace, especially `pipeline/`, `decisions/`, `stabilization/`, and these root memory files.
- Selected canonical Git target and broader HMOS knowledge: the local
  `HMOS_REPOSITORY` checkout. Existing legacy worktrees are not clean; use the
  reviewed stabilization worktree for controlled changes.
- Clean reviewed migration worktree: the local `HMOS_STABILIZATION` checkout,
  branch `codex/stabilization-20260809`. The reviewed Phase 5–18 payload is
  integrated there at local commit
  `4198196f0c54cf42827e7075eed98650c9a76d9e`, whose parent is
  `38f7601dd4563154b632ca5b2651653e043f6006`; the worktree is clean and no
  push was performed.
- Canonical active-development generator source: `generator/`. Execution is
  fail-closed and limited to no-write configuration validation. The exact
  upload-Excel/WB binding-to-format, exact-cm plan, pure raster partition, and
  `10+1` slide guard are implemented inside that no-write boundary. Logical
  slide `06` now has six independent exact-size geometry plans; per-size source
  allocation, Hero projection, controlled OpenCV, visual QA, and a separate
  reviewed execution unlock are still required.
- Reviewed base configuration and its boundary: `generator/runtime/config.base.json`,
  `generator/runtime/project.base.json`, and `generator/config/BASE_CONFIG_REVIEW.md`.
  These files are safe validation inputs, not Release approval.
- Local-path binding contract and no-write all-profile planner:
  `pipeline/PROFILE_BINDING_LOCATOR.md` and
  `pipeline/profile_size_wb_binding_applier_v1.py`. Real locators remain local
  and untracked; binding mutation remains locked.
- Binding-to-generator physical-format contract:
  `generator/runtime/data_authority.py`. A non-empty product catalog must carry
  the pinned accepted-matrix marker and numeric dimensions produced by the
  pipeline. Its immutable physical-format plan controls the scene key; source
  image ratio is telemetry only. Hero geometry and rendering remain locked.
- Exact-centimetre geometry authority: `generator/runtime/geometry_authority.py`.
  It derives the visible front and one non-overlapping 3×3 continuous-source
  partition from the selected physical size before output creation. The same
  strictly validated frozen plan reaches sequential and fast paths and their
  cache identity. It is a no-render plan: visual QA, Hero, and Release remain
  locked.
- Six-size slide-`06` authority: `generator/runtime/size_slide_geometry.py`.
  It derives and strictly validates one physical/exact plan for each accepted
  size, binds the six expanded `06-WxH` records to the unmodified product
  variants, and gives each output its own policy/cache identity before any
  output directory. It performs no I/O and grants no render or Release access.
- Six-size source/output handoff preparation:
  `generator/runtime/size_slide_source_handoff.py`. It binds six already
  validated opaque source handles one-to-one to those six `06-WxH` records and
  exact geometry/raster commitments without selecting paths or reading bytes.
  Shared-slide fallback, decoding, worker serialization, render, and Release
  remain forbidden; `project_generator.py` does not consume this module.
- Held logical source-routing preparation:
  `generator/runtime/slide_source_routing.py`. It fixes the partition at seven
  shared-Artwork pixel consumers, one exact-size geometry-evidence slide, and
  three source-independent slides, with every execution flag false. The locked
  generator now prevents Artwork accent and fast-cache identity from leaking
  into `06/07/08/11`, but the earlier batch preflight can still inspect Artwork;
  this is not an end-to-end no-read or renderer-integration claim.
- Combined source-routing handoff:
  `generator/runtime/source_routing_handoff.py`. It composes the logical route,
  one verified shared-source plan, and the six verified `06-WxH` evidence
  bindings into 16 path-free output fingerprints. The actual Artwork `1042`
  local inputs pass this no-I/O/no-decode boundary. The module remains outside
  renderer execution and grants no content, visual-QA, Preview, or Release
  permission.
- Exact raster boundary: `generator/runtime/raster_geometry.py`. It converts the
  accepted centimetre plan into nine half-open source-pixel rectangles only
  when the source has the exact physical aspect. It performs no I/O or render
  and does not use product depth in crop mathematics.
- Accepted `10+1` slide guard: `generator/runtime/slide_geometry_policy.py`.
  Shared slides pass only with a reviewed pinned geometry-neutral digest;
  callers cannot supply one. Each digest must include the exact effective
  configuration plus hashes of the contained template and optional lighting
  template resolved by the generator. All ten exact current vertical shared
  forms `01/02/03/04/05/07/08/09/10/11` are narrowly pinned as
  physical-geometry-neutral. The historical slide-`01`, slide-`02`,
  slide-`03`, slide-`04`, slide-`07`, slide-`08`, slide-`09`, and slide-`10`
  bytes/configs remain pinned separately as
  geometry-bearing or stronger legacy-override evidence. Changed forms revert to unproven;
  square/horizontal forms, source provenance, composed content, and visual QA
  stay unapproved. All six current vertical slide-`06` outputs require their
  own strict no-render exact-SKU geometry handoff; execution remains locked.
- Accepted vertical shared-slide treatment: retain all ten exact shared
  vertical neutral pins and logical slide `06` as six exact-size variants.
  No vertical shared redesign remains, while the ten-shared architecture stays
  unchanged. The pure-standard-library
  `generator/runtime/shared_slide_treatment.py` contract passed independent
  review and was integrated locally at commit
  `80711852f96a5066d2a0497361b64ffeca9c32a7` without push. It creates no
  redesign and grants no render or Release permission.
- Point-of-use slide-asset boundary:
  `generator/runtime/slide_asset_runtime.py`. Preflight hashes actual contained
  PNG bytes into an internal project copy; any future decoder path must require
  that hash, reread and reverify the same regular non-reparse file, and consume
  those exact bytes. Missing/changed bytes and `template_variants` block before
  artwork/output I/O. Decoder and renderer locks remain active.
- Path-free per-size source geometry contract:
  `generator/runtime/source_geometry_authority.py`. It validates six proposed
  SHA-256/pixel-extent records against the six exact sizes without reading files
  or carrying business identities. Compatibility is not source approval;
  locator, content review, visual QA, render, and Release remain false.
- Local per-size source boundary: `generator/runtime/source_locator_runtime.py`
  and `generator/config/SOURCE_GEOMETRY_LOCATOR.md`. It validates an explicitly
  selected ignored local locator, dedicated external root, exact Artwork/sizes,
  contained PNG bytes, hashes and dimensions. The integrated Phase 16
  implementation adds `generator/runtime/source_locator_preflight.py`: a standard-library,
  aggregate-only, no-write CLI that exact-selects the bound product record. It
  is not imported by the render generator and grants no content, QA, render, or
  Release approval. The in-memory plan includes private exact-Artwork and
  ordered six-handle-set commitments, so it cannot be rebound to another
  Artwork with the same matrix or assembled from multiple locator roots; those
  commitments are omitted from repr and safe summaries.
- User-confirmed one-exact-SKU pilot:
  `decisions/2026-08-11-one-exact-sku-pilot.md`. The exact Artwork `1042` / `28
  x 35 cm` selector and dedicated standard-library source preflight are
  integrated locally at commit `0448d7ca99fa169b25b4b0e9f295bbd126d8c5f9`
  without push. The actual private-locator run returned `PASS_NO_RENDER`: one
  selected size, five blocked sizes, source integrity and exact geometry passed,
  and WB counts were zero assigned / one unassigned. The locator uses the final
  singular `record` schema. A later direct user confirmation establishes usage
  rights for this exact Artwork only. Content review, visual QA, rendering,
  package emission, WB action, publication, push, and Release remain false or
  blocked.
- Phase 24 content-inspection preparation:
  `generator/runtime/single_sku_content_inspection.py` is integrated locally at
  commit `ce20243d53241c0bddf44862dba55ab82c84d558`, parent
  `b6c9344f53c425b13d6dfd51061385e215c9b201`, without push. Its safe CLI reads
  no private input and reports
  `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK` with
  decoded count zero. The strict PNG ticket and partial path/open identity
  defense prepare no decoder and grant no content, visual, render, or Release
  authority.
- Phase 25 AppContainer/worker-bundle authority and preparation:
  `decisions/2026-08-11-phase-25-appcontainer-worker-bundle.md` directly
  authorizes a transient zero-capability AppContainer, a separately located
  bundle from exact official CPython `3.13.15`, NumPy `2.3.5`, and headless
  OpenCV `4.14.0.94` artifacts, one fixed pathless synthetic PNG decode, and
  seven synthetic negative-test families. Current state is
  `PREPARATION_ONLY_NO_NATIVE_EXECUTION` /
  `AUTHORIZED_NOT_YET_EXECUTED`: official artifact pins are verified, but no
  acquisition, extracted tree, final external manifest/SBOM, profile, native
  decoder, or negative-test result is accepted. No real/private source or
  production execution is authorized. R3 fixed all `4/4` findings from
  superseded R1/R2 and established the exact-copy `420/420` integration
  baseline. A staged diff-check later found one nonsemantic extra EOF blank
  byte, so R3 is superseded solely for exact payload hygiene. Immutable R4
  removes that byte, keeps the other 15 files byte-identical, contains `16`
  files / `191076` bytes, passes `42/42` focused mocked tests plus `14/14` AST
  parsing, and receives final review `P0/P1/P2 = 0/0/0`. Generator suite
  cardinality remains expected/unchanged at `324`; no fresh R4 full-suite run
  is claimed. A later canonical-status review found a P1 in R4's stale
  isolated/noncanonical-candidate and pending-commit wording. R4 is superseded
  for that wording defect. R5 corrects only the Phase 25 runtime `AGENTS.md`,
  runtime `README.md`, and continuity status wording; preparation logic, tests,
  security semantics, and hard locks are unchanged. R5 is integrated by this
  atomic local commit; no push, and it grants no native execution authority.
- Phase 26 hard-locked operational-contract preparation:
  `decisions/2026-08-12-phase-26-hard-locked-operational-preparation.md` and
  `stabilization/PHASE_26_HARD_LOCKED_OPERATIONAL_PREPARATION_2026-08-12.md`.
  R1 is rejected superseded evidence
  after `P0/P1/P2 = 0/0/3`; R2 is superseded for four later canonical-
  integration blockers. Frozen R3 contains `19` package files / `77137` bytes
  and `17` marker-bound content files / `73854` bytes; its package reports
  `46/46` focused tests and `15/15` AST parsing. Exact marker/manifest/freeze
  hashes are recorded in the Phase 26 report. Independent review passed
  `P0/P1/P2 = 0/0/0`. A staged diff-check found one nonsemantic extra final LF
  in R3 `native_backend.py`; R3 is superseded solely for that EOF hygiene.
  R4 removes exactly that LF (`1958` bytes; SHA-256 `f59a202...`), keeps the
  other `16/17` payload files unchanged, and is integrated locally by this
  atomic commit. Immutable R4 contains `17` marker-bound files / `73853` bytes;
  content marker `9fc...`, manifest `8905...`, freeze `d23e...`; focused tests
  passed `46/46`, AST `15/15`, independent review `P0/P1/P2 = 0/0/0`, and staged
  code mapping is exact `17/17`. Fresh R4 canonical suites pass
  `370/370 + 77/77 + 19/19 = 466/466`, and the current official validator
  returns `PASS_NO_WRITE`. Status remains
  `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`; no native/network/profile/
  ACL/process/extraction/worker operation or real/private input is available.
- Phase 27 supervisor/WAL preparation:
  `decisions/2026-08-12-phase-27-supervisor-wal-preparation.md` and
  `stabilization/PHASE_27_SUPERVISOR_WAL_PREPARATION_2026-08-12.md`. R1/R2/R3
  are rejected historical evidence; R4 passed semantic/security review but is
  superseded solely for canonical mapping. Frozen R5 keeps all 16 reviewed
  runtime Python files byte-identical, contains `23` marker-bound files /
  `81292` bytes and `25` package files / `85157` bytes, and passes focused
  `42/42`, AST `21/21`, independent review `P0/P1/P2 = 0/0/0`, and canonical
  safe suites `412/412 + 77/77 + 19/19 = 508/508`. Its state is
  `INTEGRATED_LOCAL_NO_PUSH` and
  `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`; it grants no execution,
  real/private-input, push, or Release authority.
- Phase 28 synthetic operational authorization:
  `decisions/2026-08-13-phase-28-synthetic-operational-authorization.md` and
  `stabilization/PHASE_28_SYNTHETIC_OPERATIONAL_AUTHORIZATION_2026-08-13.md`.
  The user directly authorized only the exact pinned official artifact
  acquisitions, isolated bundle, transient zero-capability AppContainer and
  scoped ACLs, fixed synthetic no-real-image batch, and cleanup/residual proof.
  State is `USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED` /
  `TECHNICAL_PREREQUISITES_BLOCKED`: permission is present, but no operation has
  run. Stage A observation, Stage B operational backend/calibration, and the
  final synthetic run remain separate fail-closed gates. Real/private input,
  WB, publication, Release, and push are not authorized.
- Completed one-time integration evidence: the local Phase 19 v2r1 package
  `.codex_work/phase19-selective-integration-v2r1-20260811/`. Independent
  review passed, and its exact 68-file Phase 5–18 payload was integrated in the
  local canonical commit recorded above. The package remains no-write evidence,
  not a continuity manifest, registry, authority, mutation tool, or Release
  package. The Phase 17 package is historical handoff evidence only.
- Read-only memory consistency check:
  `stabilization/verify_continuity_memory_v1.py`. It validates this existing
  reading chain, the decision/report indexes, current scope facts and safety
  markers without repairing files or becoming another authority. Its Phase 18
  implementation passed independent review and is integrated; this does not
  make the validator a source of business truth or a Release gate bypass.
- Exact per-SKU composition planner:
  `pipeline/exact_sku_10_plus_1_planner_v1.py`. It proves an in-memory plan only;
  package copying and manifest emission remain locked.
- The former external `HeroGenerator_v0.6.1_candidate` path is superseded local
  evidence only. New tasks must not execute, edit, or treat it as authority.
- Protected immutable source-only generator evidence:
  `stabilization/rescue/herogenerator-9.2.9-source/`.
- Protected archived-chat pipeline state: `stabilization/rescue/wt-pipeline-20260809/`.
- Generator provenance version is recorded in source and rescue manifests. Old
  `VERSION.json` and version launch notes remain evidence only and are not an
  execution or release authority.
- Raw/private inputs and WB exports: local sources governed by `DATA_SOURCES.md`; never publish or commit them automatically.

## Start-of-task rule

Before creating anything new, search for the same function, decision, layout, prompt, registry, or generator component. If an existing solution is found, report it and determine whether it is active, superseded, candidate, or archive material.

Do not run destructive Git commands, bulk staging, release generation, WB upload, or mass file moves while the project is in stabilization status.

Safe internal stabilization phases continue automatically under
`decisions/2026-08-09-delegated-stabilization-autonomy.md`; its explicit safety
and external-action boundaries still apply.

The no-render raster and slide-policy guard is recorded in
`decisions/2026-08-10-no-render-raster-and-slide-geometry-preflight.md`. It does
not authorize renderer execution or change the accepted `10+1` composition.

The direct product-depth correction is recorded in
`decisions/2026-08-11-product-depth-one-cm-correction.md`. Factual product
depth is exactly `1 cm`; the former `1.7 cm` assertion in Production Rules,
dependent prompt/QA wording, and generator memory is superseded for that field
only. Source band and product depth remain separate semantic fields. This
correction grants no render or Release permission.

The template-byte boundary for any later neutral-slide certificate is recorded
in `decisions/2026-08-10-template-asset-hash-boundary.md`. It certifies no
current slide and grants no renderer permission.

The separate local-file boundary for exact per-size source PNGs is recorded in
`decisions/2026-08-10-per-size-source-locator-boundary.md`. Phase 11 used no real
data and remains disconnected from rendering; the integrated Phase 16
implementation adds only the separate no-write integrity preflight described
below.

The exact ignore rule and separate no-write operational preflight are recorded
in `decisions/2026-08-10-no-write-source-locator-preflight.md`. The Phase 16
integration used no real locator or source files and remains disconnected from
rendering.

The later one-exact-SKU pilot is governed by
`decisions/2026-08-11-one-exact-sku-pilot.md`. Its exact selector and separate
no-write preflight are `INTEGRATED_LOCAL_NO_PUSH`; the actual private-locator
run is `PASS_NO_RENDER`. The locator was migrated to the final singular
`record` schema and validated exactly one selected source while keeping the
other five sizes blocked. This does not shorten or replace the six-size locator
contract. The later
`decisions/2026-08-11-artwork-1042-rights-and-isolated-opencv-smoke.md`
supersedes only the rights-pending state for Artwork `1042` and authorizes a
strictly isolated `opencv-python-headless==4.14.0.94` install plus import/API
and synthetic no-render smoke. That exact operation passed in a versioned
isolated local target: OpenCV `4.14.0` imported and four synthetic API checks
passed, while the base Python remained `cv2`-absent. Content review, visual QA,
real-image decode, rendering, package emission, WB activity, publication,
push, and Release remain unapproved or blocked.

The later
`decisions/2026-08-20-artwork-1042-shared-and-six-size-sources.md`
supersedes the earlier missing-six-size-source statement for exact Artwork
`1042`. One accepted shared master and six deterministic exact-aspect PNGs now
exist under dedicated local roots, and both ignored locator preflights pass.
The ordinary generator remains disconnected from these locators.

The later direct
`decisions/2026-08-21-artwork-1042-one-local-preview.md` authorizes and records
one consumed local Preview exception for Artwork `1042` at `28 x 35 cm`. The
exact `10+1` set completed with `11` desktop, `11` master, and `33` mobile
files, all under the ignored runtime root. It grants no second run and no WB,
publication, push, or Release under that decision. A later decision below
supersedes only the second-run prohibition. Composed/mobile visual QA remains
pending.

The later
`decisions/2026-08-21-all-15-local-source-preparation.md` authorizes local
source preparation for the complete accepted 15-Artwork matrix. The path-free
receipt pins `15` reviewed source images, `15` clean shared masters, `90`
exact-size records, and `45/45` passing no-render preflights. Its pure
`1 -> 5 -> 15` chain is preparation only; it establishes no all-15
rights/provenance certificate and by itself does not revive the consumed
Artwork `1042` Preview or authorize any new Preview, batch render, WB action,
publication, Release, or push.

The follow-on
`decisions/2026-08-21-all-15-source-provenance-observation.md` records a
path-redacted exact-hash/container observation for those same 15 sources. All
15 exact hashes were found, but no embedded C2PA/JUMBF manifest was present, so
no signature-backed provenance approval exists. This does not authorize
decode, Preview, rendering, WB activity, publication, Release, or push.

The later direct
`decisions/2026-08-21-all-15-source-use-authority.md` accepts the user's
source-use authority for those exact 15 byte-pinned records. Missing
C2PA/JUMBF manifests no longer block source use by themselves. This is not a
digital-signature or external-license-audit claim; both remain explicitly
unverified, and all execution/output permissions remain false.

The later
`decisions/2026-08-21-generator-source-integration-preparation.md` accepts only
the isolated path-free source plus geometry-policy integration plan. Its
policy hashes are transport-bound but still require independent recomputation;
its point-of-use reader is prepared and tested, but neither `process_artwork` nor
the ordinary execution entry consumes it. All execution and Release flags
remain false.

The follow-on
`decisions/2026-08-21-all-15-batch-source-stage-preflight.md` accepts the exact
all-15 local stage preflight. It revalidates all `15` locator pairs into `240`
path-free output routes and pins aggregate plan digest `7113f9dc...db534`.
This closes batch source selection only at the standalone no-decode/no-render
boundary. The core generator remains disconnected and no new Preview, WB,
Release, publication, or push permission is added.

The follow-on
`decisions/2026-08-21-closed-1-5-15-stage-projections.md` closes the missing
path-free stage-selection handoff. The actual parent plan now projects exactly
to `1/5/15` Artworks and `16/80/240` Media Master routes with independent
commitment hashes. All three projections still report composed visual QA,
decode, render, Preview, WB, Release, and push false.

The later direct
`decisions/2026-08-21-core-source-stage-validation-connection.md` permits the
core parser to select that exact batch stage only under
`--validate-config-only`. The execution lock is checked first, fast workers and
all render-like options are rejected, and the result remains an aggregate
no-write validation. `process_artwork`, shared-byte decode, Preview, WB,
Release, publication, and push remain disconnected or forbidden.

The follow-on
`decisions/2026-08-21-frozen-runtime-source-stage-validation.md` permits only
that same exact envelope through the frozen dependency launcher. All bundle,
tree, manifest, isolated-interpreter, and module-origin checks remain active.
One complete local no-write run passed for `15` Artworks and `240` routes with
no decode, render, output, or execution unlock.

The later
`decisions/2026-08-21-locked-process-source-integration.md` accepts the narrow
core validation connection requested by the user. `process_artwork` can now
revalidate one exact in-memory 16-output integration plan against its freshly
derived geometry and policy map before the still-closed execution lock. It
does not read source bytes, call the prepared payload reader, decode, render,
create outputs, or pass the plan to fast workers. The ordinary entry still does
not construct or supply this plan; Preview, WB, Release, publication, and push
remain blocked.

The follow-on
`decisions/2026-08-21-artwork-1042-locked-stage-to-process-validation.md`
permits the exact locked source-stage validation entry to construct and pass
one integration plan for Artwork `1042` only. It independently proves the
logical 11-slide route and expanded 16-output policy map, calls
`process_artwork` with its internal no-render validation flag, and returns zero
before source-byte access, decode, output creation, or rendering. One frozen
runtime run passed with execution and output flags false. The other fourteen
Artworks, fast workers, ordinary rendering, Preview, WB, Release, publication,
and push remain blocked.

The later direct
`decisions/2026-08-21-artwork-1042-second-local-preview.md` authorizes exactly
one new Artwork `1042` / `28 x 35 cm` Preview after the first capability was
consumed. The result record
`decisions/2026-08-21-artwork-1042-second-local-preview-result.md` confirms the
new run completed with `11` desktop, `11` master, and `33` mobile cards. The
exact source-stage plan reached `process_artwork`, its point-of-use reader
returned the verified shared bytes to the in-memory decoder, and fast workers,
WB, Release, and push remained zero. A later third one-run Preview tested the
accepted correction package and is also consumed. Its manual review closes
the earlier Hero, Interior, Details, and watermark findings but leaves slide
`06-28x35` was blocked by stale baked copy and overlapping status text in those
immutable bytes. The exact text-free correction is now active under the later
2026-08-22 decision, without rendering. One exact fourth corrected Preview is
now complete through a separate consumed-before-render capability. It produced
the exact `10+1` set, and manual inspection closes the slide-`06` layout
failure. Any further/different Preview remains prohibited. Product readiness,
batch visual QA, and Release/content approval remain blocked.

The current full-objective audit is
`pipeline/hmos_mass_generator_completion_audit_v1.json`. It proves six
requirements complete and two still blocked. The exact corrected pilot Preview
and its visual-layout QA are complete. Registry identity and controlled
`1 -> 5 -> 15` execution remain later gates. The audit does not unlock
rendering or any output action.

The later preparation-only boundary is recorded in
`decisions/2026-08-11-single-sku-content-inspection-preparation-boundary.md`.
Real decode still requires a new exact one-shot `USER_CONFIRMED` permission and
successful review/completion of the now-authorized Phase 25 no-capability
Windows AppContainer profile, self-contained Python/NumPy/OpenCV bundle,
external dependency manifest/SBOM, and synthetic tests. The existing isolated
OpenCV target is compatibility evidence, not a trust anchor. Every content,
visual, render, OCR, WB, publication, push, and Release gate remains closed.

The direct Phase 25 authority is recorded in
`decisions/2026-08-11-phase-25-appcontainer-worker-bundle.md`. It supersedes
only the Phase 24 statement that the named AppContainer/bundle construction and
synthetic test batch lacked permission. Its official publication pins are
verified, but execution remains `AUTHORIZED_NOT_YET_EXECUTED` and the current
implementation checkpoint is `PREPARATION_ONLY_NO_NATIVE_EXECUTION`. It does
not authorize real/private image access, the later one-shot content inspection,
render, OCR, WB activity, publication, push, or Release.

The Phase 26 preparation decision is recorded in
`decisions/2026-08-12-phase-26-hard-locked-operational-preparation.md`. It
accepts R3 as immutable preparation-only evidence and records the
pure/declarative fixed-fail boundary. R3 is superseded solely for a staged
nonsemantic extra final LF in `native_backend.py`; R4 removes exactly that LF,
keeps `16/17` payload files unchanged, and is integrated locally by this atomic
commit. R4 passed focused `46/46`, AST `15/15`, independent review
`P0/P1/P2 = 0/0/0`, and fresh canonical suites `466/466`. This does not establish operational readiness or widen
Phase 25 or mark its authorized synthetic operation executed.
The CPython SPDX SHA-256 and all exact archive topologies remain `UNSET`;
external supervisor/Job lifetime, crash-consistent WAL/recovery, measured
limits, operational workers, native backend, module closure, causal listener,
cleanup evidence, a new immutable package, and explicit operational unlock
remain Phase 27 blockers. Real/private decode still needs the later separately
worded one-shot direct user permission.

The Phase 27 preparation decision is recorded in
`decisions/2026-08-12-phase-27-supervisor-wal-preparation.md`. It accepts only
frozen R5 pure-contract preparation. Protected persistence/authentication,
live recovery and native supervisor/Job ownership, topology/license closure,
measured limits, operational workers and module/DLL closure, causal evidence,
and the full operational matrix remain blocked. Phase 25 stays
`AUTHORIZED_NOT_YET_EXECUTED`. Its former missing-authority gate is superseded
only by the narrow Phase 28 direct authorization; all technical prerequisites
remain blocked, and real/private decode still requires the later exact
one-shot direct user confirmation.

The Phase 28 operational authorization is recorded in
`decisions/2026-08-13-phase-28-synthetic-operational-authorization.md`. It
closes only the permission gate for the bounded synthetic operation. It does
not establish readiness or a passing result. Execution must remain staged as
A) exact official-artifact observation, B) operational backend and calibration,
and C) final synthetic no-real-image run with cleanup/residual proof.

The historical Phase 17 no-write integration-gate contract is recorded in
`decisions/2026-08-10-selective-integration-gate.md`. Its local payload preserves
the earlier Phase 5–16 handoff bytes only; it does not authorize a recursive
copy, staging, commit, push, render, data access, or Release.

The completed cumulative v2r1 handoff is recorded in
`decisions/2026-08-10-cumulative-selective-integration-gate-v2.md`. It extends
the same no-write contract through Phase 18. Its exact payload is now integrated
locally, while the package still supersedes only the older payload, not its
safety rules or any project authority. It grants no push, render, data, OCR,
profile-apply, or Release permission.

The read-only continuity-memory validation contract is recorded in
`decisions/2026-08-10-continuity-memory-validator.md`. It detects drift in the
existing memory chain; it does not supersede decisions, resolve conflicts,
mutate files, or grant execution or Release permission.

The initial two narrow vertical physical-geometry certificates are recorded in
`decisions/2026-08-10-vertical-neutral-slide-certifications.md`. They apply only
to the exact pinned bytes/configuration of slides `05` and `11`; the later
slide-`07` certificate is recorded in
`decisions/2026-08-13-vertical-slide-07-neutral-materials.md`; the slide-`08`
  certificate and Registry-only dynamic-contents boundary are recorded in
  `decisions/2026-08-14-vertical-slide-08-neutral-completeness.md`; the
  slide-`09` claim-free Gift shell is recorded in
  `decisions/2026-08-14-vertical-slide-09-neutral-gift.md`; the slide-`10`
  claim-free Closing shell is recorded in
  `decisions/2026-08-14-vertical-slide-10-neutral-closing.md`; and the four
  slide-`01`–`04` shells are recorded in
  `decisions/2026-08-20-vertical-slides-01-to-04-neutral-shells.md`. They do not
  authorize rendering or publication.

The historical exact vertical shared-slide conflicts for
`01/02/03/04/07/08/09/10` are retained as negative byte-pinned evidence. The
later decisions supersede them only for their respective new exact
bytes/configurations; all historical negative pins remain active evidence.

The original fixed neutral-redesign treatment for eight blocked vertical shared IDs
is recorded in
`decisions/2026-08-11-vertical-shared-slide-neutral-redesign-treatment.md`.
The later slide-`07`, slide-`08`, slide-`09`, slide-`10`, and combined
slide-`01`–`04` decisions reduce the remaining redesign set to zero.
All six later records preserve the accepted `10+1`; none promotes a shared ID
to exact-SKU or unlocks rendering.

The exact byte handoff from slide-asset preflight to any future decoder is
recorded in `decisions/2026-08-10-slide-asset-point-of-use-bytes.md`. It closes
the file-change race but grants no render or Release permission.

The six independent exact-size plans for logical slide `06` are recorded in
`decisions/2026-08-10-six-size-slide-06-geometry-handoff.md`. They replace the
unsafe selected-SKU-for-all-sizes implementation assumption without changing
the accepted `10+1` package composition or unlocking the renderer.
