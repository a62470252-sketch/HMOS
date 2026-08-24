# Decision: Record the current-R2 Artwork 1042 Preview result

Date: 2026-08-22

Status: `ACCEPTED`

## Completed one-shot result

The exact fifth local Preview authorized by
`2026-08-22-artwork-1042-current-r2-source-local-preview.md` completed once for
Artwork `1042` at `28 x 35 cm` using the current Tier-One R2 source.

The consumed receipt records `11` desktop JPGs, `11` master PNGs and `11`
mobile JPGs at each of `320/375/430` px. The current stage, Product data and
shared source were reverified at point of use. Fast workers were not used. WB,
Release, publication and push actions were zero. Attempt `5` is finalized and
cannot be reused.

## Manual visual inspection

All `11` desktop cards and all `11` `320 px` cards were inspected. The current
R2 artwork is present and coherent on every artwork-consuming slide. No broken
crop, missing image, overlapping text block or clipped composition was found.
The corrected six-size layout is intact and `28 x 35` is selected.

The result is nevertheless not ready for the marketplace:

- slide `01` still contains unresolved name and characteristics placeholders;
- slide `06-28x35` still says that the selected article will appear after SKU
  registration, although the six SKU registrations now exist;
- slide `07` still contains an unresolved Materials placeholder;
- slide `09` is visually clean, but the Gift positioning still needs content
  approval.

Slide `08` passes against the user-confirmed package contents: canvas on
stretcher frame, mounting kit and protective packaging.

The exact path-free evidence is
`pipeline/artwork_1042_current_r2_preview_visual_qa_v1.json`.

## Consequence

The old blocker `current source not previewed` is closed. It is replaced by a
more precise blocker: the current composition is technically clean, but
verified marketplace copy is incomplete on slides `01`, `06` and `07`.

This record does not authorize another Preview, fast workers, controlled stage
execution, WB, Release, publication, network upload, Registry mutation or push.
