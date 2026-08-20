# Decision: Accept local source preparation for all 15 selected artworks

Date: 2026-08-21

Status: `ACCEPTED`

## Direct user authority

The user identified the local artwork bank as the source for the selected
paintings and authorized local preparation from that bank. This extends the
source-preparation scope from exact Artwork `1042` to the complete accepted
15-artwork matrix.

This decision records technical local preparation only. It does not establish
an independent provenance or all-15 usage-rights certificate; those fields
remain false except where a separate accepted decision already governs exact
Artwork `1042`. It does not authorize a new Preview, batch render, WB action,
publication, Release, or Git push. The one-run Preview authority for Artwork
`1042` remains consumed.

## Exact accepted preparation scope

The exact accepted order is:

- Ceremonial: `518/510/525/512/966`;
- Floral: `1101/2008/1136/396/598`;
- Urban: `1048/1042/1047/1050/1043`.

All 15 source images were visually inspected as flat Artwork images rather
than frame, wall, packaging, or product-geometry photographs. Each source was
byte-pinned and converted into one clean RGB8 shared PNG plus six exact-aspect
size PNGs for `28 x 35`, `35 x 44`, `44 x 55`, `55 x 70`, `80 x 100`, and
`100 x 120 cm`. Preparation used only a maximum centered integer crop and
lossless PNG encoding. It did not resample, stretch, pad, mirror, extrapolate,
repeat edges, invent pixels, or modify the source files.

The tracked path-free receipt is
`pipeline/all_15_local_source_preparation_receipt_v1.json`. It binds the 15
source hashes, 15 shared-master hashes, 30 locator hashes, accepted Group
Profiles, and these aggregate results:

- `15` reviewed source images;
- `15` shared masters;
- `90` exact-size records;
- `45/45` no-render preflights passed: shared source, six-size source, and
  complete `7 + 6 + 3` routing for every Artwork;
- `240` Media Master output mappings: `105` shared Artwork-pixel outputs, `90`
  exact-size geometry-evidence outputs, and `45` source-independent outputs.

The local combined catalog identities are recorded as:

- product data SHA-256
  `e16bdb4bd7870efd2c80cad7cb83db17bd788fced36f40083c48bab0864feb3c`;
- preparation-stage manifest SHA-256
  `8abd75e2f5ddf6c318220aa1518be88310cecb8a5c768927dd8fc94b27d47291`;
- single-Artwork projection index SHA-256
  `dd5c5c57e9b6560c6c8bdb1e1873db611c9c27e53fcd60bbeafc1bc617bacd96`.

## Controlled 1 to 5 to 15 preparation stages

`generator/runtime/batch_preparation_stages.py` records three pure,
non-executable scopes:

1. `SOURCE_PREP_1`: Artwork `1042`;
2. `PROFILE_PREP_5`: Urban
   `1048/1042/1047/1050/1043`;
3. `MATRIX_PREP_15`: the complete accepted matrix above.

The stages represent source/preflight readiness only. Their respective
source-size counts are `6/30/90`, Media Master mapping counts are
`16/80/240`, and every Preview, WB, Release, and push flag remains false.
Advancing from prepared sources to any new render stage requires separate
direct user permission, fresh point-of-use hash/policy validation, and
composed content/mobile visual QA.
