# Decision: Prepare a dormant fail-closed marketplace-copy authority

Date: 2026-08-22

Status: `ACCEPTED`

## Decision

The generator now has one pure, dormant authority contract for future
marketplace-copy activation:
`generator/runtime/marketplace_copy_authority.py`. It performs no file, pixel,
decode, render, process, network or output operation and is imported by no
active generator entry.

The contract can form a non-executable plan only when a later record has the
exact schema `hmos.marketplace-copy-approval.v1`, exact status
`USER_CONFIRMED`, and exact candidate/decision/dictionary hashes. It then
requires the approved Artwork, selected size and seller article to match one
verified Product variant. The four visible feature labels must match four
separately verified Product facts, including the existing
`material_claims_authorized` guard.

The recovered exact Wildberries `Рисунок картины` dictionary is pinned by its
SHA-256 and all `40` observed values. Marketplace names are limited to `60`
characters. Placeholder strings, mutated copy, changed identities, unverified
facts, and every enabled action flag fail one fixed error code.

Exact implementation evidence is
`pipeline/marketplace_copy_authority_preparation_v1.json`. Focused hostile tests
pass `5/5`.

## Current KИ1042 boundary

The existing KИ1042 correction request is still only
`USER_APPROVAL_REQUIRED_NO_ACTIVE_CHANGE`. It is not an approval record and the
new module rejects it. The active slide-`06` decision still forbids displaying
seller/WB/SKU/Variant/barcode identities; showing the proposed seller article
would require a later explicit superseding decision.

This preparation does not change `project.base.json`, Product data, Approved
Registry, any slide certificate or output. It authorizes no Preview, render,
fast worker, WB action, Release, publication, network upload or push.
