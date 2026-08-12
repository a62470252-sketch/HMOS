# Phase 27 supervisor/WAL canonical integration R5

Status: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`

Source authority is clean canonical commit
`798ba2e3e9013b6374a75fc0f1dfad02b2a2d784` plus frozen R4 preparation
evidence. R4 passed `42/42` focused tests and independent security review
`P0/P1/P2 = 0/0/0`.

R5 is a canonical-layout-only adaptation. The 16 Python runtime files are
byte-identical to frozen R4. The package name is
`generator.runtime.phase27_supervisor_wal`; five tests change only their import
or AST package locator accordingly. R4 root and runtime instruction files are
reconciled into this single directory `AGENTS.md`, removing their otherwise
unavoidable canonical target collision. R4 root `README.md` is adapted here.

Canonical placement is exact:

- runtime and documentation: `generator/runtime/phase27_supervisor_wal/`;
- focused tests: `generator/tests/test_phase27_*.py`.

This candidate does not create or run a process, Job Object, profile, ACL,
recovery vault, file, archive, network connection, decoder, or worker. Shape
validation remains untrusted and unauthenticated; it never claims a real seal.
The protected vault, MAC/AEAD/key protection, durable storage, native bindings,
live recovery, and broader operational A-J matrix remain future reviewed work.

Focused verification is bytecode-disabled:

```text
python -B -m unittest discover -s generator/tests -p "test_phase27_*.py" -v
```

No canonical file is modified by this isolated candidate. A separate explicit
integration authorization remains required.
