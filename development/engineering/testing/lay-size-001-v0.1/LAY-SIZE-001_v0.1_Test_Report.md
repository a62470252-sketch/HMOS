# LAY-SIZE-001 v0.1 — Testing Report

Test Object: LAY-SIZE-001

Layout Version: 0.1

Layout Status: Testing

Execution Status: Completed

Overall Result: PASS

Scope: Two controlled non-production Size fixtures

## Engineering Question

Can one immutable LAY-SIZE-001 v0.1 definition deterministically produce correct Size Layouts for two different width, height and unit inputs without changing Composition, Production Rules or the Approved QA Checklist?

## Tested Artifacts

- Tested Layout SHA-256: `1096F351C78FA01C0AD701CFAE496D1A2308BA2436AE06CF8ACE78322EFA778C`.
- Shared Template SHA-256: `C84CCE16152DD21D9A873A285C8BA2CE8FF470FFCEE98B37037BB1884A2500EB`.
- Fixture Manifest: `LAY-SIZE-001_Fixtures_v0.1.md`.
- Template: `LAY-SIZE-001_Test_Template_v0.1.html`.
- Approved QA Reference: `../../../knowledge/HOLSTORY_Size_Layout_QA_Checklist_v0.1.md`.

## Fixture Authority

Both fixtures are Controlled Testing Inputs with no Production Authority and no Product Identity. They are not Product Passport data.

QA-SIZE-03 result for both fixtures:

```text
N/A — Controlled non-production fixture
```

## Parameterization Evidence

- Template contains no hardcoded fixture strings `35 см`, `44 см`, `35 × 44`, `50 см`, `70 см` or `50 × 70`.
- Both fixtures use the same template hash.
- Width, height and working-size text are populated from `w`, `h` and `u` parameters.
- Diagram width is calculated from `width / height` while Composition remains unchanged.

## Fixture A — FIX-SIZE-A

```text
width: 35
height: 44
unit: см
```

- Expected width text: `35 см` — PASS.
- Expected height text: `44 см` — PASS.
- Expected working-size text: `35 × 44 см` — PASS.
- Expected ratio: `35:44` — PASS.
- Render A SHA-256: `62C33322EDE331F7B97CE96F2794B5F2AABAD4837ABD48EC7FE3EE9724C16324`.
- Render B SHA-256: `62C33322EDE331F7B97CE96F2794B5F2AABAD4837ABD48EC7FE3EE9724C16324`.
- Repeatability: PASS.

## Fixture B — FIX-SIZE-B

```text
width: 50
height: 70
unit: см
```

- Expected width text: `50 см` — PASS.
- Expected height text: `70 см` — PASS.
- Expected working-size text: `50 × 70 см` — PASS.
- Expected ratio: `5:7` — PASS.
- Render A SHA-256: `96638179C54BC9BE3088C65F00AC068FE1B40FDAAE03656B4F78BA8764AC4924`.
- Render B SHA-256: `96638179C54BC9BE3088C65F00AC068FE1B40FDAAE03656B4F78BA8764AC4924`.
- Repeatability: PASS.

## Cross-Fixture Evidence

- Fixture A and Fixture B hashes differ — PASS.
- Template hash is unchanged — PASS.
- Layout definition hash is unchanged during execution — PASS.
- Composition structure is unchanged — PASS.
- Diagram proportions differ according to inputs — PASS.
- Production Rule references are unchanged — PASS.
- QA Reference is unchanged — PASS.
- Compatible Modules remain explicit `None` — PASS.

## Approved Checklist Results

| ID | Fixture A | Fixture B | Evidence Summary |
| --- | --- | --- | --- |
| QA-SIZE-01 | PASS | PASS | Tested Layout ID and Version are recorded. |
| QA-SIZE-02 | PASS | PASS | PR-20-002, PR-20-005 and PR-30-001 are recorded. |
| QA-SIZE-03 | N/A | N/A | Controlled non-production fixtures; reason recorded. |
| QA-SIZE-04 | PASS | PASS | Rendered values and units equal Fixture Manifest values. |
| QA-SIZE-05 | PASS | PASS | Ratios are 35:44 and 5:7 respectively. |
| QA-SIZE-06 | PASS | PASS | Working size is highlighted. |
| QA-SIZE-07 | PASS | PASS | Artwork is absent. |
| QA-SIZE-08 | PASS | PASS | Forbidden objects are absent. |
| QA-SIZE-09 | PASS | PASS | No scale comparison is present. |
| QA-SIZE-10 | PASS | PASS | Text is legible. |
| QA-SIZE-11 | PASS | PASS | Shared Glass Utility colors and contrast treatment are unchanged. |
| QA-SIZE-12 | PASS | PASS | Content remains inside the safe margin. |
| QA-SIZE-13 | PASS | PASS | Shared grid and spacing implementation is unchanged. |
| QA-SIZE-14 | PASS | PASS | Shared Glass Surface implementation is unchanged. |
| QA-SIZE-15 | PASS | PASS | Compatible Modules are explicit `None`. |
| QA-SIZE-16 | PASS | PASS | Prompt Components field is explicit `None`. |
| QA-SIZE-17 | PASS | PASS | Repeated hashes match within each fixture. |
| QA-SIZE-18 | PASS | PASS | Microsoft Edge headless environment and template are recorded. |
| QA-SIZE-19 | PASS | PASS | Result is limited to LAY-SIZE-001 v0.1. |
| QA-SIZE-20 | PASS | PASS | Result is not extended to other Slide Types. |

## Confirmed

- One Layout definition supports two different parameter sets.
- Fixture values are not hardcoded in the template.
- Text and diagram proportions respond to parameters.
- Composition and responsibility boundaries remain unchanged.
- Both outputs are byte-for-byte reproducible within the tested environment.
- Approved Size QA Checklist can validate the controlled Layout executions.

## Not Confirmed

- Production Product Passport traceability.
- Real-product dimension correctness.
- Approved status of Glass Utility Visual Specification v0.1.
- Prompt generation or Prompt Component compatibility.
- Approved Layout Library recording.
- Applicability to other Slide Types.

## Result Rationale

All applicable QA-SIZE checks pass for both controlled fixtures. QA-SIZE-03 is explicitly N/A because the fixtures are non-production. The test therefore demonstrates parameterization and reproducibility of LAY-SIZE-001 v0.1 without claiming production-data validity.

## Scope Control

- Draft Layout content was not changed during execution.
- Fixture Manifest and template were shared across executions.
- Layout Library was not changed.
- Production Rules, Glass Utility Specification and QA Checklist were not changed.
- Approved status is not granted by this report.
