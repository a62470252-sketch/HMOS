# Decision: Accept the all-15 batch source-stage preflight

Date: 2026-08-21

Status: `ACCEPTED`

## Scope

The user authorized local preparation of the selected Artwork bank. This
record accepts the reproducible, path-redacted batch source-stage preflight for
the complete accepted 15-Artwork vertical matrix. The implementation is
`generator/runtime/batch_source_stage_preflight.py`; its tracked result is
`pipeline/all_15_batch_source_stage_preflight_v1.json`.

The command exact-hash binds the ignored `stage15.local.json` and combined
product catalog to the already accepted preparation receipt, then revalidates
all fifteen shared and six-size locator pairs. It creates fifteen opaque
16-output source-routing plans in the accepted matrix order.

## Accepted result

The exact local run completed as
`BATCH_SOURCE_STAGE_PASS_NO_DECODE_NO_RENDER`:

- `15` Artworks;
- `240` Media Master output routes;
- `105` shared-Artwork pixel routes;
- `90` exact-size geometry-evidence routes;
- `45` source-independent routes;
- aggregate plan digest
  `7113f9dc64fea6d2dd386719860c5b681581de467c55bc356ecd8aa14c2db534`.

The result is path-free. It records source content review from the exact
accepted preparation receipt, while source provenance approval and composed
visual QA remain false. Point-of-use source revalidation remains mandatory.

## Non-authority

This record does not connect `project_generator.py`, does not decode pixels,
does not render, and does not authorize a new Preview. The ordinary generator
still cannot select the batch stage. WB activity, publication, Release, push,
and any second Artwork `1042` Preview remain unauthorized. Connecting the
sealed batch/source plans to the core execution path requires a separate
explicit user authorization and a compatibility review.
