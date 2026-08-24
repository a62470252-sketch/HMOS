# Decision: Reprepare nine exact tier-one Artwork sources

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct authority

The user explicitly authorizes one local preparation operation for exact
Artwork identities `КИ|RECT|518`, `КИ|RECT|525`, `КИ|RECT|2008`,
`КИ|RECT|396`, `КИ|RECT|598`, `КИ|RECT|1048`, `КИ|RECT|1042`,
`КИ|RECT|1050`, and `КИ|RECT|1043`.

For these nine identities only, the operation may read and decode the exact
first-tier source bytes pinned by
`pipeline/selected_15_photobank_priority_audit_v1.json`, create one clean RGB8
shared master and six deterministic exact-aspect PNGs, and write new local
source locators and preparation evidence. Preparation may use only EXIF
orientation normalization when present, RGB8 conversion, a maximum centred
integer crop, and lossless PNG encoding. It may not resample, stretch, pad,
mirror, extrapolate, repeat edges, invent pixels, or modify any source file.

To preserve the earlier evidence, new products must be written to a new
versioned controlled local root. Existing controlled roots and the original
photobank files must not be overwritten or deleted.

## Supersession boundary

This decision supersedes the no-decode restriction in
`2026-08-22-photobank-full-key-and-search-priority.md` only for the exact
nine-source preparation operation above. It does not authorize use of another
source, automatic fuzzy selection, generator/card render, Preview, fast
workers, OCR, WB action, publication, Release, Git commit, or push.

The existing source-use authority remains historical for its exact old byte
set until a later accepted record explicitly rebinds it to the new nine source
hashes. Preparation completion alone is not that rebind.
