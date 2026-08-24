# Decision: Rebind source-use authority to nine exact tier-one sources

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct authority

The user directly accepts source-use authority for the exact nine new source
records bound by
`pipeline/all_15_local_source_preparation_receipt_v2.json` and enumerated by
full Artwork key plus SHA-256 in
`pipeline/all_15_source_use_authority_rebind_request_v1.json`:

- `КИ|RECT|518`;
- `КИ|RECT|525`;
- `КИ|RECT|2008`;
- `КИ|RECT|396`;
- `КИ|RECT|598`;
- `КИ|RECT|1048`;
- `КИ|RECT|1042`;
- `КИ|RECT|1050`;
- `КИ|RECT|1043`.

Together with the historical authority that still matches the six unchanged
records, this closes the source-use-authority requirement for the complete
current `15/15` first-tier R2 source set and the no-render `1 -> 5 -> 15`
preparation scopes.

## Exact meaning

Absence of an embedded C2PA/JUMBF manifest is not, by itself, a source-use
blocker for these exact records. This direct user authority is not evidence of
a validated digital signature, a C2PA/JUMBF certificate, or an externally
audited license chain. Technical signature verification remains `0/15`, and
the external license-audit flag remains false.

The current combined path-free authority must bind the exact v2 preparation
receipt and the exact nine-key/hash rebind request. Changed bytes, another
seller type, another shape family, or another Artwork number do not inherit
this authority.

## Supersession and limits

This decision supersedes only the pending source-use rebind blocker recorded
by `2026-08-22-nine-tier-one-source-repreparation.md` and the blocked state of
`pipeline/all_15_source_use_authority_rebind_request_v1.json`. The request
remains immutable historical evidence of what was accepted; it is not rewritten
as the authority record.

Point-of-use byte revalidation, corporate Product/Passport/SKU Registry data,
current-source composed visual QA, and separate controlled execution authority
remain required. No new pixel read/decode, Preview, card render, fast worker,
WB action, publication, Release, push, or execution unlock is authorized by
this decision.
