# Slide source-routing preparation — 2026-08-14

Status: `HELD_NO_IO_PREPARATION`

This preparation records the fixed logical source partition for the accepted
`10 shared + 1 exact-size` card architecture:

- `01/02/03/04/05/09/10` consume shared Artwork pixels;
- logical `06` consumes exact-size geometry evidence only; its six expanded
  `06-WxH` outputs must never decode or display the six source files;
- `07/08/11` are source-independent.

`generator/runtime/slide_source_routing.py` derives this partition from exact
logical slide IDs and the current renderer contract. It performs no I/O and
keeps decode, render, integration, and Release permissions false. Current
legacy renderers on `01/02/03/04` leave the routing plan explicitly not ready
for integration.

The held `project_generator.py` change narrows Artwork-derived state inside the
locked renderer preparation:

- Artwork accent is passed only to the shared-pixel channel;
- `06/07/08/11` use deterministic source-free post-processing inputs;
- process-level image load, composition analysis, raster planning, accent
  extraction, debug swatch, and fast-cache source hashing are conditional on a
  selected shared-pixel consumer;
- fast fingerprints for `06/07/08/11` omit Artwork filename and digest, while
  shared-pixel slides still require an exact lowercase SHA-256.

This is not an end-to-end no-read claim. The current batch preflight runs before
the slide selection is fully routed and may still inspect/hash/decode candidate
Artwork. The shared Artwork locator, six-size handoff, higher-level per-output
routing plan, worker reacquisition, actual render, content/visual QA, Preview,
Release, WB actions, publication, and push remain disconnected or blocked.

No real/private source, locator, pixel, render, output, network operation, or
publication action was used to prepare this boundary.
