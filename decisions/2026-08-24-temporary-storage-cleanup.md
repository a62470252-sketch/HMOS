# Decision: Clean temporary storage without touching project or chat data

Date: 2026-08-24

Status: `USER_CONFIRMED_COMPLETED`

## Scope

The owner authorized cleanup of the contents of these exact temporary roots:

- `<USERPROFILE>/AppData/Local/Temp`;
- `<USERPROFILE>/.codex/.tmp`;
- `<USERPROFILE>/.codex/.sandbox-bin`.

The root directories themselves were preserved. Reparse points, locked files,
and failed deletions were required to remain. Codex `sessions`,
`archived_sessions`, project files, source artworks, and the active photobank
were outside scope.

## Result

The first execution deleted temporary files but its report failed while
calculating the size of an already empty folder. The corrected continuation
completed successfully. Therefore an exact cumulative deleted-byte count is not
claimed. The pre-cleanup folder survey was approximately `867 MiB`; the exact
post-cleanup remainder is `19,593,366` bytes (`18.68 MiB`) across `12` locked
files. The observed cleanup is therefore approximately `0.83 GiB`.

The continuation receipt is
`pipeline/temporary_storage_cleanup_20260824_v1.json`. No source, Registry,
Product Data, Preview, render, WB, Release, publication, push, active chat, or
archived chat file was changed by this cleanup.

The separate rejected-runtime-raster cleanup did not run. Those files are
OneDrive-backed, so local deletion may propagate to cloud storage and requires
a later explicit acknowledgement of that consequence.
