# Decision: Artwork 1042 — five remaining seller articles on slide 06

Date: 2026-08-23
Status: `USER_CONFIRMED`

## Confirmed configuration change

The already active `06-28x35` line remains unchanged. The following five exact
seller-article lines are approved for their own size-specific slide `06`
variants:

- `06-35x44` — `Артикул продавца: КИ1042(35х44)`;
- `06-44x55` — `Артикул продавца: КИ1042(44х55)`;
- `06-55x70` — `Артикул продавца: КИ1042(55х70)`;
- `06-80x100` — `Артикул продавца: КИ1042(80х100)`;
- `06-100x120` — `Артикул продавца: КИ1042(100х120)`.

Every line must be taken from the already approved six-SKU Registry facts and
must be attached only to the matching size variant. No WB article, barcode,
corporate identifier, Variant Code, size identifier, or other value may be
invented or displayed by this decision.

## Superseded boundary

This decision narrowly supersedes the earlier restriction that activated the
seller-article line only on `06-28x35` and left the other five size outputs
without that line. It does not supersede any other marketplace-copy, Registry,
source-use, geometry, visual-QA, or execution decision.

## Execution boundary

This is a no-render configuration authority only. Source pixels must not be
read or decoded. Preview, render, fast workers, WB actions, Release,
publication, and push remain prohibited. The completed Stage 1 output and its
receipt remain historical evidence and must not be changed.

## Consequence

After no-render validation, the active generator may prepare all six slide
`06` variants with their own exact seller article. Visual acceptance is still
open until a later, separately authorized render is inspected.
