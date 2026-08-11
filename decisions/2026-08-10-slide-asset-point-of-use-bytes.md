# Decision: point-of-use byte identity for slide assets

Date: 2026-08-10<br>
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`

## Decision

A slide template or lighting template is not trusted merely because its path
was contained and its hash was checked during no-write preflight. Any future
decoder path must consume the exact bytes reverified at point of use.

The active-development contract is:

1. Preflight resolves the effective format-specific slide, ignores any supplied
   resolved-hash field, hashes the actual contained asset, and returns a separate
   internal project copy carrying that result.
2. Point-of-use binding requires the exact preflight SHA-256 before it performs
   path or file access.
3. The asset must be a contained, regular, non-reparse PNG below the selected
   local or Approved base. Absolute paths, traversal, unsafe Windows names,
   unsupported formats, empty files, and oversized files fail closed.
4. The file is read with before/after identity checks. Point of use re-resolves
   the same path, repeats the stable read and hash, and rejects any changed,
   deleted, redirected, or replaced asset.
5. The image decoder receives those verified in-memory bytes. It must not reopen
   the path. A cached decoded image may be returned only after the current file
   has been reread and reverified against the same digest.
6. Configured artwork-selected `template_variants` remain blocked because their
   selection occurs after the certified effective-slide boundary.

Handles and summaries must not reveal local paths, content, or digests. Errors
are fixed and value-free.

## Explicit limits

This contract is wired behind the existing stabilization execution lock. Both
the artwork-processing entry point and the verified decoder path retain a
technical lock before asset/image/output I/O. The contract records
`render_execution_allowed=false` and `release_execution_allowed=false`.

It does not approve asset content, wording, claims, artwork crops, source
provenance, Hero projection, continuous-wrap corners, product depth, OpenCV,
OCR, visual QA, Release, package emission, WB upload, or network push. It does
not expand the two narrow Phase 12 certificates beyond `05/vertical` and
`11/vertical`, and it does not make the full `10+1` policy pass.

## Supersession

This decision closes the previously recorded template file-change race at the
byte-handoff boundary. It does not supersede the Phase 10 asset-hash decision,
the Phase 12 neutral certificates, or any accepted product/data/geometry rule.
