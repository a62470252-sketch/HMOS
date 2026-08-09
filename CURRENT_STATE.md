# CURRENT STATE — HMOS / HOLSTORY

Updated: 2026-08-09<br>
Lifecycle state: `STABILIZATION`<br>
Release state: `BLOCKED`

## Confirmed scope

- 15 selected artworks are assigned to three accepted Group Profiles; see `decisions/2026-08-09-group-profile-system.md`.
- The currently verified batch contains only vertical products.
- Each artwork has six verified vertical size records, producing 90 artwork-size records.
- Each artwork-format has 16 Media Master assets: 10 shared cards plus six size-specific versions of slide 06.
- Each SKU release package must contain exactly 11 cards: the 10 shared cards for the same artwork and format plus the one slide 06 for its exact size.
- Current matrix scope: 240 Media Master assets.
- Current verified binding result: 14 exact WB matches and 76 records with WB article not yet assigned.

Machine-readable authorities:

- `pipeline/profile_media_master_architecture_confirmation_v1.0.json`
- `pipeline/selected_15_format_size_wb_matrix_v1.0.json`
- `pipeline/profile_size_wb_binding_applier_v1.py`

## What already works

- HeroGenerator is a substantial local Python candidate with batch preview, deterministic rendering, mobile exports, cache, OCR/visual QA, readiness reports, and human approval editors.
- A preview run exists for five artworks. Preflight and Fast Bulk completed, but this is evidence of preview capability only.
- The exact data-authority and Media Master rules are recorded in the current `pipeline/` files.
- The mandatory secret-safety policy and project-continuity protocol are active in `AGENTS.md`.
- The only discovered HeroGenerator source has been preserved as a 250-file source-only snapshot with per-file SHA-256 hashes and no high-confidence secret findings.
- The archived chat's dirty profile-pipeline worktree has been preserved as an 84-file state snapshot; no old authority file was promoted over the current `pipeline/` records.
- `HMOS_REPOSITORY` is the selected canonical Git target because its `main` shares history with cached `origin/main` and is at cached ahead/behind `0/0`.
- A dedicated local worktree `HMOS_STABILIZATION` now exists on `codex/stabilization-20260809`, descended from canonical commit `5aab0c9`; stabilization commits remain local and no network push was performed.
- Its `.gitignore` now protects secrets, local generator overlays, controlled inputs and generated outputs. A reviewed 365-file import matches the evidence workspace byte-for-byte and remains local.
- Its `.gitattributes` keeps all rescue evidence byte-exact even with Windows `core.autocrlf=true`, preserving future manifest verification.
- A separate canonical active-development HeroGenerator source now exists under `generator/`; the immutable rescue remains untouched. The old external candidate is superseded evidence only.
- Generator execution is fail-closed during stabilization. Only no-write configuration validation is permitted; Preview, Release, OCR, upload, preflight output, and mass generation are blocked before local configuration is read or directories are created.
- The generator config loader is standard-library-only and fail-closed: CLI overrides named environment variables, examples are never selected automatically, local overlays can change only operational paths, destructive/runtime paths and filenames are contained, repository artifacts cannot escape `repository_root`, and non-empty legacy `size_variant_sources` are blocked.
- Corporate Registry data is limited to Product/Passport/SKU linkage and verification; it cannot supply or override size or seller-article authority. Same-size conflicting exact identities fail closed.
- Standalone approval editors route state through an ignored runtime root and reject absolute or traversing output paths; all editor mutation, refresh, cleanup, and server entry points are locked during stabilization.
- Synthetic tests cover config precedence, redacted CLI errors/metadata, product schema, exact identity, containment, approval state routing, current-authority enforcement, source syntax, and byte-exact rescue preservation without rendering or real product data.
- Exact seller-article identity in `pipeline/profile_size_wb_binding_applier_v1.py` now preserves leading/trailing characters and keeps Cyrillic `х`, Latin `x`, and `×` distinct. Regression tests use synthetic identifiers only.
- The archived profile preflight syntax and retired 1 GB gate were repaired only in a clearly quarantined `legacy-15x11` development copy. Low/unavailable memory is telemetry, not a blocker; the copy remains incompatible with current `240 / 10+1 / six-size` authority.

## What is not production-ready

- The active generator source is in Git, but reviewed `config.base.json` and `project.base.json` do not yet exist. Synthetic examples are intentionally non-production and cannot be selected automatically.
- The controlled bundled Python lacks OpenCV, so renderer import/smoke remains explicitly `SKIPPED_MISSING_CV2`; no dependency installation was authorized or attempted.
- No confirmed `project_output_release` exists. Product Readiness in the inspected preview is blocked.
- The final gated per-SKU assembler proving the exact `10 shared + 1 correct size` composition is missing.
- The profile/WB binding adapter has not produced active `generator_profiles` in this workspace.
- The external binding adapter and the old live generator configuration still contain machine-specific paths; one old path uses `HMOS_RAW HMOS SORTED` instead of the actual `HMOS_RAW HMOS_SORTED`.
- The binding applier still contains machine-specific registry/generator paths. Workspace mutation is now locked; only `--validate-only` may build and report a no-write plan until local locators, all-profile prevalidation, and transactional writes exist.
- Legacy Batch 58/60 adapter code remains historical implementation material, but current configuration must keep `size_variant_sources: []` and cannot activate it.
- Square and horizontal rules exist, but the current 15-artwork matrix contains no square or horizontal records, so those batch paths are not yet proven.
- Source-vault execution is not proven. The current vault folder contains the builder script, not a verified completed vault.
- The current workspace and remote Git histories are not safe to reconcile with bulk pull/reset/add/clean operations.
- Existing `HMOS_REPOSITORY` worktrees contain local modifications and untracked files, so stabilization must use a new clean worktree rather than either existing working directory.
- `tools/verify_full_face_source_wrap.py` is absent from the active external candidate, but an exact source candidate was recovered from an older backup: its size and timestamp match the active Python 3.12 bytecode header. It remains non-active until review and test.
- All three rescued profile asset packs remain quarantined: validation found stale pack hashes/statuses and one cross-profile asset reuse without explicit approval.

## Immediate stabilization priority

1. Review and promote complete deterministic `config.base.json` and `project.base.json` with relative paths and `size_variant_sources: []`; do not copy live configs wholesale.
2. Remove binding-applier machine paths through explicit local source/generator locators, then add all-profile prevalidation and transactional apply before unlocking writes.
3. Connect exact upload-Excel/WB binding and route physical format from that accepted binding, never from source-image aspect ratio.
4. Prove continuous source-bleed/full-face wrapping and block legacy invented, mirrored, stretched, extrapolated, or flat edge modes.
5. Implement and test the per-SKU `10+1` assembler and manifest.
6. After those authorities are accepted and a controlled OpenCV runtime exists, unlock one synthetic no-render fixture first, then prove one artwork, five, and all fifteen in separate reviewed steps.

No publication, Git push, mass regeneration, WB upload, deletion, or archive-folder cleanup is authorized by this document.
