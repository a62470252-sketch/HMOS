# Glass Utility v0.1 — Support Coverage Testing Report

Date: 2026-07-13

Test Identity: Support Coverage v0.1

Test Object: HOLSTORY Glass Utility Visual Specification v0.1

Test Object Status: Testing

Coverage Object: Support

Applicable Rules: PR-20-004, PR-20-005, PR-30-001

Execution Status: Completed

Overall Result: PASS

Specification Change: None

## Engineering Question

Can Glass Utility Visual Specification v0.1 deterministically produce a Support Layout with controlled non-production icons and short texts that complies with PR-20-004 and preserves the boundary between Glass Utility, Card and Layout Content?

## Controlled Input

Three neutral fixtures were used:

- SUP-FIX-A;
- SUP-FIX-B;
- SUP-FIX-C.

Each fixture contains one short neutral text and one inline outline icon. The fixtures have no Production Authority, do not contain buyer promises, do not define approved icon IDs and do not constitute approved Support content.

## Test Artifacts

| Artifact | Role | SHA-256 |
| --- | --- | --- |
| `Support_Test_v0.1.html` | Single HTML/CSS source and controlled fixture input | `D9BABC9054CC8D03A1FC9A621503FBDE63FC0D51AC97BC4E06D0A58BE88F5572` |
| `Support_Test_v0.1_Render_A.png` | Independent render A | `F0447A38DAD176F8E24080751BD25E269D16E07D07B08839F34A3EFA2D86FEF2` |
| `Support_Test_v0.1_Render_B.png` | Independent render B | `F0447A38DAD176F8E24080751BD25E269D16E07D07B08839F34A3EFA2D86FEF2` |

Renderer: Microsoft Edge 150.0.4078.65, headless mode, device scale factor 1.

Output dimensions: 900 × 1200 px for both renders.

## Reproduction Evidence

Two independent renders were produced from the same source. Their SHA-256 values are identical.

Deterministic Reproduction: PASS

## Contrast Evidence

| Pair | Contrast Ratio | Result |
| --- | ---: | --- |
| Primary text `#1F2428` on background `#F4F2EE` | 14.003:1 | PASS |
| Secondary text `#677078` on background `#F4F2EE` | 4.509:1 | PASS |
| Primary text `#1F2428` on computed glass composite `#FCFBFA` | 15.149:1 | PASS |
| Secondary text `#677078` on computed glass composite `#FCFBFA` | 4.878:1 | PASS |

Candidate Accent `#667A68` is used for non-text outline icons. Its contrast against the background is 4.129:1.

## QA Checks

| ID | Check | Observable Evidence | Result |
| --- | --- | --- | --- |
| GU-SUP-01 | Canvas is 900 × 1200 px with 3:4 aspect ratio | Both PNG files are 900 × 1200 px | PASS |
| GU-SUP-02 | Safe margin is 64 px | `.canvas` padding is `64px`; visible content remains inside the boundary | PASS |
| GU-SUP-03 | Grid uses 12 columns | `.canvas` and `.cards` use `repeat(12, minmax(0, 1fr))` | PASS |
| GU-SUP-04 | Gutter is 24 px | Grid gap uses `24px` | PASS |
| GU-SUP-05 | Base spacing unit is 8 px | Spacing values derive from `--space: 8px` | PASS |
| GU-SUP-06 | Background uses `#F4F2EE` | Declared and visibly rendered | PASS |
| GU-SUP-07 | Primary text uses `#1F2428` | Heading, fixture IDs and section label use the primary token | PASS |
| GU-SUP-08 | Secondary text uses `#677078` | Fixture text and test limitation note use the secondary token | PASS |
| GU-SUP-09 | One candidate accent `#667A68` is used | Only outline icons use the accent token | PASS |
| GU-SUP-10 | Glass surface tokens are reproduced | Fill, border, 28 px radius, 24 px blur and specified shadow are declared on each card | PASS |
| GU-SUP-11 | Three cards share one consistent visual definition | All three instances use the same `.card` rule | PASS |
| GU-SUP-12 | Icons are large, outline, 2 px, rounded and without decorative fill | Three inline SVG icons inherit one icon rule | PASS |
| GU-SUP-13 | Texts are short and readable | Three neutral short fixture texts are visibly readable | PASS |
| GU-SUP-14 | Text contrast is at least 4.5:1 | All rendered text/background pairs meet or exceed 4.5:1 | PASS |
| GU-SUP-15 | Artwork and product images are absent | Source contains no image asset and render contains no Artwork | PASS |
| GU-SUP-16 | Neon, chrome, strong glow and decorative futurism are absent | Visual inspection confirms neutral technical treatment | PASS |
| GU-SUP-17 | Fixture data is separated from Glass Utility styling | Fixture objects are defined in a dedicated data array outside CSS rules | PASS |
| GU-SUP-18 | Cards do not own data or redefine Layout content | Cards receive fixture data from the external array and provide only visual containment | PASS |
| GU-SUP-19 | Two independent renders are identical | Render A and Render B have the same SHA-256 | PASS |
| GU-SUP-20 | Result remains limited to Support and the current renderer | Source and report explicitly identify controlled Support scope and Edge renderer | PASS |

## Confirmed

- Glass Utility Visual Specification v0.1 can produce a deterministic controlled Support test instance in Microsoft Edge.
- The instance complies with the observable content boundary of PR-20-004: Glass Utility Cards, large icons and short texts; no Artwork.
- The tested implementation preserves the documented boundary between Glass Utility styling, Card containment and controlled Layout content.
- All twenty authorized checks passed.

## Not Confirmed

- Approval of Glass Utility Visual Specification v0.1.
- Brand suitability.
- Approval of Inter as a Typography Module or Typography ID.
- Approval of any icon source or Icon ID.
- Approval of the controlled fixture texts as production Support content.
- Creation or approval of a permanent Support Layout.
- Reproduction in a renderer other than Microsoft Edge 150.0.4078.65.
- Compatibility with Materials or Package.

## Result Rationale

The authorized Support Coverage experiment is fully observable and reproducible. Every required QA check passed, including the applicable Production Rule boundary, the separation of controlled data from Glass Utility styling, text readability and identical independent renders. Therefore the result is PASS within the stated Support-only and renderer-specific scope.

PASS does not change the status of Glass Utility Visual Specification v0.1 and does not authorize any transition to Approved.
