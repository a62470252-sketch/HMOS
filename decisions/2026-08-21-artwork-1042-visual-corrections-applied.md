# Decision: Exact Artwork 1042 visual corrections are applied without rendering

Date: 2026-08-21
Status: `USER_CONFIRMED`

## Decision

The user directly approves the exact changes recorded in
`pipeline/artwork_1042_visual_correction_request_v1.json`. The immutable
application result is
`pipeline/artwork_1042_visual_corrections_applied_v1.json`. The active vertical
configuration now uses:

- slide `01` subtitle `Название уточняется` and certificate
  `dce6ea4f27caeef6c4884a073ba61d9a8cf91e290a3c3f0a630b5eadcf50938d`;
- slide `03` flat editorial R2 template SHA-256
  `6139b12183fb2c664f919d10ef9aa64aa35432ea0fe7e2d9c7ce030003e7268d`
  and certificate
  `e0e2f7ad3b1ea88fce2e701737333b41b059ab18b3f71530a1f1aafc277f3d9f`;
- slide `05` heading `Детали` and certificate
  `18b37264674f17ffe77327d417b4cfe5c4dddd7dad5d0090494ca35c17821dfb`;
- slide `06` heading `Шесть размеров`, semantic redraw enabled, and the larger
  missing-SKU status copy specified by the request. Its exact-SKU geometry
  authority is unchanged.

This decision supersedes only the separate-approval boundary in
`2026-08-21-artwork-1042-visual-correction-request.md` for those exact changes.

## Limits

The replacement slide `03` certificate establishes only physical-geometry
neutrality. No new composed content or visual-QA verdict is inferred. The
existing watermark source fix and all applied changes still require a later,
separately authorized Preview for visual confirmation.

No Preview, render, OCR, fast worker, WB action, publication, Release, push, or
execution unlock is authorized or performed.
