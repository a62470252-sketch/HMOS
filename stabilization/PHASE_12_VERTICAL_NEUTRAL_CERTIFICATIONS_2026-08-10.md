# Phase 12 — vertical neutral-slide certificates

Date: 2026-08-10<br>
Status: `ISOLATED_CANDIDATE / NO_RENDER / RELEASE_BLOCKED`

## Outcome

The exact current vertical forms of slides `05` and `11` now have narrow,
source-pinned `GEOMETRY_NEUTRAL` certificates. The decision is limited to
independence from physical SKU dimensions. It is not a visual, content, source,
render, or Release approval.

The policy map contains exactly two entries:

- `05 / vertical` — effective digest
  `915d05f994a668f3a1e3e939ce2b037346744781251ec658348ef31f82f9488a`;
- `11 / vertical` — effective digest
  `a3f5851a3871472f48546b54701a19c9e2b2c2fbd2176e5b39a2597471d8a6e9`.

Both digests include the exact project fields plus the generator-verified
template SHA-256. Only `project.base.json` declarations and source-pinned
certificates can establish this state; local overlays and callers cannot.

## Evidence

- Slide `05` template SHA-256:
  `e178f4cb8dcea793dcb9c75f499a84c0fb73e95fa6e94209db0e5aaeed6ed0e7`.
- Slide `11` template SHA-256:
  `c4a03442269379ddf934b114a75443a20b618ca0128a65112e79806cab9b2bec`.
- `render_flat_slide` has no product, selected-size, physical-plan, or
  exact-geometry-plan input; current slide `05` has only fixed editorial crop
  quads and no physical side plane.
- `render_support_hmos` accepts only the template; current slide `11` has no
  placement or product input.
- Any template hash or effective-config change is rejected.
- Square and horizontal forms remain unapproved and absent from the current
  configuration.
- The complete runnable isolated suite passed `172/172`; the separate immutable
  rescue-manifest test is intentionally outside this generator-only candidate
  and was not represented as a candidate failure.
- A no-write audit using the actual resolved vertical template bytes returned
  `PASS_NO_RENDER` only for `05` and `11`. Slides `01/02/03/04/06/07/08/09/10`
  remained `BLOCKED`, so the all-slide precondition still fails closed.
- No renderer, image decoder, OpenCV, OCR, real product data, local locator,
  output directory, Release operation, network, or canonical write was used.

Exact Phase 12 generator delta:

| Path | Status | SHA-256 |
|---|---|---|
| `generator/runtime/project.base.json` | modified | `a788dea9c43aec3ac8bc33de79b74c17a67615ed5e191f446f7c2f9bfd675143` |
| `generator/runtime/slide_geometry_policy.py` | modified | `dd24daf2e9b49ee6e9119efe624904a2d80712cc9371bc45fd8dc5598483cf91` |
| `generator/tests/test_slide_geometry_policy.py` | modified | `91454dd30545bc8f44f2fc4859b53686e5b7be62affef52b44fc0dba8862d3d0` |
| `generator/tests/test_neutral_slide_certifications.py` | added | `222d4357cf1a43361d0be968f8917bd129f302d77e2ff05dbd4c57cd14c7d800` |
| `generator/README.md` | modified | `b44992dc4447ed30f181741c0ec9d90619fcf813c5ecb34ff57294c4106fbf42` |
| `generator/config/README.md` | modified | `8c63ccfdc307e994888fe0d1fcc4cea30ca007f012350a56b93ebd04b03dd022` |

## Remaining blockers

This phase does not make the full slide set valid. Slides
`01/02/03/04/09/10` remain geometry-bearing, slides `07/08` remain
uncertified, and slide `06` still requires the exact-SKU declaration/handoff.
Point-of-use template-byte consumption, source content/provenance review,
exact projection, corner visual QA, and the execution lock remain separate
preconditions.
