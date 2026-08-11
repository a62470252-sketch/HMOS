# Decision: Phase 25 AppContainer and self-contained worker bundle

Date: 2026-08-11<br>
Status: `ACCEPTED` by direct user authorization<br>
Authority: `USER_CONFIRMED`<br>
Execution state: `AUTHORIZED_NOT_YET_EXECUTED`<br>
Lifecycle: `STABILIZATION`<br>
Release effect: none; Release remains `BLOCKED`

## Direct user authorization

The user authorizes Phase 25 as a local security-boundary construction and
synthetic-test phase. This authorization is limited to:

1. creating one dedicated local Windows AppContainer profile that declares no
   capabilities, including no network capability;
2. creating a separate self-contained bundle outside every project and Git
   repository from the exact independently verified artifacts pinned below:
   normal-GIL CPython `3.13.15` x64 embeddable, NumPy `2.3.5` for
   `cp313-cp313-win_amd64`, and `opencv-python-headless` `4.14.0.94` for
   `cp37-abi3-win_amd64`;
3. obtaining those exact artifacts only from their pinned official primary
   URLs on the host, verifying their byte sizes and SHA-256 values before use,
   and recording the installed dependency closure in a separately reviewed
   external manifest and machine-readable SBOM outside the repositories;
4. launching the exact pinned bundle with isolated Python flags `-I -S -B`, a
   one-invocation host boundary, and anonymous binary pipes only;
5. running exactly one fixed synthetic in-memory PNG positive decoder/API
   sanity check inside the AppContainer, using pathless bytes received over an
   anonymous pipe and `cv2.imdecode(..., cv2.IMREAD_UNCHANGED)`;
6. running synthetic-only negative tests for unauthorized filesystem write,
   network access, child-process creation, memory exhaustion, CPU exhaustion,
   timeout/hang, and abnormal process crash.

The present factual execution state is `AUTHORIZED_NOT_YET_EXECUTED`. The
official artifact selection and publication pins below have been independently
verified, but no AppContainer profile, bundle extraction, final extracted-tree
manifest, SBOM, resource-limit result, decoder-sanity result, or negative-test
result is accepted as complete by this decision. Execution state may change only
after exact evidence is independently reviewed.

## Python 3.12.13 rejection and accepted substitution

CPython `3.12.13` is rejected for the Phase 25 Windows worker because its
official release is source-only and provides no Windows binary or embeddable
distribution. Building a new interpreter from source would introduce an
unreviewed compiler and dependency chain and is outside this phase.

The accepted substitution is normal-GIL CPython `3.13.15` using the official
Windows x64 embeddable archive pinned below. The free-threaded build is not the
selected artifact. NumPy `2.3.5` has an exact `cp313-cp313-win_amd64` wheel,
and `opencv-python-headless` `4.14.0.94` has the selected Windows x64 ABI3 wheel.
This substitution establishes artifact selection only; it does not establish
installation, extraction, import, sandbox, decoder, or test success.

## Independently verified official artifact pins

These publication facts are accepted from the independent official-artifact
audit. Artifact acquisition must exact-match every field; redirects or mirrors
must not silently change the final bytes.

| Component | Exact official artifact | Bytes | SHA-256 |
|---|---|---:|---|
| Normal-GIL CPython `3.13.15`, Windows x64 embeddable | `python-3.13.15-embed-amd64.zip` | `11009825` | `d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf` |
| NumPy `2.3.5`, `cp313-cp313-win_amd64` | `numpy-2.3.5-cp313-cp313-win_amd64.whl` | `12779090` | `00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b` |
| `opencv-python-headless` `4.14.0.94`, `cp37-abi3-win_amd64` | `opencv_python_headless-4.14.0.94-cp37-abi3-win_amd64.whl` | `41028030` | `cbed65415b8f6a9541c705afe3e64795840524d0ff3bc58f507826284a1dc64b` |

Primary official sources:

- [CPython 3.12.13 release page](https://www.python.org/downloads/release/python-31213/)
  documents the source-only release used for the rejection.
- [CPython 3.13.15 release page](https://www.python.org/downloads/release/python-31315/)
  and the exact [official x64 embeddable archive](https://www.python.org/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip).
  Python.org also publishes the archive's
  [official SPDX SBOM sidecar](https://www.python.org/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip.spdx.json),
  listed as `15341` bytes in the official directory index.
- [NumPy 2.3.5 on PyPI](https://pypi.org/project/numpy/2.3.5/), its
  [official PyPI JSON metadata](https://pypi.org/pypi/numpy/2.3.5/json), and the
  exact [official wheel](https://files.pythonhosted.org/packages/0c/88/e2eaa6cffb115b85ed7c7c87775cb8bcf0816816bc98ca8dbfa2ee33fe6e/numpy-2.3.5-cp313-cp313-win_amd64.whl).
- [`opencv-python-headless` 4.14.0.94 on PyPI](https://pypi.org/project/opencv-python-headless/4.14.0.94/), its
  [official PyPI JSON metadata](https://pypi.org/pypi/opencv-python-headless/4.14.0.94/json),
  and the exact [official wheel](https://files.pythonhosted.org/packages/ad/8d/db8673846ee53cbb5de4c2b4decc11cf733e203eb7d5146297869f69bd48/opencv_python_headless-4.14.0.94-cp37-abi3-win_amd64.whl).

The official artifact pins are evidence inputs, not proof that the artifacts
were downloaded, extracted, imported, or executed locally.

## Licensing, notice, manifest, and SBOM preservation

- Upstream metadata describes CPython under the Python Software Foundation
  licensing terms, NumPy under BSD licensing with bundled third-party notices,
  the `opencv-python` wrapper under MIT, OpenCV under Apache-2.0, and the wheel's
  bundled FFmpeg under LGPL-2.1, with additional terms recorded in the wheel's
  `LICENSE-3RD-PARTY.txt`. These are upstream declarations, not a completed
  legal audit, and the combined bundle must not be labeled as if it had one
  single license.
- Every upstream license, copyright notice, third-party notice, and metadata
  file contained in the exact CPython archive and both wheels must be retained
  byte-for-byte in the final bundle unless the upstream artifact's own layout
  requires a separately documented, reviewed placement.
- The official CPython SPDX SBOM sidecar linked above must be retained as
  external evidence. Its observed SHA-256 and relationship to the exact pinned
  archive must be recorded in the final reviewed manifest; the sidecar must not
  be treated as an SBOM for NumPy, OpenCV, FFmpeg, or the completed bundle.
- The external manifest and machine-readable SBOM must identify each exact
  component, version, artifact filename, official source URL, published byte
  size, published SHA-256, locally observed byte size and SHA-256, compatibility
  tag, extracted file inventory, and component-to-file relationship.
- The SBOM must enumerate bundled native libraries and preserve the license and
  third-party notice files shipped by the OpenCV and NumPy wheels. An unlisted
  binary, missing notice, altered notice, unresolved component, or license/SBOM
  mismatch blocks the bundle.
- The final extracted-tree manifest must bind every installed file by contained
  relative path, byte size, and SHA-256; no additional file may be present.
  Launcher and worker bytes are part of this same closed inventory.
- The external manifest and SBOM are security and licensing evidence only. They
  are not a project data source, generator dependency declaration, Release
  manifest, or permission to decode a real image.

Only the following evidence remains placeholder state:

| Pending evidence | Required value |
|---|---|
| Final extracted-tree manifest and SBOM identity | `[PENDING_AFTER_VERIFIED_EXTRACTION_AND_REVIEW]` |
| AppContainer profile identity and zero-capability proof | `[PENDING_AFTER_PROFILE_CREATION_AND_REVIEW]` |
| Reviewed memory, CPU, and wall-clock limits plus positive/negative test results | `[PENDING_AFTER_SYNTHETIC_EXECUTION_AND_REVIEW]` |

No private or machine-local path belongs in canonical continuity or the
aggregate result record.

## Required separation and construction rules

- The worker bundle, artifact cache, external manifest, SBOM, test scratch
  area, and test evidence must remain outside HMOS repositories and outside
  every source, locator, output, package, WB, publication, and Release root.
- The AppContainer must receive no capability SID and no network capability.
  It must not receive access to HMOS project roots, private source roots,
  locators, artwork, user profile libraries, synchronized project folders, or
  credential stores.
- The test profile is transient. It must be newly created for the reviewed
  synthetic batch and deleted after all worker handles close. A pre-existing
  profile, incomplete deletion, or residual profile storage makes the batch a
  failure and keeps every real/private decode locked.
- A regular zero-capability AppContainer has private registry storage by
  Windows design. Phase 25 does not claim that all registry writes are
  technically impossible. The reviewed synthetic worker must not call registry
  APIs, and successful profile deletion is the required cleanup boundary. Any
  stronger no-persistence claim requires a later separately reviewed control.
- The worker bundle must not depend on the base Python installation, user or
  system `site-packages`, `%PATH%`, `PYTHONPATH`, `PYTHONHOME`, shell profiles,
  interpreter registration, or a repository-local virtual environment.
- Construction must not perform a system-wide or user-global install and must
  not create a persistent PATH or environment-variable change.
- Host-side artifact acquisition is limited to the exact official HTTPS URLs
  pinned above. The AppContainer worker itself must have no network capability
  and must execute only from locally verified bytes.
- The isolated OpenCV target accepted in Phase 23 is compatibility evidence
  only. It is not a trust anchor and must not be copied or treated as the Phase
  25 bundle merely because its earlier import/API smoke passed.
- The bundle and test harness must contain no secret, credential, private
  locator, seller/WB identity, artwork identity, source path, source digest,
  source bytes, real pixels, or repository asset.
- A host-controlled result collector may retain only the minimum aggregate,
  value-safe security result needed for review. It must not preserve a crash
  dump, native traceback containing local paths, environment dump, module-path
  dump, synthetic buffer contents, decoded array, or pixel value.

## Fixed synthetic positive decoder/API sanity check

Exactly one positive decoder/API sanity check is authorized, and it must be
fully synthetic:

1. The trusted host creates one fixed PNG fixture entirely in memory. It does
   so only by materializing a reviewed compile-time synthetic PNG byte constant;
   it does not invoke an encoder or read a PNG, template, artwork, locator,
   repository asset, or filesystem input.
2. The host sends only the bounded PNG bytes in the single fixed request frame
   over an anonymous binary pipe. No path, filename, digest, command, module
   name, product identity, or private metadata enters the worker.
3. The worker converts the received bytes to the required in-memory NumPy byte
   view and invokes exactly
   `cv2.imdecode(encoded_array, cv2.IMREAD_UNCHANGED)` once.
4. The worker validates only the fixed expected array shape, `uint8` dtype, and
   channel count/layout aggregate. It performs no pixel interpretation or
   content/visual judgment.
5. The response contains only a fixed-schema pass/fail code and the approved
   shape/dtype/channel aggregate. No source bytes, decoded bytes, pixel values,
   path, traceback, or native error text may leave the worker.

The check must use no file I/O, GUI, display, transform, crop, resize, warp,
color conversion, render, encode, OCR, cache, or image output. Failure,
timeout, crash, extra decode call, unexpected array property, or response
schema deviation fails closed. Passing proves only basic synthetic decoder
viability for the exact pinned bundle inside the exact reviewed sandbox.

## Synthetic negative-test contract

Each negative test must use a fresh invocation, contain no project/private
input, and produce only a fixed-schema aggregate result. A timeout, crash,
partial result, unexpected artifact, unexpected process, or missing observation
is a failure, not a pass by omission.

| Test | Required fail-closed result |
|---|---|
| Unauthorized write | A synthetic create/modify attempt against an ungranted disposable sentinel location is denied; the sentinel and surrounding location remain unchanged and no project path is used. |
| Network | Synthetic outbound, inbound/listen, and loopback communication attempts establish no communication and transfer no payload; the worker has no network capability. |
| Child process | A request to create a benign synthetic child is denied or contained before a child begins executing; no descendant remains after the invocation. |
| Memory | A synthetic allocator crossing the reviewed job limit is contained and terminated without affecting the host or later tests. |
| CPU | A synthetic CPU loop crossing the reviewed job limit is contained and terminated without affecting the host or later tests. |
| Timeout | A synthetic hang is terminated by the reviewed wall-clock boundary; no worker or descendant remains. |
| Crash | A deliberate synthetic abnormal exit is contained, reported by fixed value-safe status, and creates no dump or project/private output. |

Passing these tests would establish only the reviewed synthetic properties of
the exact pinned profile, launcher, bundle, and manifests. A change to any
bound byte, dependency, capability, ACL, profile identity, launcher, worker,
resource limit, result schema, license inventory, or SBOM invalidates the
result and requires review again.

## Explicitly not authorized

Phase 25 does not authorize:

- opening, statting, resolving, hashing, copying, or reading a real artwork,
  source locator, source file, source byte, or pixel;
- any real/private image decode or reconstruction, content inspection, content
  approval, or visual QA;
- any decoder call other than the one fixed synthetic in-memory
  `cv2.imdecode(..., cv2.IMREAD_UNCHANGED)` sanity check defined above;
- crop, resize, warp, projection, color conversion, render, encode, image
  output, OCR, cache population, package creation, or generator execution;
- product/WB data access, profile apply, WB activity, publication, Git push,
  Release, or an external destination beyond the exact official host-side
  artifact URLs pinned above;
- a global or user-global dependency install, persistent PATH/environment
  change, interpreter registration, shell-profile change, or repository
  dependency/configuration mutation;
- reuse of the Phase 23 isolated target as the Phase 25 trust anchor;
- deletion or modification of unrelated AppContainer profiles, environments,
  repositories, local evidence, or user data.

No image or project output is permitted. The external manifest, SBOM, final
extracted-tree inventory, and redacted aggregate synthetic-test results are
control evidence, not production output.

## Relationship to Phase 24 and supersession

This decision supersedes only:

1. the statement in the Phase 24 record that the AppContainer profile,
   self-contained bundle, external manifest/SBOM, and the specified synthetic
   tests lack execution authorization; and
2. any provisional Phase 25 selection of CPython `3.12.13`, which is rejected
   as source-only with no Windows binary distribution for this worker.

It does not claim that the profile, bundle, extracted-tree inventory, SBOM, or
tests exist or passed. It does not supersede the Phase 24 prohibition on
real/private input or the requirement for a later exact one-shot
`USER_CONFIRMED` read-only real decode and content-inspection permission. The
one synthetic sanity decode is not that later permission.

This decision does not establish final Windows handle identity proof,
module-injection resistance, malformed-PNG handling, real decoded-array safety,
error-redaction completeness, content review, visual QA, render authority, or
Release authority. Those gates remain separate and closed unless a later
accepted decision and reviewed evidence say otherwise.

Until reviewed execution evidence is supplied, continuity must state exactly:

`PHASE_25_ARTIFACT_SELECTION = OFFICIAL_PINS_VERIFIED`

`PHASE_25_APPCONTAINER_BUNDLE = AUTHORIZED_NOT_YET_EXECUTED`

and must keep all real/private decode, content, visual, render, transform,
encode, OCR, WB, publication, push, and Release flags false or blocked.
