# Decision: Connect source integration to the locked process boundary

Date: 2026-08-21

Status: `ACCEPTED`

## User-confirmed scope

The user explicitly authorized changing
`generator/runtime/project_generator.py` so the reviewed
`generator_source_integration` can be validated by `process_artwork` only in a
closed no-render mode. The stabilization execution lock must remain closed.
Preview, render, fast workers, WB activity, publication, Release, and push must
not run.

## Accepted implementation

`project_generator.py` now imports the reviewed integration module and accepts
one in-memory `source_integration_plan` at the `process_artwork` boundary. After
the exact physical-format, six-size geometry, expanded-output, and policy-map
inputs are rederived, a pure helper revalidates the plan against those exact
objects and requires the exact sixteen output IDs.

The helper also requires every execution-like flag to remain exactly false.
Missing, malformed, mutated, mismatched, or execution-enabled plans fail with
one fixed value-free configuration error. The validation helper opens no file,
reads no source payload, decodes no image, creates no output directory, and
launches no process.

The existing execution lock remains immediately after this pure validation and
before point-of-use asset binding, source-byte access, image decode, or output
creation. The prepared shared-byte reader is not called. Fast-worker job
payloads do not receive or serialize this plan.

## Closed boundary

This decision supersedes only the earlier statement that
`generator_source_integration` must remain entirely unimported by
`project_generator.py`. It creates a validation connection, not an execution
connection: the ordinary entry still does not construct or supply the plan,
the integration object's process/ordinary-entry execution flags remain false,
and the stabilization lock still blocks the render body.

No source byte was read or decoded, no Preview or render was attempted, and no
WB, publication, Release, or push action is authorized by this record. A later
explicit decision is required before an ordinary entry may construct and pass
the plan or before any point-of-use source reader may return bytes to a decoder.
