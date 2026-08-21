# Decision: Controlled 1 -> 5 -> 15 readiness stays fail-closed

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The exact locked `--validate-config-only --source-stage-index` envelope now
composes four already accepted facts into one path-free readiness view for the
controlled `1 -> 5 -> 15` sequence:

- the exact all-15 source-stage plan and its three projections;
- current technical source and content review state;
- current Artwork `1042` production Registry readiness;
- the accepted blocked manual visual-QA observation for the consumed second
  Preview.

The result is deliberately `BLOCKED`. Source preparation is complete for
`15/15` Artworks, but provenance is ready for `0/15`, production Registry data
is ready for `0/15`, manual visual QA is ready for `0/15`, and ready stages are
`0/3`. The exact stage sizes remain `1/5/15` Artworks and `16/80/240` Media
Master routes.

Every stage carries the same five blockers:

1. source provenance unapproved;
2. production Registry incomplete;
3. manual visual QA blocked;
4. point-of-use reverification still required;
5. execution authority absent.

The path-free result is recorded in
`pipeline/controlled_1_5_15_readiness_v1.json`.

## Meaning

This is a traffic light, not a start button. It prevents a complete local file
set from being mistaken for a production-ready batch. A later stage can become
ready only through new exact accepted evidence; caller-authored booleans or a
changed summary fail closed.

## Boundaries

The readiness module performs no file or pixel access, decode, render, OCR,
network call, process launch, or write. It grants no Preview, fast worker, WB,
publication, Release, push, or execution unlock. No active slide config,
template, or geometry certificate is changed by this decision.
