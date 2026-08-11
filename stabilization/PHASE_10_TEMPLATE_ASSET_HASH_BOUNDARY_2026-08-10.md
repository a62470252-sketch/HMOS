# Phase 10 — template-asset hash boundary

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE_AWAITING_CANONICAL_INTEGRATION`<br>
Release: `BLOCKED`

## Purpose

Prevent a shared-slide neutral certificate from remaining valid after the
template or lighting asset changes. The boundary is no-render and introduces
no local product data.

## Candidate implementation

- `generator/runtime/project_generator.py` resolves the exact effective slide
  after format merge, contains every template path, checks a regular file, and
  hashes its bytes before the `10+1` policy and before output creation.
- `generator/runtime/slide_geometry_policy.py` includes the verified template
  hash and optional lighting-template hash in the effective-slide digest and
  refuses a future neutral pin when either required hash is missing or changed.
- Caller-provided resolved-hash fields are not trusted; the generator replaces
  them with the digest of the resolved file.
- The reviewed pin map remains empty, so all current shared-slide blockers stay
  active.

## Isolated verification

- cumulative no-render generator suite: 149 tests passed;
- Python AST: 28 files passed, zero errors;
- JSON parse: 25 files passed, zero errors;
- changed-file scans: zero private-key headers, token prefixes, credential URLs,
  literal secret assignments, added machine paths, or trailing whitespace;
- the one machine-path-shaped match is unchanged from the Phase 9 baseline;
- no renderer, OpenCV, OCR, real config, real product data, network, Release,
  package, WB, or canonical-write path ran.

Exact candidate source hashes:

- `generator/runtime/project_generator.py`:
  `5f90358a6e61c44c969b6612e92942c1bc079aeb1f3c27c7b7e7b93df5032191`;
- `generator/runtime/slide_geometry_policy.py`:
  `5c397ba2e8d6e5fbda5d10a931764fe32034cebfbde37ba58ddc46b70be3e683`;
- `generator/tests/test_slide_geometry_policy.py`:
  `c059a594755e4cce9de964dc51d34d6d107cc1370eb747ace040cd77a0d07507`.

## Remaining gates

No slide is certified by this phase. Slides `05` and `11` remain candidates;
slides `07` and `08` visibly carry product geometry; slides
`01/02/03/04/09/10` remain geometry-bearing by code/config audit. Point-of-use
asset verification, exact per-size source provenance, Hero projection, and
visual QA are still mandatory before any renderer unlock.
