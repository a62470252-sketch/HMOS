# Decision: Accept exact vertical geometry-neutral shells for slides 01–04

Date: 2026-08-20

Status: `ACCEPTED`

## User authority

The user explicitly authorized changing the canonical configurations of slides
`01`, `02`, `03`, and `04`. This decision applies only to the exact vertical
bytes and effective configurations recorded below. It does not authorize
rendering, private-source decoding, Preview, WB activity, publication, push, or
Release.

## Accepted exact replacements

Each source is an ImageGen PNG. The deterministic preparation tool retained the
source `caBX` chunk byte-for-byte, performed no resampling, kept source rows
`0..1447`, and duplicated only the last source column when the source width was
`1085`. The embedded manifest contains the markers `OpenAI`,
`trainedAlgorithmicMedia`, and `c2pa.created`; its cryptographic signature was
not independently validated.

| Slide | Exact template | SHA-256 | Vertical certificate |
|---|---|---|---|
| `01` | `01_Hero_GEOMETRY_NEUTRAL_AI_R1.png` | `d15a1c8dfb913bc09db91e13032d738635356eba5a8398f7686795cbff508f20` | `57f3abeeb4b5546fac176f734ad9a06ffffefd17cd915e96c30163506d79d579` |
| `02` | `02_Atmosphere_GEOMETRY_NEUTRAL_AI_R1.png` | `24572131b845fbadc4f702563cb969abf1d31e2ea832f8635f2d8d9779274708` | `33f6079844fb04af7b378a4e74334aad4f5d42f3c274f07824c4172858d6d483` |
| `03` | `03_Interior_GEOMETRY_NEUTRAL_AI_R1.png` | `2a08d986208495132ae00fa6028f8becfbc971b49c22758acbc36be3bdea33d2` | `f6e005afa5c8c0e423bcd2582ab2e47ea243471d8657f77c2bbed7c09cf1db11` |
| `04` | `04_Palette_GEOMETRY_NEUTRAL_AI_R1.png` | `d08c4cc33484e8236f5af3185ee883f6319f31d2e0ba52520b9a4122d049b670` | `331ce538b3c6e026cf0c4be61c0fc5cfaf71b50e4bd20cdf70541d9aed281655` |

All four exact configurations use `renderer: artwork_crops`, declare
`GEOMETRY_NEUTRAL`, have no lighting template or nonvertical format variant,
and use only reviewed rounded editorial apertures with no physical side,
mount, depth, bevel, or product-shadow field. Square and horizontal forms stay
uncertified.

## Content boundaries

- Slide `01` retains dynamic Hero title/subtitle wiring and the existing four
  strict Registry fact guards. The renderer now applies those guards after the
  neutral crop path. This decision does not approve the product copy or the
  composed Hero.
- Slide `02` retains only the structural title `Атмосфера`. Its circular view
  is an editorial crop, not proof of a complete product or real interior.
- Slide `03` retains only `Интерьер`. Its four room contexts and circular
  editorial views do not prove exact product scale or full Interior content
  compliance.
- Slide `04` retains only `Палитра`. Its five material fields are template
  textures recolored from Artwork-derived palette values; compatibility and
  visual harmony still require review against the approved Artwork.

The certificate establishes physical-geometry independence only. Source
provenance, Artwork integrity under crop behavior, composed content, mobile
legibility, visual QA, and production suitability remain unapproved.

## Historical evidence retained

The former exact vertical configurations remain negative byte-pinned evidence:

| Slide | Historical config digest | Historical template SHA-256 |
|---|---|---|
| `01` | `2ce0f849dcecc8f975162032abd8d327dbc0ad7eb7f1ca894b3b6f666361faea` | `80eb579345cc5b930d874601e6977fd9aa669e1276d2ec7c6d4257c826e3e982` |
| `02` | `da9088a36a3c1e4a75750181cc8e88b25df5b54284ba8b19bb899a3d6f3baaae` | `33075efb0becf6cf2a69967eacce376dac620dbd0e0fd37d163ff3b2cb0307bd` |
| `03` | `045e5eb5021c3d058e790100f42dffd2acc32499dc9d51208681b02c1a4cbc07` | `908b783f5cabd36aeb67c998fe191c5d8b6f6ddc629fcf90eb52a00a5c465c06` |
| `04` | `0b73239ad80952e9721b5d6bf652f973d7bd19bc87b2707a52f7287f7f34bbdc` | `142a15a436272622952cf9fd6c3228044538caad43dabb1ac75144c8fa7f0186` |

The old `02` and `04` forms remain subject to the stronger legacy-override
failure before their negative pins are reached. The later exact replacement
does not erase or weaken that evidence.

## Treatment consequence

All ten shared vertical IDs are now exact pinned geometry-neutral forms:
`01/02/03/04/05/07/08/09/10/11`. Logical slide `06` remains six exact-size
geometry-evidence outputs. The accepted `10 shared + 1 exact-size` architecture
is unchanged. The shared-slide redesign count becomes zero, but every execution
flag remains false and the absent approved shared/per-size source set still
blocks content QA and the controlled `1 → 5 → 15` sequence.
