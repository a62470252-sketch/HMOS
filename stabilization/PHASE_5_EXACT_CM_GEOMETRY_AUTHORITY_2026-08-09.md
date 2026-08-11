# Phase 5 — exact-centimetre geometry authority

Completed: 2026-08-10<br>
Status: `STABILIZATION / NO-RENDER PLAN / RELEASE BLOCKED`

## Purpose

Phase 5 turns the accepted physical-format facts into one immutable,
standard-library-only geometry plan before any renderer or output operation.
It does not approve a rendered result and does not unlock Hero, OpenCV, OCR,
package emission, WB upload, or Release.

## Exact geometry contract

The plan consumes only the pinned Phase 4 physical-format plan and the exact
accepted authority references. It keeps these facts distinct:

- marketplace card canvas: `1200×1600 px` (`3:4`);
- full physical width and height from the exact selected SKU;
- continuous source band: exactly `1 cm` from each side;
- visible front: full width and height minus `2 cm` per dimension;
- factual physical product depth: `1.7 cm`, from Production Rules v1.8
  `PR-10-004`; and
- visual QA: required and not yet passed.

For the accepted `35×44 cm` example, the visible front is exactly
`33×42 cm`. Source-space allocation is per axis: the horizontal band is
`1/35` at each side and the vertical band is `1/44` at each side. One shared
rounded percentage such as `0.028` is not authority.

The two exact axis partitions deterministically produce nine immutable source
cells: the visible centre, four returns, and four separately owned corner
regions. Internal seams are half-open, the terminal unit-square boundaries have
one owner, total area is exactly one, and pairwise positive-area overlap is
forbidden. This prevents corner omission or duplication while keeping the axis
fractions as the single geometry source of truth.

## Fail-closed boundary

The geometry planner rejects a missing or forged Phase 4 plan, changed
provenance, wrong format routing, invalid or duplicate sizes, selected
dimensions outside the six-size contract, dimensions too small for the
accepted partition, placement-level overrides, and every legacy wrap mode.

The only accepted source-partition marker is
`CONTINUOUS_SOURCE_PARTITION_V1`. Mirror, stretch, edge repetition,
extrapolation, flat fill, invented content, legacy full-face duplication, and
project or placement overrides are not aliases for this contract.

Before image loading or output creation, the runtime strictly validates the
transported physical-format and geometry dataclasses, rederives both from the
bound product, compares them, and routes only from the rederived trusted plan.
The canonical geometry payload is included in every fast-cache fingerprint.
Comparable objects cannot spoof equality at this boundary. Duplicate JSON keys
in visual, project, overlay, or product data fail with a value-free error.

## Deliberately unresolved renderer boundary

The exact plan proves arithmetic and provenance, not pixels or corner realism.
The `1 cm` source band and `1.7 cm` physical depth are separate approved facts;
Phase 5 does not invent a mapping between them. A later renderer adapter must
preserve the exact source partition, prove that no region is duplicated or
invented, and pass deterministic visual QA for continuous folds, corners,
orientation, factual thickness, and the absence of visible wood, staples,
seams, folds, frames, or glass.

Until that evidence exists, all renderer and Release locks remain in force.
Recovered and legacy wrap verifiers remain evidence only.

## Shared-master finding

The accepted six sizes produce four different full-size ratios and six
different visible-front ratios after the fixed 1 cm bands. Therefore one shared
raster cannot represent every SKU exactly when it depicts the product outline,
front, or wrap.

Static review classifies slides `01`, `02`, `03`, `04`, `09`, and `10` as
currently geometry-bearing; slide `06` is already the exact-size member of the
accepted `10+1` composition. Slides `05`, `07`, `08`, and `11` are only
geometry-neutral candidates and still require explicit template certification.
This phase does not create extra masters or reinterpret `10+1`; an unproven
shared slide must fail closed before renderer output.

## Verification result

Final test and staged-gate counts are recorded only after canonical integration.
No real product data, local secret, renderer, image decoder, OpenCV, OCR,
network operation, package mutation, WB upload, or Release action may be used
for this phase.
