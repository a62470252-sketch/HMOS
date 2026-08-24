# Decision: Permit one marketplace-copy local Preview for Artwork 1042

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct user authority

After the exact Marketplace copy package was applied without rendering, the
user explicitly authorized reading the approved source pixels and executing
exactly one new local Preview for Artwork `1042`, seller size `28×35`.

This is Preview attempt `6`. Attempts `1` through `5`, their outputs, receipts,
consumed markers and visual-QA records remain immutable historical evidence.
None of them is reusable execution authority.

## Exact approved inputs

- current Tier-One R2 stage-index SHA-256:
  `c8a6a2eecdb0383d055bb5c13d27f3ba6f927e5f399bbd27b47eb0163b982f09`;
- current Product-data SHA-256:
  `fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705`;
- current source-preparation receipt SHA-256:
  `9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f`;
- exact current shared-master SHA-256:
  `b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637`;
- exact current shared locator SHA-256:
  `0fd226af3323e0fd335074228eb7439acc10ac4c185750c99653e014cf6b5f26`;
- exact current per-size locator SHA-256:
  `7e3a46b6f1f1e49ad4a0a47adabe1c63d8d4478f12fa8ebac6b423ff4e91a836`;
- active project SHA-256:
  `3349046557caf151a17add187a1a14a18d742f79699aa53fa1e9320a67570cc2`;
- active generator SHA-256:
  `067eabb766b5d47951cbb730394803275c2aaa0bcaad580a3298a89f433e7e03`;
- text-free slide-`06` template SHA-256:
  `0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf`;
- historical slide-`06` activation record SHA-256:
  `f3195cf51571682ed562cddb7856c9c6734b0c4c33daa68639af1e1c7911a2bb`;
- exact Marketplace copy approval SHA-256:
  `e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d`;
- exact Marketplace copy application SHA-256:
  `249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db`;
- exact Approved Registry SHA-256:
  `5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2`.

The selected shared master is `900×1125 px`. The one-shot entry must reverify
the source bytes, stage index, active generator, active project, copy approval,
copy application and Approved Registry before source pixels are decoded.

## Exact execution envelope

The one-shot entry must:

- run only in the exact frozen isolated runtime;
- consume the attempt-`6` capability before the first render;
- select only Artwork `1042`, size `28×35`, and outputs
  `01/02/03/04/05/06-28x35/07/08/09/10/11`;
- use the exact source and Marketplace-copy inputs named above;
- run sequentially with fast workers disabled;
- write only the ignored local attempt-`6` Preview runtime, watermarked Preview
  outputs, consumed marker and receipt;
- finalize the marker only after exact output verification, so a second run
  cannot be performed with this authority;
- leave the ordinary execution lock closed.

## Prohibited actions

This decision does not authorize another Preview attempt, another Artwork or
size, fast workers, WB actions, Release output, publication, network upload,
Git push or another Registry change. It does not approve the resulting visual
composition in advance; all generated slides require manual visual QA.
