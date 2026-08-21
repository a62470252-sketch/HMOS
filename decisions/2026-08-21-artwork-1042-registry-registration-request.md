# Decision: Artwork 1042 needs an authorized Registry Create event

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The current Artwork `1042` production-readiness evidence is converted into one
exact, path-free registration request. It asks the separately authorized
Product-management/master-data process to create:

- one Product record;
- one Product Passport record;
- six SKU records for `28×35`, `35×44`, `44×55`, `55×70`, `80×100`, and
  `100×120`.

The request deliberately allocates no identifier and writes no Registry row.
The approved Registration Definition states that neither the document nor the
generator may reserve or invent a Product ID, Passport ID, SKU ID, or Variant
Code. The current request therefore records `0/8` corporate identifiers,
`0/6` Variant Codes, and no authorized Create event.

The exact request is recorded in
`pipeline/artwork_1042_registry_registration_request_v1.json`. It is bound to
the accepted Registration Definition, the current Approved Registry bytes,
and the accepted source-stage product-data identity.

## Required external authority

The official registration process must supply and verify the Create-event
authorization, authorization reference, Product/Passport/SKU identities,
Variant Codes, internal names, lifecycle states, dates, record versions,
Change Basis, Data Owner, Passport source evidence, verification facts, and
authoritative Package Contents. The generator must not infer any of these from
Artwork ID, file names, size, seller articles, or unrelated Registry rows.

## Boundaries

This is a registration request, not a parallel Registry and not permission to
edit the Approved workbook. Its module performs no file or pixel access,
identifier allocation, Registry write, decode, render, process launch, or
network call. It grants no Preview, fast worker, WB, publication, Release,
push, or execution unlock.
