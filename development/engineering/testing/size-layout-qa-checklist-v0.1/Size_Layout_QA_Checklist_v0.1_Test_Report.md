# Size Layout QA Checklist v0.1 — Testing Report

Test Object: HOLSTORY Size Layout QA Checklist v0.1

Checklist Status: Testing

Execution Status: Completed

Overall Checklist Testing Result: PASS

Scope: Size Layout only

## Engineering Question

Does Size Layout QA Checklist v0.1 reproducibly classify available Size evidence, distinguish requirement violations from missing evidence, and apply the candidate ratio tolerance of 1% without ambiguity?

## Evidence Packages

### Package A

- `../glass-utility-v0.1/Size_Test_v0.1.svg`.
- `../glass-utility-v0.1/Size_Test_v0.1_Render_A.png`.
- `../glass-utility-v0.1/Size_Test_v0.1_QA.md`.
- Preserved observable safe-margin and grid/spacing violations.

### Package B

- `../glass-utility-v0.1/Size_Test_v0.1-R1.html`.
- `../glass-utility-v0.1/Size_Test_v0.1-R1_Render_A.png`.
- `../glass-utility-v0.1/Size_Test_v0.1-R1_Render_B.png`.
- `../glass-utility-v0.1/Size_Test_v0.1-R1_QA.md`.
- Corrected deterministic Size-only PASS evidence.

Neither package contains a recorded Size Layout definition or an authoritative product-dimension source.

## Checklist Matrix — Package A

| ID | Result | Independent Classification Evidence |
| --- | --- | --- |
| QA-SIZE-01 | Not Demonstrated | No recorded Layout ID and Version are present in the package. |
| QA-SIZE-02 | Not Demonstrated | No Layout Production Rules field references all required IDs. |
| QA-SIZE-03 | Not Demonstrated | No Product Passport or other approved dimension source is present. |
| QA-SIZE-04 | Not Demonstrated | Rendered values cannot be compared to an authoritative source. |
| QA-SIZE-05 | PASS | SVG diagram ratio is 448 / 563.2 = 35 / 44. |
| QA-SIZE-06 | PASS | Working size is visibly highlighted. |
| QA-SIZE-07 | PASS | Artwork is absent. |
| QA-SIZE-08 | PASS | No forbidden content object is present. |
| QA-SIZE-09 | PASS | No unverified scale comparison is present. |
| QA-SIZE-10 | PASS | Required text is legible. |
| QA-SIZE-11 | PASS | Encoded text colors provide readable contrast in the tested output. |
| QA-SIZE-12 | FAIL | The `44 см` label violates the 64 px left safe margin. |
| QA-SIZE-13 | FAIL | Geometry does not fully follow the 8 px spacing and 12-column requirements. |
| QA-SIZE-14 | PARTIAL PASS | Glass values are partly encoded, but backdrop blur is metadata rather than a rendered effect. |
| QA-SIZE-15 | Not Demonstrated | No recorded Compatible Modules fields are present. |
| QA-SIZE-16 | Not Demonstrated | No recorded Prompt Components field is present. |
| QA-SIZE-17 | PASS | Preserved renders have identical hashes for the tested source and environment. |
| QA-SIZE-18 | PASS | Renderer and environment are recorded in the package QA evidence. |
| QA-SIZE-19 | PASS | Report is limited to the tested Size version. |
| QA-SIZE-20 | PASS | Report explicitly excludes other Slide Types. |

Package A Overall Result: FAIL.

Reason: Observable violations exist for QA-SIZE-12 and QA-SIZE-13. Missing evidence remains Not Demonstrated and is not used to create the FAIL.

## Checklist Matrix — Package B

| ID | Result | Independent Classification Evidence |
| --- | --- | --- |
| QA-SIZE-01 | Not Demonstrated | Candidate identity exists only outside a recorded Layout definition. |
| QA-SIZE-02 | Not Demonstrated | No recorded Layout Production Rules field references all required IDs. |
| QA-SIZE-03 | Not Demonstrated | No Product Passport or other approved dimension source is present. |
| QA-SIZE-04 | Not Demonstrated | Rendered values cannot be compared to an authoritative source. |
| QA-SIZE-05 | PASS | HTML diagram uses aspect ratio 35 / 44. |
| QA-SIZE-06 | PASS | Working size is visibly highlighted. |
| QA-SIZE-07 | PASS | Artwork is absent. |
| QA-SIZE-08 | PASS | No forbidden content object is present. |
| QA-SIZE-09 | PASS | No unverified scale comparison is present. |
| QA-SIZE-10 | PASS | Required text is legible. |
| QA-SIZE-11 | PASS | Recorded contrast ratios meet the candidate minimum. |
| QA-SIZE-12 | PASS | All visible content remains inside the 64 px safe margin. |
| QA-SIZE-13 | PASS | Explicit 12-column CSS Grid and authored 8 px spacing unit are present. |
| QA-SIZE-14 | PASS | Glass Surface values, including 24 px backdrop blur, are applied in CSS. |
| QA-SIZE-15 | Not Demonstrated | No recorded Compatible Modules fields are present. |
| QA-SIZE-16 | Not Demonstrated | No recorded Prompt Components field is present. |
| QA-SIZE-17 | PASS | Two renders have identical SHA-256 hashes. |
| QA-SIZE-18 | PASS | Microsoft Edge headless environment is recorded. |
| QA-SIZE-19 | PASS | Report is limited to the tested Size version. |
| QA-SIZE-20 | PASS | Report explicitly excludes other Slide Types. |

Package B Overall Result: PARTIAL PASS.

Reason: All observable visual checks pass, while recorded Layout identity, complete rule references, authoritative dimensions and Module fields are Not Demonstrated. No observable contradiction is present.

## Tolerance Controls

| ID | Deviation | Expected | Actual | Result |
| --- | ---: | --- | --- | --- |
| TC-RATIO-01 | 0.00% | PASS | PASS | PASS |
| TC-RATIO-02 | 0.50% | PASS | PASS | PASS |
| TC-RATIO-03 | 1.00% | PASS | PASS | PASS |
| TC-RATIO-04 | 1.01% | FAIL | FAIL | PASS |
| TC-RATIO-05 | 1.50% | FAIL | FAIL | PASS |

The inclusive boundary `≤ 1%` is unambiguous in the tested controls.

## Confirmed

- Observable violations are classified as FAIL.
- Missing evidence is classified as Not Demonstrated.
- A package with only missing evidence and no contradiction is classified as PARTIAL PASS.
- A package with observable mandatory violations is classified as FAIL even when other evidence is missing.
- The 1% tolerance boundary is applied consistently.
- The Checklist can be applied independently of the conclusions written in the source QA Reports.

## Not Confirmed

- Authoritative values for 35 × 44 cm.
- Suitability of the Checklist for other Slide Types.
- Approved status of the Checklist.
- Approved status of the Candidate Size Layout.
- Inter-operator replication by a second independent operator.

## Result Rationale

The Checklist receives PASS because both evidence packages and all tolerance controls were classified according to the predeclared expectations without changing the Checklist. Package B remains PARTIAL PASS and is not promoted to a full Size Layout QA PASS.

## Scope Control

- Checklist content was not changed during execution.
- Evidence packages were not changed.
- Glass Utility Visual Specification was not changed.
- Layout Library and Production Rules were not changed.
- No Approved decision is made.
