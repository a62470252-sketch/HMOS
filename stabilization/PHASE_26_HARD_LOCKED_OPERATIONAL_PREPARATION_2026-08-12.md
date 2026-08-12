# Phase 26 — hard-locked operational-contract preparation

Date: 2026-08-12<br>
Result: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`<br>
Authority: `ACCEPTED` under delegated stabilization authority<br>
Phase 25 execution state: `AUTHORIZED_NOT_YET_EXECUTED`<br>
Lifecycle: `STABILIZATION`<br>
Release: `BLOCKED`

## Scope completed

Phase 26 R3 provides a small reviewable contract layer for a future operational
Windows AppContainer backend. It is derived only from clean canonical Phase 25
commit `d508e83fcd368a9c4f566a2ab3ad80854d08e359`. It is not the operational
backend and contains no execution unlock.

The reviewed runtime surface is limited to pure raw-ZIP observation, strict
aggregate evidence schemas, proposed resource-policy records, declarative
cleanup/WAL prerequisites, inert validation of exact Phase 25 worker source
bytes, fixed-fail operational shells, and Windows x64 ABI declarations that
load no DLL.

## R1/R2 supersession and pending R3 correction

Immutable R1 was reviewed as preparation evidence and rejected for integration
with `P0/P1/P2 = 0/0/3`. It accepted the root ZIP aliases `.` and `./`, allowed
a hostile comparison callback through the `cap_exact` field, and did not
describe its freeze marker sufficiently for independent reproduction. R1 is
superseded noncanonical evidence only; none of its claimed status or review
result is carried forward as R2 proof.

R2 rejected both aliases before path normalization, exact-type-checked caller
fields before comparison or truth evaluation, and specified a domain-separated
canonical content-marker serialization. Its isolated independent gate returned
`APPROVE_PREPARATION_ONLY`, `P0/P1/P2 = 0/0/0`. A later canonical-integration
pre-audit nevertheless superseded R2 for four integration blockers: isolated-
root metadata was required by the freeze-marker test; adversarial AST discovery
scanned unrelated malformed rescue/binary material across the whole canonical
tree; the worker-lock canonical root was wrong after integration; and
`AGENTS.md` retained stale R1/noncanonical instructions.

## Frozen R3 evidence and current R4 identity

- package files / bytes: `19` / `77137`;
- marker-bound content files / bytes: `17` / `73854`;
- focused tests: `46/46 PASS`;
- Python AST parsing: `15/15 PASS`;
- content marker SHA-256:
  `ce914aac4170187756c649f3edeb233ffdab4502177b19ba0c86adb1d2ca43ab`;
- `MANIFEST.sha256` SHA-256:
  `52974ceffde94aeff424af84f017b51052b62c1cbab1f1448e2d3fe3dd6720f7`;
- `FREEZE.json` SHA-256:
  `2e78f53e4f020cb715f55886af4750b70f901c4dd2bf3476ff33af32255a4bfc`;
- R2/R3 content relation: `12` R2 files byte-identical and `5` integration-
  adapted files;
- independent R3 verdict: `PASS`, `P0/P1/P2 = 0/0/0`;
- canonical-layout simulation: `17/17` uniquely mapped, zero collision or
  pre-existing target;
- post-integration canonical suites: generator `370/370`, pipeline `77/77`,
  stabilization `19/19`, total `466/466` tests;
- official continuity validator: `PASS_NO_WRITE`.

A staged diff-check then found one nonsemantic extra final LF in R3
`native_backend.py`. R3 is superseded solely for that EOF-hygiene defect. R4
removes exactly the final LF: the file is `1958` bytes with SHA-256
`f59a202...`; the other `16/17` payload files remain unchanged. R4 is the
preparation identity integrated by this atomic commit. Immutable R4 contains
`17` marker-bound files / `73853` bytes; content marker `9fc...`, manifest
`8905...`, freeze record `d23e...`; focused tests passed `46/46`, AST parsing
passed `15/15`, independent review passed `P0/P1/P2 = 0/0/0`, and staged code
mapping is exact `17/17`. Fresh R4 canonical suites pass generator `370/370`,
pipeline `77/77`, and stabilization `19/19`, for `466/466` total. The current
official continuity validator returns `PASS_NO_WRITE`.

These facts come from the immutable R3 freeze and independent gate. Review also
confirmed that all three R1 findings remain closed, all four R2 integration
blockers are closed, and the ten runtime Python files are byte-identical to the
clean reviewed R2 runtime semantics.

R3 remains immutable preparation-only evidence; R4 is integrated locally by
this atomic commit without push. This is not operational readiness, not permission
for native/network/filesystem/profile/ACL/process/extraction actions, and not
permission for private input, image/decode/QA/OCR/WB/publication/push/Release.

## Hard locks and unresolved facts

The current status is exactly
`PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`. All native, network,
filesystem-mutation, profile, ACL, process, archive-extraction, worker,
decoder, and real/private-input flags remain false.

The following evidence remains explicitly unresolved:

- `CPYTHON_SPDX_SHA256 = UNSET`;
- `CPYTHON_ARCHIVE_TOPOLOGY_SHA256 = UNSET`;
- `NUMPY_ARCHIVE_TOPOLOGY_SHA256 = UNSET`;
- `OPENCV_ARCHIVE_TOPOLOGY_SHA256 = UNSET`;
- measured and accepted per-case limits: `PENDING_PHASE27`;
- external supervisor and crash-consistent WAL: `PENDING_PHASE27`;
- operational backend and synthetic execution evidence: `PENDING_PHASE27`.

Phase 25 retains `OFFICIAL_PINS_VERIFIED` and
`AUTHORIZED_NOT_YET_EXECUTED`. Phase 26 does not change either statement.

## Phase 27 gate

A later Phase 27 must independently implement and review:

1. a separate supervisor process that owns the Job Object lifetime;
2. a pre-mutation durable WAL, deterministic restart recovery, retry ownership,
   and proof of no residual state;
3. exact observed and independently accepted archive topologies and CPython
   SPDX sidecar digest;
4. measured runtime baselines and accepted case-specific limits;
5. native acquisition, held-handle extraction/tree trust, ACL/profile/process
   controls, fixed workers, cleanup, module/native-DLL closure, and a causal
   parent-owned loopback listener;
6. a new immutable package and explicit operational unlock.

Only after those prerequisites pass may the separately authorized synthetic
Phase 25 operation be considered for execution. Passing Phase 26 does not
preapprove Phase 27.

## No-action ledger

No DLL/native API was loaded. No network request, download, archive extraction,
tree construction, profile/SID action, ACL or loopback action, Job/process
creation, worker materialization or execution, NumPy/OpenCV import, synthetic
native test, real/private source access, image decode, transform, render,
encode, OCR, package emission, WB action, publication, push, or Release action
occurred in Phase 26.

R1/R2/R3 test results are mocked/pure contract evidence, not AppContainer or
native containment proof. A later
real/private decode still requires the separately
worded exact one-shot direct user permission after all synthetic evidence is
complete and reviewed.
