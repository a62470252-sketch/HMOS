# START HERE — HMOS / HOLSTORY

Updated: 2026-08-09<br>
Status: active project entry point

## Purpose

HMOS/HOLSTORY is a controlled production system for marketplace product cards. It connects approved product truth, visual rules, the HeroGenerator, QA, human approval, and per-SKU release packages for Wildberries.

The current production objective is not merely to create attractive images. It is to reproducibly turn an artwork plus verified product data into a checked package that is bound to the exact seller article, physical size, WB article, and barcode.

## Required reading order

1. `AGENTS.md` — security and working rules.
2. `CURRENT_STATE.md` — what works, what is blocked, and the next safe step.
3. `DATA_SOURCES.md` — which source may supply each type of product data.
4. `decisions/README.md` and the accepted decision records relevant to the task.
5. The existing HMOS continuity manifest for broader project knowledge:
   `HOLSTORY_AI_KNOWLEDGE/00_PROJECT_CONTROL/HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md`

The 2026-08-09 `USER_CONFIRMED` records in `pipeline/` are later authorities for the mass-card-generator scope. They do not silently replace unrelated Approved HMOS knowledge.

## Active component map

- Stabilization control and current decisions: this workspace, especially `pipeline/`, `decisions/`, `stabilization/`, and these root memory files.
- Selected canonical Git target and broader HMOS knowledge: the local
  `HMOS_REPOSITORY` checkout. Existing legacy worktrees are not clean; use the
  reviewed stabilization worktree for controlled changes.
- Clean reviewed migration worktree: the local `HMOS_STABILIZATION` checkout,
  branch `codex/stabilization-20260809`; local only until explicit review and
  push approval.
- Canonical active-development generator source: `generator/`. Execution is
  fail-closed and limited to no-write configuration validation. The exact
  upload-Excel/WB binding-to-format handoff is implemented in that no-write
  boundary; exact-cm geometry, continuous source-wrap, controlled OpenCV, and a
  separate reviewed execution unlock are still required.
- Reviewed base configuration and its boundary: `generator/runtime/config.base.json`,
  `generator/runtime/project.base.json`, and `generator/config/BASE_CONFIG_REVIEW.md`.
  These files are safe validation inputs, not Release approval.
- Local-path binding contract and no-write all-profile planner:
  `pipeline/PROFILE_BINDING_LOCATOR.md` and
  `pipeline/profile_size_wb_binding_applier_v1.py`. Real locators remain local
  and untracked; binding mutation remains locked.
- Binding-to-generator physical-format contract:
  `generator/runtime/data_authority.py`. A non-empty product catalog must carry
  the pinned accepted-matrix marker and numeric dimensions produced by the
  pipeline. Its immutable physical-format plan controls the scene key; source
  image ratio is telemetry only. Hero geometry and rendering remain locked.
- Exact per-SKU composition planner:
  `pipeline/exact_sku_10_plus_1_planner_v1.py`. It proves an in-memory plan only;
  package copying and manifest emission remain locked.
- The former external `HeroGenerator_v0.6.1_candidate` path is superseded local
  evidence only. New tasks must not execute, edit, or treat it as authority.
- Protected immutable source-only generator evidence:
  `stabilization/rescue/herogenerator-9.2.9-source/`.
- Protected archived-chat pipeline state: `stabilization/rescue/wt-pipeline-20260809/`.
- Generator provenance version is recorded in source and rescue manifests. Old
  `VERSION.json` and version launch notes remain evidence only and are not an
  execution or release authority.
- Raw/private inputs and WB exports: local sources governed by `DATA_SOURCES.md`; never publish or commit them automatically.

## Start-of-task rule

Before creating anything new, search for the same function, decision, layout, prompt, registry, or generator component. If an existing solution is found, report it and determine whether it is active, superseded, candidate, or archive material.

Do not run destructive Git commands, bulk staging, release generation, WB upload, or mass file moves while the project is in stabilization status.
