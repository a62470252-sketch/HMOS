# Nine-source use-authority rebind — 2026-08-22

Status: `USER_SOURCE_USE_AUTHORITY_ACCEPTED_CURRENT_R2`

The direct user decision
`decisions/2026-08-22-nine-source-use-authority-rebind.md` accepts source-use
authority for the exact nine new first-tier key/hash records in the immutable
rebind request. Together with the six unchanged records still covered by the
historical authority, the current path-free record
`pipeline/all_15_source_use_authority_v2.json` is ready for `15/15` exact R2
sources.

Missing C2PA/JUMBF manifests are not an independent source-use blocker. This
does not prove a digital signature, a C2PA/JUMBF certificate, or an externally
audited license chain. Technical signature verification remains `0/15`, the
external license-audit flag remains false, and point-of-use byte revalidation
remains required.

The exact frozen no-write validation passes for `15` Artworks / `240` routes
with source authority `15/15`. It reports `PASS_NO_DECODE_NO_RENDER`,
`real_sources_used=false`, `outputs_written=false`, and
`execution_unlocked=false`. Controlled stages remain `0/3` because Registry,
current-source visual QA, point-of-use revalidation, and execution authority
are still incomplete.

No new pixel decode, Preview, card render, fast worker, WB action, publication,
Release, commit, or push occurred. The next completion blocker is the
authorized corporate Registry Create result for one Product, one Product
Passport, and six exact SKU records.

Post-rebind verification passes `664/664` generator tests, `100/100` pipeline
tests, `19/19` stabilization tests, focused checks `24/24`, and the official
continuity validator returns `PASS_NO_WRITE`.
