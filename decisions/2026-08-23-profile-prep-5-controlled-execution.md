# Decision: Authorize exact slide-06 bindings and one controlled PROFILE_PREP_5 run

Date: 2026-08-23
Status: `USER_CONFIRMED`

## Direct user authority

The user explicitly authorizes two ordered actions for the accepted Urban
profile only:

1. without rendering, bind all `24` existing exact Product Data seller
   articles for the six sizes of Artworks `1048`, `1047`, `1050`, and `1043`
   to only their matching `06-WxH` outputs;
2. after fail-closed validation, execute one local `PROFILE_PREP_5` set for
   exact Artworks `1048`, `1042`, `1047`, `1050`, and `1043` in that order.

The six active Artwork `1042` bindings remain unchanged. No identifier, WB
article, barcode, Product/Passport/SKU identity, Variant Code, size, or copy
value may be invented. Every seller article must be copied literally from the
current accepted Product Data and must match the Approved Registry SKU.

## Exact output scope

The one controlled run may revalidate and decode only the five current
approved shared Artwork sources at point of use. It may create one new,
separate local set of exactly `80` watermarked `1200 x 1600` RGB PNG Media
Masters: `16` per Artwork, consisting of ten shared slides and six exact-size
slide-`06` variants. Existing Preview and controlled Stage-1 results must not
be overwritten.

## Hard boundaries

- run sequentially; fast workers remain disabled;
- create no desktop JPG, mobile export, report, contact sheet, cache, WB or
  Release package;
- keep the ordinary execution lock closed outside this consumed one-shot
  capability;
- do not mutate Product Data, Approved Registry, source files, or older output
  roots;
- perform no WB action, Release, publication, network upload, Git push, or
  other external action;
- the rendered result cannot approve itself and must receive manual visual QA.

This decision supersedes only the absent execution authority for exact
`PROFILE_PREP_5` and the absent slide-`06` seller-article display authority for
the four named Artworks. It does not grant `MATRIX_PREP_15`, WB, Release,
publication, or push authority.
