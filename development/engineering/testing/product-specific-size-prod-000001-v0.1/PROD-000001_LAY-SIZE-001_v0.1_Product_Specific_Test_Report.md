# PROD-000001 — LAY-SIZE-001 v0.1 Product-Specific Testing Report

Document Type: Engineering Testing Record

Test Object: LAY-SIZE-001

Layout Version: 0.1

Layout Status: Testing

Product ID: PROD-000001

Product Name: «Египетская кошка»

Passport ID: PASS-000001

Passport Status: Утверждён

Passport Record Version: v1.2

SKU ID: SKU-000001

Execution Status: Completed

Overall Result: PASS

Scope: Product-specific Size Layout evidence for 35 × 44 см only

## Engineering Question

Can LAY-SIZE-001 v0.1 reproducibly produce a Size Layout for PROD-000001 using dimensions exclusively from Approved PASS-000001 and pass QA-SIZE-01 through QA-SIZE-20?

## Authoritative Input Chain

```text
PROD-000001
→ PASS-000001 — Утверждён — v1.2
→ SIZE-0004 — 35 × 44 см
→ width: 35
→ height: 44
→ unit: см
```

Authoritative source:

```text
registry/HMOS_Product_Master_Registry_v1.1.xlsx
Sheet: Product Passports
Row: 5
```

Relevant fields:

- Passport ID: `PASS-000001`.
- Product ID: `PROD-000001`.
- Dimensional Characteristics: `SIZE-0004 — 35 × 44 см`.
- Passport Status: `Утверждён`.
- Record Version: `v1.2`.
- Verification Result: `PASS`.

Registry formula-error scan: no `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?` or `#N/A` entries observed.

## Tested Definition and Reproducible Source

- Current Layout definition: `development/engineering/drafts/LAY-SIZE-001_Size_Layout_v0.1.md`.
- Current Layout definition SHA-256: `D15B78552F4CA2CD2020CC7D72BC0EC223044E1FE7D8506D26B8F7EF68556608`.
- Shared parameterized template: `development/engineering/testing/lay-size-001-v0.1/LAY-SIZE-001_Test_Template_v0.1.html`.
- Template SHA-256: `C84CCE16152DD21D9A873A285C8BA2CE8FF470FFCEE98B37037BB1884A2500EB`.
- Approved QA Reference: `knowledge/HOLSTORY_Size_Layout_QA_Checklist_v0.1.md`.
- Applicable Glass Utility reference: `knowledge/HOLSTORY_Glass_Utility_Visual_Specification_v0.1.md` — Testing; Size-only corrected retest PASS.

The current Layout-definition hash is not asserted to equal the historical pre-report hash recorded by the earlier two-fixture test. Product-specific conformance was evaluated directly against the current version 0.1 definition fields: parameters, Composition, hierarchy, required objects, forbidden objects, Production Rules, QA Reference and explicit `None` Module references.

## Render Evidence

The exact approved parameter tuple `35`, `44`, `см` equals the tuple already rendered twice through the unchanged shared template.

- Render A: `development/engineering/testing/lay-size-001-v0.1/FIX-SIZE-A_Render_A.png`.
- Render B: `development/engineering/testing/lay-size-001-v0.1/FIX-SIZE-A_Render_B.png`.
- Output size: `900 × 1200 px`.
- Render A SHA-256: `62C33322EDE331F7B97CE96F2794B5F2AABAD4837ABD48EC7FE3EE9724C16324`.
- Render B SHA-256: `62C33322EDE331F7B97CE96F2794B5F2AABAD4837ABD48EC7FE3EE9724C16324`.
- Hash Match: PASS.
- Recorded renderer: Microsoft Edge headless HTML/CSS renderer.
- Typeface result: Arial fallback, as recorded by the applicable Size retest evidence.

### Evidence Reuse Boundary

The controlled fixture manifest is not used as the authoritative product source. Product authority originates exclusively from Approved PASS-000001.

The existing render pair is reused only as deterministic output evidence because:

1. LAY-SIZE-001 accepts only `{width}`, `{height}` and `{unit}` as data inputs;
2. product identity and Artwork are explicitly excluded from the rendered Composition;
3. the approved Product Passport supplies the exact tuple `35`, `44`, `см`;
4. the shared template contains no hardcoded `35 × 44 см` value;
5. both existing renders for that tuple have identical SHA-256 hashes.

No claim is made that the earlier controlled fixture itself had production authority.

## Geometry and Contrast Evidence

- Expected diagram ratio: `35 / 44 = 0.7954545455`.
- Authored diagram width: `min(448, 560 × 35 / 44) = 445.4545455 px`.
- Authored diagram height: `560 px`.
- Observed authored ratio: `445.4545455 / 560 = 0.7954545455`.
- Relative deviation: `0%`, within the candidate `≤ 1%` tolerance.
- Primary text `#1F2428` on `#F4F2EE`: `14.003:1`.
- Secondary text `#677078` on `#F4F2EE`: `4.509:1`.
- Safe margin: `64 px`.
- Grid: `12 columns`.
- Gutter: `24 px`.

## Approved Checklist Results

| ID | Result | Evidence |
| --- | --- | --- |
| QA-SIZE-01 | PASS | Current definition records `LAY-SIZE-001`, version `0.1`. |
| QA-SIZE-02 | PASS | Current definition references PR-20-002, PR-20-005 and PR-30-001. |
| QA-SIZE-03 | PASS | `PASS-000001`, status `Утверждён`, version `v1.2`, records `SIZE-0004 — 35 × 44 см`. |
| QA-SIZE-04 | PASS | Rendered `35 см`, `44 см` and `35 × 44 см` equal the approved source values without conversion or rounding. |
| QA-SIZE-05 | PASS | Authored diagram ratio equals `35 / 44`; relative deviation is `0%`. |
| QA-SIZE-06 | PASS | Working size `35 × 44 см` is the dominant value inside the information container. |
| QA-SIZE-07 | PASS | Artwork and product imagery are absent. `525.jpeg` is not used in this Layout. |
| QA-SIZE-08 | PASS | No forbidden or unverified objects are present. |
| QA-SIZE-09 | PASS | No scale comparison is present. |
| QA-SIZE-10 | PASS | Width, height, section label, working size and explanation are legible. |
| QA-SIZE-11 | PASS | Primary contrast is `14.003:1`; secondary contrast is `4.509:1`. |
| QA-SIZE-12 | PASS | The byte-identical render previously passed the 64 px safe-margin check; visual reinspection found no boundary violation. |
| QA-SIZE-13 | PASS | Source retains the specified 12-column grid, 24 px gutter and authored 8 px spacing multiples. |
| QA-SIZE-14 | PASS | Source retains the applicable Glass Surface values; the same Size treatment has corrected retest result PASS. |
| QA-SIZE-15 | PASS | Compatible Modules are recorded as explicit `None`. |
| QA-SIZE-16 | PASS | Prompt Components are explicit `None`; no Prompt Component is assumed. |
| QA-SIZE-17 | PASS | Two output hashes are identical. |
| QA-SIZE-18 | PASS | Renderer, HTML/CSS template, output size and fallback typeface are recorded. |
| QA-SIZE-19 | PASS | Result is limited to LAY-SIZE-001 v0.1 and the current product-specific evidence chain. |
| QA-SIZE-20 | PASS | No result is extended to Materials, Package, Support, Hero or other Slide Types. |

## Confirmed

- Approved PASS-000001 is sufficient as the authoritative dimensional source for QA-SIZE-03.
- The approved values are transferred unchanged into the rendered Size Layout.
- LAY-SIZE-001 v0.1 can produce the required Size-only Composition for PROD-000001.
- The exact output is reproducible within the recorded Microsoft Edge headless HTML/CSS environment.
- All QA-SIZE-01 through QA-SIZE-20 checks are supported for this product-specific evidence chain.

## Not Confirmed

- Approved status of LAY-SIZE-001.
- Recording of LAY-SIZE-001 in the approved Layout Library.
- Approved status of Glass Utility Visual Specification v0.1.
- Cross-renderer equivalence outside the recorded Microsoft Edge environment.
- Applicability to other product sizes or Slide Types.
- Readiness of Materials, Package, Support, Hero or the complete Marketplace Production Package.

## Result Rationale

The previous controlled-fixture test demonstrated the deterministic output for the exact tuple `35`, `44`, `см`, but correctly classified QA-SIZE-03 as N/A because the fixture had no production authority. Approved PASS-000001 now supplies that same tuple through an authoritative, verified and approved product-data chain. The deterministic output, current Layout definition and approved QA checklist were re-evaluated together. All mandatory checks are supported; therefore the product-specific result is PASS.

## Scope Control

- Product Passport was not modified.
- Product Master Registry was not modified.
- LAY-SIZE-001 was not modified.
- Glass Utility Visual Specification was not modified.
- Size Layout QA Checklist was not modified.
- Production Rules and Layout Library were not modified.
- No new Layout, Module, Prompt Component or project entity was created.
- PASS does not authorize Approved status, Layout Library recording or production publication.
