# Decision: Artwork 1042 production Registry readiness remains blocked

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The exact locked `--validate-config-only --source-stage-index` envelope now
also reads the Approved Product Master Registry and emits one path-free,
fail-closed production-readiness summary for Artwork `1042`. The check reuses
the accepted exact Product/SKU/Passport identity and six-size linkage rules. It
does not change the workbook, product data, source files, or runtime outputs.

The current result is:

- accepted size variants: `6/6`;
- exact Product ID for Artwork `1042`: absent;
- exact SKU IDs in its six bound variants: `0/6`;
- unique strictly verified linked SKU rows: `0/6`;
- unique strictly verified Passport links: `0/6`;
- one identical authoritative Package Contents value across all six SKUs:
  absent;
- production Registry readiness: `BLOCKED`.

The exact path-free observation is recorded in
`pipeline/artwork_1042_production_registry_readiness_v1.json`.

## Meaning

The Artwork source and six physical sizes are technically prepared. That does
not create a corporate product identity. Before a production `1 -> 5` stage,
the Approved Registry needs a separately reviewed Product record for this
product, a linked verified Passport, and six linked verified SKU records—one
for each accepted size. The existing unrelated Product/Passport record must not
be silently reused, and identifiers must not be invented by the generator.

## Boundaries

This decision adds a diagnostic only. It grants no Registry write, source-pixel
read, decode, render, Preview, fast-worker, OCR, WB, publication, Release,
push, or execution-unlock authority. The frozen launcher accepts the new line
only as an exact current blocked result and preserves every bundle, tree,
interpreter, module-origin, argument, and output check.
