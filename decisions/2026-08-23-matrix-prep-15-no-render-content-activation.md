# Decision: activate exact MATRIX_PREP_15 seller articles and common claims without render

Date: 2026-08-23

Status: `USER_CONFIRMED`

## Direct user authority

The user directly authorizes one closed no-render configuration transaction
that applies the two exact previously prepared `MATRIX_PREP_15` packages:

1. activate all `60` exact existing seller-article lines for the six matching
   slide-`06` size outputs of Artworks `518`, `510`, `525`, `512`, `966`,
   `1101`, `2008`, `1136`, `396`, and `598`;
2. preserve the `30` already active bindings for Artworks `1048`, `1042`,
   `1047`, `1050`, and `1043`;
3. connect the already accepted common Product/Registry facts to the shared
   slides of the remaining `14` Artworks: `Холст на подрамнике`,
   `Галерейная натяжка`, `Цифровая печать`, and
   `Крепление в комплекте`.

The exact prepared request bytes are
`pipeline/matrix_prep_15_seller_articles_request_v1.json` and
`pipeline/matrix_prep_15_registry_claim_bridge_request_v1.json`. They remain
immutable pre-activation evidence; a separate byte-pinned approval and
application receipt must record the active result.

## Truth and identity boundary

- Every seller article must be copied literally from current Product Data and
  must match the exact Approved Registry SKU, Variant Code, size and Passport.
- Each article is valid only for its matching `06-WxH` output.
- No Product, Passport, SKU, Variant, WB article, barcode, size, title,
  individual subject, SEO phrase, marketplace name or other identity/copy
  value may be invented or normalized.
- The common claim bridge may consume only the exact current Approved Registry
  facts and the accepted common gallery-wrap authority. It grants no
  individual copy authority.
- Any request, Product Data, Registry, decision or identity drift fails closed.

## Prohibited actions

This decision grants no source-pixel read, decode, Preview, card render, fast
worker, mobile output, WB action, Release, publication, network upload or Git
push. It does not authorize `MATRIX_PREP_15` execution. The ordinary execution
lock remains closed.

This decision supersedes only the `AWAITING_USER_CONFIRMATION` activation state
of the two exact prepared packages. It does not supersede their preparation
evidence or any existing external-action and execution prohibition.
