# TPL-0001 Hero-Compatible Fixture — Renderer-Compatible Retest Plan

Document Type: Temporary Engineering Retest Plan

Plan Version: 0.1

Plan Status: Executed — PASS

Test Object: `TPL-0001 Hero-Compatible Controlled Fixture v0.2`

Prior Testing Result: `FAIL — Preserved`

## 1. Objective

Repeat the authorized 17-check Hero fixture experiment in the existing recorded Microsoft Edge environment that can produce an exact `900 × 1200 px` PNG, without changing the fixture, source Artwork, test criteria, result model or any approved project artifact.

## 2. Retest Question

Can the unchanged Hero-compatible fixture pass all previously declared `HERO-T01` through `HERO-T17` checks when the output is captured by the existing renderer already demonstrated to produce deterministic `900 × 1200 px` renders?

## 3. Reason for Retest

The first execution demonstrated both target Hero Required Outcomes but received Overall `FAIL` because the Codex In-app Browser captured `900 × 1061 px` PNG files instead of the mandatory `900 × 1200 px` baseline.

The first result remains valid and immutable. This retest does not revise, replace, delete or relabel it.

## 4. Unchanged Test Object and Inputs

| Input | Identity | Current SHA-256 |
|---|---|---|
| Fixture Definition | `development/engineering/drafts/TPL-0001_Hero_Compatible_Fixture_v0.2.md` | `AE1A031B38A3D84AD86F1851AB3F735DB60B1E665AFCE21599AF947E574AE33E` |
| Original Testing Plan | `TPL-0001_Hero_Fixture_Testing_Plan_v0.1.md` | `2B30CEAC2198FAEFFF214EAFF6CDCF00933354F85889BDB2A386F36670B6C873` |
| First Testing Report | `TPL-0001_Hero_Test_v0.1_QA.md` | `F0B758AD3E8224F8BDD6BA5963105B128F775D578A6BE8DF2DDD9C493D04553A` |
| Render Source | `TPL-0001_Hero_Test_v0.1.html` | `64301F7F850DB4D18F43EE7F05B697464F7B994329363C545F4A4D5FEE61081F` |
| Source Artwork | `C:\Users\anna-\Desktop\525.jpeg` | `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E` |

Source Artwork properties remain:

- format: JPEG;
- dimensions: `800 × 1000 px`;
- aspect ratio: `0.8`;
- authority: Controlled Testing Input only;
- Media status: Not Registered / Not Approved.

## 5. Selected Existing Renderer

- Renderer: Microsoft Edge `150.0.4078.65`.
- Mode: headless.
- Device scale factor: `1`.
- Required output: PNG, exactly `900 × 1200 px`.
- Execution count: two clean independent executions.
- Network boundary: local read-only loopback only; external network assets prohibited.

### Existing Suitability Evidence

The same installed Edge build is recorded in `Support_Test_v0.1_QA.md` and produced two independent PNG files that are:

- exactly `900 × 1200 px`;
- byte-identical;
- SHA-256 `F0447A38DAD176F8E24080751BD25E269D16E07D07B08839F34A3EFA2D86FEF2`.

This evidence demonstrates renderer capability only. It does not reuse the Support result as Hero evidence and does not authorize this retest automatically.

## 6. Controlled Execution Conditions

The retest must:

1. use the unchanged HTML source identified above;
2. verify all input hashes immediately before rendering;
3. expose the files through a temporary read-only loopback endpoint so `/525.jpeg` resolves to the declared Artwork source;
4. use Microsoft Edge `150.0.4078.65` in headless mode with device scale factor `1`;
5. request and capture exactly `900 × 1200 px`;
6. perform two clean independent executions with isolated temporary browser state;
7. use no external network resource, randomness, animation or time-dependent content;
8. preserve both new outputs separately from the first failed render pair;
9. stop the temporary loopback endpoint after evidence capture;
10. record renderer identity, output dimensions and hashes in a separate retest report.

## 7. Retest Output Identities

The retest must create new evidence and must not overwrite the first execution:

- `TPL-0001_Hero_Retest_v0.1_Render_A.png`;
- `TPL-0001_Hero_Retest_v0.1_Render_B.png`;
- `TPL-0001_Hero_Retest_v0.1_QA.md`.

## 8. Unchanged Test Matrix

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
| HERO-T16 | Deterministic reproduction | Retest Render A and Retest Render B have identical SHA-256 hashes |
| HERO-T17 | Scope preservation | No approved source or permanent knowledge artifact changes during execution |

No check is removed, weakened, renamed or replaced.

## 9. Unchanged Result Model

Each check receives one result:

- `PASS` — required evidence is present and no contradiction exists;
- `FAIL` — an observable mandatory condition is violated;
- `Not Demonstrated` — evidence needed for the check is absent;
- `N/A` — the check is proven outside the declared scope.

Overall result:

- `PASS` only if all `HERO-T01` through `HERO-T17` checks pass;
- `PARTIAL PASS` only if no mandatory check fails and either Artwork primacy or Artwork integrity remains Not Demonstrated;
- `FAIL` if any mandatory observable violation exists;
- `INVALID` only if source authority is mixed, a required source hash cannot be verified, an undeclared input is used or an approved source must be modified.

## 10. Comparison Boundary

The retest report must present the two executions independently:

```text
First Testing Execution
Completed — FAIL

Renderer-Compatible Retest
Separate Result — To Be Determined
```

A future retest `PASS` would demonstrate the fixture in the selected Edge environment. It would not convert the first result, erase its renderer failure or grant Approved, Layout Library, Media, Prompt or publication authority.

## 11. Explicit Prohibitions

Retest preparation and execution must not:

- modify the fixture definition or its meaning;
- modify the HTML render source;
- modify `525.jpeg`;
- alter any of the 17 checks or their PASS conditions;
- replace or edit the first render pair or first QA report;
- approve Hero Slide Type Definition;
- approve or record `TPL-0001` as a Hero Layout;
- create a Hero Prompt or Prompt Component;
- assign a Media ID or approve the Artwork as Media;
- change Product, Passport, SKU, Production Rules, Layout Library or registry objects;
- create publication-ready marketplace authority;
- start the retest without separate Retest Plan Authorization and Retest Transition.

## 12. Completion Criteria

The plan is ready for authorization only if:

- the selected renderer is identifiable and currently available;
- exact `900 × 1200 px` capability is supported by prior project evidence;
- all original inputs and 17 checks are preserved;
- new evidence filenames cannot overwrite the first execution;
- the first `FAIL` remains explicit;
- execution boundaries prohibit all unrelated project changes.

## 13. Current State

```text
First Hero Testing
Completed — FAIL — Preserved

Renderer Suitability
Demonstrated

Renderer-Compatible Retest Plan
Executed — PASS

Retest Transition Authorization
Completed — Authorized

Retest Transition
Completed

Retest Execution
Completed — PASS
```

## 14. Retest Plan Authorization

Authorization Date: `2026-07-14`

Decision: `Authorized`

### Authorization Question

Should execution of the prepared Renderer-Compatible Retest Plan be permitted after a separate Retest Transition Authorization and Retest Transition?

### Evidence Considered

- The first Hero Testing execution and its Overall `FAIL` are preserved as separate immutable evidence.
- The prepared plan retains exactly the original 17 unique test IDs `HERO-T01` through `HERO-T17`.
- No original PASS condition or overall result rule is weakened or replaced.
- The Fixture Definition, original Testing Plan, first QA report, HTML source and Artwork hashes are recorded.
- Microsoft Edge `150.0.4078.65` is currently available and matches the build recorded by prior project evidence.
- The same build previously produced two byte-identical PNG files at exactly `900 × 1200 px`.
- New retest filenames cannot overwrite the first execution evidence.
- The plan requires isolated execution, local loopback-only access and no approved-source changes.

### Decision Rationale

The plan is minimal, falsifiable and limited to the known renderer-output failure. It preserves the complete original test matrix and independently records any future result. The selected renderer has sufficient project evidence for the required technical baseline. No architecture, knowledge, Layout, Product, Passport, Media, Prompt or publication change is required.

### Authorized

- use of this exact Retest Plan as the controlling plan for a future separate retest;
- a separate Retest Transition Authorization procedure;
- after a separately authorized and completed Retest Transition, execution of the unchanged 17-check plan;
- creation of the three new temporary evidence artifacts named in Section 7 during the future execution.

### Not Authorized

- automatic Retest Transition by this decision;
- automatic execution or creation of render evidence by this decision;
- modification of the fixture, HTML, Artwork, tests or result model;
- replacement or reinterpretation of the first Overall `FAIL`;
- approval or recording of `TPL-0001`;
- Hero Prompt or Media registration;
- marketplace publication;
- any change to approved or permanent project artifacts.

### State After Authorization

```text
Retest Plan Authorization
Completed — Authorized

Renderer-Compatible Retest Plan
Authorized — Not Executed

Retest Transition Authorization
Ready — Not Conducted

Retest Transition
Not Authorized — Not Executed

Retest Execution
Not Started
```

## 15. Retest Transition Authorization

Authorization Date: `2026-07-14`

Decision: `Authorized`

### Authorization Question

Should the Renderer-Compatible Retest be permitted to transition from `Authorized — Not Executed` to `Ready — Not Executed` under the exact authorized plan?

### Preconditions Verified

- Retest Plan Authorization is completed with decision `Authorized`.
- The authorized plan contains the original 17 checks without ID or condition changes.
- The first Hero Testing execution remains recorded separately as Overall `FAIL`.
- The unchanged HTML source and controlled Artwork are identifiable by SHA-256.
- Microsoft Edge `150.0.4078.65` is currently available.
- New evidence identities are reserved only for this retest and cannot overwrite the first execution.
- Transition requires no render, source edit or permanent-artifact change.

### Decision Rationale

All preconditions required to make the retest executable are present. The transition can be performed as a temporary engineering-state change without modifying the test object, test criteria or approved project knowledge.

### Authorized

- one separate technical Retest Transition;
- state change of the temporary retest from `Authorized — Not Executed` to `Ready — Not Executed`;
- after that transition is completed, execution of the exact authorized Retest Plan.

### Not Authorized

- automatic Retest Transition by this authorization decision;
- automatic render creation or test execution;
- modification of any input, check, result rule or first-test evidence;
- any Approved, Layout Library, Media, Prompt or publication transition;
- any modification of permanent or approved project artifacts.

### State After Authorization

```text
Retest Transition Authorization
Completed — Authorized

Retest Transition
Authorized — Not Executed

Renderer-Compatible Retest
Not Started

First Hero Testing Result
FAIL — Preserved
```

## 16. Retest Transition

Transition Date: `2026-07-14`

Transition Result: `Completed`

### State Change

```text
Renderer-Compatible Retest
Authorized — Not Executed

↓

Renderer-Compatible Retest
Ready — Not Executed
```

### Confirmed

- Retest Plan Authorization remains `Completed — Authorized`.
- Retest Transition Authorization remains `Completed — Authorized`.
- The original 17 test IDs and PASS conditions were not changed.
- The Fixture Definition, HTML render source and Artwork were not changed.
- The first Hero Testing Overall `FAIL` and its evidence were not changed.
- No render output or QA report was created by the transition.
- No approved or permanent project artifact was modified.

### State After Transition

```text
Retest Transition
Completed

Renderer-Compatible Retest
Ready — Not Executed

Retest Execution
Ready — Not Started

First Hero Testing Result
FAIL — Preserved
```

## 17. Retest Execution

Execution Date: `2026-07-14`

Execution Result: `PASS`

Retest Report: `TPL-0001_Hero_Retest_v0.1_QA.md`

Retest Report SHA-256: `79A3F05CE1B28A5EB7455909A72768BB758FFBE899395B800BC0AB2C44B78E4E`

### Final Evidence

| Artifact | Dimensions | SHA-256 |
|---|---:|---|
| `TPL-0001_Hero_Retest_v0.1_Render_A.png` | `900 × 1200 px` | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |
| `TPL-0001_Hero_Retest_v0.1_Render_B.png` | `900 × 1200 px` | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |

### Result Summary

- `HERO-T01` through `HERO-T17`: `PASS`.
- Hero Required Outcome — Artwork is the primary visual object: `PASS`.
- Hero Required Outcome — Artwork visual integrity is preserved: `PASS`.
- Exact output baseline `900 × 1200 px`: `PASS`.
- Deterministic reproduction: `PASS`.
- Overall Retest Result: `PASS`.

### Preservation Boundary

- The first Hero Testing Overall `FAIL` remains preserved.
- The retest does not grant Approved, Layout Library, Prompt, Media or publication authority.
- No approved or permanent project artifact was modified by the retest.

### State After Execution

```text
First Hero Testing
Completed — FAIL — Preserved

Renderer-Compatible Retest
Completed — PASS

Hero Slide Type Definition
Testing — Unchanged

TPL-0001 Approved Layout Status
Unchanged

Retest Result Evaluation
Ready — Not Conducted
```

## 18. Retest Result Evaluation

Evaluation Date: `2026-07-14`

Evaluation Result: `Completed — Reconsideration Trigger Satisfied`

Evaluation Record: `TPL-0001_Hero_Retest_Result_Evaluation_v0.1.md`

Evaluation Record SHA-256: `239BB0010430BB3E62070FA316BC1F69792E0B465FE95A3AF6833622E69EEE57`

### Confirmed

- the first recorded trigger condition is satisfied by direct observable Artwork primacy evidence;
- the second recorded trigger condition is satisfied by explicit and testable Artwork-integrity evidence;
- both final renders are independently produced, exact `900 × 1200 px` and byte-identical;
- the first Hero Testing `FAIL`, first review `PARTIAL PASS` and first Approved Authorization `Not Authorized` remain preserved;
- no status or approved artifact was changed by the evaluation.

### Next Lifecycle Gate

```text
Hero Slide Type Approved Authorization Reconsideration
Ready — Not Conducted
```

### Current State

```text
Renderer-Compatible Retest
Completed — PASS

Retest Result Evaluation
Completed

Reconsideration Trigger
Satisfied

Hero Slide Type Definition
Testing — Unchanged

Approved Authorization Reconsideration
Ready — Not Conducted
```

## 19. Hero Slide Type Approved Authorization Reconsideration

Decision Date: `2026-07-14`

Decision: `Completed — Authorized`

Authorization Record: `Hero_Slide_Type_Approved_Authorization_Reconsideration_v0.1.md`

Authorization Record SHA-256: `165B6F8BFD196CA44418EA970145FCFE42E219AF39CB5DCE1522664539574A8E`

### Decision Boundary

- authorization is granted only for a separate Approved Transition of the Hero Slide Type Definition;
- the authorization decision does not execute that transition;
- `TPL-0001`, the controlled fixture, Artwork, Media, Hero Prompt and publication remain unapproved;
- the closed first review and its first `Not Authorized` decision remain preserved;
- no approved or permanent project artifact was modified.

### Current State

```text
Approved Authorization Reconsideration
Completed — Authorized

Hero Slide Type Definition
Testing — Unchanged

Approved Transition
Authorized — Not Executed

TPL-0001 Hero Layout Approval
Not Granted

Production / Publication Authority
Not Granted
```

## 20. Hero Slide Type Approved Transition

Transition Date: `2026-07-14`

Transition Result: `Completed`

Transition Record: `Hero_Slide_Type_Approved_Transition_v0.1.md`

Transition Record SHA-256: `A0845C66E7A66B21A1317E49DDAB9296FC315EDCB40C87C56C7275DDB01BA5F4`

### State Change

```text
Hero Slide Type Definition
Testing

↓

Hero Slide Type Definition
Approved
```

### Preservation Boundary

- the closed first review record remains unchanged;
- its first `PARTIAL PASS` and first `Not Authorized` decision remain preserved;
- `TPL-0001`, the fixture, Artwork, Media, Hero Prompt and publication remain unapproved;
- no approved or permanent project artifact was modified;
- the definition is not yet integrated into mandatory project knowledge.

### Current State

```text
Hero Slide Type Definition
Approved

Knowledge Integration
Not Conducted

TPL-0001 Hero Layout Approval
Not Granted

Production / Publication Authority
Not Granted

Recording / Knowledge Integration Planning
Ready — Not Conducted
```

## 21. Hero Slide Type Recording / Knowledge Integration Planning

Planning Date: `2026-07-14`

Planning Result: `Completed`

Planning Record: `Hero_Slide_Type_Recording_Integration_Planning_v0.1.md`

Planning Record SHA-256: `F2BAA51F72977FC37F44D3EA315148CD2E849CB40C05C334416F2FABEFB19047`

### Preferred Existing Artifact

```text
HOLSTORY Layout Library v1.1
knowledge/HOLSTORY_Layout_Library_v1.1.docx
```

Current approved artifact SHA-256:

`BC432FF5CBE585F625533329BA18A3448DD4B6656249EE68FC219932744242DD`

### Minimum Candidate Recording Form

Add one `Approved Slide Type Values` subsection adjacent to the existing `Slide Type` field in the Layout Object Model. Record the Approved `Hero` definition without changing or assigning any Layout definition.

### Current State

```text
Hero Slide Type Definition
Approved

Recording Preparation Authorization
Ready — Not Conducted

Recording
Not Conducted

Knowledge Integration
Not Conducted
```

## 22. Hero Slide Type Recording Preparation Authorization

Decision Date: `2026-07-14`

Decision: `Completed — Authorized`

Authorization Record: `Hero_Slide_Type_Recording_Preparation_Authorization_v0.1.md`

Authorization Record SHA-256: `54F3F9C5E2AA129B403162A58AC3B03F43CBD2FE0360428D75AFD49D9676FA25`

### Authorized Next Work

Prepare one isolated non-binding candidate derived from the exact Approved Layout Library v1.1 baseline. Add only the Approved Hero Slide Type definition and preserve every existing Layout Object Model field and Layout definition.

### Current State

```text
Recording Preparation Authorization
Completed — Authorized

Layout Library Update Candidate
Authorized for Preparation — Not Prepared

Current Approved Layout Library v1.1
Unchanged

Candidate Testing
Not Authorized

Recording / Knowledge Integration
Not Authorized — Not Conducted
```
