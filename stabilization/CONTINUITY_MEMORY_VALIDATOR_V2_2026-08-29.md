# Continuity-memory validator v2 — compatibility correction

Date: 2026-08-29
Status: `INDEPENDENT_REVIEW_PASSED / RELEASE_BLOCKED`
Release: `BLOCKED`

## Scope

This change corrects only the read-only continuity-memory validation surface.
It creates no second manifest, registry, or memory file and does not touch
Approved Registry, Product Data, Excel sources, photobank contents, generator,
render, Preview, WB, Release, publication, network, commit, or push.

## Historical baseline

- The current branch began clean on the requested stabilization branch.
- Historical v1 returned `CM004_DECISION_INDEX_INVALID` on the current memory.
- `stabilization/verify_continuity_memory_v1.py` remains byte-exact at SHA-256
  `8f36eb6059fc68464bf8d23e74a91ad62f1892e5a5be0518d80bb9ec5e7c6830`.
- The decision index contained `109` accepted records before this correction was
  durably recorded.
- The four owner-authorized documents contained exactly six personal
  absolute-path occurrences. Their values are intentionally not reproduced
  here.

## Implemented result

- V2 accepts exactly the six owner-approved statuses and rejects `DRAFT` or any
  unknown token.
- English and Russian status labels, quoted and unquoted tokens, and only the
  explanation suffixes already present in accepted records are supported.
- Every decision still requires exact single indexing, a valid dated filename,
  an H1 heading, a matching date, and one allowed status. No literal
  `# Decision:` prefix or H2 is required.
- All prior fail-closed document, security, report-index, reading-order,
  lifecycle/Release, and authority-fact checks remain active.
- The six authorized path occurrences now use `<USERPROFILE>`; the active
  validator security surface contains zero personal absolute-path occurrences.
- The durable v2 decision is indexed in the existing decision index, bringing
  the final checked decision count to `110` without a parallel registry.

## Verification

- V2 on the pre-decision `109`-record memory: `PASS_NO_WRITE`.
- V2 on the final `110`-record memory: `PASS_NO_WRITE`; reports `25/25`, latest
  Phase `28`, mutation false, Release false.
- Focused v2 tests: `16/16 PASS`.
- Historical-v1 tests: `12/12 PASS`, including expected current-memory `CM004`.
- Combined historical-v1 plus current-v2 tests: `28/28 PASS`.
- Python AST parsing: `4/4 PASS`; the v2 no-write/security surface test passes.
- Changed-file hygiene: `13/13` valid UTF-8 with no NUL, missing final newline,
  or trailing whitespace.
- Tracked `git diff --check` and equivalent no-index checks for all four new
  files report no whitespace errors.
- No historical-decision H1, status, or business fact was normalized. The only
  old-decision edits were four of the six authorized path-token replacements
  required by the machine-path check.

## Remaining boundary

Independent review passed with `P0/P1/P2 = 0/0/0`. The change is ready for the
exact main-task integration commit and private branch push. Release remains
blocked.
