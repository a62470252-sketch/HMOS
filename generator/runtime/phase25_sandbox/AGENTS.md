# Phase 25 preparation runtime instructions

This directory is canonical HMOS preparation source. It carries no native
execution, mutation, publication, or Release authority.

- Do not create, delete, or modify an AppContainer profile from this tree.
- Do not execute a native launcher, bundle installer, decoder, renderer, OCR,
  WB, publication, Git push, Release, or network path.
- Tests must use synthetic bytes and mocked path/native evidence only.
- Never put a real source path, source byte, product identity, credential, or
  independently verified artifact digest into test output.
- Real dependency facts belong only in `trusted_pins.py` after
  independent review. Exact archive pins are populated; native acquisition,
  profile/ACL mutation, and launch remain unconditionally locked.
- Mocked build/tree/ACL evidence never grants operational authority. A future
  backend must recompute it from the exact archives and reviewed generated
  bytes, then revalidate the real tree and security semantics prelaunch.
- Every raised error must be a fixed value-free code.
