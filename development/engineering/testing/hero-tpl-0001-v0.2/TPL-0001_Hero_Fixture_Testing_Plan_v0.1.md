# TPL-0001 Hero-Compatible Fixture — Testing Plan

Document Type: Temporary Engineering Testing Plan

Plan Version: 0.1

Plan Status: Executed — FAIL

Test Object Status: Controlled Fixture — Not Approved

## 1. Objective

Determine whether the prepared `TPL-0001` Hero-compatible controlled fixture can make the two previously unproven Hero Required Outcomes observable in a deterministic render without changing Layout identity, architecture or approved knowledge.

## 2. Engineering Question

Can the prepared controlled fixture produce a reproducible first-card test render in which:

1. Artwork is the primary visual object; and
2. the complete Artwork is presented without crop, non-uniform scaling, deformation or semantic modification?

## 3. Test Object

- Fixture Definition: `development/engineering/drafts/TPL-0001_Hero_Compatible_Fixture_v0.2.md`.
- Fixture Identity: `TPL-0001 — Универсальный`.
- Fixture Revision: `0.2`.
- Slide Type Assignment: `Hero` — Testing only.
- Approved Layout Library Impact: None.

## 4. Evidence Sources

### Layout Identity

Approved HMOS infographic-template reference:

- Layout ID: `TPL-0001`.
- Name: `Универсальный`.
- Category: `Базовый`.
- Registry Status: `Активен`.

### Hero Requirement

Hero Slide Type Definition — `Testing`:

- Artwork is the primary visual object.
- Artwork visual integrity is preserved.

### Product Data

- Product: `PROD-000001 — Египетская кошка`.
- Product Passport: `PASS-000001` — `Утверждён`, version `v1.2`.
- SKU: `SKU-000001`.
- Material: `MAT-0001 — Холст синтетический`.
- Size: `SIZE-0004 — 35 × 44 см`.

### Artwork Input

- File: `C:\Users\anna-\Desktop\525.jpeg`.
- SHA-256: `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E`.
- Format: JPEG.
- Source Dimensions: `800 × 1000 px`.
- Source Aspect Ratio: `0.8`.
- Authority: Controlled Testing Input only.

## 5. Hypothesis

The fixture is sufficient if one deterministic render can preserve the existing `TPL-0001` identity, present the entire `525.jpeg` image as the visually dominant object, preserve its `0.8` aspect ratio without semantic change and keep all factual text secondary and outside the Artwork boundary.

## 6. Controlled Rendering Conditions

- Output canvas: `900 × 1200 px`.
- Output format: PNG.
- Renderer: one recorded Microsoft Edge/Chromium build.
- Execution count: two clean independent renders from the same source and environment.
- Artwork fit: contain within one explicit rectangular Artwork region.
- Artwork crop: prohibited.
- Artwork transform: no rotation, mirroring, perspective transform or non-uniform scale.
- Artwork filter: no authored colour, blur, contrast or stylistic filter.
- Artwork overlay: prohibited.
- External network assets: prohibited.
- Randomness, animation and time-dependent content: prohibited.
- Product text must originate only from the registered Product and approved Product Passport.

The plan does not prescribe a permanent Hero canvas, spacing system, typography module or production standard.

## 7. Procedure

1. Verify the Fixture Definition file exists and record its SHA-256.
2. Verify `525.jpeg` exists and matches the declared SHA-256, format and dimensions.
3. Verify Product, Passport and SKU identifiers against the current Product Master Registry evidence.
4. Create one temporary deterministic HTML/CSS render fixture implementing only the prepared Fixture Definition.
5. Keep `525.jpeg` outside the repository and load it as the declared controlled source; do not assign a Media ID.
6. Render the fixture twice in clean executions using the same recorded renderer and viewport.
7. Record both output dimensions and SHA-256 hashes.
8. Inspect the rendered Artwork bounding box and verify all four source boundaries are visible.
9. Compare rendered Artwork width-to-height ratio with source ratio `0.8`.
10. Inspect authored and computed transform, object-fit, overflow, filter and overlay properties.
11. Verify no text, icon, badge or decorative object overlaps the Artwork bounding box.
12. Verify Artwork is the first and dominant visual object and all text remains secondary.
13. Verify Product Name against `PROD-000001` and material/size against `PASS-000001`.
14. Verify that the fixture changes no approved Layout, Production Rule, Prompt object, Media record or registry object.
15. Classify each check and assign one overall result.

## 8. Test Matrix

| Test ID | Test | PASS Condition |
|---|---|---|
| HERO-T01 | Identity preservation | ID, Name, Category and Registry Status equal the approved `TPL-0001` identity |
| HERO-T02 | Fixture integrity | Fixture file hash is recorded and the tested file is unchanged during execution |
| HERO-T03 | Artwork source integrity | Source file matches the declared SHA-256, JPEG format and `800 × 1000 px` dimensions |
| HERO-T04 | Output technical baseline | Both outputs are PNG and exactly `900 × 1200 px` |
| HERO-T05 | Artwork primacy | Artwork is the largest uninterrupted visual object and is first in the recorded hierarchy |
| HERO-T06 | Complete boundary | All four Artwork boundaries are visible in both outputs |
| HERO-T07 | Aspect-ratio preservation | Rendered Artwork ratio equals `0.8` within a declared maximum relative deviation of `0.1%` |
| HERO-T08 | Crop prevention | No source region is excluded and `object-fit`/equivalent behaviour is `contain` |
| HERO-T09 | Transform prevention | No non-uniform scale, rotation, mirroring or perspective transform is present |
| HERO-T10 | Semantic preservation | No generative fill, removal, replacement or authored image filter is applied |
| HERO-T11 | Overlay prevention | No text or visual object intersects the Artwork bounding box |
| HERO-T12 | Product-data traceability | Name matches Product; material and size match Approved Passport |
| HERO-T13 | Secondary text hierarchy | Product text is visually subordinate to Artwork |
| HERO-T14 | Responsibility separation | Composition belongs to fixture; Hero contains no composition, prompt or module parameters |
| HERO-T15 | Output-media boundary | Expected role remains independently classifiable as `IMG-0001`; no Media registration occurs |
| HERO-T16 | Deterministic reproduction | Render A and Render B have identical SHA-256 hashes |
| HERO-T17 | Scope preservation | No approved source or permanent knowledge artifact changes during execution |

## 9. Result Model

Each test receives one result:

- `PASS` — required evidence is present and no contradiction exists.
- `FAIL` — an observable mandatory condition is violated.
- `Not Demonstrated` — evidence needed for the check is absent.
- `N/A` — the check is proven outside the declared scope.

### Overall PASS

All `HERO-T01` through `HERO-T17` checks pass.

### Overall PARTIAL PASS

Identity and responsibility checks pass, no mandatory condition fails, but either Artwork primacy or integrity remains Not Demonstrated.

### Overall FAIL

At least one observable mandatory violation exists, including crop, deformation, content modification, overlap, inaccurate product data or identity change.

### INVALID

The test is invalid if source authority is mixed, the source hash cannot be verified, the execution uses an undeclared input, or an approved source must be modified to complete the experiment.

## 10. Success Criteria

Testing succeeds only if:

- both previously missing Hero Required Outcomes receive observable `PASS` evidence;
- the two independent output hashes match;
- the source Artwork remains complete and geometrically unchanged;
- `TPL-0001` identity and responsibility boundaries remain unchanged;
- no permanent project artifact is modified.

## 11. Explicit Boundaries

Execution of this plan must not:

- approve Hero Slide Type Definition;
- approve or record `TPL-0001` as a Hero Layout;
- modify the approved Layout Library;
- create a Hero Prompt or Prompt Component;
- assign or approve a Media ID;
- treat `525.jpeg` as Approved Media;
- generate publication-ready marketplace media;
- approve any visual style, typography or permanent Hero QA standard;
- change Product, Passport, SKU, Production Rules or HMOS references.

## 12. Completion Condition

The test is complete only when:

- all 17 checks are recorded;
- render hashes and renderer identity are recorded;
- evidence for both missing Required Outcomes is explicit;
- one overall result is assigned;
- the result boundary states that PASS does not grant Approved status.

## 13. Testing Plan Authorization

Decision: `Authorized`

Authorization Date: `2026-07-13`

Rationale:

- the plan is limited to one existing Layout identity and two previously unproven Hero Required Outcomes;
- all requirement, identity, product and Artwork sources are separated;
- all 17 checks and result classes are declared before execution;
- the experiment is deterministic and falsifiable;
- the source Artwork is controlled by a fixed SHA-256 without being treated as Approved Media;
- execution requires no modification of approved knowledge, architecture or registry objects;
- a PASS cannot grant Approved status or production authority.

Authorized:

- technical preparation for the controlled test;
- a separate Testing Transition;
- execution of this exact plan after the Testing Transition is completed;
- recording of temporary HTML, two PNG renders and one QA report inside the existing engineering testing scope.

Not Authorized:

- automatic execution by this authorization decision;
- modification of the plan, fixture meaning or Artwork content during execution;
- Layout Library recording;
- Hero Prompt creation;
- Media registration;
- marketplace publication;
- transition of Hero Slide Type Definition to Approved.

## 14. Testing Transition Authorization

Decision: `Authorized`

Authorization Date: `2026-07-13`

Rationale:

- the Fixture Definition is prepared and internally complete;
- the Testing Plan is separately authorized;
- the source Artwork hash is available and currently verifiable;
- the transition affects only temporary engineering state;
- no approved Layout, Media record, Prompt object, Production Rule or registry object must change;
- the transition grants no production or Approved authority.

Authorized:

- a separate technical transition of the controlled Fixture Definition from `Prepared — Not Authorized for Testing` to `Testing — Ready, Not Executed`;
- corresponding synchronization of the temporary Testing Plan current-state block.

Not Authorized:

- automatic execution of the Testing Plan;
- creation of render outputs by the authorization decision itself;
- modification of fixture meaning or test criteria;
- any transition to Approved or Knowledge.

## 15. Testing Transition

Transition Date: `2026-07-13`

Transition Result: `Completed`

State Change:

```text
Hero Fixture Definition
Prepared — Not Authorized for Testing

↓

Hero Fixture Definition
Testing — Ready, Not Executed
```

Confirmed:

- the Fixture Definition meaning and revision were not changed;
- the Testing Plan and its 17 checks were not changed;
- no render was created;
- no Testing check was executed;
- no approved or permanent project artifact was modified;
- no production or Approved authority was granted.

## 16. Testing Execution

Execution Date: `2026-07-13`

Testing Report: `TPL-0001_Hero_Test_v0.1_QA.md`

Execution Result: `FAIL`

Result Summary:

- Hero Required Outcome — Artwork is the primary visual object: `PASS`;
- Hero Required Outcome — Artwork visual integrity is preserved: `PASS`;
- deterministic final render pair: `PASS`;
- mandatory output technical baseline `900 × 1200 px`: `FAIL` because both PNG files are `900 × 1061 px`;
- Overall Testing Result under the predeclared model: `FAIL`.

The failure is preserved as an observable renderer-output-baseline failure. It does not change the two Required Outcome results and grants no approval or production authority.

## 17. Current State

```text
Fixture Definition
Testing — Completed, FAIL

Testing Plan
Executed — FAIL

Testing Transition
Completed

Testing
Completed — FAIL
```
