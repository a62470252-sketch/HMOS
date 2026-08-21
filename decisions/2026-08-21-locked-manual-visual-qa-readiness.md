# Decision: Locked validation reports accepted manual visual-QA blockers

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The exact `--validate-config-only --source-stage-index` envelope now includes
the accepted blocked manual visual-QA observation for Artwork `1042`. A pure
standard-library module binds the exact consumed Preview receipt identity,
`11/11` reviewed slides, and five blocker codes into one immutable commitment.
It accepts only the exact current blocked observation and reduces malformed or
mutated values to one fixed error.

The path-free summary is:

- status: `BLOCKED`;
- Artwork: `1042`;
- manually reviewed slides: `11/11`;
- active manual blockers: `5`;
- configuration changes applied: `false`;
- new Preview, render, OCR, WB, Release, and push: `false`.

The frozen CPython `3.13.15` launcher independently pins the new fourth output
line, verifies the new module origin, and returns the same closed JSON object.
One real frozen-runtime validation repeated the full `15`-Artwork / `240`-route
stage check and returned `outputs_written=false` and
`execution_unlocked=false`.

## Meaning

Technical raster checks and manual visual approval are now separate facts in
the locked diagnostic. A technically readable mobile file can no longer be
mistaken for a visually approved card merely because raster warnings are zero.
The visual-QA result cannot become `PASS` from caller-supplied values; a future
approval requires a later exact reviewed record.

## Boundaries

The module performs no file access, source-pixel read, decode, render, OCR,
process launch, network operation, or write. This decision does not change any
slide configuration or geometry certificate and grants no third Preview, fast
worker, WB, publication, Release, push, or execution unlock.
