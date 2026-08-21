# Decision: Authorize a second local Preview for Artwork 1042 at 28 x 35 cm

Date: 2026-08-21

Status: `ACCEPTED`

## Direct user authority

After the first one-run Preview had been consumed, the user directly replied
`разрешаю` to the request for one new local Preview that may pass the verified
Artwork bytes to the decoder. This authorizes exactly one additional local
Preview for Artwork `1042` at `28 x 35 cm`.

This record supersedes only the consumed-state blocker for one new attempt. It
does not authorize another Artwork, another selected size, a third attempt,
batch generation, fast workers, publication, WB activity, Release, or Git
push.

## Exact Preview scope

The new Preview is the same exact `10+1` SKU selection:

- shared Artwork-pixel slides `01/02/03/04/05/09/10` use the exact reviewed
  shared master for Artwork `1042`;
- exact slide `06-28x35` uses the accepted `28 x 35 cm` geometry and source
  identity only; Artwork pixels remain forbidden on slide `06`;
- slides `07/08/11` remain source-independent;
- the exact output IDs are
  `01/02/03/04/05/06-28x35/07/08/09/10/11`.

Before the first decoder call, the one-shot entry must revalidate the frozen
runtime, the exact all-15 source-stage index, the exact Artwork `1042` product
and source bindings, the `7 + 6 + 3` routing handoff, all sixteen current
geometry-policy fingerprints, and the point-of-use shared payload. The
decoder may receive only the exact bytes returned by that verified payload;
it may not reopen the staged Artwork path for shared-pixel slides.

The source-stage plan must reach `process_artwork` only inside this exact
one-shot capability. The ordinary generator entry remains locked. Fast-bulk
mode and every worker process remain forbidden.

## Output and closed boundaries

The result must be written to a new ignored dedicated Preview root under
`generator/runtime/.runtime/`; the completed first Preview root must not be
changed. Preview watermarking remains mandatory. Local preflight, QA,
contact-sheet, mobile-export, and receipt files belong to the same one run.

The attempt is consumed before the first render-capable call. A failed or
interrupted consumed attempt cannot be retried without another direct user
authorization.

This Preview may produce local candidates and factual QA evidence only. It
does not approve composed content, visual quality, mobile quality, Registry
facts, packaging, WB readiness, publication, or Release. No network access,
dependency installation, WB write, Release action, Git push, or public upload
is authorized.
