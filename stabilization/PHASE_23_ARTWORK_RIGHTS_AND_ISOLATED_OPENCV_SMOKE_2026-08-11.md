# Phase 23 — Artwork rights and isolated OpenCV smoke

Date: 2026-08-11<br>
Result: `PASS_ISOLATED_CV2_SMOKE_NO_RENDER`<br>
Lifecycle: `STABILIZATION`<br>
Release: `BLOCKED`

## Authority recorded

The user directly confirms the right to use Artwork `1042` in HOLSTORY cards.
This supersedes only the former `SOURCE_PROVENANCE_UNAPPROVED` /
rights-pending state for that exact Artwork. It does not approve source
content, claims, composition, or visual QA and does not extend to another
Artwork or third-party asset.

The historical one-SKU technical preflight retains its aggregate provenance
count of zero because that preflight cannot establish rights. The later direct
user confirmation is the separate authority; historical evidence is not
rewritten.

## Controlled installation result

- Exact package: `opencv-python-headless==4.14.0.94` from official PyPI.
- The exact official Windows x64 wheel matched its published size and SHA-256
  before installation; the digest and artifact filename are intentionally not
  copied into durable memory.
- Installation was limited to a versioned isolated local target outside the
  repository and outside OneDrive.
- The base Python remained `cv2`-absent, and its NumPy `2.3.5` installation was
  unchanged.
- The isolated import reported OpenCV `4.14.0`.
- No global install, persistent environment variable, interpreter
  registration, shell-profile change, repository configuration change, or
  tracked dependency-file change occurred.

## Synthetic no-render smoke

Four in-memory API checks passed:

1. `cvtColor`;
2. `resize`;
3. `warpPerspective`;
4. `GaussianBlur`.

GUI mode was `NONE`. The smoke performed zero project/source file I/O, zero
source mutation, zero real-image decode, zero render, and zero OCR. It did not
read the selected Artwork, private locator, product data, WB data, repository
assets, or credentials. No network action occurred after the authorized
package download.

## Canonical and external-action boundary

At evidence capture, canonical Git remained clean at local head
`17c6ed31df07a0a604933cf4c85753057ed6d31d`. The dependency target remained
outside Git and OneDrive. No WB action, publication, Git push, Release, or
other external project action occurred.

This result establishes isolated dependency import/API availability only. It
does not connect OpenCV to the generator, decoder, Hero path, cache, source
image, or output path. A later reviewed execution boundary and explicit unlock
are still mandatory before any real-image decode or render.

## Candidate verification

The continuity overlay passed the no-write memory validator with complete
decision and report indexes, consistent Release blocks, and no machine-path or
high-confidence secret finding. The unchanged code suites at the pinned
canonical base passed `272` generator + `77` pipeline + `19` stabilization =
`368/368`; the candidate runtime-rule compatibility check passed `1/1`. No
private install path, source path, digest, seller/WB identity, barcode,
credential, image byte, or wheel filename enters this report.
