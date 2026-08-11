# Phase 15 — vertical shared-slide asset conflicts

Date: 2026-08-10<br>
Status: `PASS_NO_RENDER_CANDIDATE / CANONICAL_INTEGRATION_PENDING`<br>
Release: `BLOCKED`

## Problem closed

Slides `07` and `08` used the neutral-capable renderer name
`verified_fact_guard`, while their current vertical template pixels visibly
encoded product form. The policy therefore called them merely unproven and did
not preserve the stronger reviewed fact that these exact assets are unsuitable
for shared geometry-neutral reuse.

Phase 15 records that negative fact without granting a positive approval. The
accepted `10 shared + 1 exact-size` composition is unchanged.

## Implemented no-render boundary

- Added two immutable, repo-source pins for exact effective configuration
  digests and two separate pins for actual template SHA-256 values.
- Advanced the slide-policy contract version from `1.0` to `1.1`, preventing
  future cache identity from silently reusing the earlier semantics.
- Exact current `07/vertical` and `08/vertical` now derive
  `EXACT_SKU_GEOMETRY` capability only with the fixed trigger
  `EXACT_TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY`.
- Because their accepted role is shared and geometry-neutral, planning fails
  with the dedicated code `GEOMETRY_SHARED_ASSET_CONFLICT`.
- A changed template hash or changed effective config does not inherit the
  finding; it returns to `GEOMETRY_CLASS_UNPROVEN` and remains blocked.
- Caller labels and caller digests cannot create or preserve a finding.
- The policy performs no path, image, renderer, environment, network, WB,
  output, Release, or publication operation. Actual asset bytes remain protected
  by the separate point-of-use boundary.

## Reviewed evidence

| Slide | Template SHA-256 | Effective-config digest | Result |
| --- | --- | --- | --- |
| `07/vertical` | `80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7` | `c4dab74b957df36d98140a9df756ab7883170f283ada791bc372f86749848007` | `GEOMETRY_SHARED_ASSET_CONFLICT` |
| `08/vertical` | `4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546` | `3742604b1cabac9c24460a0763dbf81abea86d2efa392e0250b4cd9e13b8036f` | `GEOMETRY_SHARED_ASSET_CONFLICT` |

The canonical approved-reference files reproduced both pinned asset hashes, and
the Phase 15 effective project configuration reproduced both policy digests and
blocker results: `2/2 PASS`.

## Exact source delta from Phase 14

Temporary Python caches are outside the integration scope. The source delta is
exactly the following five files:

| Path | State | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `generator/config/README.md` | modified | 4549 | `df33e49efa9f1774801d136b35764cd48d7cde1063b2387a590247ebe27edd86` |
| `generator/README.md` | modified | 9403 | `70262b7eeef8fbf484a80ae342cd72eea8c10a57b8d0d41ab2bd0d555300d957` |
| `generator/runtime/README.md` | modified | 1367 | `2cdd2a00c50610c2955e1d5e86b247b094bc7feea3e48b0c7d057b269c8c19eb` |
| `generator/runtime/slide_geometry_policy.py` | modified | 29689 | `9ce718d6487c8e73f6cc9c68f654c463e0ef4f78b98c1527be0ece3468cd0963` |
| `generator/tests/test_shared_geometry_conflicts.py` | added | 6784 | `26afc9175af72e9fb6d182b7ffeeb6caa1e25330d56b36c152d3ddb27005315c` |

## Verification

- New focused regressions: `6/6 PASS`.
- Cumulative runnable isolated generator suite: `225/225 PASS`, including the
  active-source syntax check. The separate immutable-rescue test is outside the
  generator-only candidate because its sibling rescue tree is intentionally not
  copied into temporary implementation roots.
- Python AST: `37` files, `0` errors.
- JSON parse: `26` files, `0` errors.
- Phase 14 to Phase 15 source delta excluding caches: exactly `5` files.
- Phase 14 to Phase 15 continuity-document delta including this report: exactly
  `11` files.
- Count-only scan of all changed source/document files: `0` high-confidence
  secret-like findings, `0` machine-user paths, `0` UTF-8 errors, `0` NUL files,
  and `0` trailing-whitespace findings.
- No renderer, image decoder, OpenCV, OCR, browser, network, WB operation, real
  product data, source-locator creation, output generation, package emission,
  Release, Git stage/commit/push, or immutable-rescue write was performed.

## Remaining blockers

- This negative finding does not redesign slides `07/08` and does not approve
  exact-SKU replacements. Their shared use remains blocked.
- Shared slides `01/02/03/04/09/10` remain geometry-bearing. Only the exact
  pinned vertical forms of `05` and `11` have narrow neutral certificates.
- All nonvertical forms remain uncertified.
- Source selection/content/provenance, Hero projection, product-depth
  projection, corner/visual QA, renderer execution, Release, and canonical
  selective integration remain blocked or pending.

The governing decision is
`decisions/2026-08-10-vertical-shared-slide-asset-conflicts.md`.
