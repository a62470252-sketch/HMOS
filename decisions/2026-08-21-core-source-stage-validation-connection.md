# Decision: Connect the exact source-stage index to core validation only

Date: 2026-08-21

Status: `ACCEPTED`

## User-confirmed scope

The user explicitly authorized changing
`generator/runtime/project_generator.py` only to connect the reviewed
`--source-stage-index`. The stabilization execution lock must remain closed,
fast workers must be forbidden for this entry, and no Preview, render, WB,
Release, or push action may be performed.

## Accepted implementation

The core parser now accepts one explicit `--source-stage-index` only together
with `--validate-config-only`. The execution lock is evaluated before the
stage path can be selected or read. The exact request envelope rejects
`--fast-bulk`, `--fast-force`, nonzero workers, Release mode, preflight output,
OCR, baseline approval, debug output, brand override, slide/Artwork filters,
limits, and a second explicit product-data source.
Explicit visual, project, overlay, and runtime-root overrides are also rejected;
the resolved bundle must be the exact tracked base bundle with no local overlay
or separately selected product catalog.

After the ordinary reviewed project/path validation, the core calls the
accepted `batch_source_stage_preflight` and emits only its aggregate path-free
counts. The selected stage remains bound to the tracked exact stage and product
hashes and the already accepted fifteen locator pairs.

## Closed boundary

This decision supersedes only the statement that the core parser cannot select
the batch stage for no-write validation. It does not connect
`generator_source_integration`, `process_artwork`, the decoder, the renderer,
or workers. The shared-byte reader remains prepared but disconnected. The
ordinary execution entry remains locked, and the consumed Artwork `1042`
Preview is not revived. WB, publication, Release, push, and every new Preview
or render remain unauthorized.

The separately accepted frozen-runtime launcher was not changed: its argument
allowlist still permits only the original bare configuration validation and
rejects `--source-stage-index`. Therefore this turn proves the core connection
through static/hostile/full-suite tests only and performs no live core CLI
invocation. Extending that launcher requires a separate explicit permission.
