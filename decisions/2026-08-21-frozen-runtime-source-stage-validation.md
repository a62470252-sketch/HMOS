# Decision: Permit the frozen runtime to forward the source-stage validation

Date: 2026-08-21

Status: `ACCEPTED`

## User-confirmed scope

The user explicitly authorized changing only the argument-forwarding boundary
in `generator/runtime/runtime_bundle_entry.py` so that the already accepted
`--validate-config-only --source-stage-index` request can reach the frozen
runtime. All practical-bundle, application-site, tree, manifest, interpreter,
module-origin, and version checks must remain in force. Every other new target
argument remains forbidden. Preview, render, WB, Release, publication, and push
must not run.

## Accepted implementation

The public launcher accepts exactly two target envelopes: the historical bare
`--validate-config-only`, or that exact argument followed by one absolute local
`--source-stage-index` value. It rejects missing, relative, UNC, reordered,
duplicated, or additional arguments. The internal child independently parses
the same closed envelope.

The public process verifies both frozen dependency trees before it creates the
isolated child. The child starts the exact contained CPython `3.13.15` with
`-I -S -E -B`, re-verifies the binding identity and both trees, verifies exact
dependency origins and versions, imports the exact tracked generator target,
and then runs only its no-write validation entry. The stage path is not emitted
in errors or the aggregate result.

## Observed result

One authorized local run through the complete frozen launcher passed:

- status `PASS_NO_WRITE_CONFIG_VALIDATION`;
- source-stage status `PASS_NO_DECODE_NO_RENDER`;
- `15` Artworks and `240` output routes;
- CPython `3.13.15` with `-I -S -E -B`;
- NumPy `2.3.5`, OpenCV headless `4.14.0.94`, Pillow `12.3.0`,
  openpyxl `3.1.5`, and et_xmlfile `2.0.0` from their exact frozen roots;
- `outputs_written=false` and `execution_unlocked=false`.

The first attempted invocation used a relative binding path and was rejected
before launch with the fixed path error, as required. The successful retry used
the required absolute local binding.

## Closed boundary

This decision supersedes only the statement in
`2026-08-21-core-source-stage-validation-connection.md` that the frozen
launcher cannot pass the accepted stage argument and that no live core
validation has occurred. It does not connect the batch plan to
`process_artwork`, the decoder, renderer, fast workers, output writers, or any
ordinary execution entry. It grants no further Preview, render, WB, Release,
publication, or push authority.
