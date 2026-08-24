# Decision: Restore the full photobank key and source-search priority

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Decision

The user confirmed that one Artwork must not be identified by its number alone.
The exact operational identity is:

`seller type + shape family + Artwork number`

For example, the pilot identity is `КИ|RECT|1042`, while its six exact seller
articles remain `КИ1042(<size>)`. A same-number `SQUARE`, `RECT`, or different
seller-type record is a different Artwork identity and may never be merged by
number alone.

The exact source-search priority under the user-selected `фото банк` is:

1. the six explicitly selected primary folders: `ки по горизонтали`,
   `КИ прямоуг. 1 - 1000`, `КИ прямоуг. 1000 - 2000`,
   `КИ прямоуг. 2000 - 3000`, `КИ прямоуг. 3000-4000`, and
   `КИ прямоуг. 4000-5000 (1)`;
2. `РЕДАКТИРОВАННЫЕ` only when no exact primary candidate exists;
3. `НЕРЕДАКТИРОВАННЫЕ` only when neither earlier tier contains an exact
   candidate.

Within every tier, a candidate must still match the full seller-type, family,
and number identity. Folder priority never permits a fuzzy same-number match.

## Current selected-15 result

The exact workbook `заморозка карточек по несоответствию фотобанка.xlsx` was
read without modification and matched its registered SHA-256. All `15` selected
identities are exact `КИ|RECT|<number>` keys, and none is among the workbook's
`393` frozen keys.

Every selected identity has exactly one candidate in the first search tier.
Only `6/15` historically bound source hashes match those primary candidates;
`9/15` do not. Therefore the earlier all-15 preparation receipt remains valid
historical evidence for its old byte set but is no longer sufficient execution
evidence under the restored search rule. The exact path-free comparison is
recorded in `pipeline/selected_15_photobank_priority_audit_v1.json`.

## Required transition

The nine mismatched records must be rebuilt from their exact first-tier files,
then all shared-master and six-size locator hashes, provenance records, stage
digests, readiness summaries, and composed visual-QA evidence that depend on
those bytes must be recomputed. No old record may be silently relabelled as the
new source.

This decision establishes identity and selection authority only. It does not
authorize a real-image decode, transform, crop, render, Preview, fast worker,
WB action, publication, Release, or push. The existing files are not deleted or
modified.
