# Decision: Permit one corrected-slide-06 local Preview for Artwork 1042

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct user authority

The user explicitly authorizes exactly one new local Preview for Artwork
`1042` at `28 x 35 cm` after activation of the corrected slide `06` recorded
in `pipeline/artwork_1042_size_slide_activation_v1.json`.

This is Preview attempt `4`. It supersedes only the exhausted no-further-
Preview state after attempts `1`, `2`, and `3`. Their outputs, receipts,
consumed markers, and visual-QA records remain immutable historical evidence
and are not reusable execution authority.

## Exact execution envelope

The one-shot entry must:

- run only in the exact frozen isolated runtime;
- revalidate the accepted all-15 stage index and exact Artwork `1042` shared
  source at point of use;
- select only Artwork `1042`, size `28 x 35 cm`, and outputs
  `01/02/03/04/05/06-28x35/07/08/09/10/11`;
- bind the active project configuration, generator, text-free slide-`06`
  template, and slide-`06` activation evidence by exact SHA-256 before
  rendering;
- run sequentially with fast workers disabled;
- write only the ignored local Preview runtime, Preview outputs, marker, and
  receipt for attempt `4`;
- consume the capability before rendering and finalize it after exact output
  verification so the run cannot be repeated.

## Prohibited actions

This decision does not authorize a second run, another Artwork or size, fast
workers, WB actions, Release output, publication, network upload, Git push, or
any change to the Approved Registry. It does not approve the resulting
composition in advance. The eleven produced cards require new manual visual
QA, including explicit inspection of corrected slide `06` and the expected
Registry placeholders on slides `07` and `08`.
