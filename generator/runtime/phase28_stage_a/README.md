# Phase 28 Stage A canonical-layout integration candidate R5

Status: `REVIEW_READY`; preparation-only, offline, not frozen, and not canonical.

R5 preserves the twelve transferable runtime and test files from the independently
reviewed frozen R4 candidate byte-for-byte. R4 passed independent security review
with `P0/P1/P2 = 0/0/0`; R5 supersedes R4 only for target-path mapping and this
package-scoped README placement. It does not supersede R4's reviewed runtime or
test semantics.

This candidate observes only injected bytes for exactly four approved publication
endpoints: three pinned archives and the CPython SPDX sidecar. Live acquisition,
archive extraction, and build operations remain fixed-fail. No network client,
filesystem mutation, native execution, process launch, profile or ACL change,
image processing, publication, push, release, operational readiness, or acceptance
authority is implemented or granted.
