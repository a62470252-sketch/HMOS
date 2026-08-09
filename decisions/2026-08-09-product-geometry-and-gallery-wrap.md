# Decision: card canvas, product geometry, and gallery wrap

Status: `ACCEPTED`<br>
Decision date: 2026-08-09

## Decision

- The finished marketplace card canvas is `1200×1600 px`, ratio `3:4`.
- The physical artwork inside that canvas keeps the verified geometry of its exact format and SKU. The card canvas must never be treated as the artwork's physical aspect ratio.
- Physical dimensions are written as width × height in centimetres.
- The accepted gallery-wrap model includes a continuous 1 cm edge on every side. For a confirmed `35×44 cm` full image, the visible frontal area is `33×42 cm`.
- Artwork content continues across the fold. Mirrored, stretched, flat-color, or newly invented wrap content is forbidden.
- Vertical, square, and horizontal products must visually remain vertical, square, and horizontal.

## Consequences

Frontal views, perspective scenes, size diagrams, and QA must distinguish:

- the `3:4` output canvas;
- full physical dimensions;
- visible front dimensions;
- the continuous wrap regions.

Implementation is not accepted merely because the rule exists. The generator must prove the geometry with deterministic tests and visual QA.
