# Decision: narrow vertical geometry-neutral certificates for slides 05 and 11

Date: 2026-08-10<br>
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`

## Decision

The exact current vertical effective configurations of shared slides `05` and
`11` are accepted as `GEOMETRY_NEUTRAL` for physical-SKU geometry only.

- Slide `05` uses the `artwork_crops` renderer with four fixed editorial source
  crops. Its renderer entry point receives no product, selected size, physical
  format plan, or exact geometry plan.
- Slide `11` uses the `support_hmos` renderer. That entry point receives only
  the fixed template and has no product or physical-geometry input.

The certificates are valid only for format key `vertical`, the exact effective
configuration, and these exact template bytes:

| Slide | Template SHA-256 | Effective-slide certificate |
|---|---|---|
| `05` | `e178f4cb8dcea793dcb9c75f499a84c0fb73e95fa6e94209db0e5aaeed6ed0e7` | `915d05f994a668f3a1e3e939ce2b037346744781251ec658348ef31f82f9488a` |
| `11` | `c4a03442269379ddf934b114a75443a20b618ca0128a65112e79806cab9b2bec` | `a3f5851a3871472f48546b54701a19c9e2b2c2fbd2176e5b39a2597471d8a6e9` |

The generator must resolve and hash the actual contained template before the
policy check. A changed byte, changed effective field, absent verified hash, or
different format fails closed. Callers and local configuration cannot provide
or extend the certificate map.

## Explicit limits

This decision does **not** approve:

- square or horizontal variants;
- slide `07`, slide `08`, or any other shared slide;
- source content, crop quality, wording, claims, fonts, icons, colour, or visual
  composition;
- continuous-wrap projection, corner mapping, product depth, Hero execution,
  OpenCV, OCR, visual QA, Release, package emission, WB upload, or network push.

The remaining `10+1` project still fails closed. Slides
`01/02/03/04/09/10` remain geometry-bearing, `07/08` remain uncertified, and
slide `06` remains the exact-size member requiring its strict physical and
geometry handoff. This decision does not unlock rendering.

## Supersession

This decision narrows the prior statement that the neutral pin map was empty.
It does not supersede the template-byte boundary, exact geometry authority, or
the accepted `10 shared + 1 exact-size` composition.
