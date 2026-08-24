# Decision: local Registry Create package prepared for КИ1042

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Authority

The user authorized preparation of a local Registry Create package for
`КИ1042`: one Product application row, one Product Passport application row,
and six SKU application rows. The authorization explicitly prohibited
inventing corporate identifiers or Variant Codes and did not authorize a write
to the Approved Registry.

## Confirmed package data

- Seller articles, each verified by one exact match in the corresponding Upload
  Excel at `Товары!B556`:
  - `КИ1042(28х35)`;
  - `КИ1042(35х44)`;
  - `КИ1042(44х55)`;
  - `КИ1042(55х70)`;
  - `КИ1042(80х100)`;
  - `КИ1042(100х120)`.
- Package Contents for the Product Passport application row and all six SKU
  application rows:
  `Картина на подрамнике; комплект для крепления; защитная упаковка`.
- Natural source key: `КИ | RECT | 1042`.

## Local output

The package is stored outside Git at:

`<LEGACY_RAW_WORKSPACE>/outputs/019fe660-1c60-7011-b0c0-76c840d95014/Registry_Create_КИ1042_local_v1.xlsx`

SHA-256:
`ebfef0b05c3fb7f709bbf6343602e78cf968ba3924f68fdaf6a8dddf77215af3`

The workbook contains seven sheets: overview, Product, Product Passport, six
SKU rows, unresolved official fields, controls, and source trace. All twelve
structural and non-invention controls pass after export and re-import.

## Still not registered

Product ID, Passport ID, six SKU IDs, six Variant Codes, official names,
statuses, corporate dates, record versions, Change Basis, Data Owner, required
Passport references/evidence, and verification results remain blank. They must
be supplied by an authorized corporate Registry Create event.

The Approved Registry was not changed. Artwork/card Preview or render, fast
workers, WB action, Release, publication, and push were not run.
