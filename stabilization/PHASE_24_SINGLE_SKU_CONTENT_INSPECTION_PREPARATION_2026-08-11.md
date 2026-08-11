# Phase 24 — single-SKU content-inspection preparation

Date: 2026-08-11<br>
Result: `PASS_PREPARATION_ONLY_NO_DECODE`<br>
Runtime status: `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK`<br>
Lifecycle: `STABILIZATION`<br>
Release: `BLOCKED`

## Scope completed

Phase 24 integrates a fail-closed preparation boundary for a future read-only
content inspection of the already selected one-SKU source. The four-file code
change is local commit `ce20243d53241c0bddf44862dba55ab82c84d558`, parent
`b6c9344f53c425b13d6dfd51061385e215c9b201`, with no push:

- `generator/runtime/single_sku_content_inspection.py`;
- `generator/runtime/single_sku_source_preflight.py`;
- `generator/runtime/source_locator_runtime.py`;
- `generator/tests/test_single_sku_content_inspection.py`.

This phase prepared no decoder worker, decoded no source, and approved no
content or visual result.

## Locked coordinator result

Phase 24 permits and tests ticket preparation only with synthetic fixtures.
The public library function `prepare_single_sku_content_inspection` is
technically callable, but runtime policy prohibits real or private input until
every later gate and the new exact one-shot `USER_CONFIRMED` unlock are
complete. The production CLI has no ticket-preparation path, reads no private
locator or source, and accepts no locator, loader, OpenCV, GUI, or output
argument. Its aggregate result remains:

- usage-rights-confirmed count: `1`;
- source count: `0`;
- prepared ticket count: `0`;
- strict-ticket-pass count: `0`;
- real-decode permission count: `0`;
- decoded source count: `0`;
- content-reviewed count: `0`;
- visual-QA pass count: `0`;
- render/package/WB/publication/push/Release permission counts: `0`.

Synthetic tests exercised immutable opaque-ticket preparation; the production
CLI cannot invoke it. `run_restricted_decode_worker` remains unconditionally
locked with fixed code `SCI006_RESTRICTED_WORKER_LOCKED`.
The production module imports no OpenCV, NumPy, Pillow, renderer, browser, OCR,
network, subprocess, or file-output-writing surface.

## Strict no-decode PNG ticket

The preparation ticket is limited to one exact metadata-free source profile:

- extent: `900 x 1125 px`;
- bit depth: 8;
- interlace: none;
- allowed layouts: `GRAY`, `RGB`, `RGBA`;
- allowed chunks: `IHDR`, one or more contiguous `IDAT`, then `IEND`;
- every ancillary chunk, including text, color-profile, EXIF, and APNG chunks,
  is rejected;
- CRC, bounded zlib completion, exact inflated size, legal PNG row-filter
  bytes, and decoded-byte bounds are checked without pixel reconstruction or
  native image decode.

The pure decoded-array result validator checks only exact dimensions, `uint8`,
channel layout, contiguity, and byte count. It is not a decoder and cannot
change any execution flag.

## Source-byte and serialization hardening

The source read now surrounds one bounded open-handle read with regular-file,
non-reparse, containment, `lstat`/`fstat`, device/inode/size, post-read,
re-resolve, byte-count, digest, and PNG-extent checks. This closes several
portable path-change cases, but it remains partial TOCTOU defense. It does not
prove final Win32 handle identity, no-follow open semantics, AppContainer
isolation, or the absence of every Windows filesystem race.

All eight of eight (`8/8 PASS`) source-bearing opaque object types reject copy,
state extraction, reduce/pickle across all tested protocols, dataclass
conversion, variable
inspection, and generic JSON serialization. Tests verify fixed value-free
errors and representations without exposing private paths, hashes, identities,
filenames, source bytes, or pixels.

## Verification

- Generator suite: `282/282 PASS`.
- Pipeline suite: `77/77 PASS`.
- Stabilization suite: `19/19 PASS`.
- Unique full safe total: `378/378 PASS`.
- The focused ten Phase 24 tests are already included in the generator total
  and are not double-counted.
- Canonical code integration was clean at the recorded commit; no push was
  performed.

All Phase 24 source-bearing tests used synthetic temporary fixtures. The safe
CLI read no private input. No real Artwork source file or private source bytes
were accessed; no private locator, isolated OpenCV target, native decoder, OCR,
renderer, output, package, WB endpoint, publication path, push, or Release path
was used.

## Mandatory future gates

Real decode is still blocked pending all of the following:

1. a new exact one-shot `USER_CONFIRMED` permission for the already selected
   source and a strictly read-only content-inspection purpose;
2. separate authorization and review of a Windows AppContainer profile with no
   capabilities and one invocation;
3. a self-contained Python + NumPy + OpenCV worker bundle, isolated launch
   flags `-I -S -B`, and an external pinned executable/dependency manifest;
4. negative tests for filesystem, process, network, module injection, malformed
   input, resource limits, crash handling, error redaction, and result schema;
5. final Win32 handle/AppContainer identity proof stronger than the current
   portable checks.

The previously smoke-tested isolated OpenCV target remains compatibility
evidence only and is not a trust anchor for this future worker.

## Retained blocks

`source_content_reviewed`, `visual_qa_passed`, real decode, transform, render,
OCR, package emission, WB activity, publication, push, and Release all remain
false or blocked. The other five accepted sizes remain outside this pilot, and
the six-size contract is unchanged.
