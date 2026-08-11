# Phase 22 — one exact-SKU source pilot

Date: 2026-08-11<br>
Status: `PASS_INTEGRATED_LOCAL_NO_PUSH`<br>
Implementation state: `INTEGRATED_LOCAL_NO_PUSH`<br>
Actual preflight: `PASS_NO_RENDER`<br>
Release: `BLOCKED`

## User-confirmed scope

The pilot is limited to Artwork `1042` at exact physical size `28 x 35 cm`
and format `VERTICAL`. The accepted matrix has no assigned WB identity for this
record. The other five accepted sizes remain
`BLOCKED_NOT_SELECTED_FOR_PILOT`.

The accepted six-size contract and the `10 shared + 1 exact-size slide 06`
package remain unchanged. The pilot source cannot be reused or transformed to
stand in for another size.

## Integrated no-write boundary

The exact one-SKU selector and dedicated standard-library source preflight are
integrated in the 12-file local commit
`0448d7ca99fa169b25b4b0e9f295bbd126d8c5f9`, parent
`efdd5b24fecf438b5b854a9608356391ce059800`. No push was performed.

The private ignored locator was migrated to its final schema with exactly one
singular `record`. The implementation revalidates the exact accepted Artwork,
size, source extent, WB state, controlled-source integrity, and exact geometry.
It is separate from the six-size locator and is not imported by the render
generator.

## Actual aggregate result

The actual private-locator preflight returned `PASS_NO_RENDER`:

- selected source count: `1`;
- blocked size count: `5`;
- source integrity: pass;
- exact physical and raster geometry: pass;
- WB assigned count: `0`;
- WB unassigned count: `1`;
- source content review: false;
- source provenance approval: false;
- visual QA: false;
- render execution: false;
- package emission: false;
- WB action: false;
- publication: false;
- push: false;
- Release: false.

The run emitted aggregate state only. No private path, source digest, source
filename, seller article, WB article, barcode, metadata payload, or source
bytes are recorded in project memory.

## Verification

- Exact staged safety gate: `PASS`.
- Generator suite: `272/272 PASS`.
- Pipeline suite: `77/77 PASS`.
- Stabilization suite: `19/19 PASS`.
- Full safe suite total: `368/368 PASS`.
- No OpenCV import, renderer call, OCR, profile apply, package write, WB action,
  publication, network push, or Release action occurred.

## Remaining boundary

The technical source and geometry result is not content, ownership, licence,
provenance, or visual approval. Source content review, traceable provenance,
visual QA, Hero projection, shared-slide redesigns, renderer execution, package
emission, WB activity, publication, push, and Release remain blocked.

OpenCV is not installed in the controlled environment. No installation request
has yet been authorized; any later approved installation would remain separate
from renderer and Release authorization.

The governing decision is
`decisions/2026-08-11-one-exact-sku-pilot.md`.
