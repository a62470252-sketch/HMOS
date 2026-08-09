# Phase 3 — base config, binding plan, and exact SKU plan

Date: 2026-08-09<br>
Status: `STABILIZATION / NO-WRITE CANDIDATES / RELEASE BLOCKED`

## Outcome

This phase closes three reproducibility gaps without using real product values
or enabling generation:

1. The canonical generator has reviewed deterministic base JSON files. The old
   live config supplied structure only; its one machine path and two legacy size
   sources were removed. Product data was not read or copied.
2. Binding filesystem locations moved to one ignored local locator. The accepted
   matrix remains the fact authority and is pinned by path, metadata, and hash.
   All target profile bytes are planned in memory before the locked transaction
   boundary.
3. The exact SKU planner verifies each 16-asset Media Master and selects exactly
   11 cards per SKU: shared `01–05, 07–11` plus the exact size-specific `06`.

## Safety boundary

- Real binding apply, render, OCR, package copy, manifest emission, Release, WB
  upload, network push, and dependency installation remain blocked.
- Real locator files, workbooks, product data, inputs, outputs, approvals, and
  credentials remain local and untracked.
- CLI reports expose aggregate counts, lifecycle states, and hashes only.
- Exact seller identity is never trimmed, normalized, case-folded, or used for
  fuzzy matching.
- Missing WB identity keeps a valid 11-card plan but sets
  `release_allowed=false`; no value is invented and no SKU is dropped.

## Verification boundary

All tests use placeholder-only JSON, synthetic identifiers, synthetic files,
and temporary directories. No renderer, OpenCV import, OCR, real workbook,
browser, network, or external service was invoked.

The production unlock sequence remains: accepted binding-to-generator adapter,
physical-format routing, continuous source-wrap proof, controlled dependency
runtime, then reviewed synthetic and limited artwork stages.
