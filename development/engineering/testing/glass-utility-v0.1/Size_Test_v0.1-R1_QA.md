# Glass Utility v0.1 — Corrected Size Retest QA

Test Identity: Size Test v0.1-R1

Test Object: HOLSTORY Glass Utility Visual Specification v0.1

Specification Status: Testing

Specification Change: None

Layout: Size

Applicable Production Rule: PR-20-002

Execution Status: Completed

Overall Result: PASS

## Engineering Question

Does Glass Utility Visual Specification v0.1 allow independent and deterministic reproduction of a Size Layout that complies with PR-20-002 and can be evaluated through observable conformance criteria?

## Test Inputs

- Independent visual source: `Size_Test_v0.1-R1.html`.
- Dimension: 35 × 44 cm.
- Candidate reference used only after rendering: `../../../../knowledge/assets/glass-utility/Glass_Utility_Size_Reference_v0.1.png`.
- Renderer: Microsoft Edge headless HTML/CSS renderer.
- Output size: 900 × 1200 px.
- Typeface result: documented Arial fallback; Inter is unavailable in the test environment.

## Reproduction Evidence

- Render A: `Size_Test_v0.1-R1_Render_A.png`.
- Render B: `Size_Test_v0.1-R1_Render_B.png`.
- Render A SHA-256: `A23D9F8CC4C76129CD4FC0645ABF5719144941E4BCC17D635FD2BB6893C5063E`.
- Render B SHA-256: `A23D9F8CC4C76129CD4FC0645ABF5719144941E4BCC17D635FD2BB6893C5063E`.
- Hash Match: PASS.

## Contrast Evidence

- Primary text `#1F2428` on background `#F4F2EE`: 14.003:1.
- Secondary text `#677078` on background `#F4F2EE`: 4.509:1.
- Primary text `#1F2428` on white: 15.657:1.
- Secondary text `#677078` on white: 5.041:1.

The candidate minimum 4.5:1 contrast requirement is satisfied in the tested combinations.

## Checks

| ID | Result | Evidence |
| --- | --- | --- |
| GU-T01 | PASS | Rendered output is 900 × 1200, ratio 3:4. |
| GU-T02 | PASS | Canvas is exactly 900 × 1200 px. |
| GU-T03 | PASS | All visible content remains inside the 64 px safe area. |
| GU-T04 | PASS | CSS base background is `#F4F2EE`. |
| GU-T05 | PASS | Primary text is `#1F2428`. |
| GU-T06 | PASS | Secondary text is `#677078`. |
| GU-T07 | PASS | Accent is `#667A68`. |
| GU-T08 | PASS | Fill, border, 28 px radius, 24 px backdrop-filter blur and required shadow are explicitly applied in CSS and rendered. |
| GU-T09 | PASS | The documented Arial fallback is available and used because Inter is unavailable. |
| GU-T10 | PASS | Required sizes, weights and line heights are explicitly encoded in CSS. |
| GU-T11 | PASS | A 12-column CSS Grid is explicit; gaps and authored spacing values use the 8 px base unit. Fractional column widths are the deterministic result of the 900 px canvas and are not additional spacing tokens. |
| GU-T12 | PASS | No Artwork or artwork fragment is present. |
| GU-T13 | PASS | Only a dimension diagram and highlighted working size are present. |
| GU-T14 | PASS | Width is 35 cm, height is 44 cm, and the diagram uses aspect ratio 35:44. |
| GU-T15 | PASS | All required text is visually legible. |
| GU-T16 | PASS | No neon, chrome or decorative futuristic effects are present. |
| GU-T17 | PASS | Glass Surface acts only as a visual container and does not own the dimension data. |
| GU-T18 | PASS | Two independent renders have identical SHA-256 hashes. |
| GU-T19 | PASS | Post-render comparison shows no semantic conflict with the Size candidate reference. |
| GU-T20 | PASS | Findings are explicitly limited to Size. |

## Confirmed

- The specification can be independently implemented as deterministic HTML/CSS.
- PR-20-002 content boundaries are reproducible.
- Required visual values are expressible and observable in the tested renderer.
- Safe margin, grid, spacing, color, typography and Glass Surface constraints are reproducible.
- Repeated rendering is byte-for-byte deterministic in the tested environment.

## Not Confirmed

- Applicability to Materials, Package or Support.
- Availability of an approved Typography ID.
- Availability of an approved Icon source.
- Cross-renderer equivalence outside the tested Microsoft Edge environment.
- Approved suitability or mandatory knowledge status.

## Result Rationale

All GU-T01 through GU-T20 checks pass in the corrected Size-only retest. This PASS is limited to the tested Layout, renderer, inputs and version. It does not supersede or delete the preserved first-test FAIL and does not authorize Approved status.

## Scope Control

- Specification values were not changed.
- The first SVG, renders and FAIL QA report remain preserved.
- Candidate reference was not used as a construction source.
- Production Rules and Layout Library were not changed.
- No conclusion is made for Materials, Package or Support.
- Approved status is not considered.
