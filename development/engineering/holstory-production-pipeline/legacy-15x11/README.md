# Legacy 15×11 profile preflight candidate

Status: `QUARANTINED_ENGINEERING_CANDIDATE`<br>
Authority: `NONE`<br>
Execution: `BLOCKED`

This small active-development copy exists only to repair and test the archived
candidate's syntax and the user-confirmed removal of the former 1 GB hard
block. The immutable archived state remains under
`stabilization/rescue/wt-pipeline-20260809/` and was not edited.

This candidate is not compatible with the current accepted architecture. It
still models `15 × 11 = 165` slide work items and legacy 35×44 assumptions,
while the current authority requires 240 Media Masters, six sizes per artwork,
and exact per-SKU assembly of `10 shared + 1 size-specific` card. Do not copy it
to root `pipeline/`, do not execute it as a current preflight, and do not use it
for Release.

The only repaired behavior is:

- Python syntax is valid;
- available memory remains non-negative telemetry;
- the retired 1024 MB threshold is recorded for history only;
- low or unavailable memory never creates a generation blocker.

The rescued profile asset packs were not promoted. Validation found stale pack
hashes/statuses and unapproved cross-profile asset reuse, so they remain
evidence only.
