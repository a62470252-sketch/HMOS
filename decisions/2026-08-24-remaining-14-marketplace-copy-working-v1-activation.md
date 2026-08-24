# Decision: activate working marketplace copy v1 for the remaining 14 Artworks without render

Date: 2026-08-24

Status: `USER_CONFIRMED`

## Direct user authority

The user approves the complete working version `v1` of the individual titles,
plots, categories, Wildberries `Рисунок картины` values, SEO phrases and
descriptions for Artworks `518`, `510`, `525`, `512`, `966`, `1101`, `2008`,
`1136`, `396`, `598`, `1048`, `1047`, `1050`, and `1043` exactly as recorded
in `pipeline/remaining_14_marketplace_copy_owner_review_v1.json`.

For Artworks `518` and `525`, the approved main category is `Животные`. This
explicitly resolves the conflict with the older analytical group report that
classified them under `Люди`. The source report remains historical evidence;
it is not rewritten.

The approved copy is a current working version and may later be superseded by
a newer separately confirmed version. Until that happens, version `v1` is the
active individual-copy authority for these exact 14 Artworks.

## Fail-closed application boundary

The active generator may consume the exact byte-pinned owner-review file only
through a separate official Approval file and a pure no-render authority
contract. The Approval must pin this decision, the exact owner-review bytes,
the recovered Wildberries value dictionary, the current Product Data and the
Approved Registry facts needed at point of use.

The application may attach only the approved working fields to the matching
Product:

- primary and alternative title;
- approved main category and exact plot;
- one approved Wildberries `Рисунок картины` value;
- approved rooms and SEO groups;
- approved description template and the exact selected-size description;
- six deterministic marketplace names derived from the approved short title
  and six existing exact sizes;
- the selected-size marketplace name and the existing common Hero title
  `Интерьерная картина`.

All six seller articles must already exist in Product Data and the Approved
Registry and must remain byte-exact. WB articles, barcodes, Product IDs,
Passport IDs, SKU IDs, Variant Codes, sizes and other identifiers must not be
created, normalized or replaced by this decision.

Any change to the approved owner-review file, decision, Approval file,
dictionary, Product Data, Registry identity, seller article, size, common
Product claims or approved copy must fail closed.

## Supersession

This decision supersedes only the draft file's prior
`DRAFT_OWNER_REVIEW_REQUIRED` / generator-no-consume boundary for the exact
approved bytes. It does not turn the draft itself into an authority when read
alone and does not supersede the existing Artwork `1042` marketplace-copy
approval.

## Prohibited actions

No source pixel may be read or decoded. Card Preview, card render, fast
workers, mobile output, WB action, Release, publication, network upload and Git
push remain prohibited. The ordinary execution lock remains closed.
