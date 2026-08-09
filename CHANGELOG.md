# Project memory changelog

## 2026-08-09

- Added persistent secret-safety and project-continuity rules in `AGENTS.md`.
- Added `START_HERE.md`, `CURRENT_STATE.md`, and `DATA_SOURCES.md`.
- Extracted accepted decisions from the old Group Profile / 15-card-sets chat into versioned decision records.
- Added short passports for the three confirmed Group Profiles.
- Recorded superseded and unconfirmed chat material so it is not revived as an active rule.
- Archived the old Codex chat `HOLSTORY — Group Profile System и 15 комплектов` after its durable decisions were extracted and verified.
- Audited both local Git roots. The mixed workspace has unrelated local/remote histories; `HMOS_REPOSITORY` was selected as the canonical target based on its common cached remote history.
- Created a 250-file, 95.7 MiB source-only HeroGenerator rescue with per-file SHA-256 manifest; excluded live configs, inputs, approvals, caches, debug and generated outputs.
- Preserved 84 uncommitted files from the archived chat's profile-pipeline worktree with Git state and SHA-256 provenance.
- Recorded that the three old worktree pipeline authorities differ from the current `pipeline/` authorities and must remain evidence only.
- Recovered `verify_full_face_source_wrap.py` from a backup; its source size/timestamp match the active `.pyc` header, and it remains a non-active candidate pending test.
- Created clean local worktree `HMOS_STABILIZATION` on branch `codex/stabilization-20260809` from canonical commit `5aab0c9`; no fetch, stage, commit, or push was performed.
- Hardened `.gitignore` in the clean worktree, then selectively imported 365 reviewed memory, authority, and rescue files; all source/target SHA-256 hashes matched and nothing was pushed.
- Added `.gitattributes` so rescue evidence is never line-ending-normalized and its recorded hashes remain reproducible across future checkouts.
- Passed the reproducible staged security gate: 368 files, zero secret signatures, zero live-config paths, zero JSON errors, zero rescue-blob mismatches, zero active diff-check errors, and no file over 100 MiB; captured the baseline in a local commit without push.
- Removed two incomplete rescue directories created by Windows path-length failures; both contained only task-created copies without manifests, and all source files remained untouched.
- No generator run, WB upload, Git stage/commit/push, source-data modification, or destructive cleanup was performed.
