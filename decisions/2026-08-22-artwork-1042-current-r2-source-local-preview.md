# Decision: Permit one current-R2-source local Preview for Artwork 1042

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct user authority

After being told that the current-source visual check requires a new one-shot
Preview, the user explicitly authorized the launch. This authorizes exactly
one local Preview for Artwork `1042`, seller size `28 x 35 cm`, using the
current Tier-One R2 source and the currently activated corrected slide `06`.

This is Preview attempt `5`. Attempts `1` through `4`, their outputs, receipts,
consumed markers and visual-QA records remain immutable historical evidence.
None of them is reusable execution authority.

## Exact current inputs

- current R2 stage-index SHA-256:
  `c8a6a2eecdb0383d055bb5c13d27f3ba6f927e5f399bbd27b47eb0163b982f09`;
- current Product-data SHA-256:
  `fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705`;
- current source-preparation receipt SHA-256:
  `9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f`;
- exact original Artwork-1042 source SHA-256:
  `2a64858025f722a1d25ebc24fe381d9b665ffa5c8ff28c014878f32813b08061`;
- exact current shared-master SHA-256:
  `b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637`;
- exact current shared locator SHA-256:
  `0fd226af3323e0fd335074228eb7439acc10ac4c185750c99653e014cf6b5f26`;
- exact current per-size locator SHA-256:
  `7e3a46b6f1f1e49ad4a0a47adabe1c63d8d4478f12fa8ebac6b423ff4e91a836`.

The current shared master is `900 x 1125 px`. The run must revalidate the
source bytes and current stage at point of use before pixels are decoded.

## Exact execution envelope

The one-shot entry must:

- run only in the exact frozen isolated runtime;
- consume the attempt-`5` capability before the first render;
- select only Artwork `1042`, size `28 x 35 cm`, and outputs
  `01/02/03/04/05/06-28x35/07/08/09/10/11`;
- use the current R2 stage, Product data, shared locator, per-size locator and
  shared source named above;
- bind the active project configuration, generator, text-free slide-`06`
  template and slide-`06` activation evidence by exact SHA-256;
- run sequentially with fast workers disabled;
- write only the ignored local attempt-`5` Preview runtime, Preview outputs,
  consumed marker and receipt;
- finalize the marker only after exact output verification, so a second run
  cannot be performed with this authority.

## Prohibited actions

This decision does not authorize another Preview attempt, another Artwork or
size, fast workers, WB actions, Release output, publication, network upload,
Git push or another Registry change. It does not approve the resulting visual
composition in advance; the generated cards still require manual visual QA.
