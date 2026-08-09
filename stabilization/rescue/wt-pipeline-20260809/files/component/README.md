# HOLSTORY Production Pipeline

Status: engineering candidate. This directory is not an approved release package
and does not change the active Product Master Registry or generator binding.

## Permanent objective

Deliver three confirmed Group Profiles, exactly fifteen artworks, eleven release
assets per artwork, technical and human visual QA, and Wildberries upload packages
only after Product/SKU and Release Gates pass.

## Confirmed scope

- GP-CEREMONIAL-FIGURE-01: 518, 510, 525, 512, 966.
- GP-LIGHT-LARGE-FLORAL-01: 1101, 2008, 1136, 396, 598.
- GP-URBAN-REFLECTIONS-01: 1048, 1042, 1047, 1050, 1043.
- Artwork 966 is required; 965 is forbidden.
- A finished marketplace card is 1200 x 1600 pixels (3:4).
- Product geometry is independent of card geometry. A 35:44 painting stays 35:44
  inside the 3:4 card without crop, stretch, or aspect-ratio substitution.
- Other physical sizes require their own confirmed size-specific corporate SKU.
- No invented data, implicit fallback, default beige/floral substitution, or
  marketplace identifier promotion is allowed.

## Owner-confirmed product model and candidate governance

Owner decision recorded on 2026-08-09:

- Keep the seven pipeline contracts in the repository as
  ENGINEERING_CANDIDATE_REVIEW_REQUIRED.
- They are not approved Project Knowledge, not production eligible, and not
  release eligible until owner review through the Draft PR.
- One artwork is one Product.
- Each existing, evidence-confirmed physical size is a separate SKU/Variant.
- Initial scope contains existing confirmed sizes only. No size may be invented
  from a filename, visual similarity, another artwork, or an assumed assortment.
- Physical dimensions use WIDTH x HEIGHT in centimeters. Aspect ratio uses
  WIDTH:HEIGHT and may be mathematically reduced; this does not change the size.
- The delivery target remains fifteen Product Media Master sets x eleven cards,
  totalling 165 assets. Every exact SKU still requires an explicit compatibility
  or release binding; cross-size reuse is never automatic.
- The 1200 x 1600 pixel 3:4 canvas is the complete marketplace card, not the
  product shape. The painting uses exact SKU geometry with CONTAIN, no stretch,
  and no aspect-ratio substitution.

## Owner-confirmed gallery-wrap geometry

The physical size stored for each SKU is the full image size including a
continuous 1 cm wrap region on every side. The visible front is derived as:

- front width = full image width - 2 cm;
- front height = full image height - 2 cm;
- full-image and front-visible aspect ratios are stored separately.

For the confirmed 35 x 44 cm SKU, the visible front is 33 x 42 cm (11:14).
A head-on render uses 33:42 geometry. An angled render adds the exact continuous
source strips on the physical sides. Mirror wrap, stretched wrap, solid-color
replacement, generated edge content, and use of 35:44 as the front-face ratio
are release blockers.

This commit updates contracts and gates only. Existing blocked RenderPlans do
not constitute runtime verification of the gallery-wrap calculation.

## Registry authority

- Corporate data source:
  registry/HMOS_Product_Master_Registry_v1.1.xlsx
  (9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9).
- Control-logic donor:
  HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx
  (1674501347DF754746D3B54EA1450FE265B6DD5BA2BF1DCC99EED4FFB286D9CA).
- Reconciled candidate:
  outputs/019fe1e1-b856-7020-89d0-4b8a1c1ca56f/registry_reconciliation/HMOS_Product_Master_Registry_reconciled_candidate_v1.2.xlsx
  (5B9697E9FA10B6D405B670CAC718925230FDB646705D80A014BDA24E0A41A425).
- The reconciled workbook is a candidate pending explicit promotion. This change
  deliberately does not overwrite either current registry copy.

## Product and release gates

- Confirmed chain:
  525 -> PROD-000001 -> PASS-000001 -> SKU-000001 / VAR-0001, size 35x44.
- The other fourteen artworks do not yet have confirmed corporate Product,
  Passport, SKU, and Variant chains.
- Marketplace seller articles, WB articles, barcodes, source workbook rows, and
  image matches are evidence only. None is a corporate SKU or Product Gate pass.
- All fifteen release packages remain blocked.
- Three profile asset packs are still missing and must be completed before render.

## Controlled registration work order

The registration work order records the exact 15-artwork scope without assigning
or inventing corporate IDs. All fifteen artworks have a unique source-image
match and operational 35 x 44 evidence, but operational evidence is not a
corporate SKU. Artwork 525 is the only owner-confirmed corporate chain.

For the other fourteen artworks, Product, Passport, SKU, and Variant values stay
null until Corporate Registry ID Control allocates and approves them. Other
physical sizes remain NOT_AUDITED_NOT_INCLUDED. The recommended registration
unit is one complete Group Profile of five artworks at a time, starting with
GP-CEREMONIAL-FIGURE-01 because it contains the confirmed 525 reference chain.

## Contents

- pipeline/: deterministic profile selector, binding engine, RenderPlan engine,
  confirmed profile inputs, 11-slide contract, QA contracts, and release gates.
- registry/: reproducible registry reconciliation builder with hash-pinned input
  authority and repository-relative paths.
- MIGRATION_MANIFEST_2026-08-09.json: exact committed file inventory and hashes.

Temporary chat audit, canonical transcript snapshot, exploratory previews, raw
marketplace workbooks, and artifacts marked Do Not Commit are intentionally
excluded.

## Checks

Run from development/engineering/holstory-production-pipeline/pipeline:

~~~powershell
python -m unittest -v test_group_profile_engine_v1.py test_group_profile_binding_engine_v1.py test_render_plan_engine_candidate_v0_1.py
~~~

Current result: selector 17/17, binding 8/8, RenderPlan 18/18, total 43/43 PASS.
The local-only marketplace evidence audit is 24/24 PASS but is excluded because
its governing metadata says Do Not Commit.

## Gallery-wrap RenderPlan runtime candidate

The RenderPlan engine now derives full-image and front-visible geometry
separately, reduces ratios without changing physical dimensions, records exact
front source-region coordinates, and binds a gallery-wrap view policy to every
slide. The deterministic JSON dry-run is regenerated without image rendering.

Source-strip continuity still requires visual evidence and human QA. The five
focused gallery-wrap tests pass as part of the 18/18 RenderPlan suite.

## Profile asset-pack manifests

The owner confirmed all three visual directions. Three profile-specific
manifests now exist with the exact 17-slot blueprint. Every pack is
intentionally 0/17 and BLOCKED_ASSET_PACKS_INCOMPLETE. No asset path,
provenance, license, or hash has been invented.

The local validator forbids remote URLs, secrets, path traversal, wrong-profile
routing, unapproved cross-profile reuse, generic fallback, and replacement of
the exact continuous product wrap with a profile asset. Thirteen focused tests
are defined but are not yet run. Real local assets and human asset-pack QA
remain prerequisites.

## Safety

- Local-only by default; no network call or image generation is performed here.
- API use is allowed only through an approved secret store or process environment.
  Keys, tokens, provider payloads, and private data must never enter source,
  RenderPlans, outputs, logs, or Git.
- Available memory is operational telemetry only; the owner retired the 1 GB image/heavy-work gate on 2026-08-09.
- Wildberries upload files are prohibited until Product/SKU and Release Gates pass.

## Profile-aware generation preflight

The local preflight engine now joins the exact confirmed 3-profile and
15-artwork scope, later mapping confirmations, registry binding state, the
three asset-pack reports, all 165 RenderPlan instructions, and the live memory
gate. It emits no generation job for a blocked artwork.

The current report correctly distinguishes structural readiness from execution
permission: 15/15 RenderPlans contain 11 instructions, but 0/15 are executable.
Artwork 525 has the only confirmed Product/Passport/SKU mapping; the other 14
remain unregistered. All three pack manifests remain 0/17, the reconciled
registry is not promoted and generator-bound, and gallery-wrap source
continuity still lacks visual evidence.

The earlier below-1-GB memory observation remains historical evidence only. By
owner decision on 2026-08-09 it no longer blocks image or heavy work. Product/SKU,
asset-pack, visual QA, Release, no-fallback, secret-protection, and WB gates remain. Thirteen focused
preflight tests are defined but were not run in this low-memory implementation
step.

## Fourteen-artwork corporate registration proposal

A non-binding proposal now assigns a deterministic proposed sequence from
PROD/PASS/SKU-000002 through 000015 and VAR-0002 through 0015. The values are
not reserved, are not written to either registry, and do not pass a Product or
SKU Gate. A fresh Corporate Registry ID Control check and explicit owner
approval are mandatory before allocation.

The proposal uses neutral internal identities such as HOLSTORY ART-518 instead
of promoting generic marketplace titles or inventing visual names. It also
keeps the 35 x 44 operational size, shared material/construction, package
dimensions, and weights in owner-confirmation status. Other sizes remain
NOT_AUDITED_NOT_INCLUDED.
