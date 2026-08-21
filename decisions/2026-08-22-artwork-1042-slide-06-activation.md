# Decision: Activate the exact Artwork 1042 slide 06 correction without render

Date: 2026-08-22
Status: `ACCEPTED`

## User-confirmed decision

The user directly authorizes activation of the exact candidate recorded in
`pipeline/artwork_1042_size_slide_candidate_v1.json` without rendering. The
ordinary execution lock remains closed. Preview, fast workers, WB, Release,
publication, and push remain prohibited.

## Applied exact change

- slide `06` now uses the byte-pinned text-free local template
  `06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png`, `1086 x 1448` RGB8,
  SHA-256 `0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf`;
- the active renderer consumes the exact six-size geometry set and the exact
  selected `06-WxH` binding;
- it draws six non-overlapping size cards in the reviewed `4 + 2` layout and
  highlights only the selected size;
- it no longer reads or displays seller article, WB article, SKU ID, Variant
  Code, barcode, or lifecycle fallback text;
- one shared status line states that the selected-size article will appear
  only after SKU registration;
- the active effective slide digest is
  `371a39e96af2960bec9bc4dbdf2dd845287595850fb0ebc896bc9c07945c446d`,
  with derived class `EXACT_SKU_GEOMETRY` and trigger
  `EXACT_TRIGGER_RENDERER`.

The exact current-state evidence is
`pipeline/artwork_1042_size_slide_activation_v1.json`.

## Supersession

This decision supersedes only the statement in the 2026-08-21 third-Preview
visual-QA record and the 2026-08-22 candidate preparation that the slide-`06`
correction is non-active. It does not rewrite the immutable R3 Preview result:
those rendered bytes still failed slide `06-28x35` and remain historical
evidence.

## Remaining boundary

No image was rendered or decoded during activation. The correction still
needs one separately authorized local Preview and manual visual review.
Corporate Product, Passport, and six SKU identities remain absent, controlled
stages `1 -> 5 -> 15` remain `0/3`, and WB, Release, publication, and push
remain prohibited without later explicit authority.
