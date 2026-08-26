# Legacy workspace retirement and source-task archive

Date: 2026-08-26

Status: `USER_CONFIRMED`

Implementation state: `RETIREMENT_COMPLETE_QUARANTINED_SOURCE_TASK_ARCHIVED`

## Direct owner instruction

The owner instructed the project to finish the controlled retirement of the
old HMOS workspace, extract the important durable conclusions from the
separate task beginning `Заверши контролируемое выведение старой папки HMOS из
эксплуатации...` into the existing project-memory system, and archive only that
source task.

The source task is Codex thread
`01a0358c-7487-7693-8c64-fd57571a44c9`. The main coordination task is Codex
thread `01a0338b-a48c-7de1-8fc4-4d84b2f46ac1`; it remains active and must not
be archived under this decision. The main task collects relevant results from
other project tasks, analyses them, preserves durable conclusions in the
existing project-memory system, and may dispatch later work to separate tasks.

## Exact folder distinction

Two similarly named directories must not be confused:

- `<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS_SORTED__OLD_RETIRED_2026-08-25_DO_NOT_USE`
  is the retired legacy workspace with an underscore between `HMOS` and
  `SORTED`;
- `<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS SORTED` is a distinct
  retained raw/source workspace with a space and must not be deleted as the
  legacy quarantine target.

The active project worktree remains
`<USERPROFILE>/OneDrive/Документы/HMOS_STABILIZATION` on branch
`codex/stabilization-20260809`.

## Verification and final safe state

Read-only verification on 2026-08-26 found the exact quarantine target present
with `33,928` files / `6,992,872,744` bytes, matching the accepted quarantine
receipt. The original underscore workspace path remains absent. The retained
same-`C:` offline preservation package is present.

Only the workstation `C:` filesystem was available during this verification;
no separately verified external physical-disk copy was available. Therefore
permanent deletion was not performed. The controlled retirement is complete
at the safe state `QUARANTINED_DO_NOT_USE`, which preserves the earlier
external-disk prerequisite and deletion prohibition.

The important marketplace, photobank, grouping and visual conclusions already
collected by the main coordination task are recorded in
`decisions/2026-08-26-marketplace-visual-customer-voice-working-principles.md`.
The additional owner-confirmed brand spelling and accepted WB-template handling
lesson recovered from the source task are recorded in
`decisions/2026-08-26-holstory-brand-and-wb-template-handling.md`. Only the
source task was archived after these records and their index/changelog
references were verified. The main coordination task remains active.

## Continuing limits

- Do not reactivate the retired underscore workspace.
- Do not archive the main coordination task under this decision.
- Do not delete the quarantine target or either preservation package until an
  external physical-disk copy has been separately verified and the owner gives
  a later exact deletion instruction.
- Do not delete or rename the distinct space-named retained raw/source
  workspace under this decision.
- Do not change Registry, Product Data, source artworks or photobank files.
- No Preview, render, fast workers, WB, Release, publication, network upload or
  push is authorized.

This record supplements the 2026-08-25 preservation, offline-backup and
quarantine decisions. It does not rewrite their historical evidence or
supersede their permanent-deletion safeguards.
