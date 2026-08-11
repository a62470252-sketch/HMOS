# Phase 9 — per-size source geometry contract

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE_AWAITING_CANONICAL_INTEGRATION`<br>
Release: `BLOCKED`

## Purpose

The active generator has one artwork input but six accepted physical sizes.
Because those sizes do not all have the same exact ratio, one source file cannot
silently become authority for all six geometries. Phase 9 defines the path-free,
no-I/O validation boundary that a later reviewed locator must satisfy.

## Candidate contract

`generator/runtime/source_geometry_authority.py` accepts only:

- the strict pinned physical-format plan;
- exactly six frozen evidence records;
- for each exact size: a lowercase SHA-256 digest, positive integer pixel
  extent, and the fixed role `FULL_CONTINUOUS_SOURCE_FOR_EXACT_PHYSICAL_SIZE`.

It does not accept paths, environment variables, product identifiers, seller
articles, WB data, approval flags, or renderer controls. Evidence order is not
authority. The exact size set must equal the bound six-size set.

For each record, the module derives a size-specific physical plan, exact-cm
geometry, and 3x3 raster partition. A source digest may be reused only with the
same pixel metadata and only where each size independently passes exact-aspect
validation. The result contains hashes and geometry compatibility only.

## Explicit non-claims

The result always records:

- `source_locator_validated = false`;
- `source_content_reviewed = false`;
- `visual_qa_passed = false`;
- `render_execution_allowed = false`;
- `release_execution_allowed = false`.

Therefore a compatible raster is not yet an approved artwork source. A later
review must bind local contained files and their hashes to the exact Artwork +
physical-size authority without exposing local paths or business identifiers.

## Isolated verification

- 13 Phase 9 tests passed;
- the cumulative no-render generator suite passed 147 tests;
- 28 Python files passed AST parsing and 25 JSON files parsed;
- Phase 9 added 698 lines relative to the Phase 8 candidate;
- added-line scans found zero secret-like values, zero machine paths, and zero
  trailing-whitespace findings;
- no files were opened by the module, and no renderer, OpenCV, OCR, real data,
  locator, network, Release, package, WB, or canonical-write path ran.

Canonical and staged-gate counts remain pending exact reviewed integration.
