# Decision: read-only continuity-memory validator

Date: 2026-08-10<br>
Status: `ACCEPTED_CONTRACT` under
`2026-08-09-delegated-stabilization-autonomy.md`<br>
Implementation state: `CANDIDATE / INDEPENDENT_REVIEW_PENDING`<br>
Release effect: none; Release remains `BLOCKED`

## Decision

Durable project memory must be mechanically checked before a new task relies on
it. The accepted validator contract is read-only and validates the existing
memory system rather than creating another manifest or registry.

The validator must:

1. Require `AGENTS.md`, `START_HERE.md`, `CURRENT_STATE.md`, `DATA_SOURCES.md`,
   `CHANGELOG.md`, and `decisions/README.md` as regular contained UTF-8 files.
2. Prove that the decision index covers every direct decision record exactly
   once, that every record has a dated decision filename and an allowed
   `USER_CONFIRMED`, `ACCEPTED`, or `ACCEPTED_CONTRACT` state, and that an
   accepted contract with pending implementation says so explicitly.
3. Prove that `stabilization/README.md` references every Phase report exactly
   once and that its declared phase equals the highest report endpoint.
4. Preserve the required reading order, mandatory security/continuity headings,
   current `STABILIZATION / BLOCKED` state, and the accepted current-scope facts
   `15 / 90 / 240 / 14 / 76 / 10+1` without treating the validator as their
   authority.
5. Reject invalid UTF-8, NUL content, missing final newlines, trailing
   whitespace, machine-user paths, and high-confidence secret signatures in the
   active control documents and decisions. Diagnostics contain fixed codes
   only; no document content or path is emitted.
6. Import no renderer, image, network, Git, browser, OCR, WB, or mutation code
   and provide no write, repair, copy, stage, commit, push, or Release mode.

## Scope boundary

The validator detects continuity drift; it does not decide which business fact
is true, supersede an accepted decision, repair a conflict, read real product or
source data, or authorize a later phase. A detected conflict remains a blocker
for human or explicitly delegated resolution under the existing precedence
rules.

The implementation remains a candidate until independent review. Its passing
self-tests do not authorize canonical integration or weaken the Phase 17 gate.

## Supersession

This decision replaces informal manual checking of the active memory index with
a deterministic additional check. It does not replace the memory documents,
the continuity manifest, accepted decisions, or any data/security/Release
authority.
