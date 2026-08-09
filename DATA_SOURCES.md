# DATA SOURCES — authority and identity rules

Updated: 2026-08-09<br>
Status: accepted for the current card-generator scope

## Authority by field

| Data | Authoritative source |
|---|---|
| Product existence and upload scope | Excel files of products prepared for WB cabinet upload |
| Artwork number and seller type | Upload Excel |
| Format and physical size | Upload Excel |
| Seller article | Upload Excel, preserved exactly |
| WB article and barcode | WB cabinet export, after exact full seller-article match |
| Product/Passport/SKU internal chain | Approved corporate registry or a separately approved mapping artifact |

## Mandatory join rule

Join only by the full, exact seller article. Do not trim, normalize, fuzzy-match, reconstruct, or replace characters.

In particular, the Cyrillic `х` (`U+0445`) inside an article such as `35х44` must remain unchanged. Latin `x`, Cyrillic `х`, and the multiplication sign `×` are different identifiers for matching purposes. Changing the article can create a duplicate product in the marketplace cabinet.

Seller article and WB article are different identifiers. Neither may substitute for the other.

## Meaning of an incomplete WB export

The WB export is a subset of prepared products. If an upload-Excel product is absent from the export, the product, format, and size still exist; its WB article may simply not be assigned yet.

Never use the WB export to create, remove, or redefine product formats or sizes. Never invent a missing WB article or barcode.

## Current verified snapshot

The current operational evidence is `pipeline/selected_15_format_size_wb_matrix_v1.0.json`:

- 15 artworks;
- 90 vertical artwork-size records;
- 14 exact WB matches;
- 76 WB articles not yet assigned.

The unexecuted Source Vault builder exists only in the external mixed evidence
workspace, outside the canonical worktree. Its presence is non-authoritative and
is not evidence that a complete vault or 15 WB matches currently exist. Until a
vault is actually built and verified, the later matrix above governs this batch.

Legacy Batch 58/60 workbooks are historical evidence. They must not automatically overwrite current upload Excel or WB-export data. Conflicts require explicit reconciliation.

## Local source locators

`pipeline/source_locator.example.json` defines path fields only. A real
`source_locator.local.json` is local and ignored. It may locate the approved
matrix evidence, canonical generator, registry, and isolated profile staging;
it cannot add, remove, normalize, or override any artwork, format, size, seller
article, WB article, barcode, or Group Profile fact.

The binding validator pins the accepted matrix file, metadata, and SHA-256, then
requires the exact selected-artwork identity sets in the upload and WB sources
to match it. A missing, changed, duplicate, or additional identity blocks the
plan. CLI summaries contain counts and status only, never local paths or values.

## Generator handoff

The generator may obtain physical format, orientation, and numeric dimensions
only from the pinned binding contract produced from this authority chain. It
must not infer them from source-image aspect ratio, project format overrides,
the corporate Registry, the WB export alone, or seller-article parsing.

Source-image aspect ratio may be retained only as composition telemetry. It
does not change the exact product format or physical dimensions. Missing WB
identity still leaves the prepared product and its format/size in the plan, but
Release remains blocked and no value is invented.
