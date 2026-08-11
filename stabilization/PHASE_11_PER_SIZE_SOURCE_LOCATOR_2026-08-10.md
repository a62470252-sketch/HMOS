# Phase 11 — per-size source locator boundary

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE_AWAITING_CANONICAL_INTEGRATION`<br>
Release: `BLOCKED`

## Purpose

Connect the Phase 9 path-free six-size compatibility plan to a safe local-file
boundary without reading real project sources, exposing paths, or enabling the
renderer.

## Candidate implementation

- `generator/runtime/source_locator_runtime.py` selects one exact ignored local
  filename, reads only the named environment variable when no explicit path is
  supplied, rejects duplicate/malformed JSON, and uses fixed error codes.
- Exact Artwork identity and the complete six-size set are validated before the
  controlled source root or source files are touched.
- The dedicated source root must sit outside the repository and contain an
  exact marker. Traversal, absolute record paths, missing files, reparse points,
  path aliases, duplicate physical files, non-PNG sources, changed hashes,
  changed dimensions, malformed PNG chunks, and aspect mismatch fail closed.
- The returned plan contains no Artwork identity or public path field. Repr and
  aggregate summary omit paths, bytes, and source digests; generic dataclass
  serialization is unavailable for path/byte-bearing objects.
- `read_verified_source_bytes()` repeats the checks at point of use and returns
  bytes in a safe-repr immutable payload with render/Release still false.
- The runtime entry point does not import or call this module.

## Isolated verification

- Phase 11 locator tests: 15 passed;
- cumulative no-render generator suite: 165 tests passed;
- Python AST: 30 files passed, zero errors;
- JSON parse: 26 files passed, zero errors;
- seven incremental generator paths plus one proposed root `.gitignore` update;
  no deletion;
- the new ignore pattern matches the exact local locator filename in a Git
  behavior check;
- incremental scans: zero private-key headers, token prefixes, credential URLs,
  literal secret assignments, machine paths, or trailing whitespace;
- no real locator, source image, config, product data, renderer, OpenCV, OCR,
  network, Release, package, WB, or canonical-write path ran.

Exact incremental hashes:

- `generator/runtime/source_locator_runtime.py`:
  `63d5351b794c0088d77de1a764819139051883d71ddebfd7ceb68e20e6acb962`;
- `generator/tests/test_source_locator_runtime.py`:
  `ddadb275606e1e2e16cffb16025e8d5319587e26fb102fbe71d13cc3de44ecf7`;
- `generator/tests/test_execution_lock.py`:
  `98dbb03edea18712d074a614e2fdedd2e077ca2b8f918a1340db85adaf6ae6ac`;
- `generator/config/examples/source_geometry_locator.example.json`:
  `35637069704950ebaf44cb892ee244364f18a469d669e96f995d3c9c875a5e1f`;
- `generator/config/SOURCE_GEOMETRY_LOCATOR.md`:
  `591c789e66414be4b64a2074270648f64837be7b200ea3d464729ef13bf5b7e5`;
- `generator/README.md`:
  `919764f87fc55346d56b2e0cd0aa88220940f20af91718b9857ac6aecfc47800`;
- `generator/config/README.md`:
  `cb72f6714735110873cd8d76388c8d3110a18be605279fee54b0af19f8ebb60f`.
- root `.gitignore` candidate:
  `8f406b89789ab368aef3a51f15c56530a01ceb8f767cf26700d9a3c5ec9d899e`.

## Remaining gates

Canonical `.gitignore` does not yet include the new exact local filename. No
real locator has been created or reviewed, and the local hashes still cannot
prove correct visual content. PNG decode, source-content/provenance review,
template certification, Hero projection, and visual QA remain separate gates.
