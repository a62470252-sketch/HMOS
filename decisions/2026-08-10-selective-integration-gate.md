# Decision: one-time selective-integration gate

Date: 2026-08-10<br>
Status: `ACCEPTED_CONTRACT` under
`2026-08-09-delegated-stabilization-autonomy.md`<br>
Implementation state: `CANDIDATE / INDEPENDENT_REVIEW_PENDING`<br>
Release effect: none; Release remains `BLOCKED`

## Decision

Pending stabilization changes must not be recovered through a recursive copy,
`git add .`, or manual selection from several phase directories. They are bound
instead into one local, one-time, no-write integration package.

The accepted gate contract is:

1. Pin the exact canonical branch and clean commit that existed before the
   pending changes.
2. Preserve only the exact union of reviewed candidate deltas. Every record
   binds operation, repo-relative path, prior canonical SHA-256 or absence,
   resulting byte count, and resulting SHA-256 in ordinal path order.
3. Reject dirty Git state, another branch or commit, extra/missing/changed
   payload files, path traversal, Windows aliases, case collisions, and a
   changed canonical base.
4. The verifier is standard-library and read-only. It may call local Git only
   for root, branch, commit, and status inspection. It must not copy, write,
   stage, commit, push, fetch, render, read real product/source data, or expose
   paths and file hashes in CLI output.
5. A passing result proves only that the prepared bytes still match the pinned
   pre-integration state. It does not authorize mutation. A later integration
   must copy only the payload paths, stage them explicitly, run the full staged
   safety gate and tests, inspect the staged diff, and commit atomically.
6. The package and gate are integration evidence only. They are not a second
   continuity manifest, registry, product-data authority, Release package, or
   replacement for `START_HERE.md`, `CURRENT_STATE.md`, `DATA_SOURCES.md`, or
   the accepted decisions.

## Current pinned package

The current candidate is relative to canonical branch
`codex/stabilization-20260809` at commit
`38f7601dd4563154b632ca5b2651653e043f6006`. It contains 62 payload files:
41 additions and 21 modifications from pending stabilization Phases 5–16.

The candidate remains subject to an independent implementation review before
canonical integration. Passing its own adversarial tests is necessary but does
not waive that review.

## Supersession

This decision replaces ad-hoc future transfer of the Phase 5–16 isolated
candidates with one deterministic gate. It does not supersede any project,
product, geometry, media, source, security, visual-QA, or Release authority and
does not grant canonical write permission.
