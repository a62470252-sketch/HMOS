# Decision: Accept the closed 1 to 5 to 15 source-stage projections

Date: 2026-08-21

Status: `ACCEPTED`

## Accepted technical result

The exact accepted all-15 source-stage plan can now be projected, without
pixel decode or render, into the three controlled scopes already defined by
the project:

1. `SOURCE_PREP_1`: `1` Artwork / `16` Media Master outputs;
2. `PROFILE_PREP_5`: `5` Artworks / `80` Media Master outputs;
3. `MATRIX_PREP_15`: `15` Artworks / `240` Media Master outputs.

Every projection preserves the exact source-routing order from the parent
plan, returns no local path, and has its own deterministic SHA-256 commitment.
The actual ignored stage was revalidated for all three scopes. The path-free
result is recorded in `pipeline/all_15_batch_stage_projection_v1.json`.

## Closed execution state

This decision closes only the previously missing no-I/O stage-selection
handoff. Every projection keeps source provenance approval, composed visual
QA, decode, render, Preview, WB, Release, publication, and push false. It does
not authorize a new Preview or inherit permission from either consumed Artwork
`1042` one-run capability.

Progression remains fail-closed: stage `1` must obtain its applicable
Product/SKU, OCR/brand-safety, content, and composed/mobile visual-QA evidence
plus a new explicit execution permission before stage `5` can be considered.
Stage `5` must pass the same reviewed gates before stage `15`; no stage
inherits WB, Release, publication, or push authority.
