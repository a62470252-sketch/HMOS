# Phase 26 preparation runtime instructions

This directory is canonical-compatible HMOS preparation source derived from
the reviewed Phase 25 base. It carries no native execution, mutation,
publication, or Release authority.

- Keep every native, network, filesystem-mutation, profile, ACL, process,
  archive-extraction, and bundle-build surface unconditionally locked.
- Executable code is limited to structurally pure parsers, validators, schema
  constructors, and ABI assertions. Tests use synthetic in-memory values only.
- Do not load a DLL, download anything, inspect a local/private source, invoke
  a caller callback, or materialize an operational worker/payload.
- Every non-pure operational surface must fail with the fixed preparation-only
  error as its first executable statement.
- Tests and reviews may inspect only the explicit Phase 26 runtime/test scope;
  unrelated repository, rescue, binary, archive, or private material is out of
  scope.
- Phase 27 external supervisor/WAL evidence and a separate reviewed unlock are
  mandatory before any operational action.
