# Decision: Record Artwork 1042 corrected mobile-Hero Preview result

Date: 2026-08-23

Status: `ACCEPTED`

## Completed one-shot result

The exact seventh local Preview authorized by
`2026-08-23-artwork-1042-mobile-hero-correction-and-local-preview.md`
completed once for Artwork `1042` at `28×35`.

The consumed receipt records `11` desktop JPGs, `11` master PNGs and `11`
mobile JPGs at each of `320/375/430` px. Fast workers were not used. WB,
Release, publication and push actions were zero. Attempt `7` is finalized and
cannot be reused.

## Manual visual inspection

Mobile slide `01` was inspected at `320`, `375` and `430` px. All four
confirmed feature labels are fully readable in a two-by-two grid above the
Preview watermark band. They do not overlap the band, each other or the image
edge.

A byte comparison against attempt `6` covered the `55` core card files. Exactly
three files changed: mobile slide `01` at `320/375/430` px. The other `52`
files, including all desktop cards, all masters and mobile slides `02-11`, are
unchanged. Their accepted attempt-6 visual review therefore remains current.

The exact path-free evidence is
`pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json`.

## Consequence

The blocker `MOBILE_HERO_FEATURE_LABELS_OBSCURED_BY_PREVIEW_WATERMARK` is
closed. Artwork `1042` now passes the current-source pilot visual QA.

This does not complete batch visual QA for the other Artworks and does not
grant controlled-stage execution, another Preview, fast workers, WB, Release,
publication, network upload, Registry mutation or push authority.
