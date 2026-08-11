# Decision: per-size source locator boundary

Date: 2026-08-10<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Release effect: none; Release remains `BLOCKED`

## Context

Phase 9 can prove that six path-free SHA-256/pixel records are geometrically
compatible with the six exact physical sizes, but it cannot safely find or read
the corresponding private local files. The existing pipeline
`source_locator.local.json` has a different responsibility: it locates
upload/WB/Registry/profile evidence. Mixing generator artwork files into that
schema would couple two independent safety boundaries.

## Decision

1. Per-size artwork sources use a separate generator-local contract with the
   exact ignored filename `source_geometry_locator.local.json`. It has no
   implicit default and can be selected only explicitly or through the single
   named path variable `HOLSTORY_SOURCE_GEOMETRY_LOCATOR`.
2. The local locator must match the already bound Artwork identity exactly and
   must contain exactly the already bound six physical sizes. It cannot add or
   override format, profile, seller article, WB article, barcode, or dimensions.
3. The source root must be a dedicated absolute directory outside the tracked
   repository, must not be a filesystem root or reparse point, and must contain
   the exact marker `.hmos-controlled-per-size-source-root`.
4. Every record uses a contained relative path to a distinct regular,
   non-reparse PNG. Validation checks the complete file SHA-256, PNG chunk
   structure/CRC, IHDR pixel dimensions, expected metadata, and the Phase 9
   exact-aspect geometry/raster contract.
5. Objects carrying paths or bytes have safe representations and do not support
   generic dataclass serialization. CLI/error surfaces use fixed value-free
   codes; aggregate summaries contain no path, Artwork identity, or source
   digest.
6. Before any later consumer receives source bytes, the point-of-use reader
   rechecks the dedicated root, marker, path, file type, SHA-256, structure, and
   dimensions. Returned bytes still grant no renderer permission.

## Explicit non-claims

Passing this boundary proves local locator integrity and exact geometry
compatibility only. It always leaves content review, source-provenance approval,
visual QA, render, and Release false. No real locator or source file was used or
created during this phase.

PNG is the only accepted Phase 11 container. JPEG/WebP and cloud-placeholder or
other reparse files fail closed pending a separately reviewed reader. A hydrated
reviewed PNG in the dedicated controlled root is the safe current option.

## Integration boundary

Before canonical integration, `.gitignore` must add
`**/source_geometry_locator.local.json`. The module remains disconnected from
the generator entry point and does not authorize Preview, OCR, rendering,
package emission, Release, WB upload, network access, push, or publication.
