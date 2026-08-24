# Decision: Preserve the old workspace before any deletion

Date: 2026-08-25

Status: `USER_CONFIRMED`

Implementation state: `COMPLETED_VERIFIED_NO_DELETION`

## Owner instruction

The owner authorized the controlled preservation stage for the old
`<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS_SORTED` workspace and explicitly
prohibited deletion at this stage.

## Completed scope

- Every non-Git file in the old root was compared against the active
  stabilization worktree, canonical repository checkout and retained raw
  workspace by byte length and SHA-256.
- All `4,217` unique non-Git files (`1,019,482,117` bytes) were copied into a
  new private preservation package under the retained raw workspace.
- Every copied file was hash-verified during copying and independently reopened
  and hash-verified again after completion.
- The `13,015` exact duplicates (`3,272,207,633` bytes) were recorded in a
  manifest only; none was deleted.
- A verified Git bundle preserved all three local branch heads from the old
  root repository, including the old `main` history absent from active Git and
  remote refs.
- A locator-only overlay now resolves the eleven required external evidence
  artifacts to retained, exact-hash copies without rewriting their approved
  content or authority.

Exact tracked evidence is
`pipeline/legacy_workspace_preservation_receipt_20260825_v1.json`. The private
package summary is bound there by SHA-256.

## Superseded scope

This decision closes the preservation and locator-rebinding blockers recorded
in `pipeline/legacy_workspace_retirement_audit_20260825_v1.json`. It does not
supersede the audit's evidence that the old root contains duplicates and Git
metadata, and it does not authorize deletion.

## Still prohibited

- deleting any file or directory from the old workspace;
- deleting the old workspace root from OneDrive;
- treating a local verified copy as proof that OneDrive cloud synchronization
  has completed;
- changing Registry, Product Data, source artworks or active photobank files;
- Preview, render, fast workers, WB, Release, publication, network upload or
  Git push.

Any deletion requires a later direct owner decision after cloud-sync status and
the exact deletion target are checked again.
