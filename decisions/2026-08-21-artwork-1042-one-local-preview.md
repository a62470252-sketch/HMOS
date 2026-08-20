# Decision: Authorize one local Preview for Artwork 1042 at 28 x 35 cm

Date: 2026-08-21

Status: `ACCEPTED`

## Direct user authority

The user explicitly authorized exactly one local Preview for Artwork `1042`
at `28 x 35 cm`, with no WB action, Release, or Git push.

This is a one-run exception to the general renderer execution lock. It
supersedes only the missing execution permission for this exact local Preview.
It does not authorize another Artwork, another selected size, a second attempt,
batch generation, publication, WB activity, Release, push, or a clean-room or
AppContainer claim.

## Exact Preview scope

The authorized Preview is one `10+1` SKU card set:

- shared Artwork-pixel slides `01/02/03/04/05/09/10` use the exact reviewed
  shared master for Artwork `1042`;
- exact slide `06-28x35` uses the accepted `28 x 35 cm` geometry and source
  identity only; Artwork pixels must remain absent from slide `06`;
- slides `07/08/11` remain source-independent;
- the exact requested output IDs are
  `01/02/03/04/05/06-28x35/07/08/09/10/11`.

Before decoding or output creation, the one-shot entry must revalidate the
frozen practical Python/application runtime, the exact ignored product and
source locators, the `7 + 6 + 3` routing handoff, the shared source byte hash,
the six-size geometry handoff, and all current geometry-policy fingerprints.
The shared source may be staged only into the ignored, dedicated one-shot
runtime root. The tracked generator's ordinary entry remains locked.

The exact authorized source is the accepted `4000 x 5000` RGB8 shared master
with SHA-256
`f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09`.
The selected exact-size source has the same pixels and digest, but its role in
slide `06` is geometry evidence only.

## Output and non-authority

The output must be written only under the ignored dedicated local Preview root
inside `generator/runtime/.runtime/`. Preview watermarking remains mandatory.
Supporting local preflight, QA, contact-sheet, mobile-export, and receipt files
belong to the same single Preview run; they do not constitute extra Preview
runs.

The run may produce a candidate and factual QA report. It does not preapprove
composed content, visual quality, mobile quality, Registry facts, packaging,
WB readiness, publication, or Release. Placeholder behavior on fact-guarded
slides remains correct when Registry evidence is absent. No network access,
dependency installation, user/global environment mutation, WB write,
publication, Release, Git push, or real/private batch action is authorized.

The one-shot local state is consumed before the first render-capable call. A
failed or interrupted consumed attempt cannot be repeated without new direct
user authorization.
