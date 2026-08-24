# Decision: bind the official КИ1042 Registry chain into the current R2 stage

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Authority

After the post-Registry no-render recheck identified the exact missing link,
the user directly instructed the project to write the approved identities into
the current local R2 stage product. This authorization covers only the exact
already registered `КИ1042` Product, Passport, six SKU IDs and six Product-local
Variant Codes, plus the control summaries needed to revalidate that binding.

Preview, render, fast workers, WB, Release, publication, push and execution
unlock remained prohibited.

## Exact binding written

- Product: `PROD-000002`.
- Product Passport: `PASS-000002`.
- `КИ1042(28х35)`: `SKU-000001` / `VAR-0001`.
- `КИ1042(35х44)`: `SKU-000002` / `VAR-0002`.
- `КИ1042(44х55)`: `SKU-000003` / `VAR-0003`.
- `КИ1042(55х70)`: `SKU-000004` / `VAR-0004`.
- `КИ1042(80х100)`: `SKU-000005` / `VAR-0005`.
- `КИ1042(100х120)`: `SKU-000006` / `VAR-0006`.

The binding verifier requires an exact match to the Registry SKU row for
Product ID, Passport ID, SKU ID, Variant Code, exact full seller article, and
the exact readable Registry size. It does not infer or normalize identifiers.

## No-render verification result

The updated local identities are:

- product data SHA-256:
  `fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705`;
- current R2 stage index SHA-256:
  `c8a6a2eecdb0383d055bb5c13d27f3ba6f927e5f399bbd27b47eb0163b982f09`;
- current source-preparation receipt SHA-256:
  `9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f`.

The current stage again passed at `15` Artworks / `240` routes with plan digest
`43a4db53...ff3b0e`. The exact frozen Python `3.13.15` envelope returned
`PASS_NO_WRITE_CONFIG_VALIDATION`, with outputs unwritten and execution locked.

Production Registry readiness for Artwork `1042` is now `READY`:

- Product ID `1/1` and Passport ID `1/1` present;
- size variants `6/6`, SKU IDs `6/6`, Variant Codes `6/6`;
- verified SKU rows `6/6` and Passport links `6/6`;
- identical Package Contents verified;
- registration state `COMPLETED` with `8/8` corporate identifiers and `6/6`
  Variant Codes allocated.

The path-free current result is
`pipeline/artwork_1042_production_registry_readiness_v3.json`. The v2 result is
historical evidence of the now-closed missing-binding state.

## Remaining boundary

Registry readiness is complete for `1/15` Artworks, not the whole batch. The
controlled stages remain blocked by current-source visual QA, point-of-use
reverification and absent execution authority; the five- and fifteen-Artwork
stages also lack Registry chains for the other products.

No pixel was decoded, no card or Preview was rendered, the Approved Registry
was not changed by this binding, and no fast worker, WB action, Release,
publication or push ran.
