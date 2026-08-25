# Decision: Complete the legacy-workspace quarantine rename without deletion

Date: 2026-08-25

Status: `USER_CONFIRMED`

Implementation state: `COMPLETED_VERIFIED_NO_DELETION`

## Owner instruction

The owner authorized completion of the previously approved safe retirement
plan for the legacy
`<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS_SORTED` workspace. The exact
operation remained limited to a reversible atomic sibling-directory rename.
Deletion, force-closing processes and per-file movement remained prohibited.

## Completed result

- Immediately before the operation, the private
  `a62470252-sketch/HMOS` branch `codex/stabilization-20260809` was confirmed
  locally and at origin at
  `e153017742f687e5fc09487e7ccad596cb76998a` with ahead/behind `0/0`.
- Both independently verified preservation packages existed before the rename.
  Each contained `4,222` files / `1,104,833,052` bytes; all `4,217` unique
  files and five control-file SHA-256 values passed, and each Git bundle
  verified as a complete three-head history.
- After the blocking Codex/ChatGPT handles were released normally, Windows
  completed one in-place rename to the exact sibling target
  `<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS_SORTED__OLD_RETIRED_2026-08-25_DO_NOT_USE`.
  The former path is absent and the target is present.
- Post-rename reconciliation found `33,928` files / `6,992,872,744` bytes.
  Every one of the `33,919` files / `6,947,515,583` bytes in the prior receipt
  baseline remains accounted for: the Git segment is unchanged, all `17,232`
  expected non-Git paths are present, and no expected length differs. The
  entire delta is nine files / `45,357,161` bytes whose filesystem timestamps
  fall after the prior receipt and before the completed rename. The rename did
  not create, remove or rewrite those files.
- The OneDrive preservation package and the same-`C:` offline package remain
  present at their exact verified aggregate counts. `HMOS_STABILIZATION` and
  `HMOS_REPOSITORY` remain accessible functional Git worktrees/checkouts.
- No process was forcibly closed, no file was moved individually, and no file
  or directory was deleted.

Exact tracked evidence is
`pipeline/legacy_workspace_quarantine_rename_receipt_20260825_v1.json`.

## Historical evidence preserved

This decision supplements
`2026-08-25-legacy-workspace-offline-backup-and-quarantine.md`. It does not
rewrite that decision or either earlier receipt. Their blocked-attempt and
preservation results remain exact historical evidence with their original
SHA-256 bindings.

## Continuing limits

- The offline package is outside OneDrive but remains on the same physical
  `C:` disk. It is not an external-disk backup.
- The retired target is quarantine evidence and must not become an active HMOS
  workspace.
- Permanent deletion of the target or either preservation package remains
  prohibited until a later direct owner decision and a separately verified
  external-disk copy.
- Registry, Product Data, source artworks, the active photobank, Preview,
  render, fast workers, WB, Release and publication remain outside this
  decision.
