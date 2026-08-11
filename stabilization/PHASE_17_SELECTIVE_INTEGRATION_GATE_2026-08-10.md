# Phase 17 — selective integration gate

Date: 2026-08-10<br>
Status: `PASS_NO_WRITE_CANDIDATE / INDEPENDENT_REVIEW_PENDING`<br>
Canonical integration: `PENDING`<br>
Release: `BLOCKED`

## Problem closed

The pending stabilization work after canonical Phase 4 existed across separate
source and documentation candidate roots. Manual copying could omit a file,
choose the wrong overlapping version, or apply the bytes to a changed canonical
base. During consolidation, one overlapping locator instruction was found to be
stale in the documentation candidate and was synchronized byte-for-byte from
the already tested Phase 16 source candidate before packaging.

Phase 17 creates one local no-write package for the exact pending delta from
Phases 5–16. It does not modify canonical Git and is not a new project-memory
system or authority.

## Pinned payload

- Canonical branch: `codex/stabilization-20260809`.
- Canonical commit: `38f7601dd4563154b632ca5b2651653e043f6006`.
- Canonical status at verification: clean.
- Payload files: `62`.
- Additions: `41`.
- Modifications: `21`.
- Payload bytes: `1,145,134`.
- Deterministic record aggregate:
  `b0c4adfdf8aa61cf2dabcee2863014e74e0e44728b201b2a9b2735542631988f`.
- Ordered path aggregate:
  `01d344417316614db34f33f99b5a437fdb1e80addec6f81d63438c63b06584bc`.

Payload groups: six root control files, ten decisions, twelve stabilization
records, one generator root document, three generator-config files, fifteen
runtime files, and fifteen generator tests. There are no deletions.

## Package boundary

The local package is `.codex_work/phase17-selective-integration-20260810/` in
the mixed evidence workspace. Its `payload/` tree contains only the 62 target
files. The package-level files are not part of that payload:

| Package file | Bytes | SHA-256 |
| --- | ---: | --- |
| `README.md` | 1361 | `7416e6a7097bbf0c8f2e2475a08be608cceb0dc91a5937b346e2a5cef35e2e84` |
| `selective_integration_gate_v1.json` | 897 | `2d016e74548830417e11184c86718d92242ba3688ccd03a705cc8b804601f76c` |
| `verify_selective_integration_gate_v1.py` | 15907 | `5cda37fb3ea41ac395069438f4a0f3609f60d9e395bc2904cbca076172a18ad1` |
| `tests/test_selective_integration_gate_v1.py` | 11427 | `7de792f3dab6cf5ad90a7f5d697a4aa7f364882ded2eaa73525ec3c480b265da` |

The verifier accepts only a canonical-root argument. It resolves its gate and
payload beside its own source, checks exact clean Git identity, recomputes the
full path/base/result record aggregate, and prints aggregate JSON only. It has
no copy or write mode.

## Verification

- Focused adversarial unit tests: `10/10 PASS`.
- Actual no-write gate against canonical: `PASS_NO_WRITE` with all six pinned
  counts/byte and Git-state fields matching.
- Payload reconstruction from the Phase 16 source/document candidates:
  `62/62` exact files; four overlapping paths became `4/4` byte-identical after
  the stale instruction was synchronized.
- Python AST: verifier and test both parse successfully.
- JSON: gate parses with duplicate-key rejection; all fixed types and lock flags
  validate.
- Count-only package/payload scan: `0` high-confidence secret-like findings,
  `0` machine-user paths, `0` UTF-8 errors, `0` NUL files, and `0`
  trailing-whitespace findings.
- No canonical write, copy into canonical, stage, commit, push, fetch, network,
  renderer, OCR, browser, WB operation, real config, real locator, real source
  image, output, Release, or immutable-rescue mutation was performed.

## Remaining gate

The implementation still requires an independent read-only review before use
for canonical integration. After that review, canonical integration still needs
an explicitly writable session, exact-path copying only, explicit staging,
full staged secret/live-path/rescue checks, the cumulative safe test suite, and
human diff review before a local commit. Push remains separately blocked.

The governing contract is
`decisions/2026-08-10-selective-integration-gate.md`.
