# Phase 20 — vertical shared-slide neutral-redesign treatment

Date: 2026-08-11<br>
Status: `PASS_INTEGRATED_LOCAL_NO_PUSH`<br>
Canonical integration: `COMPLETE_LOCAL`<br>
Release: `BLOCKED`

## Outcome

A read-only audit converted the remaining vertical shared-slide ambiguity into
one explicit treatment contract without changing the accepted `10+1`
composition. The reviewed pure-standard-library planner now records the fixed
treatment map in canonical source, but performs no redesign, asset access,
rendering, or mutation.

## Exact current vertical audit

| Slide | Accepted role | Current no-render result | Required treatment |
| --- | --- | --- | --- |
| `01` | shared | blocked: exact geometry derived | redesign to geometry-neutral |
| `02` | shared | blocked: legacy geometry override | redesign to geometry-neutral |
| `03` | shared | blocked: exact geometry derived | redesign to geometry-neutral |
| `04` | shared | blocked: legacy geometry override | redesign to geometry-neutral |
| `05` | shared | pass: exact pinned neutral certificate | retain existing pin only |
| `06` | exact-size | pass: strict exact-size handoff | retain six independent variants |
| `07` | shared | blocked: pinned shared-asset conflict | redesign to geometry-neutral |
| `08` | shared | blocked: pinned shared-asset conflict | redesign to geometry-neutral |
| `09` | shared | blocked: exact geometry derived | redesign to geometry-neutral |
| `10` | shared | blocked: legacy geometry override | redesign to geometry-neutral |
| `11` | shared | pass: exact pinned neutral certificate | retain existing pin only |

No exact-SKU promotion is authorized for a shared ID. Under the current
authority, such a promotion would change the ten-shared/sixteen-asset Media
Master architecture rather than implement it.

## Integrated contract

The canonical module and its synthetic test module are limited to:

- a zero-argument immutable treatment plan;
- the exact eight redesign-required IDs, the two existing neutral pins, and
  logical slide `06` with six exact-size variants;
- strict validation that rejects forged roles, counts, treatments, unlocks,
  comparable values, and changed fingerprints;
- a counts-and-locks-only aggregate result;
- explicit `mutation_allowed=false`, caller self-certification false,
  `render_execution_allowed=false`, and `release_execution_allowed=false`.

Any changed config or asset still requires a separate review and new pin in the
existing slide-policy boundary. The planner neither reads nor certifies those
materials.

## Verification

- Existing focused policy suites: `49/49 PASS` across the slide policy, narrow
  neutral certificates, negative shared-asset conflicts, and six-size slide
  handoff.
- Phase 20 candidate suite: `15/15 PASS`.
- Independent code review: `PASS`; `P0/P1/P2 = 0/0/0`.
- Exact two-file staged integration gate: `PASS`.
- Local integration commit:
  `80711852f96a5066d2a0497361b64ffeca9c32a7`, parent
  `14fafef8690f5041c2eeeb769e978fe46ca9bf8d`.
- Post-integration suites: `251` generator + `77` pipeline + `18`
  stabilization = `346/346 PASS`.
- Read-only alignment check: accepted/shared/exact IDs, policy version, exact
  `05/11` neutral-pin set, `07/08` conflict inclusion, and the eight-ID redesign
  partition all match the integrated canonical policy.
- AST inspection confirms standard-library-only imports and no filesystem,
  network, Git, renderer, OCR, WB, or Release execution surface.
- Count-only candidate scans find zero invalid UTF-8, NUL files, missing final
  newlines, trailing-whitespace lines, high-confidence secret matches, literal
  credential assignments, or machine-user paths.
- Canonical edits were limited to the exact reviewed two-file implementation
  and the exact continuity set that records it. No real-data read, asset decode,
  render, OCR, profile apply, package emission, push, or Release occurred.

## Remaining boundary

All eight redesigned configs/assets must still be created and reviewed
separately before new neutral certificates can be pinned.
Source allocation, content/provenance review, Hero projection, depth mapping,
visual QA, renderer execution, profile apply, push, and Release remain blocked.

The governing decision is
`decisions/2026-08-11-vertical-shared-slide-neutral-redesign-treatment.md`.
