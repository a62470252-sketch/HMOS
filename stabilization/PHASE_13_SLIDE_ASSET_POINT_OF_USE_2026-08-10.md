# Phase 13 — slide-asset point-of-use bytes

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE / NO_RENDER / RELEASE_BLOCKED`

## Outcome

The active-development generator now has a standard-library asset boundary
that carries preflight hashes into an internal project copy and requires the
same bytes again immediately before any future decode. The decoder receives the
verified bytes, not a reopened path.

The boundary rejects missing/changed/deleted assets, absolute or traversing
paths, unsafe filename components, symlink/reparse files, unsupported suffixes,
empty/oversized files, invalid expected digests, forged handles, and unstable
reads. Its handles, payload repr, summaries, and errors do not expose paths,
digests, or content.

Configured `template_variants` are blocked. The current project has none.

## Verification

- The cumulative runnable isolated suite passed `188/188` synthetic/no-render
  tests. The immutable rescue-manifest test remains outside this generator-only
  candidate and is not represented as a candidate failure.
- All active Python and JSON sources are parsed separately in the final gate.
- No renderer, OpenCV, OCR, real configuration, real product/source data,
  output directory, Release operation, network, or canonical write was used.
- The actual vertical no-write audit still returns `PASS_NO_RENDER` only for
  slides `05` and `11`; all other accepted slide IDs remain `BLOCKED`.

Exact Phase 13 generator delta:

| Path | Status | SHA-256 |
|---|---|---|
| `generator/runtime/slide_asset_runtime.py` | added | `291d3509a09b1860d15cff6559ae1e56d3b37d7638329d9d6897d32a67264fe4` |
| `generator/runtime/project_generator.py` | modified | `f1eefb7380621a661fbeb4d8ac7427bb77c886417ce3d694bba8806b58d19ecc` |
| `generator/runtime/hero.py` | modified | `3211888d52e7f1d612b5aca840cc8e3cd1bdda644fbada9a188dd763841a3448` |
| `generator/tests/test_slide_asset_runtime.py` | added | `d5d3a3329b82e87de32840a9d7b3e27c602d2118cb075afa3294d4dacc8c355e` |
| `generator/tests/test_execution_lock.py` | modified | `18467225442f0e75d3092e2e094d2a7b21b00006fd8a1352b78d08d66f362b8f` |
| `generator/tests/test_slide_geometry_policy.py` | modified | `caa9c3c047eb9d555d633b3f530b6562a7cb1e7304215121f4143ab3f44b8257` |
| `generator/README.md` | modified | `1ee608eb2c4d7ba19a9d4ea6c413eca6b609eda487d121aa48b15cd624784c62` |
| `generator/config/README.md` | modified | `12db67683cb62b07b1e87c4ded007a627c6fcab43e9a6625e95eb376777f24ee` |

## Remaining blockers

The decoder and artwork-processing entry points remain technically locked.
Source-content/provenance review, per-size source selection, exact Hero
projection, corner visual QA, remaining shared-slide treatment, slide `06`
per-size geometry, and explicit execution/Release decisions are still required.
