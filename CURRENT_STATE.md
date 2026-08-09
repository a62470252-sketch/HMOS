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
- A clean local worktree `HMOS_STABILIZATION` now exists on `codex/stabilization-20260809` at base commit `5aab0c9`; no network push was performed.
- Its `.gitignore` now protects secrets, local generator overlays, controlled inputs and generated outputs. A reviewed 365-file import matches the evidence workspace byte-for-byte and remains local.
- Its `.gitattributes` keeps all rescue evidence byte-exact even with Windows `core.autocrlf=true`, preserving future manifest verification.

## What is not production-ready

- The active generator runtime remains outside Git. Its source is now rescued, but the snapshot has not yet been imported and tested in the canonical repository.
- No confirmed `project_output_release` exists. Product Readiness in the inspected preview is blocked.
- The final gated per-SKU assembler proving the exact `10 shared + 1 correct size` composition is missing.
- The profile/WB binding adapter has not produced active `generator_profiles` in this workspace.
- The adapter and generator configuration contain external absolute paths; one path uses `HMOS_RAW HMOS SORTED` instead of the actual `HMOS_RAW HMOS_SORTED`.
- The generator runtime still references older Batch 58/60 size sources in places. They must not override the accepted upload-Excel authority.
- Square and horizontal rules exist, but the current 15-artwork matrix contains no square or horizontal records, so those batch paths are not yet proven.
- Source-vault execution is not proven. The current vault folder contains the builder script, not a verified completed vault.
- The current workspace and remote Git histories are not safe to reconcile with bulk pull/reset/add/clean operations.
- Existing `HMOS_REPOSITORY` worktrees contain local modifications and untracked files, so stabilization must use a new clean worktree rather than either existing working directory.
- `tools/verify_full_face_source_wrap.py` is absent from the active external candidate, but an exact source candidate was recovered from an older backup: its size and timestamp match the active Python 3.12 bytecode header. It remains non-active until review and test.

## Immediate stabilization priority

1. Make generator paths configurable and reproducible through safe examples plus an ignored local overlay.
2. Repair the preflight candidate syntax in active development code, leaving the evidence snapshot immutable, and add a regression test.
3. Implement and test the per-SKU `10+1` assembler and manifest.
4. Prove the sequence on one artwork, then five, then all fifteen.

No publication, Git push, mass regeneration, WB upload, deletion, or archive-folder cleanup is authorized by this document.
