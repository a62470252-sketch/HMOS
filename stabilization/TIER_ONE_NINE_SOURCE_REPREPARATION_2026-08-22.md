# Tier-one nine-source repreparation — 2026-08-22

Status: `PASS_LOCAL_NO_CARD_RENDER`

The exact operation authorized by
`decisions/2026-08-22-nine-tier-one-source-repreparation.md` completed once in a
new versioned controlled local root. All nine exact source hashes were checked
before and after processing; no source file changed. Visual review confirmed
nine flat Artwork images.

The operation created `9` RGB8 shared masters and `54` exact-aspect size PNGs
using only maximum centred integer crops and lossless PNG encoding. The local
result contains `110` files / `107,187,855` bytes, including the new locators,
one mixed current `stage15.local.json`, and a local receipt.

The path-free receipt is
`pipeline/all_15_local_source_preparation_receipt_v2.json`. The combined current
15-Artwork stage passes all `45/45` shared/six-size/routing checks and produces
the closed `16/80/240` projections under parent plan digest
`43a4db5...ff3b0e`.

No card render, Preview, fast worker, WB action, publication, Release, commit,
or push occurred. Because nine exact source hashes changed, the old source-use
authority and the old Artwork `1042` Preview remain historical for their old
bytes. The exact next request is
`pipeline/all_15_source_use_authority_rebind_request_v1.json`; it grants
nothing by itself.

Post-operation verification passes `664/664` generator tests, `98/98`
pipeline tests, `19/19` stabilization tests, focused checks `28/28`, and the
official continuity validator returns `PASS_NO_WRITE`. The actual current R2
stage repeats `PASS_NO_DECODE_NO_RENDER` for `15` Artworks / `240` routes.
