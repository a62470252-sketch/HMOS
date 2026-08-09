# Decision: product-data authority and exact identity

Status: `ACCEPTED`<br>
Decision date: 2026-08-09

## Decision

- Upload Excel files are the sole authority for which prepared products exist and for their artwork, seller type, format, physical size, and exact seller article.
- The WB cabinet export supplies only an already assigned WB article and barcode.
- The two sources are joined only by an exact full seller-article match.
- Absence from the WB export does not remove a product and does not redefine its format or size.
- Missing WB identifiers remain unassigned; they are never invented.
- Seller article and WB article are separate identifiers.
- Preserve the seller article byte-for-byte/character-for-character for business use, especially Cyrillic `х` in size tokens.

## Consequences

- A size-specific final release card is blocked until the exact WB article required by the accepted card contract is available.
- Legacy operational workbooks may provide historical evidence but cannot silently override the current source pair.
- Any conflicting duplicate or non-exact match blocks the affected record for review.

The detailed active rule is also recorded in `DATA_SOURCES.md` and the current `pipeline/` JSON files.
