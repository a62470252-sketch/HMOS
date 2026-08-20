# Shared Artwork source boundary — standalone preparation

Date: 2026-08-14
Status: `CANDIDATE_PREPARATION_ONLY`
Execution: `SYNTHETIC_OFFLINE_TESTS_ONLY`
Release effect: none; Release remains `BLOCKED`

## Prepared scope

This candidate adds a pure-standard-library exact `(Artwork, format)` authority,
an ignored one-PNG local locator, an aggregate no-write/no-decode preflight, and
point-of-use byte revalidation. Public representations and summaries omit
paths, exact identities, source digests, and source bytes. All content,
provenance, visual-QA, decode, render, and Release permissions remain false.

The candidate intentionally contains no physical-size, seller/SKU/WB, barcode,
Group Profile, slide-routing, output, or package field. It remains disconnected
from `project_generator.py` and cannot replace the accepted six-source
slide-`06` boundary.

## Evidence boundary

Only synthetic PNGs under temporary test directories may be used for candidate
verification. No real/private locator, Artwork source, product source, or
rendered output is part of this preparation. The candidate does not create an
`ACCEPTED` decision, approve provenance or content, unlock decoding/rendering,
or authorize Preview, WB, publication, push, or Release.

Focused and full-suite results are to be recorded only after the candidate has
passed them and independent review has completed.

## 2026-08-20 closure verification

The earlier bounded review returned `P0/P1/P2 = 0/3/3`. The candidate now
closes all six reported findings:

- UNC, device, mapped-network, and reparse-parent paths are rejected before a
  locator, product-data file, repository root, or source root is opened;
- selection binds the exact locator path, file identity, metadata, SHA-256, and
  bytes, and validation rejects later path/byte/file replacement;
- the standalone entry sets `sys.dont_write_bytecode` before importing any
  project-local module, and an actual subprocess without `-B` leaves no
  `__pycache__`;
- malformed JSON integer conversion is reduced to the fixed redacted locator
  error;
- schema/runtime whitespace, lowercase-PNG suffix, and dimension ceilings are
  aligned;
- the documentation now distinguishes the opaque library plan/handle from the
  standalone aggregate-only preflight result.

Fresh local verification passed `47/47` focused shared-source tests,
`557/557` generator tests, `77/77` pipeline tests, and `19/19` stabilization
tests. The continuity validator returned `PASS_NO_WRITE`, and
`git diff --check` passed. These results retain the preparation-only boundary:
no real/private locator or source was used, and decode, render, Preview,
publication, WB, push, and Release remain blocked. This closure record does
not claim a new independent rereview or an accepted integration decision.
