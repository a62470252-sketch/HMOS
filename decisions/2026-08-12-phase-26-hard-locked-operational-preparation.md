# Decision: Phase 26 hard-locked operational-contract preparation

Date: 2026-08-12<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Implementation state: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`<br>
Lifecycle: `STABILIZATION`<br>
Release effect: none; Release remains `BLOCKED`

## Context

The directly user-authorized Phase 25 scope remains limited to a transient
zero-capability AppContainer, a separately located exact-pinned worker bundle,
one fixed pathless synthetic PNG decode, and seven synthetic negative-test
families. Its official publication pins are verified, but the bundle operation
remains `AUTHORIZED_NOT_YET_EXECUTED`.

Phase 25 R5 intentionally contained no operational WinDLL backend. Phase 26
therefore reviews only a smaller, fresh preparation contract derived from the
clean canonical Phase 25 commit
`d508e83fcd368a9c4f566a2ab3ad80854d08e359`. It does not execute the already
authorized synthetic operation.

## Accepted preparation boundary

1. The Phase 26 R3 payload status is exactly
   `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`. Its executable scope is
   restricted to pure parsing, validation, schema construction, fixed error
   handling, and Windows x64 ABI assertions that load no native library.
2. Every operational function for native binding, artifact acquisition,
   extraction or bundle construction, AppContainer profile handling, ACL
   handling, process control, and worker materialization fails with the fixed
   preparation-only error as its first executable statement. The sealed
   backend constructor and all methods remain locked even after an
   `object.__new__` bypass attempt.
3. The raw-ZIP component is a bounded, in-memory observation parser only. It
   cannot extract or build. Exact expected topologies for the three pinned
   archives remain `UNSET` pending observation and independent acceptance.
4. The official `15341`-byte CPython SPDX sidecar remains publication evidence
   only. Its locally observed SHA-256 remains `UNSET`; Phase 26 does not claim
   that it was acquired or verified locally.
5. Per-case memory, CPU, and wall values are
   `PROPOSED_UNACCEPTED_PHASE27_MEASUREMENT_REQUIRED`. They are not accepted
   resource limits and cannot be used to launch a process.
6. A separate external supervisor that owns the Job Object lifetime and a
   crash-consistent pre-mutation WAL with deterministic recovery remain
   mandatory Phase 27 prerequisites. A thread watchdog is not accepted.
7. Aggregate evidence schemas carry no local path, SID, handle, descriptor,
   source, product, or pixel value. Exact built-in type checks precede
   comparisons of caller-supplied fields so hostile comparison or truth-value
   callbacks cannot run.
8. The exact immutable Phase 25 worker source may be checked only as inert
   bytes against its committed size, SHA-256, and AST shape. Phase 26 does not
   copy, transform, materialize, import, or execute it and contains no
   operational or negative-test worker payload.

## Superseded R1/R2/R3 evidence and current R4 identity

The immutable Phase 26 R1 preparation package is rejected for integration and
is superseded evidence after independent review returned
`P0/P1/P2 = 0/0/3`. Its three P2 findings were:

- raw-ZIP root aliases `.` and `./` were accepted after path normalization;
- `ModuleEvidence.cap_exact` could dispatch a hostile comparison callback;
- the freeze content-marker algorithm was not self-described sufficiently for
  independent reproduction.

The immutable R2 package corrected the three R1 findings and its isolated gate
returned `APPROVE_PREPARATION_ONLY`, `P0/P1/P2 = 0/0/0`. A later canonical-
integration pre-audit superseded R2 after identifying four integration
blockers: the freeze-marker test required isolated-root metadata; adversarial
AST discovery scanned the whole canonical tree, including unrelated malformed
rescue/binary material; the worker-lock canonical root was wrong after
integration; and `AGENTS.md` retained stale R1/noncanonical instructions. R2
therefore remains historical preparation evidence and is not the Phase 26
integration identity.

R3 is frozen and independently approved. Its immutable identity is:

- total package files / bytes: `19` / `77137`;
- marker-bound content files / bytes: `17` / `73854`;
- focused synthetic/pure tests: `46/46 PASS`;
- Python AST result: `15/15 PASS`;
- content marker SHA-256:
  `ce914aac4170187756c649f3edeb233ffdab4502177b19ba0c86adb1d2ca43ab`;
- manifest SHA-256:
  `52974ceffde94aeff424af84f017b51052b62c1cbab1f1448e2d3fe3dd6720f7`;
- freeze-record SHA-256:
  `2e78f53e4f020cb715f55886af4750b70f901c4dd2bf3476ff33af32255a4bfc`;
- R2/R3 content relation: `12` R2 files byte-identical and `5` integration-
  adapted files;
- independent preparation review: `PASS`, `P0/P1/P2 = 0/0/0`;
- canonical-layout simulation: `17/17` uniquely mapped, zero collision or
  pre-existing target;
- post-integration canonical suites: generator `370/370`, pipeline `77/77`,
  stabilization `19/19`, total `466/466` tests;
- official continuity validator: `PASS_NO_WRITE`.

A staged diff-check then found one nonsemantic extra final LF in R3
`native_backend.py`. R3 is superseded solely for that exact EOF-hygiene defect.
R4 removes exactly the final LF: the file is `1958` bytes with SHA-256
`f59a202...`; the other `16/17` payload files are unchanged. R4 is the
preparation identity integrated by this atomic commit. Its immutable identity
contains `17` marker-bound files / `73853` bytes; content marker `9fc...`,
manifest `8905...`, and freeze record `d23e...`. Focused tests passed `46/46`,
AST parsing passed `15/15`, independent review passed
`P0/P1/P2 = 0/0/0`, staged code mapping is exact `17/17`, and the current
official continuity validator returns `PASS_NO_WRITE`. Fresh R4 canonical
suites pass generator `370/370`, pipeline `77/77`, and stabilization `19/19`,
for `466/466` total.

R1/R2 tests used synthetic in-memory values and inert source-byte validation
only. They are preparation-contract evidence, not Windows, AppContainer,
native containment, decoder, cleanup, or operational execution evidence. The
frozen package reports the exact pure test and AST results above. Independent
review preserved all three R1 closures, found all four R2 integration blockers
closed, and returned `PASS`, `P0/P1/P2 = 0/0/0`.

R3 remains immutable preparation-only evidence; R4 is integrated locally by
this atomic commit without push. This is not operational readiness, not permission
for native/network/filesystem/profile/ACL/process/extraction actions, and not
permission for private input, image/decode/QA/OCR/WB/publication/push/Release.

## Mandatory Phase 27 blockers

Before any host acquisition or native action, a separate reviewed Phase 27
must complete all of the following:

1. implement an external supervisor process that owns the Job Object lifetime;
2. implement a crash-consistent pre-mutation WAL, deterministic recovery,
   retry ownership, and residual-state proof;
3. observe and independently accept exact topologies for all three pinned
   archives and the observed SHA-256 of the official CPython SPDX sidecar;
4. measure the exact runtime and independently accept per-case memory, CPU,
   and wall limits;
5. implement and review native acquisition, held-handle extraction and tree
   closure, ACL/profile/process controls, cleanup/recovery, fixed operational
   and negative-test worker bytes, exact loaded-module/native-DLL closure, and
   a parent-owned causal loopback listener;
6. freeze and independently review a new immutable package and record an
   explicit operational unlock before executing the authorized synthetic
   batch.

Any missing prerequisite or changed bound byte fails closed. Phase 27 itself
must not infer permission for real/private input.

## No action and retained prohibitions

Neither reviewed Phase 26 R1/R2 evidence nor this continuity-draft work loaded
a DLL, used the network, downloaded an
artifact, extracted an archive, built a bundle, created or deleted a profile,
queried or changed an ACL or loopback exemption, created a Job or process,
imported NumPy/OpenCV, executed a worker, or ran a native synthetic test.
No real/private artwork, locator, path, digest, source byte, pixel, product/WB
identity, credential, project asset, or output was opened or supplied.

Real/private image decode still requires a later exact one-shot direct
`USER_CONFIRMED` permission after the synthetic sandbox evidence is completed
and reviewed. Content review, visual QA, transform, render, encode, OCR,
package emission, WB activity, publication, Git push, and Release remain false
or blocked.

## Supersession and authority

This decision records R1 and R2 as superseded historical preparation evidence
and R3 as superseded solely for staged EOF hygiene. R4 is the immutable
preparation-only integration identity: it differs only by removal of the final
LF from `native_backend.py`, with the other `16/17` payload files unchanged.
R4 focused tests, AST, independent review, staged mapping, fresh canonical
`466/466` suites, and current continuity validation passed as recorded above.
This creates no operational unlock.

This decision does not supersede or widen the direct Phase 25 authorization,
does not mark the Phase 25 bundle as executed, and does not supply the future
one-shot real-decode permission. It creates no product, source, content,
visual, renderer, WB, publication, push, or Release authority.
