# Phase 26 AppContainer operational-contract preparation R3

Status: `PREPARATION_ONLY_OPERATIONAL_LOCKED`

This integration-adapted candidate describes reviewable contracts required
before a future native synthetic AppContainer batch. It performs no native,
network, profile, ACL, process, extraction, bundle-build, decoder, image, WB,
publish, push, or Release operation.

The only executable surfaces are pure parsing, validation, schema construction,
and x64 ABI assertions. All operational surfaces are fixed-fail. Exact extracted
archive topologies, the CPython SPDX sidecar hash, native evidence, and the
Phase 27 external supervisor/WAL remain `UNSET` or blocked.

## Exact preparation scope

- `abi_contract.py` asserts the Windows x64 declarations only. In particular,
  `FILE_STANDARD_INFO` is 24 bytes with its two one-byte booleans at offsets 20
  and 21; child-process policy storage is a four-byte `DWORD` held through
  process creation; token AppContainer SID/capability reads require the
  two-call variable-buffer protocol; and loopback-config ownership requires
  `HeapFree` for every returned non-null SID followed by the returned array on
  success, failure, and partial iteration.
- `raw_zip.py` is an in-memory, bounded, non-ZIP64 observation parser. It checks
  local/central equality, exact contiguous record ranges, method/flag policy,
  strict names, streamed size/CRC, and case-insensitive topology aliasing. It
  cannot extract or build. Each expected archive-topology digest remains
  `UNSET` pending observation and independent review.
- `job_policy.py` contains per-case numeric proposals only, explicitly marked
  `PROPOSED_UNACCEPTED_PHASE27_MEASUREMENT_REQUIRED`. They are not accepted
  limits because Python/NumPy/OpenCV baseline consumption has not executed.
- `cleanup_contract.py` requires a separate external supervisor and durable
  pre-mutation WAL in Phase 27; a thread watchdog is forbidden. Held ACL/tree
  handles survive until exact descriptor/owner/group restoration completes,
  and cleanup attempts every later step after an earlier failure.
- `evidence_schemas.py` defines aggregate-only module, listener, ACL, profile,
  and tree observations. The module cap is exactly 512; local paths, SID values,
  handles, identities, and descriptors are never output fields.
- `worker_contract.py` validates the exact immutable Phase 25 worker source by
  its committed byte size, SHA-256, and AST shape. It neither executes nor
  copies/materializes that source. No operational or negative-test worker
  bytes, transformed payload, image, archive, wheel, executable, DLL, or Pyd
  exists in this candidate.
- `native_backend.py` contains constants and fixed-fail shells only. Its public
  functions, constructor, methods, and `object.__new__` bypass attempts cannot
  create capability.

## Canonical integration behavior

- Runtime code is located at `generator/runtime/phase26_sandbox` and tests at
  `generator/tests`, so the candidate can be reviewed in isolation or placed at
  those exact canonical paths without changing imports.
- Phase 26 AST/adversarial review has an explicit allowlisted scope: the Phase
  26 runtime package and `generator/tests/test_phase26_*.py` only. It never
  parses unrelated repository, rescue, archive, binary, image, or private files.
- Worker-lock tests discover the authoritative repository by walking ancestors
  and validated siblings for both `START_HERE.md` and `generator`, then validate
  the exact committed Phase 25 worker and trusted-pins bytes.
- Canonical tests validate the pure domain-separated marker helper and a fixed
  known vector without requiring package metadata. When isolated `MANIFEST` and
  `FREEZE` evidence is present, the same test also recomputes and checks it.

## Phase 27 blockers

Before any real host action, a separate reviewed phase must establish all of:

1. an external supervisor process that owns the Job Object lifetime;
2. a crash-consistent pre-mutation WAL with deterministic recovery/retry;
3. observed and independently accepted exact topologies for all three pinned
   archives plus the observed SHA-256 of the official 15,341-byte CPython SPDX
   sidecar;
4. measured per-case memory/CPU/wall baselines and accepted limits;
5. implemented/reviewed native bindings, acquisition, held-handle extraction,
   ACL/profile/process controls, cleanup/recovery, and the seven synthetic
   negative workers;
6. a new immutable review package and an explicit operational unlock.

Until then, all native/network/filesystem/profile/ACL/process/extraction flags
remain false. Real/private source access, image decode, content or visual QA,
render, OCR, WB, publication, push, and Release remain outside this candidate.

Focused verification is pure and bytecode-disabled:

```text
python -B -m unittest discover -s generator/tests -p "test_phase26_*.py" -v
```

## Frozen content-marker specification

The isolated freeze record uses domain
`HMOS_PHASE26_PREPARATION_CONTENT_MARKER_V1`. Its `content_marker_sha256` is
computed over this exact canonical byte sequence:

1. select every content file except isolated `MANIFEST.sha256` and
   `FREEZE.json` evidence;
2. sort records by forward-slash relative path using ordinal byte ordering;
3. for each record append the ASCII domain, one NUL byte, lowercase 64-character
   content SHA-256, one NUL byte, the unpadded decimal byte length, one NUL byte,
   the UTF-8 forward-slash relative path, and one LF byte;
4. concatenate every record with no BOM, prefix, suffix, extra blank record, or
   final transformation; the last record therefore also ends in exactly one LF;
5. SHA-256 that complete byte sequence and render it as lowercase hexadecimal.

`generator/tests/test_phase26_freeze_marker.py` always verifies the pure helper
against a fixed vector. It additionally verifies isolated metadata when both
files are present and carry the R3 freeze schema; canonical integration has no
dependency on those evidence files.
