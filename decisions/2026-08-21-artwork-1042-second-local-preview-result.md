# Decision: Record the second Artwork 1042 local Preview result

Date: 2026-08-21

Status: `ACCEPTED`

## Completed one-run result

The separately authorized second local Preview for Artwork `1042` at
`28 x 35 cm` completed once. Its new isolated runtime root is ignored and
separate from the completed first Preview root.

The exact result contains:

- `11` desktop JPG cards plus one contact sheet;
- `11` master PNG cards;
- `11` mobile JPG cards at each of `320`, `375`, and `430` px;
- exact output IDs
  `01/02/03/04/05/06-28x35/07/08/09/10/11`.

The completed marker is SHA-256
`6dfffa9df33be1c3de6c3b30925f08ffd93631dee3e8719e26c75486a8d909a3`.
The path-redacted receipt is SHA-256
`866299a900c8cd957ef9033277fb86bab42d5865dbb2d2200b37376387c4f111`.
It binds source-stage index SHA-256
`8abd75e2f5ddf6c318220aa1518be88310cecb8a5c768927dd8fc94b27d47291`,
the frozen runtime binding, and shared source SHA-256
`f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09`.

The receipt records `source_stage_process_connected=true`,
`point_of_use_payload_decoded=true`, `fast_workers_used=false`, and zero WB,
Release, and push actions. The point-of-use reader returned the verified bytes
to the in-memory decoder; the shared-pixel renderer did not reopen the staged
Artwork path. Slide `06-28x35` remained geometry-evidence-only.

## QA observation and closed state

The generated QA has zero missing selected slides, zero raster warnings, and
`mobile_set_rhythm=PASS`. Manual contact-sheet and representative 320 px
inspection found coherent layouts, readable structural copy, correct
`28 x 35` selection, and correct Registry-controlled placeholders on slides
`07/08`.

This is still a Preview candidate, not an approved release. Product readiness
is `BLOCKED` for all eleven slides and brand safety is `NOT_TESTABLE` because
OCR was not authorized. On inspected 320 px cards, the left edge clips the
beginning of the bottom Preview watermark text. The card content itself is not
clipped, but final composed/mobile visual QA remains unapproved.

The second one-run capability is now consumed. No third Preview, rerender,
fast worker, WB action, publication, Release, or push is authorized by this
result.
