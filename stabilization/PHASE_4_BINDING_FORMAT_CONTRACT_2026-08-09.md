# Phase 4 — binding-to-generator physical-format contract

Date: 2026-08-09<br>
Status: `STABILIZATION / NO-WRITE CONTRACT / RELEASE BLOCKED`

## Purpose

Phase 4 connects the accepted upload-Excel/WB binding facts to the active
generator without enabling rendering, profile mutation, package emission, or
Release. It removes source-image aspect ratio and project overrides from the
physical-format authority path.

## Contract

The pipeline materializes a versioned product binding in memory. Each bound
artwork carries:

- the accepted matrix SHA-256 and exact-source roles;
- its exact Group Profile, artwork format, and orientation;
- six verified size variants with integer width and height in centimetres;
- the exact selected size and seller-article identity;
- assigned WB article and barcode only when both are present in the exact WB
  join; and
- `release_execution_allowed=false`.

The generator converts that record into an immutable, standard-library-only
physical-format plan before any output directory can be created. The plan
selects the scene key from the accepted product binding. Source-image aspect
ratio is composition telemetry only and can never select or replace product
format or physical dimensions.

## Fail-closed boundary

Validation blocks a missing or changed contract marker, a non-exact artwork or
format identity, an orientation mismatch, a non-positive or duplicate physical
size, a geometry/format conflict, a selected size or seller identity without one
exact variant, a partial WB identity pair, or any release-enabled input.
Errors use fixed codes and do not expose local paths or business identifiers.

The generated profile runner and renderer override remain technical BLOCKED
stubs. Binding apply, renderer import, OpenCV, Hero geometry, OCR, package copy,
manifest emission, WB upload, Release, and network push remain disabled.

## Deliberately unresolved geometry

This contract transports trusted numeric dimensions but does not claim that
the renderer implements the accepted gallery wrap. The later geometry proof
must keep these facts separate:

- the `1200×1600 px` marketplace card canvas;
- full physical width and height;
- the visible front after a continuous 1 cm source partition on every side
  (2 cm total per dimension; 35×44 cm full becomes 33×42 cm visible);
- the separate Approved physical product depth of 1.7 cm; and
- front-corner visual QA.

Legacy mirror, edge-repeat, extrapolated, flat, and invented wrap modes remain
blocked. No recovered verifier is promoted by this phase.

## Verification result

Only placeholder and synthetic identities, in-memory plans, AST checks, and
temporary directories were used. Canonical safe suites passed `162/162`:

- generator: `73/73`;
- pipeline: `77/77`;
- stabilization and cross-contract: `7/7`; and
- quarantined legacy checks: `5/5`.

The final staged security gate passed on exactly 21 files: secret-pattern hits,
forbidden live paths, JSON/AST errors, staged rescue paths, and rescue blob
mismatches were all `0`; the worktree had no unstaged or untracked files. No
renderer, Hero geometry, OpenCV, OCR, real product data, WB upload, package
mutation, Release, or network operation was used.
