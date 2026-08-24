# Decision: Remove only exact duplicates from the old photobank copy

Date: 2026-08-24

Status: `USER_CONFIRMED_COMPLETED`

## Authorized scope

The owner authorized deletion of duplicates belonging to the old photobank.
The active photobank was fixed as:

`C:\Users\anna-\Desktop\Все картины\фото банк`

The old copy found for cleanup was:

`C:\Users\anna-\Downloads\Картины интерьерные (2)`

The previously observed desktop path
`C:\Users\anna-\Desktop\Картины интерьерные` did not exist at execution time
and was not modified.

## Safety rule

A file in the old copy was eligible for permanent deletion only when the active
photobank contained a file at the same relative path, both files had the same
byte length, and both SHA-256 hashes were identical. Both copies were checked
again immediately before deletion. The active copy was never a deletion target.

Old-only files, different-length files, different-hash files, and files with a
read/hash failure were required to remain untouched.

## Completed result

- exact duplicates deleted: `9,818`;
- bytes removed: `58,048,115,098` (`54.06 GiB`);
- deletion failures: `0`;
- active photobank files after cleanup: `9,974`;
- old-copy files retained: `115` (`174.88 MiB`);
- retained because the same path had another length: `28`;
- retained because the path existed only in the old copy: `87`;
- same-size SHA-256 mismatches: `0`;
- SHA-256 read failures: `0`.

The exact audit and deletion manifest is
`pipeline/old_photobank_duplicate_cleanup_manifest_v1.json`, SHA-256
`d341cf1ef19ddf4a6da169ea2482d6d137de7fc82cfe14866963445276808907`.
The pre-deletion manifest is retained beside it. The remaining `115` files are
not approved for automatic deletion and must be reviewed separately if further
cleanup is desired.

This cleanup did not decode image pixels, change active artwork sources, run a
Preview/render, use fast workers, call WB, create a Release, publish, upload,
push, or alter Registry/Product Data.
