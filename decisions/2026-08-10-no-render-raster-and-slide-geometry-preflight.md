# Decision: no-render raster and slide-geometry preflight

Date: 2026-08-10<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Release effect: none; Release remains `BLOCKED`

## Context

The accepted physical-size and continuous-source rules cannot safely reach the
legacy renderer as loose dimensions or a single bleed percentage. The six
accepted sizes have different visible-front ratios, while the accepted SKU
package remains exactly `10 shared + 1 exact-size slide 06`.

## Decision

1. The centimetre-to-pixel boundary is a pure, standard-library, no-I/O plan.
   It requires an exact physical aspect, uses deterministic half-up integer
   rounding, and partitions the source into nine half-open rectangles that
   cover every source pixel exactly once. Crop, stretch, padding, mirroring,
   extrapolation, edge repetition, and minimum-band clamping are forbidden.
2. The accepted ten shared slide IDs remain shared. They may pass only after
   their exact effective configuration is independently proven geometry-neutral
   and its digest is pinned in reviewed source. A caller-supplied digest is not
   authority.
3. Slide `06` remains the exact-size member of `10+1` and requires the strict
   physical-format plus exact-geometry handoff.
4. The current effective configuration is intentionally blocked:
   `01/02/03/04/09/10` are geometry-bearing; `05/07/08/11` are only unproven
   neutral candidates; `06` has no accepted declaration in the current base
   project.
5. A direct call to the active artwork processor remains technically locked
   before image I/O. The slide-policy fingerprint and raster-contract version
   participate in future fast-cache identity.
6. One artwork source is not evidence for six different exact SKU geometries.
   Before any render unlock, the project must either process one exact selected
   SKU source per `10+1` package or adopt a separately reviewed six-size source
   locator and validation contract. No source may be invented or silently
   transformed to fit another ratio.

## Boundaries

This decision does not certify any template as geometry-neutral, does not
approve Hero projection or corner optics, does not create or select real source
files, and does not authorize Preview, OCR, Release, package emission, WB
upload, dependency installation, network access, push, or publication.

It supersedes no product-data, Media Master, Group Profile, or product-geometry
decision. It only makes their pre-render enforcement fail closed.
