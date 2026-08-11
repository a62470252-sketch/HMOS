# Decision: single-SKU content-inspection preparation boundary

Date: 2026-08-11<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Release effect: none; Release remains `BLOCKED`

## Context

The exact Artwork `1042` / `28 x 35 cm` source has already passed the
aggregate no-render integrity and geometry preflight, and the user has directly
confirmed usage rights for this Artwork. The later OpenCV decision authorized
only an isolated dependency install plus synthetic API smoke and explicitly
left real-image decode, content review, visual QA, rendering, and Release
blocked.

The next safe internal step is therefore preparation of a fail-closed boundary,
not inspection of the private source. This decision records that preparation
without treating the user's earlier permission to inspect local images as a
current decoder unlock.

## Accepted preparation boundary

1. The integrated `generator/runtime/single_sku_content_inspection.py` module
   exposes the public library function
   `prepare_single_sku_content_inspection`, but this Phase 24 authority permits
   and tests ticket preparation only with synthetic fixtures. The production
   CLI has no ticket-preparation path, accepts no locator, loader, OpenCV, GUI,
   or output argument, reads no private input, imports no native decoder, starts
   no process, and reports
   `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK` with
   source, prepared-ticket, strict-ticket-pass, and decoded counts all zero.
   Although the library function is technically callable, runtime policy
   prohibits supplying real or private input until every later gate and the new
   exact one-shot `USER_CONFIRMED` unlock are complete.
2. The source request and point-of-use payload remain exact-SKU, immutable,
   value-safe, and no-decode. Every content, visual, render, package, WB,
   publication, push, and Release flag remains false.
3. The ticket accepts only a strict metadata-free PNG profile: exactly
   `900 x 1125 px`, 8-bit, non-interlaced `GRAY`, `RGB`, or `RGBA`, with only
   `IHDR`, one or more contiguous `IDAT` chunks, and `IEND`. CRC, bounded zlib
   completion, exact inflated length, row-filter bytes, and decoded-byte upper
   bounds are checked without reconstructing or decoding pixels.
4. All eight of eight (`8/8 PASS`) source-bearing opaque object types deny
   copy/state/reduce/pickle and generic serialization. Their representations
   and fixed failures contain no
   private path, digest, identity, filename, source bytes, or pixel values.
5. The existing point-of-use reader now compares path `lstat`, opened-handle
   `fstat`, post-read `fstat`, a second path check, resolved containment, byte
   count, digest, and PNG extent around one bounded handle read. This is useful
   partial path/open identity hardening, not final proof of Windows handle
   identity or an AppContainer boundary.
6. The pure future-array validator checks only the exact expected width,
   height, `uint8` type, channel layout, contiguity, and byte count. It grants no
   permission to obtain such an array and establishes no content or visual
   result.
7. `run_restricted_decode_worker` remains unconditionally locked with fixed
   value-safe code `SCI006_RESTRICTED_WORKER_LOCKED`.

## Remaining mandatory prerequisites

Real-image decode remains blocked until all of the following are separately
completed and reviewed:

1. a new direct `USER_CONFIRMED` one-shot permission naming the exact already
   selected Artwork/SKU source and explicitly authorizing only the reviewed
   read-only decode/content-inspection scope;
2. a separately authorized Windows AppContainer profile with no capabilities
   and a one-invocation limit;
3. a dedicated self-contained Python + NumPy + OpenCV bundle, launched with
   isolated `-I -S -B` flags, whose executable and dependencies are pinned by
   an external reviewed manifest;
4. negative tests for process, filesystem, network, module-injection, malformed
   PNG, resource-limit, crash, error-redaction, and output-schema boundaries;
5. final Windows handle/AppContainer proof that is stronger than the current
   portable `lstat`/`fstat` checks.

The already smoke-tested isolated OpenCV target is compatibility evidence only.
It is not a trust anchor, is not attached to the generator, and cannot be reused
as the future worker bundle merely because import/API smoke passed.

## Completed implementation evidence

The four-file code boundary is integrated locally at commit
`ce20243d53241c0bddf44862dba55ab82c84d558`, parent
`b6c9344f53c425b13d6dfd51061385e215c9b201`, without push. Full safe suites
passed `282` generator + `77` pipeline + `19` stabilization = `378/378`
unique tests; the focused ten inspection tests are included in the generator
total and are not counted again.

The implementation and tests used synthetic temporary fixtures only. No real
source, private locator, OpenCV target, decoder, OCR, renderer, output,
package, WB service, publication path, push, or Release path was invoked.

## Supersession and limits

This decision accepts only the integrated preparation boundary. It does not
supersede the Phase 23 real-image-decode prohibition, create the required user
unlock, authorize the AppContainer profile or dependency bundle, or establish
source content review or visual QA.

`source_content_reviewed`, `visual_qa_passed`, `real_decode_execution_allowed`,
`render_execution_allowed`, `package_execution_allowed`, `wb_action_allowed`,
`publication_allowed`, `push_allowed`, and `release_execution_allowed` remain
false.
