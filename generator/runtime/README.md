# Generator runtime source

Status: `STABILIZATION_CANDIDATE`

Execution: `BLOCKED_PENDING_ACCEPTED_BINDING`

This directory contains source and static templates only. Do not place real
product data, credentials, input images, output, approvals, caches, or local
configuration here. Those values belong in an ignored runtime directory and
must never be committed.

The active command currently permits configuration validation only. Rendering,
Preview, Release, OCR, uploads, and mass generation remain blocked until an
accepted exact upload-Excel/WB binding and physical-format adapter are connected
and independently verified.

See `../README.md` and the repository-root `CURRENT_STATE.md` for the current
safe workflow. Retained historical filenames are `EVIDENCE_ONLY` under this
directory's `AGENTS.md` and `LEGACY_FILES_QUARANTINE.md`; their byte-exact
originals remain in immutable rescue evidence under `stabilization/rescue/`.
