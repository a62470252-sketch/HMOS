# Decision: prepare the exact remaining-14 Registry Create scope without identifiers

Date: 2026-08-22

Status: `ACCEPTED`

## Preparation result

The current accepted `15`-Artwork matrix and stage order were reduced to the
exact Registry work still missing after the completed `КИ1042` Create event.
The path-free preparation record is
`pipeline/unregistered_14_registry_preparation_v1.json`, SHA-256
`85bb0f6b518d5023ff7b814bf382546658abf7a7a8cc604137100550946f15ec`.

It records:

- `14` additional Products and `14` linked Product Passports;
- `84` exact six-size SKU rows and `84` Product-local Variant Codes;
- `112` corporate identifiers in total: `14` Product IDs, `14` Passport IDs
  and `84` SKU IDs;
- `84/84` exact seller articles already present in the accepted matrix;
- `13` existing WB article/barcode pairs to preserve and `71` not-yet-assigned
  WB identities that must not be invented;
- no new `SIZE-ID` values.

The exact five-Artwork stage order is `1048, 1042, 1047, 1050, 1043`.
Because `КИ1042` is already registered, only `КИ1048`, `КИ1047`, `КИ1050`
and `КИ1043` require new Registry chains before the five-Artwork stage can be
Registry-ready. The fifteen-Artwork stage requires all `14` remaining chains.

The common-fact audit separates what already applies to every HOLSTORY
painting from facts that cannot be copied from `КИ1042` silently. Gallery wrap,
moisture-resistant surface, exact `1 cm` depth and the approved rear
construction rule are already common authority. Assignment of `BR-0001`,
`CAT-0002`, the internal-name pattern, synthetic/polyester canvas, digital
printing, Russia, the exact Package Contents and Collection scope still needs
one direct decision for the new Artwork scope.

## Authority boundary

This is a requirements record, not a Registry Create event and not a second
Registry. It does not assign or reserve any `PROD`, `PASS`, `SKU` or `VAR`
value. Internal names, Passport descriptions/collections, package-content
scope, material bindings, dates, change basis, owner/evidence fields and the
exact authorized Create scope remain unresolved authoritative inputs.

The Approved Registry is unchanged. No source pixel was read, and no decode,
Preview, render, fast worker, WB action, Release, publication or push ran.

## Verification

The read-only verifier
`pipeline/verify_unregistered_14_registry_preparation_v1.py` revalidates the
bound matrix, current R2 source/stage evidence, current Approved Registry hash,
the completed `КИ1042` readiness record, stage ordering, all `84` exact seller
articles, WB/barcode counts and the zero-allocation boundary. It returns
`PASS_NO_REGISTRY_WRITE`; focused hostile tests pass `5/5`.
