# Decision: Use the updated two-folder photobank search priority

Date: 2026-08-24

Status: `USER_CONFIRMED`

## Decision

The active artwork source root is:

`C:\Users\anna-\Desktop\Все картины\фото банк`

For every new source lookup, search only in this exact order:

1. `РЕДАКТИРОВАННЫЕ`;
2. `НЕРЕДАКТИРОВАННЫЕ`, only when the first folder has no exact candidate.

The six folders that formed the first tier under the 2026-08-22 decision no
longer participate in active source search. They remain named only inside
historical records whose old result must stay reproducible.

The full source identity rule is unchanged: a candidate must match seller type,
shape family, and artwork number, for example `КИ|RECT|1042`. A same-number or
fuzzy match is not allowed.

## Superseded scope

This decision supersedes only the source-search order in
`decisions/2026-08-22-photobank-full-key-and-search-priority.md`. It does not
supersede the full-key identity rule, Registry data, seller articles, sizes, or
any product decision.

Because the owner also reports that the artwork files were updated, existing
source preparation receipts and source-use authority remain historical evidence
for their exact old hashes. Before any new pixel decode, Preview, render, or
release operation, the selected current files must receive a new path-free
source audit and exact SHA-256 binding under this two-folder rule.

No pixel decode, Preview, render, fast worker, WB action, Release, publication,
network upload, Registry change, Product Data change, or push is authorized by
this decision.
