# Decision: one exact-SKU local-source pilot

Date: 2026-08-11<br>
Status: `USER_CONFIRMED`<br>
Release effect: none; Release remains `BLOCKED`

## Direct user confirmation

The first real-source pilot is limited to one exact SKU. Codex may select the
Artwork from the available accepted variants and may inspect local images in
read-only mode. OpenCV installation is not authorized by this decision and
requires a separate explicit request and approval.

## Exact pilot selection

- accepted Artwork: `1042`;
- accepted physical size: `28 x 35 cm`;
- accepted format: `VERTICAL`;
- matrix WB state: `WB_NOT_ASSIGNED_YET`;
- source selection: one local PNG candidate, copied without modifying the
  evidence source into a dedicated controlled local root;
- technical source state: regular non-reparse PNG, `900 x 1125 px`, exact
  `4:5` full-physical aspect, PNG structure/CRC/IHDR and decode checks passed,
  no embedded metadata detected;
- provenance state: `SOURCE_PROVENANCE_UNAPPROVED`;
- execution state: `SELECTED_NO_RENDER`.

The selected size comes from the pinned matrix before the image is considered.
The `4:5` pixel ratio cannot select or redefine the SKU because three accepted
sizes share that ratio. Size `28 x 35 cm` is chosen for this pilot because it
provides the highest available source-pixel density per physical centimetre.

No local path, source filename, digest, seller article, WB article, barcode, or
image bytes are recorded in this decision.

## Pilot contract

1. Exactly one accepted Artwork + physical-size record may enter the pilot.
2. Exactly one ignored local locator may bind one contained source to that
   record. The existing six-size locator remains unchanged and cannot be
   shortened, populated with placeholders, or supplied with the same image for
   another size.
3. Product identity and numeric dimensions come only from the accepted matrix
   and binding authority. Filename, image aspect, metadata, Registry data, or
   parsing of seller/WB identities cannot select the SKU.
4. The source must remain a hydrated regular non-reparse PNG under a dedicated
   controlled local root and must pass marker, containment, structure, CRC,
   IHDR, digest, and exact integer-aspect checks on every validation.
5. Crop, stretch, padding, mirroring, extrapolation, outpainting, edge
   repetition, tolerance-based aspect acceptance, and reuse for another size
   are forbidden.
6. Read-only visual inspection establishes only the selected content
   candidate. It does not establish ownership or provenance. Provenance needs
   traceable evidence or a separate direct user confirmation.
7. The missing WB assignment is valid only for the local no-render geometry
   pilot. It cannot be filled, inferred, or treated as permission for package
   emission or WB activity.

## Existing architecture and remaining five sizes

The accepted `10 shared + 1 exact-size slide 06` package and the six accepted
physical sizes remain unchanged. The other five source sizes are explicitly
`BLOCKED_NOT_SELECTED_FOR_PILOT`. This pilot cannot stand in for their source
files, geometry checks, content review, provenance review, or visual QA.

## Supersession

This decision supersedes only the earlier immediate-next-step expectation that
the first real-source validation must contain all six sizes. It selects the
already permitted one-exact-SKU alternative in the accepted no-render raster
and slide-geometry preflight boundary.

It does not supersede the six-size source-locator contract, product-data
authority, six accepted sizes, Media Master architecture, exact geometry,
one-centimetre source band, one-centimetre product depth, source provenance,
visual QA, renderer locks, secret-safety policy, or Release gates.

It grants no OpenCV installation, render, OCR, profile apply, package emission,
WB upload, publication, network action, Git push, or Release permission.
