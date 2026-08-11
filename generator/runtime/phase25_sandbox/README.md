# Phase 25 Windows AppContainer sandbox preparation module

Status: `PREPARATION_ONLY_NO_NATIVE_EXECUTION`

This canonical package contains integrated preparation-only contracts for one
pathless, in-memory synthetic PNG decode: pure validation, wire, worker, Win32
ABI, storage, launch-state contracts, and mocked tests. It does not contain an
operational WinDLL backend. Its integration did not download or install a bundle, create/delete an
AppContainer profile, change an ACL or loopback exemption, launch a child,
import NumPy/OpenCV, or inspect any real/private image.

## Fixed future security shape

- The exact fixed moniker is `HMOS.Phase25.SyntheticDecode.v1`. A future batch
  must query by that moniker, reject a pre-existing profile, create it for that
  batch, re-query the loopback configuration without mutating it, and delete
  the profile only after all child/process/thread/pipe/job handles close.
- `SECURITY_CAPABILITIES` carries the exact profile SID with a null capability
  array, capability count zero, and reserved value zero. Before the one resume,
  the host must query the process token and prove AppContainer status, the exact
  SID, zero token capabilities, and zero matching loopback exemptions.
- `STARTUPINFOEXW` has four attributes: exact three-handle stdio
  `HANDLE_LIST`, zero-capability `SECURITY_CAPABILITIES`, restricted child
  policy, and `JOB_LIST`. A separately inheritable sentinel handle is excluded
  and is probed before resume by duplicating its numeric value from the
  suspended child. A failed duplicate proves invalidity; a successful duplicate
  must compare as a different object with `CompareObjectHandles`. The original
  sentinel object must be absent. Parent pipe ends are non-inheritable and all
  six pipe directions are exact.
- `CreateProcessW` uses an exact application path, mutable exact command line,
  `bInheritHandles=TRUE`, `CREATE_SUSPENDED`, `CREATE_NO_WINDOW`,
  `CREATE_UNICODE_ENVIRONMENT`, and `EXTENDED_STARTUPINFO_PRESENT`. The fully
  configured Job Object is associated atomically through `JOB_LIST`; its
  limits are queried back, the exact validated handle is passed to creation,
  and `IsProcessInJob` must confirm that same handle. `ResumeThread` must return
  the previous suspend count exactly `1` once.
- The job has kill-on-close, active process `1`, process/job memory limits,
  per-process user-time and hard CPU-rate limits, and no breakaway flags. Host
  membership is queried first: a parent outside a job needs no sacrificial
  assignment probe; a parent inside a job requires a same-limits sacrificial
  process created suspended, atomically assigned, never resumed, then
  terminated, waited, and closed. Either incompatible or incomplete branch
  fails closed.
- The run uses one monotonic absolute deadline across setup, READY, live module
  verification, ACK, response, and exit. Cleanup gets a separate bounded grace:
  kill/wait, close every handle, remove only the invocation ACL changes,
  delete the exact created profile, then prove its storage absent. Cleanup
  receives one immutable capability carrying the exact moniker/profile/bundle,
  SID digest, and captured restore-descriptor identities. The host checks the
  cleanup deadline after every step and once more at the end; any failure or
  overrun overrides success with a fixed residual-state code.
- The child environment is exactly `SystemRoot` and `WINDIR`; Python is invoked
  with `-I -S -B -u`. There is no sentinel, path, `LOCALAPPDATA`, `TEMP`, `TMP`,
  `PATH`, `PYTHONPATH`, or `PYTHONHOME` input. Actual profile and Temp routing is
  bound by the profile API and child-side denial probes, not environment trust.
- `IsWow64Process2` must report a native AMD64 host/child
  (`process_machine=UNKNOWN`, `native_machine=AMD64`). WOW64 or another native
  architecture fails closed.

## Filesystem and dependency closure

The AppContainer SID receives only inherited object/container read-execute
access to the verified bundle. The exact profile root and its exact `Temp`
child receive an inherited deny-write policy while host/SYSTEM control and the
pre-change descriptors are preserved for exact restoration. Tests require
denied bundle-root, bundle-child, profile-root, and profile-TEMP probes using
the exact AppContainer token, plus zero unapproved writable filesystem
handles. Stdout/stderr pipe handles are the only approved writable handles.
Every listed file also requires link count one, a unique volume/file-ID pair,
zero alternate data streams, and the same inspection handle held through the
immediate prelaunch recheck.

AppContainer private registry storage can be writable. This candidate makes no
registry no-persistence claim; its status is
`UNPROVEN_TRANSIENT_PROFILE_CLEANUP_REQUIRED`. A future cleanup failure keeps
all real/private decode paths locked.

After import, the worker computes a fixed five-bit READY mask: OpenCV GUI
`NONE`; exact `sys.path`; `isolated`, `no_site`, `no_user_site`,
`ignore_environment`, `dont_write_bytecode`, and `safe_path` all exact with no
`site` module; and the exact reviewed NumPy and cv2 import versions under the
bundle. No value or path is carried. While the process stays alive, the host
independently proves those origins and every loaded module path through
`EnumProcessModulesEx`/`GetModuleFileNameExW`. Non-OS modules must be under the
bundle; OS modules must be under exact System32/WinSxS roots. One live process
handle is used for enumeration and path queries and held through ACK. Paths
are never emitted.

## Sole prepared worker operation

The worker accepts one bounded binary request containing one compile-time
74-byte PNG constant (SHA-256
`7a20c683b13c4699d0a879d2a5fc7fe2478e712e1f42d613a9de8c1b5e73efe2`).
It imports only after validating that request, sends READY, waits for the
matching ACK, and then calls exactly one
`cv2.imdecode(..., IMREAD_UNCHANGED)`. It returns only a fixed seven-byte
width/height/dtype/channel/contiguity descriptor and never pixels. There is no
path, locator, arbitrary payload, transform, encode, GUI, filesystem, network,
or process command surface.

The future operational negative suite is not implemented or executed here.
Its seven authorized families remain blockers: (1) both bundle and
profile/TEMP filesystem-write denial, (2) network/loopback denial, (3) child
process denial, (4) memory-limit termination, (5) CPU-limit termination,
(6) wall-hang termination, and (7) crash containment. Current tests exercise
only metadata and mocked fail-closed state transitions; they are not native
sandbox evidence.

## Exact official archive trust anchors

`trusted_pins.py` is the sole machine-readable source for the three reviewed
archive-acquisition tuples: artifact filenames, distribution versions, sizes,
SHA-256 values, package tags, and exact official URLs. The accepted Phase 25
decision records their review provenance. The standalone worker necessarily
carries its two import-version checks; a regression test mechanically binds
them to the reviewed authority. This README does not duplicate the tuple.

The future acquisition operation must derive a new absent LocalAppData target
with the Known Folder API, reject redirects and any host/path mismatch, verify
each archive before parsing, and never use pip/scripts or `extractall`.
CPython's shipped license and an SPDX record/source reference must be retained;
all wheel `dist-info` and license files remain in the full inventory.

Final manifest/tree/worker/security-descriptor hashes are build evidence, not
portable self-authenticating pins. The production root of trust must be the
three exact archive bytes pinned in `trusted_pins.py`, deterministic safe
extraction, and the exact
reviewed generated `_pth`/worker/SBOM bytes. Expected full-tree records must be
recomputed from those inputs and compared immediately before launch. The
external manifest stays outside the bundle as evidence/cache and cannot
self-authorize a different tree.

The metadata validator intentionally does not unlock acquisition. Raw
central/local-header equality, compression/flag allowlists, non-overlap and
streamed CRC/size checks, and post-extraction ADS/hardlink/file-ID/reparse
checks are explicit P0 operational prerequisites.

The native backend must additionally bind exact handle access/direction and
inheritability queries, `IsWow64Process2`, Duplicate/CompareObjectHandles, and
same-live-process-handle module path inspection. These are modeled and tested
as evidence contracts only; no WinDLL implementation exists in the integrated
Phase 25 preparation scope.

## Intentional locks and canonical placement

`acquisition.download_or_build()`, `builder.prepare_reviewed_bundle()`,
`win32_ctypes.bind_operational_native_api()`, and `launcher.launch()` always
return the fixed preparation-only failure. No native backend file is present.

This canonical package is paired with four focused
`generator/tests/test_phase25_sandbox_*.py` modules. Its presence grants no
native-execution, filesystem-mutation, publication, or Release authority.

Run the synthetic/mocked suite without bytecode output:

```text
python -B -m unittest discover -s generator/tests -v
```
