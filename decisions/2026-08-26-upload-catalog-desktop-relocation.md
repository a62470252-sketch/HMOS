# Decision: current Desktop locator for the 16 upload-catalog workbooks

Status: `ACCEPTED`<br>
Decision date: 2026-08-26

## Decision

The owner confirmed that the exact 16 upload-catalog workbooks formerly kept
as direct children of `<USERPROFILE>/Desktop/Все картины` now reside in:

`<USERPROFILE>/Desktop/Все картины/Шаблон товаров в магазине оригинал`

This directory is the current Desktop re-find locator for those exact files.
It applies only to the 16 filenames registered under
`planned_upload_catalogs.files` in
`pipeline/recovered_upload_and_photobank_documents_v1.json`.

## Verification

Read-only verification established that:

- the current directory exists and contains all `16` registered workbooks;
- their combined size is `2,693,658` bytes;
- every filename, individual byte count and SHA-256 matches the accepted v1
  register;
- none of the 16 registered filenames remains as a direct child of the former
  Desktop directory;
- the preserved upload package recorded under the legacy-vault portable path
  remains a separate, valid identity-matching preservation copy.

The exact machine-readable result is
`pipeline/upload_catalog_desktop_relocation_receipt_20260826_v1.json`.

## Reference boundary

Active `HMOS_STABILIZATION` text/configuration references and Office-package
XML were checked for a former-directory reference tied to one of the 16 exact
filenames. No active reference required replacement. Historical workbooks and
reports in the legacy repository still record the locations observed at their
creation time; they remain immutable evidence and are not rewritten.

The path relocation does not change product existence, format, physical size,
seller-article or other source authority. The accepted file hashes remain the
identity boundary. A later byte change is a new candidate requiring review.

No path below `<USERPROFILE>/Desktop/Все картины` may be mass-rewritten. In
particular, the photobank, WB-export, artwork and working-group paths are
outside this decision.

## Non-actions

No source workbook was edited, copied, renamed or moved by this decision. No
Registry, Product Data, photobank or artwork file was changed. No Preview,
render, worker, WB, Release, publication or network action was run. Historical
evidence and the accepted v1 register were not rewritten.
