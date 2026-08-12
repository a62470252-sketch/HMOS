# Decision: Phase 27 supervisor and WAL preparation

Date: 2026-08-12<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Implementation state: `INTEGRATED_LOCAL_NO_PUSH`<br>
Operational state: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`<br>
Lifecycle: `STABILIZATION`<br>
Release effect: none; Release remains `BLOCKED`

## Context

Phase 25 remains `AUTHORIZED_NOT_YET_EXECUTED`. Phase 26 established a
fixed-fail preparation boundary and required a separately reviewed external
supervisor, ordered construction and cleanup, durable pre-mutation WAL,
deterministic recovery, and authenticated aggregate evidence before any
operational unlock.

Phase 27 prepares those contracts only. It does not perform the already
authorized synthetic AppContainer operation and does not authorize any
real/private input.

## Accepted preparation boundary

1. The canonical package is `generator.runtime.phase27_supervisor_wal`.
2. The package defines pure, exact-built-in contracts for attempt ownership,
   supervisor construction order, Job lifetime, capability and identity
   binding, WAL transitions, recovery ownership, cleanup, residual-state
   proof, durability, vault and guardian evidence, and binary record shape.
3. Construction and cleanup are represented as ordered state transitions.
   Cleanup cannot be reported complete from an incomplete or repeated
   abandonment path.
4. Recovery may advance only the exact current operation and mode. An
   `APPLIED` record cannot be accepted without its required `INTENT`, and
   recovery cannot skip or invent a transition.
5. Aggregate success requires authenticated, attempt-bound evidence. Shape
   validation alone is untrusted and cannot produce `PASS_SEALED`.
6. Caller-supplied values are checked as exact built-in types before
   comparison, truth evaluation, iteration, or membership decisions. The WAL
   chain is bounded.
7. Every operational entry point remains fixed-fail. The package contains no
   native API, network, process, thread, filesystem mutation, profile, ACL,
   archive extraction, decoder, worker, or serialization implementation.

## Supersession and frozen R5 identity

R1, R2, and R3 are rejected historical preparation evidence. Their findings
were corrected successively and none of those revisions is an active
integration identity.

R4 passed focused tests and independent security review with
`P0/P1/P2 = 0/0/0`, but remained an isolated-layout package. It is superseded
solely for canonical package/import/AST mapping and root instruction-file
collision handling; its 16 runtime Python files remain the reviewed semantic
baseline.

R5 is the canonical-layout adaptation. Its 16 runtime Python files are
byte-identical to R4; five tests change only their canonical import or AST
locator, and the root/runtime instructions are reconciled in the package
directory. Its frozen identity is:

- marker-bound content: `23` files / `81292` bytes;
- complete package: `25` files / `85157` bytes;
- focused synthetic/pure tests: `42/42 PASS`;
- Python AST parsing: `21/21 PASS`;
- independent review: `PASS`, `P0/P1/P2 = 0/0/0`;
- content marker:
  `HMOS_PHASE27_R5_FROZEN_PREPARATION_ONLY_23_FILES_42_TESTS_P0P1P2_0_0_0`;
- content-marker SHA-256:
  `54dbd2c1d7e151d9e14ea46f0a0396155a26859e449a6c591a04bc72da0ea832`;
- `MANIFEST.sha256`: `2767` bytes, SHA-256
  `223465882af28ee7ab8eaf89f89d2b71a14ffb2e9b8e6741ae63c43b8c2dc16a`;
- `FREEZE.json`: `1098` bytes, SHA-256
  `7dfd2b17495117c61f5c41c8d5b87644b10dac5339e83eed85d707251b222cbe`.

The exact 23-path mapping from clean canonical commit
`798ba2e3e9013b6374a75fc0f1dfad02b2a2d784` has no target, case-fold,
ignore, or ancestor-file conflict and does not replace root `AGENTS.md`.
Canonical safe suites pass generator `412/412`, pipeline `77/77`, and
stabilization `19/19`, for `508/508` total.

## Retained operational locks

R5 is reviewable preparation, not a live supervisor, WAL, recovery vault, or
native backend. Protected persistence, MAC/AEAD/key protection, real durable
recovery, native bindings, live Job/process ownership, exact archive/license
closure, measured limits, operational workers, loaded-module/DLL closure,
causal listener evidence, and the broader operational matrix still require a
separate implementation and review.

Before the already authorized synthetic AppContainer batch may execute, the
frozen preparation identity must receive a separate explicit operational
unlock. A later real/private decode still requires a separately worded exact
one-shot direct user confirmation after synthetic sandbox evidence passes.

## No-action ledger

Phase 27 preparation loaded no DLL, used no network, acquired or extracted no
artifact, created no profile or Job, changed no ACL, launched no process or
worker, imported no native decoder, and decoded no synthetic or private image.
It read no real/private artwork, locator, source path, source byte, pixel,
product/WB identity, credential, or project asset.

Content review, visual QA, transform, render, encode, OCR, package emission,
WB activity, publication, Git push, and Release remain false or blocked.

## Authority effect

This decision accepts only frozen R5 preparation and its local canonical
mapping. It supersedes R1/R2/R3 as integration candidates and R4 solely for
canonical mapping. It does not widen Phase 25, mark the authorized synthetic
operation executed, supply operational unlock, or create product, source,
content, visual, renderer, WB, publication, push, or Release authority.
