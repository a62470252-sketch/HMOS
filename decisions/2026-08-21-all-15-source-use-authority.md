# Decision: User source-use authority is sufficient for the exact 15 local sources

Date: 2026-08-21
Status: `USER_CONFIRMED`

## Decision

The user directly authorizes use of the exact `15` source records bound by
`pipeline/all_15_local_source_preparation_receipt_v1.json`. This closes the
source-use-authority blocker for the controlled `1 -> 5 -> 15` sequence.
Absence of embedded C2PA/JUMBF manifests is not, by itself, a blocker for those
exact bytes.

The path-free authority record is
`pipeline/all_15_source_use_authority_v1.json`. It binds the exact preparation
receipt and the earlier technical provenance observation. It does not change
either artifact or infer authority for changed bytes.

## Exact meaning

This is direct user source-use authority. It is not evidence of a validated
digital signature, an externally audited license chain, or a C2PA/JUMBF
certificate. The technical signature count remains exactly `0/15`, and the
external license-audit flag remains false.

## Limits

Point-of-use byte revalidation, production Registry data, composed content and
visual QA, and separate execution authority remain required. No Preview,
render, fast worker, WB action, publication, Release, push, or execution unlock
is authorized by this decision.
