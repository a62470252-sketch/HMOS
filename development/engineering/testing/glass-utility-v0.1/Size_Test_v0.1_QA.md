# Glass Utility v0.1 — Size Testing QA

Test Object: HOLSTORY Glass Utility Visual Specification v0.1

Specification Status: Testing

Layout: Size

Applicable Production Rule: PR-20-002

Execution Status: Completed

Overall Result: FAIL

## Engineering Question

Does Draft Glass Utility Visual Specification v0.1 allow independent and deterministic reproduction of a Size Layout that complies with PR-20-002 and can be evaluated through observable conformance criteria?

## Test Inputs

- Visual source: `Size_Test_v0.1.svg`.
- Dimension: 35 × 44 cm.
- Candidate reference used only after rendering: `../../../../knowledge/assets/glass-utility/Glass_Utility_Size_Reference_v0.1.png`.
- Renderer: Microsoft Edge headless SVG renderer.
- Output size: 900 × 1200 px.

## Reproduction Evidence

- Render A: `Size_Test_v0.1_Render_A.png`.
- Render B: `Size_Test_v0.1_Render_B.png`.
- Render A SHA-256: `22AB580839BFA01D0A0146691BFC4528197A21866E6B255E02B439238B6A6AE7`.
- Render B SHA-256: `22AB580839BFA01D0A0146691BFC4528197A21866E6B255E02B439238B6A6AE7`.
- Hash Match: PASS.

## Checks

| ID | Result | Evidence |
| --- | --- | --- |
| GU-T01 | PASS | Rendered output is 900 × 1200, ratio 3:4. |
| GU-T02 | PASS | Canvas is exactly 900 × 1200 px. |
| GU-T03 | FAIL | The visible `44 см` label extends inside the required 64 px left safe margin. |
| GU-T04 | PASS | SVG base background is `#F4F2EE`. |
| GU-T05 | PASS | Primary text is encoded as `#1F2428`. |
| GU-T06 | PASS | Secondary text is encoded as `#677078`. |
| GU-T07 | PASS | Accent is encoded as `#667A68`. |
| GU-T08 | PARTIAL PASS | Fill, border, radius and shadow are encoded; 24 px backdrop blur is declared as metadata but not rendered as a controllable effect. |
| GU-T09 | PASS | Inter is unavailable; the documented Arial fallback is available and used. |
| GU-T10 | PASS | Required sizes and weights are explicitly encoded in SVG. |
| GU-T11 | FAIL | Several geometry coordinates do not follow the required 8 px base spacing unit; full 12-column alignment is not demonstrated. |
| GU-T12 | PASS | No Artwork or artwork fragment is present. |
| GU-T13 | PASS | Only a dimension diagram and highlighted working size are present. |
| GU-T14 | PASS | Width is 35 cm, height is 44 cm, and the diagram ratio is 35:44. |
| GU-T15 | PASS | All required text is visually legible. |
| GU-T16 | PASS | No neon, chrome or decorative futuristic effects are present. |
| GU-T17 | PASS | Glass Surface acts only as a visual container and does not own the dimension data. |
| GU-T18 | PASS | Two independent renders have identical SHA-256 hashes. |
| GU-T19 | PASS | Post-render comparison shows no semantic conflict with the Size candidate reference. |
| GU-T20 | PASS | Findings are explicitly limited to Size. |

## Confirmed

- The Draft can be converted into a deterministic code-native source.
- PR-20-002 content boundaries are reproducible.
- Core colors, typography hierarchy and Glass Surface values are expressible.
- Repeated rendering is byte-for-byte deterministic in the tested environment.

## Not Confirmed

- Full safe-margin compliance.
- Full 8 px spacing and 12-column grid compliance.
- Observable and measurable 24 px backdrop-blur reproduction.
- Applicability to Materials, Package or Support.
- Approved suitability.

## Result Rationale

The result is FAIL because two mandatory observable requirements, safe margin and spacing/grid compliance, are violated. Backdrop blur is only partially demonstrated. The failure applies to this Size test execution and does not authorize changes to the specification.

## Scope Control

- Specification values were not changed.
- Candidate reference was not used as a construction source.
- Production Rules and Layout Library were not changed.
- No conclusion is made for Materials, Package or Support.
- Approved status is not considered.
