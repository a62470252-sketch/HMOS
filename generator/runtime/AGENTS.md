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
- Do not render, run Preview or Release, invoke OCR, upload to WB, install
  dependencies, open approval servers, or start mass generation until
  `CURRENT_STATE.md` records a later accepted unlock decision.
- Never edit or execute the immutable copy under `stabilization/rescue/`.
- Do not run the locator preflight against real project data unless the user has
  selected or approved the local files for that validation task. A passing
  result proves identity/hash/geometry compatibility only, never content,
  provenance, visual QA, render, or Release approval.
- The single-SKU pilot authorization does not authorize OpenCV/Pillow
  installation, OCR, Hero, Preview, package emission, WB action, network use,
  push, publication, or Release. Its successful summary is counts-only; five
  non-selected sizes and every execution flag remain blocked. An assigned WB
  identity or any other source extent fails closed.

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
