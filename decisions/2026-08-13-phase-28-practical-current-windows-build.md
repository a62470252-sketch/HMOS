# Decision: Phase 28 practical current-Windows bundle

Date: 2026-08-13<br>
Status: `USER_CONFIRMED`<br>
Practical build state: `PASS_PRACTICAL_CURRENT_WINDOWS`<br>
Strict clean-room/AppContainer state: `SEPARATE_OPTIONAL_ASSURANCE_TRACK_NOT_COMPLETED`<br>
Lifecycle: `STABILIZATION`<br>
Release effect: none; Release remains `BLOCKED`

## Direct user decision

After reviewing the cost and purpose of a clean Windows/VM proof, the user
rejected that infrastructure for the present task and directed HMOS to continue
the practical isolated build on the current computer. This decision therefore
separates two outcomes:

- the practical dependency bundle and synthetic compatibility check may run on
  the current Windows installation with an explicit environment limitation;
- a clean-room, fully closed-module, transient-AppContainer security proof is a
  separate optional assurance track and is not claimed by the practical result.

This supersedes only the earlier requirement that the practical dependency
build itself wait for completion of the strict Stage A/Stage B/AppContainer
proof. It does not invalidate the earlier preparation work and does not turn a
practical smoke result into a clean-room security attestation.

## Exact completed practical result

The build acquired only the four accepted official files and observed the
following exact publication facts:

| Component | Bytes | Observed SHA-256 | Result |
|---|---:|---|---|
| CPython `3.13.15` normal-GIL x64 embeddable ZIP | `11009825` | `d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf` | published size/hash matched |
| NumPy `2.3.5` cp313 x64 wheel | `12779090` | `00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b` | published size/hash matched |
| headless OpenCV `4.14.0.94` ABI3 x64 wheel | `41028030` | `cbed65415b8f6a9541c705afe3e64795840524d0ff3bc58f507826284a1dc64b` | published size/hash matched |
| CPython archive SPDX sidecar | `15341` | `ba428f93acb06764f0005246f8ca48bb1c04feef64ce7db0b177fb2fd371c423` | accepted URL/size matched; digest first observed locally |

All three archives passed standard ZIP CRC validation and practical extraction
checks: bounded member/file totals, no encrypted members, no symbolic links,
no duplicate or traversal paths, and no global/user installation. The former
strict raw-ZIP evidence observer rejected the official archives under its
narrow metadata policy; that observer result is not represented as passing and
is not used as the practical compatibility criterion.

The isolated bundle contains exactly `1047` manifest-bound files totalling
`181036134` bytes. Its tree SHA-256 is
`f47895ded71b5de6ffeb29acaadf13d90c2ef7df942c4b515670857336218986`.
The external bundle manifest SHA-256 is
`2ddc6526e154b06a2734e68bd807950f97eeeef4a8cec0fd600e08557d31a74d`.
It retains upstream license/third-party notice files and includes a
machine-readable SPDX 2.3 bundle inventory with `47` packages, `1046`
non-SBOM file records, SHA-1/SHA-256 file checksums, package verification codes
for analyzed components, and explicit component/file/dependency relationships.
Where exact license provenance cannot be concluded from shipped evidence, the
inventory deliberately records `NOASSERTION`; it is an inventory, not a legal
compliance opinion. Its SHA-256 is
`54c37213b030bd3c9464693ae2498d66219c44caa157fd1f082c0a923b030f3d`.
The upstream CPython SPDX sidecar is retained separately as upstream evidence.

The exact embedded interpreter was launched with `-I -S -E -B`. It imported
NumPy `2.3.5` and OpenCV `4.14.0` from the isolated bundle and decoded only the
fixed in-memory synthetic PNG. The result was `3 x 2`, three-channel,
`uint8`, C-contiguous, with no pixel payload retained. The synthetic result
SHA-256 is
`153fb1fc7924cb26b9bd6cd2169c11a70a655aac4840f5205ed97a600c32d5fb`.
The final practical result record SHA-256 is
`93880652d1286ed68c2330002df84efd5d830cc0f4aa7998b66f531d5bd7a363`.
Independent bounded review returned `P0/P1/P2 = 0/0/0` for this practical
functional scope. The freeze record SHA-256 is
`d1c8447e190110adca26a82367c91f55baaff22bb64cce123a4825f94cad696f`.

## Exact limitations

- No AppContainer profile or capability boundary was used in this practical
  run.
- The current Windows process/module environment is not asserted to be a
  clean-room or closed-module environment.
- No global or user-global dependency install, persistent `PATH` or environment
  change, registry integration, or repository-local runtime was created.
- No real/private artwork, source locator, product/WB input, credential, real
  pixel, renderer, OCR, publication, WB action, Git push, or Release operation
  was used or unlocked.
- This result proves practical bundle integrity and synthetic import/decode
  compatibility only. It is not an accredited certificate, malware assessment,
  production approval, or permission for a real/private decode.

## Result handling

The bundle, downloaded artifacts, complete file manifest, SPDX inventories,
and smoke result remain together in one separately located external task
directory outside HMOS repositories. Canonical project memory records only
aggregate identities and limitations, not a machine-local path.
