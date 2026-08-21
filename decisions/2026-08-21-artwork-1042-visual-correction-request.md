# Decision: Artwork 1042 visual corrections are exact but not yet active

Date: 2026-08-21
Status: `ACCEPTED`

## Decision

The five manual blockers from the consumed Artwork `1042` second Preview now
have one exact, machine-checkable correction request. The request does not
modify the active project. It binds the current `project.base.json`, exact
template hashes, and these proposed changes:

- slide `01`: replace the false flowering subtitle with
  `Название уточняется`; proposed neutral certificate
  `dce6ea4f27caeef6c4884a073ba61d9a8cf91e290a3c3f0a630b5eadcf50938d`;
- slide `03`: replace the room/circle R1 template with the reviewed flat
  editorial R2 candidate; proposed template SHA-256
  `6139b12183fb2c664f919d10ef9aa64aa35432ea0fe7e2d9c7ce030003e7268d`
  and neutral certificate
  `e0e2f7ad3b1ea88fce2e701737333b41b059ab18b3f71530a1f1aafc277f3d9f`;
- slide `05`: replace the evaluative perfection claim with `Детали`; proposed
  neutral certificate
  `18b37264674f17ffe77327d417b4cfe5c4dddd7dad5d0090494ca35c17821dfb`;
- slide `06`: keep exact-SKU geometry, replace the universal claim with only
  `Шесть размеров`, enable semantic cleanup/redraw, and enlarge the exact
  missing-article status to `14/12` reference/minimum font sizes;
- all `320 px` outputs: retain the existing wrapped-watermark source fix and
  verify it only through a later separately authorized Preview.

The exact path-free request is
`pipeline/artwork_1042_visual_correction_request_v1.json`. Offline tests
recompute all three proposed shared-slide digests and prove that the current
active project still has the old values.

## Approval boundary

This decision accepts the correction request as preparation evidence only. It
does not accept replacement geometry certificates, copy the R2 candidate into
the active runtime, or change slide `06`. Those exact changes still require a
separate direct user approval because even a text change alters a byte-bound
shared-slide certificate.

## Limits

No active config, template, certificate, Preview output, or source is changed.
No render, OCR, fast worker, WB action, publication, Release, push, or execution
unlock is authorized. The R2 slide `03` candidate still lacks composed content
and visual approval; its proposed certificate concerns physical geometry only.
