# Phase 25 — AppContainer worker-bundle preparation

Date: 2026-08-12<br>
Result: `PREPARATION_ONLY_NO_NATIVE_EXECUTION`<br>
Authority: `ACCEPTED` by direct user authorization<br>
Execution state: `AUTHORIZED_NOT_YET_EXECUTED`<br>
Lifecycle: `STABILIZATION`<br>
Release: `BLOCKED`

## Scope recorded

The user directly authorized a narrowly bounded Phase 25 local security phase:
one transient zero-capability Windows AppContainer profile; one separately
located self-contained Python + NumPy + headless OpenCV bundle; official pinned
artifact acquisition; one fixed pathless synthetic in-memory PNG decode; and
seven synthetic-only negative-test families.

This record does not claim that the authorized native operation has happened.
At this preparation checkpoint, no artifact was downloaded, no bundle was
extracted, no external installed-tree manifest or completed bundle SBOM was
created, no AppContainer profile was created or deleted, no ACL or loopback
setting was changed, no child was launched, and no native positive or negative
test was run.

## Official artifact selection

The independent primary-source audit selected and pinned:

| Component | Artifact | Bytes | SHA-256 |
|---|---|---:|---|
| Normal-GIL CPython `3.13.15` x64 embeddable | `python-3.13.15-embed-amd64.zip` | `11009825` | `d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf` |
| NumPy `2.3.5` for CPython 3.13 x64 | `numpy-2.3.5-cp313-cp313-win_amd64.whl` | `12779090` | `00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b` |
| Headless OpenCV `4.14.0.94` Windows x64 ABI3 | `opencv_python_headless-4.14.0.94-cp37-abi3-win_amd64.whl` | `41028030` | `cbed65415b8f6a9541c705afe3e64795840524d0ff3bc58f507826284a1dc64b` |

CPython `3.12.13` was rejected for this Windows worker because the official
release is source-only and provides no Windows embeddable binary. Selecting
normal-GIL CPython `3.13.15` establishes publication compatibility only. It is
not evidence of local acquisition, extraction, import, sandboxing, or decoder
success.

## Preparation implementation result

The isolated preparation candidate provides validation, acquisition,
safe-extraction, wire-protocol, worker, storage/ACL, Win32 ABI, and launcher
state contracts with mocked synthetic tests. Its result status is
`PREPARATION_ONLY_NO_NATIVE_EXECUTION`. The native WinDLL backend and the
operational seven-family negative suite are intentionally absent or locked.

The immutable R1 checkpoint contained `16` files / `189373` bytes and passed
`40/40` focused mocked tests, including an independent root rerun. Independent
R1 review returned preparation `APPROVE_WITH_P2_FOLLOW_UP`, operational/native
unlock `REJECTED_HARD_LOCKED`, and `P0/P1/P2 = 0/0/3`.

The three R1 P2 findings were: duplicated exact dependency pins outside the
declared sole machine-readable authority; incomplete unsigned pointer-range and
boolean rejection in the Win32 contract; and incomplete explicit rejection of
root-normalized `.` / `./` archive paths. Therefore the R1 identity above is
frozen evidence only and is superseded by the corrected R2 preparation
candidate.

R2 fixed the three R1 findings, but independent R2 review returned one further
preparation-level P2: worker-required dependency versions were not yet
mechanically tied to the sole reviewed archive-tuple authority. R2 is therefore
also superseded evidence. R3 fixed all `3/3` R1 and `1/1` R2 findings, passed
final security review, and established this exact-copy integration baseline:

- canonical generator suite: `324/324 PASS` in the normal environment with
  `-B -m unittest discover -s generator/tests -q` (`54.538 s`);
- pipeline suite: `77/77 PASS`;
- stabilization baseline suite: `19/19 PASS`;
- unique integrated-preparation total: `420/420 PASS`; the focused `42/42`
  tests are included in the generator `324/324` and are not counted twice.

A later staged diff-check found exactly one nonsemantic extra EOF blank byte in
`generator/runtime/phase25_sandbox/__init__.py`. R3 is superseded only for this
exact payload-hygiene finding; it is not superseded for behavior, security, or
test failure. Immutable R4 removes that one byte, keeps the other 15 files
byte-identical to R3, and has this unambiguous identity:

- payload files: `16`;
- payload bytes: `191076`;
- packaged `PAYLOAD_SHA256SUMS.txt` SHA-256:
  `e08faf05650632593009ec7bf65c6b24cffcbad06a6e9573349cd5b6993679e3`;
- manifest entries verified: `16/16`;
- `PHASE25_R4_READY.marker` SHA-256:
  `bc081bb4b65d4a6a5246f3ecbd5ea2dfeea72da4c108b6d439223466c74790a2`;
- focused mocked tests: `42/42 PASS`;
- Python AST parse: `14/14 PASS`;
- corrected R1/R2 P2 findings: `4/4`;
- corrected R3 staged diff-check finding: `1/1`;
- final independent R4 review: `APPROVE_PREP_INTEGRATION`,
  `P0/P1/P2 = 0/0/0`; operational/native execution remains separately
  `HARD_LOCKED_UNAPPROVED`.

Because the R4 delta is only that nonsemantic EOF byte, generator suite
cardinality remains expected/unchanged at `324`. The completed `420/420` result
above remains the R3 exact-copy integration baseline; no fresh R4 full-suite
execution is claimed.

A later canonical-status review found one P1: R4 still described the already
staged canonical preparation source as an isolated/noncanonical R3 candidate
and described this atomic commit as pending. R4 is superseded for that wording
defect. R5 corrects only
`generator/runtime/phase25_sandbox/AGENTS.md`,
`generator/runtime/phase25_sandbox/README.md`, and the active continuity status
statements. Executable preparation logic, tests, security semantics, native
state, and every hard lock are unchanged. R5 is integrated by this atomic local
commit; no push. No commit hash is asserted inside the commit itself. No native
backend or native execution result is included in this preparation integration.

## Prepared security contract, not native proof

The preparation contract requires all of the following to fail closed before a
future one-time synthetic batch can proceed:

1. exact official HTTPS host/path, size, and SHA-256 verification before safe
   extraction, with no pip execution, redirects, mirrors, or unlisted files;
2. deterministic full-tree reconstruction from the three verified archives and
   fixed reviewed generated bytes, with licenses, notices, CPython SPDX
   evidence, external manifest, and machine-readable bundle SBOM preserved;
3. a newly created fixed AppContainer profile, exact SID, zero capabilities,
   zero loopback exemptions, exact inherited handle list, restricted child
   policy, and atomic Job Object association before the one resume;
4. read-execute-only bundle access, denied bundle/profile/TEMP writes, bounded
   memory/CPU/wall time, active-process limit one, kill-on-close, and complete
   handle/profile cleanup;
5. isolated `-I -S -B -u` Python startup with an exact minimal environment,
   exact `sys.path`, no host/user site injection, and live loaded-module origin
   verification;
6. one fixed pathless synthetic PNG request and exactly one
   `cv2.imdecode(..., cv2.IMREAD_UNCHANGED)` call, returning only the approved
   shape/dtype/channel aggregate;
7. fresh-process synthetic negative observations for filesystem write,
   network/loopback, child process, memory, CPU, timeout/hang, and crash.

The profile is transient, but Windows AppContainer private registry storage can
be writable by design. Phase 25 therefore makes no claim that all registry
writes are technically impossible. The worker must not call registry APIs, and
successful profile deletion plus absence of residual profile storage is the
required cleanup boundary.

## Canonical and data boundary

This continuity overlay is prepared against clean local canonical commit
`0f22fc20894639fe7f63bea9b8967cfbecfe0ee9` on
`codex/stabilization-20260809`. The reviewed Phase 25 preparation source and
these nine continuity documents are integrated by this atomic local commit; no
push was performed. R5's runtime correction is wording-only in `AGENTS.md` and
`README.md`; it does not change preparation behavior or authority.

No real artwork, private source, locator, source path, source digest, source
byte, real pixel, product/WB identity, credential, project asset, or output was
opened or supplied to this work. No render, transform, encode, OCR, cache,
package, WB action, publication, push, or Release action occurred.

## Retained locks and next gate

Phase 25 supersedes only the Phase 24 statement that the AppContainer/bundle
construction and named synthetic tests lacked user authorization. It does not
supersede Phase 24's real/private-input prohibition and is not the later exact
one-shot real decode permission.

The local preparation integration is complete through this atomic local commit
with no push. The next gate is not another integration commit: native
acquisition, bundle/profile creation, and the synthetic
positive/negative batch remain unexecuted until a separately reviewed
operational backend and execution evidence exist. Real/private decode requires
a later separately worded direct user permission even after every synthetic
Phase 25 gate passes.

`source_content_reviewed`, `visual_qa_passed`,
`real_decode_execution_allowed`, `render_execution_allowed`,
`package_execution_allowed`, `wb_action_allowed`, `publication_allowed`,
`push_allowed`, and `release_execution_allowed` remain false.
