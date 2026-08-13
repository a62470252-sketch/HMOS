# Decision: geometry-neutral vertical slide 08 with Registry-only contents

Date: 2026-08-14
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`

## Decision

The exact vertical shared-slide `08` bitmap
`generator/runtime/layered_templates/08_Completeness_GEOMETRY_NEUTRAL_AI_R1.png`
is accepted as physically `GEOMETRY_NEUTRAL` only for the exact bytes and
effective configuration below.

- PNG: `1086 x 1448`, RGB8, `1511184` bytes.
- SHA-256:
  `4d127d592161bc033f7df9149fbd5b54947c7a64badb1fb4fcaa140a4a6928ee`.
- Exact vertical effective-configuration certificate:
  `a4804e2f7863d6b3f80ec1dc186c98acfb9ea5f830887f75b7dc0584f3c870d8`.

The bitmap contains only the title `Комплектация`, one abstract flat checklist
symbol, and one empty UI information panel. It contains no product silhouette,
front/back, frame, stretcher, side return, mounting hardware, package, physical
dimension, size ratio, perspective product plane, or quantity claim. Its PNG
chunk CRCs are valid. The retained `caBX` chunk contains the markers `OpenAI`,
`trainedAlgorithmicMedia`, and `c2pa.created`; this records an embedded
manifest, not an independently validated C2PA signature.

## Dynamic content boundary

No package-content statement is baked into the asset. The guard may draw the
exact `Package Contents` value only when all of the following hold:

This claim-free dynamic shell is accepted because the current Registry has no
authoritative contents. No baked package-content statement is authorized; the
shell remains geometry-neutral and fail closed.

1. the product has the accepted six-variant physical-format binding and six
   distinct exact Registry SKU identities; all Product, Passport, and SKU IDs
   satisfy their exact corporate `PROD/PASS/SKU-[0-9]{6}` formats;
2. each exact SKU resolves to one unique Registry row with the exact Product
   identity, canonical size, exact positive `SKU Status`, exact positive
   `Verification State`, and exact Passport ID;
3. each Passport ID resolves to one unique strictly verified Passport for the
   same Product, with both exact positive `Passport Status` and exact positive
   `Verification Result`;
4. every SKU-specific value (or its exact linked Passport fallback) is a
   bounded printable non-filler string with one to twelve nonempty list items,
   and all six effective values are byte-identical;
5. `package_contents_authorized` and `package_contents_verified` are exact
   booleans `true` derived by the Registry overlay, never product-catalog data.

Otherwise the existing neutral placeholder is mandatory. The current Approved
Registry has zero SKU rows and zero populated `Package Contents` values, so
the real positive path is currently unavailable by design.

`package_contents_authorized` records this exact Registry linkage and equality
only. It is not a semantic, legal, advertising, or content-QA approval. The
received-objects/quantities rule and the prohibition on product properties or
advertising claims still require the separate content review before Release.

## Continuity and limits

The historical slide-`08` negative pins remain accepted evidence for the old
`08_Completeness.png` bytes/configuration. This decision supersedes only the
redesign-required status for the new exact bitmap/configuration; it does not
erase or reinterpret the old finding.

The retained neutral shared slides are now `05/07/08/11`; the remaining
redesign set is `01/02/03/04/09/10`. The accepted `10 shared + 1 exact-size 06`
SKU package and `16`-asset Media Master are unchanged.

This certificate does not approve Registry contents, source artwork,
rendering, content or visual QA, OCR, WB upload, publication, push, or Release.
