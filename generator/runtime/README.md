# Generator runtime source

Status: `STABILIZATION_CANDIDATE`

Execution: `BLOCKED_STABILIZATION_NO_RENDER`

This directory contains source and static templates only. Do not place real
product data, credentials, input images, output, approvals, caches, or local
configuration here. Those values belong in an ignored runtime directory and
must never be committed.

The active render command currently permits configuration validation only. A
separate standard-library `source_locator_preflight.py` command may read one
explicitly selected ignored product catalog, exact locator, and its six PNG
files to validate identity/hash/geometry without decoding or writing. The exact
upload-Excel/WB binding, physical-format plan, exact-centimetre geometry, six
size-specific slide-`06` plans, and point-of-use asset checks otherwise remain
inside no-write boundaries. Rendering, Preview, Release, OCR, uploads, and mass
generation remain blocked pending reviewed source content, the remaining
shared-slide decisions, Hero projection, visual QA, and an explicit execution
unlock. Exact current vertical assets `07` and `08` are already pinned as
negative geometry-bearing evidence and cannot satisfy the shared neutral
contract; changed forms revert to unproven rather than inheriting that result.

See `../README.md` and the repository-root `CURRENT_STATE.md` for the current
safe workflow. Retained historical filenames are `EVIDENCE_ONLY` under this
directory's `AGENTS.md` and `LEGACY_FILES_QUARANTINE.md`; their byte-exact
originals remain in immutable rescue evidence under `stabilization/rescue/`.
