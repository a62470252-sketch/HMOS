# Generator Runtime Instructions

These rules extend the repository-root `AGENTS.md` and apply to every file and
subdirectory under `generator/runtime/`.

## Stabilization execution lock

- This is active-development source, not an approved production runtime.
- Only no-write configuration validation and the explicit standard-library
  `source_locator_preflight.py` integrity check are allowed. The latter may read
  a user-selected ignored product catalog, exact local locator, and its six PNG
  source files, but it may not decode, transform, render, copy, or write them.
- After direct user authorization of one exact-SKU pilot, the separate
  standard-library `single_sku_source_preflight.py` integrity check is also
  allowed. It may read only the pinned tracked accepted matrix, one explicitly
  selected ignored `single_sku_source_geometry_locator.local.json`, and that
  locator's one contained PNG. It may not read Upload/WB workbooks or profiles,
  infer a size from pixels, decode through an image library, transform, render,
  copy, create, or write any project or source file. The user-confirmed
  Artwork/size, `WB_NOT_ASSIGNED` state, and `900 x 1125` source extent are
  exact pins; the public API may not override its repository root.
- Phase 24 permits and tests the public library function
  `prepare_single_sku_content_inspection` only with synthetic fixtures. The
  function is technically callable, but runtime policy prohibits real or
  private input until all later gates and the new exact one-shot
  `USER_CONFIRMED` unlock are complete. The argument-free production CLI of
  `single_sku_content_inspection.py` has no ticket-preparation path, reads no
  private locator or source, and reports only the locked aggregate state
  `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK`.
  `run_restricted_decode_worker` is unconditionally locked with
  `SCI006_RESTRICTED_WORKER_LOCKED`; no real decode or content/visual review has
  occurred. Its strict `900 x 1125`, 8-bit, metadata-free PNG checks, all
  eight of eight (`8/8 PASS`) opaque serialization blocks, and portable
  path/open identity checks are preparation only. The latter are partial
  TOCTOU hardening, not final Win32 handle or AppContainer proof.
- The smoke-tested isolated OpenCV target is compatibility evidence only, not a
  trust anchor. Any future one-shot real decode needs a new exact
  `USER_CONFIRMED` unlock plus separate authorization and review of a
  no-capability Windows AppContainer worker, self-contained Python + NumPy +
  OpenCV bundle, external pinned dependency manifest, isolated `-I -S -B`
  launch, negative tests, and stronger handle/isolation proof.
- Do not render, run Preview or Release, invoke OCR, upload to WB, install or
  upgrade dependencies, open approval servers, or start mass generation until
  `CURRENT_STATE.md` records a later accepted unlock decision. The sole
  completed dependency exception is the exact isolated
  `opencv-python-headless==4.14.0.94` install and synthetic no-render smoke
  recorded by the later user-confirmed decision; do not repeat, extend, or
  persistently attach that target to the generator.
- The exact vertical slide-`07` R2 ImageGen asset may be inspected and hashed
  only. Its embedded C2PA manifest is retained but not independently signature-
  validated. Geometry neutrality does not approve its claims: the bitmap stays
  behind `material_claims_authorized` plus the four exact supporting registry
  facts, and no render/Preview/Release execution is added.
- The exact vertical slide-`01` to slide-`04` R1 ImageGen shells are
  geometry-only. Their reviewed non-product apertures may be inspected and
  hashed, but this does not authorize reading an Artwork, composing a card, or
  treating an editorial crop as a complete or exact-scale product view. The
  slide-`01` feature facts remain behind the existing exact Registry guards;
  slides `02`, `03`, and `04` use only the neutral structural titles
  `Атмосфера`, `Интерьер`, and `Палитра`. Their embedded manifest markers are
  retained but not signature-validated. Source provenance, crop integrity,
  palette/interior adequacy, composed content/visual QA, render, Preview, WB,
  publication, push, and Release remain blocked.
- The exact slide-`09` R1 ImageGen shell is geometry-only. It may show dynamic
  Artwork through one circular crop and the neutral title `Подарок`; it cannot
  reintroduce the old slogan, occasion labels, people, boxes, or product form.
  Its embedded manifest markers are retained but not signature-validated.
  Source provenance, composed Gift content/visual QA, render, Preview, WB,
  publication, push, and Release remain blocked.
- The exact slide-`10` R1 ImageGen shell is geometry-only. It may show dynamic
  Artwork through the reviewed organic crop and only the brand headline
  `HOLSTORY`; the old harmony/accent copy, rectangular canvas, side plane, and
  legacy override cannot return. Its embedded manifest markers are retained
  but not signature-validated. Composed Closing content/visual QA, render,
  Preview, WB, publication, push, and Release remain blocked.
- Never edit or execute the immutable copy under `stabilization/rescue/`.
- Do not run the locator preflight against real project data unless the user has
  selected or approved the local files for that validation task. A passing
  result proves identity/hash/geometry compatibility only, never content,
  provenance, visual QA, render, or Release approval. A later direct user
  confirmation separately establishes usage rights for exact Artwork `1042`
  and does not change the historical preflight counters.
- The later direct user authority selects the local source bank for technical
  preparation of all `15` Artworks. Their tracked path-free receipt and
  `45/45` no-render preflights permit preservation and repeat integrity checks
  only. A later exact direct decision separately grants source-use authority
  for the same 15 byte-pinned records without claiming digital signatures or
  external license audit. The pure `1 -> 5 -> 15` preparation scopes grant no
  decode, Preview, batch render, WB, publication, Release, or push authority.
  Seven separate exact Artwork `1042` one-run Preview capabilities were each
  consumed once. The decision-hash-bound R7 result confirms corrected slide
  `06`, current marketplace copy, and readable mobile Hero feature labels at
  `320/375/430 px`. Every later/different Preview remains prohibited; batch
  visual QA and Release gates remain open.
- The later user-confirmed full-key/search-priority decision supersedes use of
  Artwork number alone for source selection. Bind every source to exact
  `seller type + shape family + number`. The current 2026-08-24 rule searches
  only `РЕДАКТИРОВАННЫЕ` first and `НЕРЕДАКТИРОВАННЫЕ` second; the former six
  primary folders are inactive. Never cross seller type/family for a
  same-number candidate. The historical 15-Artwork audit found `6` hashes matching
  tier one and `9` requiring rebuild. That exact one-shot authorization was
  later granted and consumed: the nine records now have new shared masters and
  `54` deterministic size variants under the R2 receipt. Preserve the old
  preparation receipt as historical evidence. Because the owner replaced the
  artwork files, do not decode/rebuild again without a new exact audit and
  authorization. The later direct exact rebind covered the nine new hashes and
  combined with the six unchanged records as historical `15/15` source-use
  authority for that exact byte set. Changed bytes fail closed. Technical signatures
  remain `0/15`, external license audit remains false. Preview `R7` is
  current-source QA for Artwork `1042` only; it cannot approve the other
  fourteen Artworks.
- The direct decision
  `decisions/2026-08-23-profile-prep-5-controlled-execution.md` granted one
  exact `PROFILE_PREP_5` exception for Artworks `1048`, `1042`, `1047`, `1050`,
  and `1043`. The capability is now consumed. Its isolated receipt contains
  exactly `80` watermarked Media Master RGB PNGs (`16` per Artwork), with
  `30/30` matching size-specific seller-article variants. It created no mobile,
  WB, Release, publication or push output and did not overwrite prior results.
  Do not rerun, recover by rerendering, generalize the permit, or treat it as
  `MATRIX_PREP_15` or Release authority. The later 2026-08-24 working-copy
  approval closes the former title/subject/SEO configuration gap without
  rerendering; therefore these `80` files remain historical technical and
  visual evidence, not the final current-copy Stage-15 output set.
- `controlled_stage_readiness.py` may only compose the exact accepted blocked
  source-stage, Registry, and manual visual-QA summaries. It is a no-effect
  `1 -> 5 -> 15` traffic light, not execution authority. It must keep all three
  stages blocked until new exact accepted evidence closes every prerequisite,
  and it may never read files or pixels, decode, render, launch a process, or
  grant Preview, WB, publication, Release, or push.
- `source_use_authority.py` may only bind the exact current all-15 v2
  preparation receipt, historical authority, immutable nine-key/hash rebind
  request, provenance observation, and direct rebind decision. It must preserve
  technical signatures at `0/15`, external license audit false, point-of-use
  revalidation true, current-source visual QA false, and every execution/output
  flag false.
- `registry_registration_request.py` is a non-registering requirements record,
  not a second Registry. It must keep Product/Passport/SKU IDs and Variant Codes
  unallocated until an authorized corporate Create event supplies them. It may
  never infer identifiers, modify the Approved workbook, read source pixels,
  or grant execution, Preview, WB, publication, Release, or push.
- `pipeline/artwork_1042_visual_correction_request_v1.json` is now the exact
  applied no-render correction record. Its slide `01/03/05` pins and slide `06`
  semantic profile may change only under a later exact decision. The first
  accepted 2026-08-22 slide-`06` decision activated the text-free template and
  six-card renderer contract without identity fallback. The later exact
  marketplace-copy decision narrowly supersedes that rule only for the
  approved seller-article line on `06-28x35`; WB/SKU/Variant Code/barcode/
  lifecycle identity remains forbidden. Application does not authorize
  another Preview or any render/output action.
- `marketplace_copy_authority.py` is now connected only to the exact
  byte-pinned `USER_CONFIRMED` Artwork `1042` / `28×35` approval. The active
  generator must revalidate the Approved Registry chain and serialized plan at
  point of use. Only `06-28x35` may display
  `Артикул продавца: КИ1042(28х35)`; the other five sizes may not inherit it,
  and WB/SKU/Variant/barcode/lifecycle identity remains forbidden. The copy
  plan itself remains non-executable: Preview, render, fast workers, WB,
  Release, publication and push are false. Preview `R6` confirmed the exact
  copy; it does not authorize another run.
- The same selected bank may be read by the exact
  `source_provenance_preflight.py` command for hash/container observation only.
  Its output must remain path-redacted. Absence or presence of an embedded
  marker is evidence, not a rights or provenance conclusion; signature
  validation, decode, render, Preview, WB, publication, Release, and push stay
  outside this command.
- `generator_source_integration.py` is preparation only. It may bind synthetic
  or already validated in-memory handoffs and exercise the path-free shared-byte
  reader. Its policy fingerprints are transport binding only and must be
  independently recomputed at the process boundary. Under the later explicit
  user decision, `project_generator.py` may import it and `process_artwork` may
  purely revalidate one exact already-built plan before the closed execution
  lock. Do not call its payload reader, supply it to workers, construct it in
  the ordinary entry, or treat it as execution authority. Its
  process/ordinary-entry execution flags and every
  decode/render/Preview/WB/Release/push flag must remain false.
- Six exact decision-hash-bound local Preview exceptions for Artwork `1042`
  at `28 x 35 cm` were each consumed once. Their one-shot entries
  revalidated the selected plan and point-of-use bytes, passed those bytes
  directly to the in-memory decoder, prohibited fast workers, and completed
  with zero WB, Release, publication, and push actions. Every capability is
  consumed. The sixth capability bound the current source, Registry,
  marketplace copy, project/generator/template, and activation evidence.
  Do not generalize the path to another Artwork, size, entry, or run.
- The direct 2026-08-23 decision
  `decisions/2026-08-23-artwork-1042-six-size-slide-06-visual-check.md`
  grants one additional source-independent visual exception. Its executor may
  decode only the pinned text-free slide-`06` template and write exactly six
  watermarked desktop PNGs for the six accepted KИ1042 sizes. It must not read
  Artwork/photobank bytes, render another slide, create mobile output, use fast
  workers, or change the ordinary generator lock. Its output is visual-check
  evidence only and grants no WB, Release, publication, or push authority.
  This capability is now consumed. The successful `v2` receipt contains six
  PNGs and the path-free manual result is
  `pipeline/artwork_1042_six_size_slide06_visual_qa_v1.json`; do not rerun or
  generalize it. The retained `v1` marker produced no decoded template or PNG.
- The exact locked `--validate-config-only --source-stage-index` envelope may
  select Artwork `1042`, recompute its logical 11-slide and expanded 16-output
  contracts, and pass one immutable plan to `process_artwork` only with
  `source_integration_validation_only=True`. It must return before the payload
  reader, decode, asset binding, output creation, or render. Do not extend this
  exception to another Artwork, ordinary entry, or worker without a later
  explicit decision.
- That same exact no-write envelope may read only the Approved Product Master
  Registry tables and emit the fixed path-free Artwork `1042` production
  Registry readiness summary. Size-adapter loading/cache writes are disabled
  on this diagnostic path. The current `READY` result proves only the exact
  `КИ1042` Product/Passport/SKU/Variant binding and is not Registry-write,
  identifier-allocation, Preview, render, WB, Release, or push authority.
- The same exact no-write envelope may also import the pure
  `manual_visual_qa.py` observation module and emit its fixed path-free Artwork
  `1042` summary. The module binds only the accepted consumed Preview `R7`
  receipt and its passing pilot review; the only remaining visual blocker is
  `BATCH_VISUAL_QA_INCOMPLETE`. It performs no file access and cannot accept a
  caller-authored PASS. Do not use it to approve another Artwork, replace a
  geometry certificate, or authorize another Preview.
- The direct 2026-08-23 `USER_CONFIRMED` decision
  `decisions/2026-08-23-matrix-prep-15-no-render-content-activation.md`
  activates only the two exact byte-pinned `MATRIX_PREP_15` preparation
  packages in ordinary product configuration. It connects `60` new exact
  seller-article/size lines while preserving the existing `30`, and bridges
  only the accepted common Registry material, gallery-wrap, print, mounting
  and package claims for the other `14` Artworks. Every approval, request,
  Product Data, Registry and decision identity must fail closed on drift. Do
  not infer or generate an individual title, subject, Hero line, SEO phrase,
  WB identity, SKU, Variant Code or other identifier. This authority grants no
  pixel read, decode, Preview, render, fast worker, mobile file, WB, Release,
  publication, push or `MATRIX_PREP_15` execution permission.
- The later direct 2026-08-24 `USER_CONFIRMED` decision narrowly supersedes
  that no-individual-copy boundary for exact Artworks `518`, `510`, `525`,
  `512`, `966`, `1101`, `2008`, `1136`, `396`, `598`, `1048`, `1047`, `1050`,
  and `1043`. Consume the exact owner-review bytes only through
  `remaining_14_marketplace_copy_approval_v1.json` and
  `remaining_14_marketplace_copy_authority.py`; changed bytes, facts or IDs
  must fail closed. Working v1 activates only the approved titles, plots,
  categories, WB picture values, SEO, descriptions and deterministic six-size
  names. `518` and `525` use `Животные`. The existing KИ1042 authority remains
  separate. Do not create a WB article, barcode, Registry ID, SKU, Variant
  Code, pixel/output capability or external-action authority. A later copy
  version requires a new explicit owner confirmation.
- `batch_source_stage_preflight.py` may read only the explicitly selected exact
  all-15 stage/product/locator preparation and emit a path-redacted aggregate
  plan. It must not decode pixels, render, write outputs, import
  `project_generator.py`, or turn the standalone result into execution
  authority. Its optional `--scope` may select only the accepted `1`, `5`, or
  `15` preparation projection; every execution flag must remain false.
- Ordinary `project_generator.py --source-stage-index` use is limited to the
  exact `--validate-config-only` envelope. The stabilization lock must remain
  before stage selection; fast workers, decode, render, Preview, WB, Release,
  and push must stay unreachable. The consumed one-shot exceptions above may
  receive and decode only the exact Artwork `1042` bytes bound by its permit;
  it may not consume the other fourteen plans or authorize another run.
- `runtime_bundle_entry.py` may forward only bare `--validate-config-only` or
  the exact accepted `--validate-config-only --source-stage-index
  ABSOLUTE_LOCAL_PATH` envelope. Preserve all bundle/tree/module checks and the
  independent child parse. Do not add another target, argument, output action,
  or execution path under this authority.
- The later OpenCV decision authorizes no Pillow or other dependency, real
  source decode, OCR, Hero, Preview, package emission, WB action, further
  network use, push, publication, or Release. Its completed isolated smoke
  proves only OpenCV import/API availability; five
  non-selected sizes and every execution flag remain blocked. An assigned WB
  identity or any other source extent fails closed.
- The direct `USER_CONFIRMED` decision
  `decisions/2026-08-24-matrix-prep-15-controlled-execution.md` grants one
  exact, one-time `MATRIX_PREP_15` exception through
  `controlled_stage_15.py` only. Before any source byte is read, the executor
  must validate the exact decision, request, readiness, current code hashes,
  all accepted input hashes, isolated runtime binding, absent new output root,
  exact 15-Artwork order, and exact 16-output contract. It may then reverify
  and decode only the 15 approved shared sources, run sequentially, consume
  its marker before the first rendered file, and create exactly 240
  watermarked RGB PNG Media Masters at `1200 x 1600` in the new isolated root.
  It must not overwrite earlier Stage 1/5 evidence or create desktop JPG,
  mobile, contact-sheet, report, or cache outputs. Fast workers, WB, Release,
  publication, network upload, push, Registry mutation, Product Data mutation,
  and source mutation remain prohibited. Ordinary execution remains locked,
  and the execution receipt cannot approve its own manual visual quality.
  This exact exception is now consumed and completed. Do not rerun, recreate,
  recover by rerendering, generalize, or treat it as WB/Release authority.
  Current accepted evidence is
  `pipeline/matrix_prep_15_execution_result_v1.json` plus
  `pipeline/matrix_prep_15_visual_qa_v1.json`; the latter closes separate visual
  review with four nonblocking source-resolution warnings and no blocking
  defect.

## Historical-file quarantine

The following retained filenames are `EVIDENCE_ONLY`, regardless of statements
inside them. They have no execution, geometry, version, configuration, or
approval authority and their launch commands must not be followed:

- `README_HMOS_V*.md`
- `QUICK_START_RU.txt`
- `PROJECT_LINK_RU.txt`
- `GEOMETRY_LOCKED.txt`
- `VERSION.json`
- `VERSION.txt`

Their byte-exact originals are preserved under
`stabilization/rescue/herogenerator-9.2.9-source/`. Current authority is the
repository-root `START_HERE.md`, `CURRENT_STATE.md`, `DATA_SOURCES.md`, accepted
records in `decisions/` and `pipeline/`, plus `generator/README.md`.

No `.bat` launcher in this directory is active or approved. Do not recreate or
run a legacy launcher during stabilization.
