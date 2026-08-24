# Local Release Candidate 15 — zero-output recovery

Date: 2026-08-24

Status: USER_CONFIRMED

## Direct authority

After the first consumed attempt stopped with zero candidate PNG files, the
user authorizes one exact recovery attempt described by
`pipeline/local_release_candidate_15_zero_output_recovery_request_v1.json`.
The exact 15 approved sources may be reverified and read again. The recovery
must run sequentially in the new isolated `v2` root and create exactly 240 RGB
PNG files at 1200 x 1600 without Preview watermarks.

## Local-candidate readiness boundary

The already observed missing fields `category_approved`,
`collection_approved`, `brand_safe_verified`, and, only for the six
size-specific slide-06 outputs, `size_release_allowed`, are permitted only for
this local visual candidate. Any other missing field blocks the run.

This permission does not fill, approve or reinterpret those fields. The
candidate remains blocked for product Release and publication. Registry and
Product Data must remain unchanged.

## Preserved prohibitions

The failed `v1` root and all older results must remain untouched. Fast workers,
WB, product Release, publication, network upload, Git push, Registry mutation,
Product Data mutation and source-file mutation remain prohibited.

All 240 new PNG files must be reopened and technically verified. Watermark
absence must be proven against the exact verified Stage-15 outputs, and manual
visual QA remains required before reporting completion.
