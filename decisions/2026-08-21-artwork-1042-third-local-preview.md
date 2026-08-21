# Decision: Permit one corrected local Preview for Artwork 1042

Date: 2026-08-21

Status: `USER_CONFIRMED`

## Direct user authority

The user explicitly authorizes exactly one new local Preview for Artwork
`1042` at `28 x 35 cm` after application of the exact visual-correction package
recorded in
`pipeline/artwork_1042_visual_corrections_applied_v1.json`.

This is Preview attempt `3`. It supersedes only the exhausted no-further-
Preview state after attempts `1` and `2`; their outputs, receipts, and consumed
markers remain historical evidence and are not reusable authority.

## Exact execution envelope

The one-shot entry must:

- run only in the exact frozen isolated runtime;
- revalidate the accepted all-15 stage index and exact Artwork `1042` shared
  source at point of use;
- select only Artwork `1042`, size `28 x 35 cm`, and the exact current outputs
  `01/02/03/04/05/06-28x35/07/08/09/10/11`;
- consume the current corrected project configuration and exact active slide
  certificates without changing them during execution;
- run sequentially with fast workers disabled;
- write only the ignored local Preview runtime/output/receipt for attempt `3`;
- consume the capability before rendering and finalize it after exact output
  verification so the run cannot be repeated.

## Prohibited actions

This decision does not authorize a second run, another Artwork or size, fast
workers, WB actions, Release output, publication, network upload, Git push, or
any change to the Approved Registry. It does not itself approve the resulting
composition. The eleven produced cards require a new manual visual-QA verdict.
