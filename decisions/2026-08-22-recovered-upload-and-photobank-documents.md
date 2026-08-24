# Decision: recovered upload and photobank documents remain durable project evidence

Status: `ACCEPTED`<br>
Decision date: 2026-08-22

## Decision

The user confirmed that the recovered WB upload workbooks and the photobank
freeze audit are the documents that must remain findable for later work.
Their portable locations, exact file names, byte sizes, SHA-256 identities,
roles, and observed control counts are recorded in
`pipeline/recovered_upload_and_photobank_documents_v1.json`.

The tracked register points to local files through `<USERPROFILE>` aliases. It
does not copy private workbooks into Git, move them, rename them, or make them
public. The local source files remain unchanged.

## Recorded sets

- The preserved upload package contains `16` Excel files and `26,055` exact
  seller-article rows: `16,800` rectangular `КИ`, `8,805` square `КИ`, and
  `450` square `КИД` rows.
- The full photobank freeze audit covers those `26,055` SKU rows and `4,651`
  unique Artwork keys. Its current exact bytes report `393` frozen Artwork
  keys affecting `2,235` SKU rows and `4,258` Artwork keys admitted to
  grouping. The `Не_найдено` category contains `261` Artwork keys affecting
  `1,556` SKU rows.
- The recovered working-group directory contains the fourteen working upload
  copies plus the main group-mapping report, three waiting lists, the visual
  normalization manifest, and the Batch 29/30 audit workbooks.

## Authority boundary

The upload Excel files retain the authority already established by
`2026-08-09-product-data-authority.md` for product existence, Artwork/type,
format, physical size, and exact seller article. This record does not replace
or reinterpret that decision.

The group-mapping, waiting-list, classification, and freeze workbooks are
operational evidence. They may identify records requiring review, but they may
not create or remove products, invent WB identifiers, or override an exact
upload-Excel seller article.

Before any later operational use, the file must be re-found at its portable
location and its size/SHA-256 must match the tracked register. A changed file
is a new candidate requiring a new review; it does not inherit these observed
counts automatically.

## Non-actions

No source workbook or photobank file was modified. No WB action, Preview,
render, Release, publication, network upload, or Git push was performed or
authorized by this record.
