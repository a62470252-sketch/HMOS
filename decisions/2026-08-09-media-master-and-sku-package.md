# Decision: Media Master and per-SKU package

Status: `ACCEPTED`<br>
Decision date: 2026-08-09

## Decision

For every confirmed artwork-format:

- generate 10 shared visual cards: slides `01, 02, 03, 04, 05, 07, 08, 09, 10, 11`;
- generate six size-specific versions of logical slide `06` for the accepted six-size contract;
- total Media Master: 16 assets per artwork-format;
- generate vertical, square, and horizontal formats separately and preserve their true shapes;
- do not reuse shared cards across different formats.

For one exact SKU:

- assemble exactly 11 cards;
- use the 10 shared cards from the same artwork and format;
- add exactly one slide 06 matching that SKU's exact size and format;
- never publish the entire 16-file Media Master as one SKU package.

## Current scope

The verified 15-artwork matrix contains vertical products only: 15 × 16 = 240 Media Master assets. Square and horizontal behavior remains a required rule but is not proven by this batch.

## Release condition

Preview generation does not imply release approval. The SKU package needs a provenance/assembly manifest and must pass Product/SKU, technical, human, security, and Release gates.

Machine-readable authority: `pipeline/profile_media_master_architecture_confirmation_v1.0.json`.
