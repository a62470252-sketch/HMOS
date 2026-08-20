# Decision: Prepare the generator source-integration boundary

Date: 2026-08-21

Status: `ACCEPTED`

## Scope

The ongoing generator objective requires the reviewed shared source, the six
exact-size geometry-evidence sources, and the three source-independent slides
to remain distinct when they eventually reach the renderer. This record accepts
the isolated preparation module
`generator/runtime/generator_source_integration.py` for that future transition.

The module does not change `project_generator.py`, does not select local paths,
and does not unlock the ordinary generator entry. A proposed direct edit of the
core execution path was intentionally not applied because it requires a
separate explicit authorization after its compatibility risk is explained.

## Closed preparation contract

The module accepts only a strictly revalidated 16-output source-routing handoff
and the exact 16 geometry-policy fingerprints for the same effective project:

- seven shared Artwork-pixel outputs;
- six `06-WxH` exact-size geometry-evidence outputs whose pixels remain unused;
- three source-independent outputs.

It produces an immutable, non-serializable, path-free integration plan. Every
output transport-binds its source fingerprint and supplied geometry-policy
fingerprint. The module does not independently recompute slide-asset policy;
that validation remains mandatory at the future process boundary. Changed
source bytes fail the prepared point-of-use reader before payload return;
mutated plans, policy maps, output IDs, execution flags, and serialization
attempts fail with fixed value-free codes.

The point-of-use reader returns only the exact reverified shared-source payload;
it does not decode or render it. It rejects slide `06` and every other
non-shared output. The prepared plan records
`point_of_use_reader_prepared=true`, while both
`process_artwork_boundary_connected` and
`ordinary_entry_source_selection_connected` remain false.

## Non-authority

This is preparation, not execution. Source content/provenance approval,
composed visual QA, decode, Preview, batch rendering, WB activity, publication,
Release, and push all remain false. Connecting this capability to the core
generator requires a later explicit user decision and a compatibility review;
it must not be inferred from this preparation record.
