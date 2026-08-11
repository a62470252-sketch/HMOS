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

Phase 24 accepts only the integrated preparation boundary for a future
one-source content inspection. Its production CLI reads no private input and
reports
`SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK` with zero
decoded sources. The preparation includes a strict metadata-free PNG ticket,
opaque serialization denial, and partial path/open identity hardening; it is
not final Win32 handle or AppContainer proof. A new exact one-shot
`USER_CONFIRMED` permission plus a separately authorized and reviewed
AppContainer profile, self-contained Python/NumPy/OpenCV bundle, external
dependency manifest, and negative tests remain mandatory before real decode.
Content review, visual QA, render, OCR, WB, publication, push, and Release stay
false or blocked.
