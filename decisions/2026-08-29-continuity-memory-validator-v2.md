# Decision: continuity-memory validator v2 compatibility correction

Date: 2026-08-29
Status: `USER_CONFIRMED_COMPLETED`

## Direct owner authorization

The owner explicitly authorized the proposed continuity-memory validator fix.
The authorization is limited to the existing stabilization worktree and does
not permit changes to business data, rendering, WB, Release, publication,
network activity, commit, or push.

## Decision

1. `stabilization/verify_continuity_memory_v1.py` remains byte-exact historical
   implementation evidence. Its `CM004_DECISION_INDEX_INVALID` result on the
   current memory is retained rather than repaired by rewriting old decisions.
2. `stabilization/verify_continuity_memory_v2.py` is the active read-only
   validator. It checks the existing decision and stabilization indexes without
   creating a second manifest, registry, or memory file.
3. The complete allowed decision-status vocabulary is exactly:
   `ACCEPTED`, `ACCEPTED_CONTRACT`, `USER_CONFIRMED`,
   `USER_CONFIRMED_ACTIVE`, `USER_CONFIRMED_COMPLETED`, and
   `ACCEPTED_EXECUTION_RESULT`. `DRAFT` and every unknown status fail closed.
4. English `Status:` and Russian `Статус:` are accepted with or without
   backticks, together with only the explanation suffixes already present in
   accepted records. Every decision still requires one indexed dated filename,
   one H1 heading, a matching date, and one allowed status. H1 wording is not
   restricted to `# Decision:`, and H2 is not required.
5. UTF-8, NUL, final-newline, trailing-whitespace, secret, machine-path,
   required-file, report-index, reading-order, lifecycle/Release, and key
   authority-fact checks remain fail closed. The validator exposes no write,
   repair, Git, renderer, network, browser, OCR, WB, or Release surface.
6. Exactly six personal absolute-path occurrences in the four authorized active
   documents are made portable with `<USERPROFILE>`; no other path or business
   statement is changed by that cleanup.

## Supersession boundary

V2 supersedes v1 only as the current executable continuity-memory check. It
does not supersede the Phase 18 contract, any accepted decision, the existing
continuity manifest, data authority, execution gate, or Release block.
