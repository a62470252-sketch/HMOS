# Decision: cumulative selective-integration gate v2

Date: 2026-08-10<br>
Completed: 2026-08-11<br>
Status: `ACCEPTED_CONTRACT` under
`2026-08-09-delegated-stabilization-autonomy.md`<br>
Implementation state: `CANDIDATE / INDEPENDENT_REVIEW_PASSED / PAYLOAD_INTEGRATED`<br>
Canonical integration: `COMPLETE_LOCAL_NO_PUSH`<br>
Release effect: none; Release remains `BLOCKED`

## Decision

The Phase 19 v2 contract governed the latest cumulative handoff for canonical
integration. Its corrected v2r1 package extends the accepted Phase 17 no-write
gate contract through stabilization Phase 18 and supersedes the Phase 17
package only as the preferred byte payload. The older package remains
historical verification evidence.

The integrated v2r1 payload remained pinned to the clean canonical branch and
pre-integration commit and contained exactly the reviewed union of Phase 5–18
changes: 68 files, 47 additions, 21 modifications, no deletions, and 1,192,580
bytes. Its deterministic record aggregate is
`d795d9ce77ca30c576321b63708b3d6557ec5464c9f3e9f229e9fed04fba2303`;
its ordered-path aggregate is
`8d83473540f75b265a25aa108fbb968fa86b0c723be051578b3704d9ead919cd`.

All Phase 17 safety requirements remain mandatory: exact repo-relative paths,
prior canonical hashes or absence, resulting byte counts and hashes, ordinal
record aggregation, clean Git identity, path-alias rejection, aggregate-only
output, and no mutation mode.

## Use boundary

The v2r1 package does not include its own Phase 19 decision or report because
self-including hash evidence would be circular. Those two records remain outside
the payload and are handled as a later reviewed continuity-only update.

The corrected package is retained at
`.codex_work/phase19-selective-integration-v2r1-20260811/`. Independent
read-only review passed. The writable integration session copied only the 68
pinned paths, staged them explicitly, passed the complete safety gate and
cumulative tests, inspected the staged delta, and committed atomically as
`4198196f0c54cf42827e7075eed98650c9a76d9e`, with parent
`38f7601dd4563154b632ca5b2651653e043f6006`. The canonical worktree was clean
after commit. No push, data/source access, profile apply, renderer, OCR, WB
action, publication, or Release occurred.

The package itself remains candidate no-write integration evidence and has no
apply mode. Completion of its exact local integration does not unlock any later
production action.

## Supersession

This decision supersedes only the Phase 17 package as the latest cumulative
handoff candidate. It does not supersede the Phase 17 gate architecture, any
accepted project/data/geometry/visual/security decision, or the canonical
project-memory chain.
