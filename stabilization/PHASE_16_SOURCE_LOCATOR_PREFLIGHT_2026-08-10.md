# Phase 16 — no-write source-locator preflight

Date: 2026-08-10<br>
Status: `PASS_NO_RENDER_CANDIDATE / CANONICAL_INTEGRATION_PENDING`<br>
Release: `BLOCKED`

## Problem closed

The Phase 11 source locator could validate six local exact-size PNGs only when
called as a library, its exact local filename was not protected in canonical
Git, and no safe operational command connected it to the already bound product
catalog. Connecting it to the render generator would have widened the execution
surface and imported image dependencies before the source gate.

Phase 16 adds a separate standard-library no-write preflight instead. The render
generator remains disconnected and locked.

## Implemented boundary

- Added the exact root ignore rule
  `**/source_geometry_locator.local.json`; the preceding ignore file is otherwise
  byte-for-byte unchanged. Three Git behavior checks prove the exact runtime
  name is ignored while the example and backup near-names are not.
- Added `generator/runtime/source_locator_preflight.py`, which imports no Hero,
  OpenCV, Pillow, NumPy, renderer, browser, OCR, network, WB, or package code.
- Product data is selected only through `--product-data`,
  `HOLSTORY_PRODUCT_DATA`, or the existing ignored local default. The source
  locator still has no implicit default and requires its exact filename through
  `--source-locator` or `HOLSTORY_SOURCE_GEOMETRY_LOCATOR`.
- The locator's exact Artwork identity selects one validated catalog record in
  memory. No CLI Artwork value, normalization, seller-article parsing, default
  product, or fallback is used.
- Product data is copied through a strict plain-JSON boundary before authority
  validation. Comparable objects, invalid numbers, malformed/duplicate JSON,
  missing records, and incomplete bindings fail with fixed value-free codes.
- The Phase 11 boundary then validates the dedicated source root, marker, six
  distinct contained regular PNGs, full hashes, PNG structure/dimensions, and
  all six exact geometry/raster plans.
- Success output is aggregate JSON only. It carries no local path, Artwork,
  seller/WB identity, source hash, or source bytes, and all content/provenance,
  visual-QA, render, and Release flags remain false.
- Runtime instructions allow only this narrow read-only integrity preflight in
  addition to configuration validation. They continue to forbid all render,
  mutation, OCR, upload, Preview, Release, and mass-generation entry points.

## Exact integration delta from Phase 15

Temporary Python caches are excluded. The intended selective integration delta
is exactly these nine paths:

| Path | State | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `.gitignore` | modified | 1877 | `8f406b89789ab368aef3a51f15c56530a01ceb8f767cf26700d9a3c5ec9d899e` |
| `generator/config/README.md` | modified | 4867 | `4bf9fc496c2aa0ea07f9a5421e63ce452fb3038d80afa998bff3e8a6eaa20751` |
| `generator/config/SOURCE_GEOMETRY_LOCATOR.md` | modified | 2840 | `3c17bf32bd612dc15f1801de10ef326b4ed9b39f79503cbf94e21dc83e7f3fdd` |
| `generator/README.md` | modified | 10022 | `b21458933430918a9ca773d3b561b43743f344dcc5c34495a632180626ba1697` |
| `generator/runtime/AGENTS.md` | modified | 1920 | `ba77db9bdb9bec5478f3fa66564cb7aa179cc8625bec3f8332c59eaaeec13e1a` |
| `generator/runtime/README.md` | modified | 1595 | `7ba85f20aaed6ad802c65258d00dc9ed8c0f96db41059cd9a602d6755a0f4e2a` |
| `generator/runtime/source_locator_preflight.py` | added | 5657 | `391de8919ef1bbb4bf1ea430aafd8794f19816f5dc8462b746526a29b31fc1eb` |
| `generator/runtime/source_locator_runtime.py` | modified | 36625 | `c681135aa1fd8d1be8a5f91771c4174060893ef2662d68ee906c9f377f84a992` |
| `generator/tests/test_source_locator_preflight.py` | added | 14724 | `b32a4ccb020577a033be3e507c82fb099db93a35936fd3b7a16e0f7078673df7` |

## Verification

- New focused source-locator preflight tests: `10/10 PASS`.
- Existing Phase 11 source-locator tests: `15/15 PASS`.
- Cumulative runnable isolated generator suite: `235/235 PASS`, including the
  active-source syntax check. The separate immutable-rescue test remains outside
  the generator-only candidate because the sibling rescue tree is intentionally
  not copied into temporary implementation roots.
- Python AST: `39` files, `0` errors.
- JSON parse: `26` files, `0` errors.
- Git ignore behavior: `3/3 PASS`; candidate rule count `1`, all prior ignore
  lines preserved in order.
- A real subprocess validated a synthetic six-PNG locator and returned only
  safe aggregate JSON without changing any input file.
- Phase 15 to Phase 16 source/integration delta excluding caches: exactly `9`
  paths. Continuity-document delta including this report: exactly `11` paths.
- Count-only scan of all changed source/document files: `0` high-confidence
  secret-like findings, `0` machine-user paths, `0` UTF-8 errors, `0` NUL files,
  and `0` trailing-whitespace findings.
- No real locator, real product catalog, real source PNG, renderer, image
  decoder, OpenCV, OCR, browser, network, WB operation, output, package,
  Release, Git stage/commit/push, or immutable-rescue write was used.

## Remaining blockers

- Canonical selective integration is pending; the canonical worktree remains
  clean and unchanged by this phase.
- A real ignored locator and source set require explicit user selection or
  approval before even this no-write validation may run against them.
- Locator PASS cannot establish source content or provenance. Separate reviewed
  content and visual QA remain mandatory.
- The render generator does not consume the locator plan. Hero projection,
  shared-slide redesign/exact treatment, renderer execution, Release, and
  publication remain blocked.

The governing decision is
`decisions/2026-08-10-no-write-source-locator-preflight.md`.
