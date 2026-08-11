# Decision: vertical shared-slide neutral-redesign treatment

Date: 2026-08-11<br>
Status: `ACCEPTED` under
`2026-08-09-delegated-stabilization-autonomy.md`<br>
Implementation state: `INTEGRATED_LOCAL_NO_PUSH`<br>
Release effect: none; Release remains `BLOCKED`

## Decision

The accepted Media Master and per-SKU composition remains unchanged:

- ten shared slides: `01/02/03/04/05/07/08/09/10/11`;
- six exact-size Media Master variants of logical slide `06`;
- exactly ten shared cards plus one exact-size slide `06` in one SKU package.

Within that unchanged architecture, the vertical shared-slide treatment is:

- retain only the existing exact pinned physical-geometry-neutral treatment
  for slides `05` and `11`;
- retain slide `06` as the exact-size member with six independent strict
  physical and exact-geometry handoffs;
- require slides `01`, `02`, `03`, `04`, `07`, `08`, `09`, and `10` to be
  redesigned to geometry-neutral form before they can qualify as shared Media
  Masters.

Promoting any of those eight shared IDs to exact-SKU output would change the
accepted ten-shared and sixteen-asset Media Master architecture. That option is
not authorized by this decision and requires a later explicit user-confirmed
decision that identifies the architecture it supersedes.

## Current evidence boundary

The current exact vertical forms remain fail-closed:

- `01`, `03`, and `09` derive exact-SKU geometry from their renderer/config;
- `02`, `04`, and `10` retain the forbidden legacy
  `side_source_fraction` override;
- `07` and `08` are exact byte/config-pinned shared-asset geometry conflicts;
- only `05`, exact-size `06`, and `11` pass their current no-render policy
  boundaries.

This decision selects the required treatment; it does not claim that any of the
eight redesigns exists or is approved.

## Integrated implementation contract

The Phase 20 treatment planner may encode only the fixed accepted map above. It
must:

1. preserve all eleven logical IDs, ten shared IDs, six exact-size `06`
   variants, sixteen Media Master assets, and the eleven-card SKU package;
2. accept no caller-supplied approval, treatment override, hash, label, config,
   asset bytes, or business identity;
3. require separate review and a new exact pin after any relevant config or
   asset change;
4. return immutable treatment records and aggregate counts/locks without paths,
   content, identities, or digests;
5. remain pure standard-library, no-I/O, no-render, no-mutation, and keep
   render and Release false.

The reviewed two-file implementation passed the staged gate and was integrated
locally at commit `80711852f96a5066d2a0497361b64ffeca9c32a7`, parent
`14fafef8690f5041c2eeeb769e978fe46ca9bf8d`. The post-integration suites pass
`251` generator + `77` pipeline + `18` stabilization = `346/346`; no push
occurred.

## Explicit limits

This decision does not create or approve redesigned templates, source pixels,
content, claims, provenance, Hero projection, depth mapping, corner optics,
visual QA, OpenCV, rendering, OCR, profile apply, package emission, Release,
WB upload, network push, publication, or real-data access.

The exact existing pins for `05/vertical` and `11/vertical` remain valid only
for their already accepted effective configs and contained template bytes. A
changed byte or field returns to separate review; neither a caller flag nor the
treatment planner can create or extend a certificate.

## Supersession

This decision resolves the implementation treatment for the eight blocked
vertical shared IDs while the accepted `10+1` architecture remains in force.
It does not supersede the Media Master composition, product/data/geometry
authorities, existing neutral certificates, negative `07/08` findings,
slide-`06` six-size handoff, point-of-use byte boundary, security rules, or
Release gates.
