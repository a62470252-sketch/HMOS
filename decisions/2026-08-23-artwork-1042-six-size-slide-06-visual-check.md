# Decision: Authorize one Artwork 1042 six-size slide-06 visual check

Date: 2026-08-23
Status: `USER_CONFIRMED`

## Decision

The user's exact direct authorization permits one new local visual result for
Artwork `1042`, limited to these six current variants of logical slide `06`:

- `06-28x35` — `КИ1042(28х35)`;
- `06-35x44` — `КИ1042(35х44)`;
- `06-44x55` — `КИ1042(44х55)`;
- `06-55x70` — `КИ1042(55х70)`;
- `06-80x100` — `КИ1042(80х100)`;
- `06-100x120` — `КИ1042(100х120)`.

The executor may decode only the byte-pinned text-free slide-`06` template and
may write exactly six new watermarked local PNG files plus its local marker and
receipt. It must use the current approved Product Data and the two accepted
marketplace-copy/seller-article approvals. Each seller article may appear only
on its matching size variant.

The executor must consume this authority before it writes the first rendered
file, must fail closed if any pinned input changes, and must not overwrite the
completed controlled Stage-1 output or any earlier Preview.

## Explicit exclusions

- do not open, read, copy, hash, or decode the Artwork image or any photobank
  source;
- do not render slides `01`–`05` or `07`–`11`;
- do not create mobile exports, Release files, WB actions, publications, or
  pushes;
- do not use fast workers;
- do not change the ordinary generator execution lock;
- do not treat this visual result as Release approval.

## Supersession

This is a narrow one-run exception to the previous no-render state for the six
exact slide-`06` variants only. It does not supersede any Registry, source,
geometry, WB, publication, or Release decision.

## Executed-byte preservation

The exact pre-continuity-formatting bytes consumed by the completed one-shot
run are preserved at
`pipeline/artwork_1042_six_size_slide06_user_authority_original_v1.md` with
SHA-256 `f612a85c1dd4d196c164a84c7b18aa2961760a0b39bb880077a8e15d099e367b`.
This active record changes only the required heading/date formatting; it does
not alter the authorized scope or execution history.
