# Decision: Keep an offline backup before legacy-workspace quarantine

Date: 2026-08-25

Status: `USER_CONFIRMED`

Implementation state: `OFFLINE_BACKUP_COMPLETED_QUARANTINE_RENAME_BLOCKED`

## Owner instruction

After reviewing the preservation result, the owner instructed the safe plan to
be carried out without deleting the old workspace. The plan requires a second
copy outside OneDrive before an reversible quarantine rename.

## Completed scope

- The tracked preservation and relocation evidence was committed and pushed to
  the private `a62470252-sketch/HMOS` repository on branch
  `codex/stabilization-20260809` at commit `eeb5235`.
- The untracked local source-stage configuration was excluded from that commit.
- A second package was copied outside OneDrive to
  `<USERPROFILE>/HOLSTORY_OFFLINE_BACKUP/2026-08-25/legacy_workspace_retirement_preservation_v1`.
- All `4,217` unique files (`1,019,482,117` bytes) in the offline copy were
  reopened and verified against their recorded SHA-256 values.
- All five package control files matched their pinned SHA-256 values, and the
  Git bundle passed verification as a complete history containing all three
  preserved branch heads.
- The complete offline package contains `4,222` files / `1,104,833,052` bytes.

The exact operational receipt is
`pipeline/legacy_workspace_offline_backup_receipt_20260825_v1.json`.

## Quarantine rename result

The exact old root was prepared for an in-place rename to an explicitly marked
`OLD_RETIRED_2026-08-25_DO_NOT_USE` name. Windows refused the rename because a
process currently holds the old directory open. The operation stopped without
a partial rename:

- the old path still exists;
- all `33,919` files / `6,947,515,583` bytes remain there;
- the proposed target path does not exist;
- no file was moved or deleted.

The directory must not be forcibly unlocked by terminating unknown processes.
A later task should be opened from `HMOS_STABILIZATION`, with Explorer windows,
terminals and tasks that use the old root closed, before retrying the same
reversible rename.

## Important limitation

The offline copy is outside OneDrive but remains on the same physical `C:`
disk. It protects against accidental OneDrive deletion or synchronization, but
it is not a substitute for an external-disk backup. When an external disk is
available, copy and verify this package there before permanent deletion.

## Still prohibited

- deleting or force-moving the old workspace;
- force-closing unknown processes to obtain the rename;
- deleting either preservation package;
- changing Registry, Product Data, artwork sources or the active photobank;
- Preview, render, WB, Release, publication or unrelated network upload.

This decision supplements, and does not replace,
`2026-08-25-legacy-workspace-preservation-without-deletion.md`.
