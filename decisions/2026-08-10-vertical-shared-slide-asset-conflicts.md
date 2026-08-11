# Decision: exact vertical assets 07 and 08 conflict with shared geometry

Date: 2026-08-10<br>
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`

## Decision

The exact current vertical effective configurations and template bytes for
shared slides `07` and `08` are geometry-bearing and cannot satisfy the accepted
`GEOMETRY_NEUTRAL` requirement for the ten shared Media Masters.

The reviewed negative pins are:

| Slide | Repo-relative template | Template SHA-256 | Effective-config digest |
| --- | --- | --- | --- |
| `07` | `HOLSTORY_AI_KNOWLEDGE/02_LAYOUT_LIBRARY/Approved/References/CAT-LAY-FLOWERS-001/Portrait/07_Materials.png` | `80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7` | `c4dab74b957df36d98140a9df756ab7883170f283ada791bc372f86749848007` |
| `08` | `HOLSTORY_AI_KNOWLEDGE/02_LAYOUT_LIBRARY/Approved/References/CAT-LAY-FLOWERS-001/Portrait/08_Completeness.png` | `4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546` | `3742604b1cabac9c24460a0763dbf81abea86d2efa392e0250b4cd9e13b8036f` |

Slide `07` visibly depicts canvas weave, a wooden subframe, and a
gallery-wrapped product edge. Slide `08` visibly depicts the rear construction
of a stretched canvas and a product package. Those forms encode a particular
physical product presentation, so they are not independent of exact SKU
geometry merely because their renderer is named `verified_fact_guard`.

The source policy must therefore:

1. advance the slide-policy contract version so no future cache can silently
   reuse the earlier classification semantics;
2. require both the exact effective-config digest and exact generator-verified
   template hash before recognizing the negative finding;
3. derive `EXACT_SKU_GEOMETRY` capability with the fixed trigger
   `EXACT_TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY`;
4. block the accepted shared-slide contract with
   `GEOMETRY_SHARED_ASSET_CONFLICT` before rendering;
5. return a changed config or changed asset to `GEOMETRY_CLASS_UNPROVEN`, never
   transfer the finding or any approval to new bytes;
6. reject caller labels or caller digests as authority.

## Explicit limits

This is negative geometry evidence only. It does not approve the content,
claims, materials, completeness, product construction, template design,
exact-SKU use, rendering, visual QA, Release, or publication. It does not turn
slides `07` or `08` into additional size-specific masters and does not change
the accepted `10 shared + 1 exact-size` package composition.

## Supersession

For the exact pinned vertical bytes/configurations only, this decision
supersedes the earlier status `uncertified/unproven` with the stronger factual
status `geometry-bearing shared conflict`. It does not supersede the narrow
neutral certificates for `05/vertical` and `11/vertical`, the six-size slide
`06` decision, or any product-data, source, visual-QA, Release, or security
authority.
