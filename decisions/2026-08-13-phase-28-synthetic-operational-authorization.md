# Decision: Phase 28 synthetic operational authorization

Date: 2026-08-13<br>
Status: `USER_CONFIRMED`<br>
Authority state: `USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED`<br>
Technical state: `TECHNICAL_PREREQUISITES_BLOCKED`<br>
Lifecycle: `STABILIZATION`<br>
Release effect: none; Release remains `BLOCKED`

## Direct authorization

The user directly authorizes the bounded synthetic Windows security operation
already defined by Phase 25 and prepared by Phases 26–27. The authorization is
limited to:

1. acquiring only the exact pinned official normal-GIL CPython `3.13.15` x64
   embeddable archive, NumPy `2.3.5` cp313 x64 wheel, headless OpenCV
   `4.14.0.94` ABI3 x64 wheel;
2. verifying those bytes and building the isolated bundle outside every HMOS
   repository, source, locator, output, WB, publication, and Release root;
3. creating only the transient zero-capability AppContainer profile and scoped
   ACLs required for the reviewed synthetic batch;
4. running only the fixed synthetic in-memory PNG check and seven synthetic
   negative-test families, with no real/private image or project input; and
5. deleting temporary profile/ACL/bundle-test state and producing the required
   value-safe cleanup and residual-state proof.

## Authority is not readiness

This permission closes only the separate operational-authority gate referenced
by Phase 27. It does not certify the backend, measurements, bundle, profile,
ACLs, supervisor, Job, workers, module/DLL closure, recovery, cleanup, or test
results. Current state remains exactly
`USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED` and
`TECHNICAL_PREREQUISITES_BLOCKED`.

Execution must remain fail-closed in three gates:

- Stage A — exact official-artifact observation and evidence binding, without
  extraction, native loading, profile/ACL mutation, or worker execution;
- Stage B — operational backend implementation, independent review, runtime
  measurement and case-specific limit calibration, without declaring the
  final batch passed; and
- final synthetic run — only after both prior gates pass, using the exact
  reviewed identities and producing cleanup/residual proof.

Failure or identity drift at any gate stops the operation. Passing one gate
does not imply that a later gate passed.

## Explicit exclusions

This decision does not authorize any opening, resolving, statting, hashing,
copying, reading, or decoding of real/private artwork, source, locator, pixel,
product/WB input, credential, or repository asset. It does not authorize real
content inspection, visual QA, rendering, transformation, encoding, OCR,
package emission, WB activity, publication, Release, Git push, global install,
persistent environment change, or unrelated profile/ACL/data modification.

A future real/private decode still requires a separately worded exact one-shot
direct user confirmation after the synthetic evidence passes independent
review.

## No-action record

This authority record itself performed no network request, download,
extraction, bundle construction, native call, filesystem mutation, profile,
ACL, loopback, Job, process, worker, decoder, synthetic test, cleanup, or
residual scan. It read no real/private input. The operational result remains
not yet executed.

## Supersession

This decision supersedes only the Phase 27 statement that a separate explicit
operational authorization was still missing. It does not supersede frozen
Phase 27 R5 preparation bytes or their safety locks, does not widen Phase 25,
and does not supersede any real/private-input, WB, publication, push, or
Release prohibition.
