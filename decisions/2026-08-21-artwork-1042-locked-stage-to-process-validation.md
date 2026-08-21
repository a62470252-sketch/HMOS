# Decision: Validate Artwork 1042 stage plan inside process_artwork

Date: 2026-08-21

Status: `ACCEPTED`

## User-confirmed scope

The user explicitly authorized connecting the reviewed plan selected by
`--source-stage-index` to `process_artwork` for exact Artwork `1042` only and
only in no-render mode. Source-pixel reads, Preview, render, fast workers, WB
activity, Release, and push remain forbidden.

## Accepted implementation

The existing exact `--validate-config-only --source-stage-index` envelope now
performs one additional closed validation for Artwork `1042` before returning:

1. the batch plan exact-selects the single opaque Artwork `1042` routing;
2. the same byte-pinned stage and product JSON are re-read and revalidated;
3. the logical 11-slide source route and the expanded 16-output geometry/policy
   map are independently recomputed and compared;
4. an immutable 16-output generator integration plan is constructed;
5. that plan is passed to `process_artwork` with an exact internal
   `source_integration_validation_only=true` request.

Inside `process_artwork`, the physical plan, exact geometry, six-size geometry,
expanded bindings, logical source route, and all sixteen policy fingerprints
are revalidated. The function then evaluates the stabilization lock in
validation mode and returns zero before point-of-use asset binding, source-byte
access, decode, output-directory creation, or rendering.

The initial candidate incorrectly compared a logical 11-slide handoff directly
with the expanded 16-output project and failed closed at the integration gate.
No source payload was read. The accepted correction preserves both levels and
requires their exact 11-to-16 relationship instead of weakening either check.

## Observed result

One run through the unchanged frozen runtime envelope passed with:

- `15` stage Artworks and `240` aggregate routes revalidated;
- exact Artwork `1042` passed through the locked process validation with `16`
  output bindings;
- `PASS_NO_DECODE_NO_RENDER` and `PASS_NO_WRITE_CONFIG_VALIDATION`;
- `real_sources_used=false`, `outputs_written=false`, and
  `execution_unlocked=false`;
- no Preview, render, fast worker, WB, Release, publication, or push action.

## Closed boundary

This decision supersedes only the statement that the stage-validation entry
cannot construct or pass any integration plan to `process_artwork`. It may now
do so for exact Artwork `1042` in the closed validation branch only. The other
fourteen Artworks do not enter `process_artwork`; no ordinary render entry
receives a plan; the prepared payload reader is not called; and the consumed
Artwork `1042` Preview authority is not revived.

A later explicit decision is still required before any shared Artwork payload
may be returned to a decoder or before another Preview or render may run.
