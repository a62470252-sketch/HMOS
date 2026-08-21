# Decision: Artwork 1042 second Preview fails manual visual approval

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The exact already-consumed second local Preview for Artwork `1042` at
`28 x 35 cm` was inspected without creating another render. All `11` desktop
cards and all `11` mobile cards at `320 px` were reviewed, with representative
checks at `375 px` and `430 px`.

The Preview remains `BLOCKED`. Machine QA reports zero raster warnings and
marks all `33` mobile files technically passable, but it has no visual
baselines and all `11` cards remain unapproved. Manual review found content
and composition defects that machine checks do not detect:

- Hero uses a flowering subtitle for an urban Artwork;
- Interior's circular crops can be mistaken for round physical paintings;
- Details uses an unsupported evaluative perfection claim;
- Sizes uses an unsupported universal suitability phrase and has secondary
  copy that is too small at `320 px`;
- the exact consumed `320 px` files contain the already-recorded clipped
  Preview warning;
- Materials and Completeness correctly remain placeholders because Registry
  facts are absent.

The path-free evidence is recorded in
`pipeline/artwork_1042_second_preview_visual_qa_v1.json`.

## Safe next corrections

The proposed copy changes are deliberately narrow: an explicit unverified-name
placeholder on Hero, `Детали` on slide `05`, and `Шесть размеров` on slide
`06`. Slide `03` needs a separate composition correction or a new reviewed
shell. The existing wrapped-watermark source fix must be verified only in a
later separately authorized Preview.

No active slide configuration or geometry certificate is changed by this
decision. Even a text-only change alters the exact certified effective-slide
digest for slides `01` and `05`; accepting replacement certificate hashes
therefore requires a separate explicit reviewed decision rather than silently
weakening the geometry gate.

## Boundaries

This decision accepts only the observation and blocker list. It does not
approve content, visual QA, Registry data, OCR, a third Preview, render, fast
workers, WB, publication, Release, push, or an execution unlock. The exact R2
files remain immutable evidence and are not edited in place.
