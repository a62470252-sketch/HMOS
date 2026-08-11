# Phase 14 — six-size slide 06 geometry handoff

Date: 2026-08-10<br>
Status: `PASS_NO_RENDER_CANDIDATE / CANONICAL_INTEGRATION_PENDING`<br>
Release: `BLOCKED`

## Problem closed

The accepted Media Master structure contains six size-specific versions of
logical slide `06`, but the active-development handoff previously transported
only the geometry plan of the selected SKU. That plan could not truthfully
represent the other five physical sizes or their different visible-front
ratios.

Phase 14 replaces that implementation assumption with six independent plans.
It does not change the accepted composition: one Artwork-format still has ten
shared masters plus six size-specific slide-`06` masters, and one SKU package
still has the same ten shared cards plus its one exact-size slide `06`.

## Implemented no-render boundary

- Added pure standard-library `generator/runtime/size_slide_geometry.py`.
- Strictly derives one selected-size `PhysicalFormatPlan` and one
  `ExactGeometryPlan` for every one of the six accepted numeric sizes.
- Freezes canonical size identities, exact source-size identities, plan digests,
  and no-render/no-Release flags.
- Rejects malformed, duplicate, missing, reordered, forged, or substituted
  plans and size variants with fixed value-free codes.
- Requires each expanded slide `06` to carry the exact corresponding validated
  product variant, including exact seller identity and complete-or-empty WB
  pairing. No trim, case fold, Unicode normalization, or `x`/`х`/`×`
  substitution occurs.
- Declares logical slide `06` as `EXACT_SKU_GEOMETRY` in the reviewed base
  project.
- Expands and validates all six slide-`06` records before the first output
  directory.
- Gives each `06-WxH` output its own exact geometry payload and slide-policy
  fingerprint for future fast-cache identity.
- Rebuilds and compares the same six-size set in direct processing before the
  execution lock, image I/O, or output I/O.
- Passes the frozen set and policy fingerprints through both sequential and
  fast-worker paths. The size renderer has a strict point-of-use binding check
  before image mutation.

## Exact source delta from Phase 13

Temporary Python caches are outside the integration scope. The source delta is
exactly the following 11 files:

| Path | State | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `generator/config/README.md` | modified | 4171 | `dbc1c9c182aeb9744620c7f9c4a28c4c445e68b49247e8afaf06a1da5df0d654` |
| `generator/README.md` | modified | 8993 | `901dae7aa614cc69e855c3f609991f8eb86c38667b362dd5f3423ca85882bdab` |
| `generator/runtime/project.base.json` | modified | 82186 | `a8e9cf2b17ebf3805f1c7afb3c2e085b1b647186d6868afd12f3774ef92b5d1f` |
| `generator/runtime/project_generator.py` | modified | 397364 | `2cdc5ad4c6a3154dea4ff30ce2978f39be274a1db8b6a1fd1b85ed0be2ff8fa2` |
| `generator/runtime/README.md` | modified | 1149 | `3ba3830a33ca0b6a33d69f25c8254b6b2b2083cbf26344b09bd850a8124b0d4e` |
| `generator/runtime/size_slide_geometry.py` | added | 21309 | `4e8b443c1f9e7db05d9832796074589498610ff4adc20c23d86a4e0a0fd032a0` |
| `generator/tests/test_geometry_handoff.py` | modified | 14422 | `8436a28854fbb1219b39406f5f414fabf5da36f01153191a971d4a52068dc956` |
| `generator/tests/test_neutral_slide_certifications.py` | modified | 7606 | `b6b877dd0edf41dfff4eccb6d5c8a687f3e2f17320c9ca4839fb2050a7357614` |
| `generator/tests/test_size_slide_geometry.py` | added | 19361 | `19b54515ff75f5ad4b3c6ad19d74ff74c87dfb3124258aa978576d50c8304ea1` |
| `generator/tests/test_size_slide_handoff.py` | added | 14439 | `2b7a3c52c18502a41e6e52dcd9c352cdb9b135bb7a716f659dbac37b8321a857` |
| `generator/tests/test_slide_geometry_policy.py` | modified | 37069 | `de3437de5d8d9af614c5f9e2e0dc7d896eee820136296c875054eecf6b57e3ff` |

## Verification

- Cumulative runnable isolated no-render tests: `219/219 PASS`.
- Python AST: `36` files, `0` errors.
- JSON parse: `26` files, `0` errors.
- Phase 13 to Phase 14 source delta excluding caches: exactly `11` files.
- Phase 13 to Phase 14 continuity-document delta: exactly `11` files.
- The 11 recorded source rows reproduce exactly: `0` missing, `0` byte-count
  mismatches, and `0` SHA-256 mismatches.
- Count-only scan of all 22 changed source/document files: `0` high-confidence
  secret-like findings, `0` machine-user paths, `0` UTF-8 errors, `0` NUL files,
  and `0` trailing-whitespace findings.
- No renderer, OpenCV import/smoke, OCR, browser, network, WB operation, real
  source locator, real product data, output generation, package emission,
  Release, Git stage/commit/push, or immutable-rescue write was performed.

## Remaining blockers

- The generator execution lock remains unconditional outside no-write config
  validation.
- The six plans prove geometry identity, not source-image allocation or content
  provenance. No real per-size source set has been selected or approved.
- Shared slides other than the exact pinned vertical forms of `05` and `11`
  remain blocked; `07/08` are not geometry-neutral and
  `01/02/03/04/09/10` are geometry-bearing.
- Hero does not yet consume the accepted exact raster partition, product-depth
  projection remains unproved, and corner/visual QA remains false.
- Canonical selective integration and its staged safety gate remain pending.

The governing decision is
`decisions/2026-08-10-six-size-slide-06-geometry-handoff.md`.
