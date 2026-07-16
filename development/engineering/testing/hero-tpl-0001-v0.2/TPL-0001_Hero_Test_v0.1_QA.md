# TPL-0001 Hero-Compatible Fixture — Testing Report

Document Type: Temporary Engineering Testing Report

Test Date: 2026-07-13

Test Object: `TPL-0001 Hero-Compatible Controlled Fixture v0.2`

Testing Plan: `TPL-0001 Hero Fixture Testing Plan v0.1`

Overall Result: `FAIL`

## 1. Engineering Question

Can the prepared controlled fixture produce a reproducible first-card test render in which:

1. Artwork is the primary visual object; and
2. the complete Artwork is presented without crop, non-uniform scaling, deformation or semantic modification?

## 2. Tested Evidence

| Artifact | SHA-256 |
|---|---|
| `TPL-0001_Hero_Compatible_Fixture_v0.2.md` | `0988ECB8AC3975BCEC4CF154BF23CD8B8D4AE2F360BD8027130D54FDBC94CFED` |
| `TPL-0001_Hero_Fixture_Testing_Plan_v0.1.md` | `3533AAF17F32A2CE106C588F146C1F436904B54981081A8E005C4FF8CAEE4946` |
| `TPL-0001_Hero_Test_v0.1.html` | `64301F7F850DB4D18F43EE7F05B697464F7B994329363C545F4A4D5FEE61081F` |
| Source Artwork `525.jpeg` | `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E` |
| `TPL-0001_Hero_Test_v0.1_Render_A.png` | `23717E8DBC1814E777E93DD70F15D7004A381425E2DF9A6034262810E07014DF` |
| `TPL-0001_Hero_Test_v0.1_Render_B.png` | `23717E8DBC1814E777E93DD70F15D7004A381425E2DF9A6034262810E07014DF` |

## 3. Environment

- Browser surface: Codex In-app Browser.
- Engine class: Chromium-based browser surface; exact build identifier was not exposed by the controlled environment.
- Requested viewport: `900 × 1200 px`.
- Observed DOM viewport: `900 × 1200 px`.
- Observed DOM canvas: `900 × 1200 px`.
- Screenshot method: browser viewport screenshot.
- Actual PNG dimensions: `900 × 1061 px`.
- Network use: loopback-only read-only source at `127.0.0.1`; no external network asset was used.

The browser rejected direct `file://` navigation. A temporary read-only loopback server exposed the unchanged source files without copying the Artwork into the repository or transmitting it externally.

## 4. Observable Geometry

| Object | X | Y | Width | Height | Area |
|---|---:|---:|---:|---:|---:|
| Canvas | 0 | 0 | 900 | 1200 | 1,080,000 |
| Artwork | 120 | 40 | 660 | 825 | 544,500 |
| Product Copy | 64 | 899 | 772 | 90.2 | 69,634.4 |

Additional observations:

- source dimensions: `800 × 1000 px`;
- source aspect ratio: `0.8`;
- rendered Artwork aspect ratio: `0.8`;
- relative aspect-ratio deviation: `0%`;
- Artwork share of DOM canvas area: `50.4167%`;
- Artwork/Product Copy overlap: `0 px²`;
- Artwork/Product Name overlap: `0 px²`;
- Artwork/Product Facts overlap: `0 px²`;
- all four Artwork boundaries are visible above screenshot Y coordinate `865`;
- all required product text is visible above screenshot Y coordinate `989.2`.

## 5. Computed Artwork Properties

```text
object-fit: contain
object-position: 50% 50%
transform: none
filter: none
opacity: 1
overflow: visible
```

The browser loaded the image directly from the declared `525.jpeg` source and reported natural dimensions `800 × 1000 px`.

## 6. Test Matrix

| Test ID | Result | Evidence |
|---|---|---|
| HERO-T01 | PASS | DOM identity remains `TPL-0001`, `Универсальный`, `Базовый`, `Активен`; Slide Type is isolated as Testing-only `Hero`. |
| HERO-T02 | PASS | Fixture Definition SHA-256 was recorded before result classification and no semantic fixture edit occurred during execution. |
| HERO-T03 | PASS | Artwork source matches declared SHA-256, JPEG format and `800 × 1000 px` natural dimensions. |
| HERO-T04 | **FAIL** | Both outputs are PNG but are `900 × 1061 px`, not the predeclared mandatory `900 × 1200 px`. |
| HERO-T05 | PASS | Artwork is hierarchy rank 1, occupies 544,500 px² and is substantially larger than the 69,634.4 px² text region. |
| HERO-T06 | PASS | All four Artwork boundaries are visible at X `120–780`, Y `40–865` in both final outputs. |
| HERO-T07 | PASS | Rendered Artwork ratio is exactly `660/825 = 0.8`; relative deviation from source is `0%`. |
| HERO-T08 | PASS | `object-fit: contain`; Artwork region and image share the same `660 × 825 px` geometry; no source region is excluded. |
| HERO-T09 | PASS | Computed transform is `none`; no rotation, mirroring, perspective or non-uniform scale is authored. |
| HERO-T10 | PASS | The unchanged JPEG is loaded directly; no generated fill, replacement, removal or authored image filter exists. |
| HERO-T11 | PASS | Measured overlap with Product Copy, Product Name and Product Facts is `0 px²`. |
| HERO-T12 | PASS | `Египетская кошка` matches `PROD-000001`; material and `35 × 44 см` match approved `PASS-000001`. |
| HERO-T13 | PASS | Artwork is first in hierarchy and more than seven times the Product Copy area; text remains secondary. |
| HERO-T14 | PASS | Composition is implemented only by the fixture; no prompt wording or compatible-module parameters are assigned to Hero. |
| HERO-T15 | PASS | DOM output role remains `IMG-0001`; no Media ID was assigned and no Media registration occurred. |
| HERO-T16 | PASS | Final Render A and Render B are byte-identical and share SHA-256 `23717E...14DF`. |
| HERO-T17 | PASS | No approved Layout, Production Rule, Prompt object, Media record or registry object was changed by the execution. |

## 7. Required Outcome Results

| Hero Required Outcome | Result | Evidence |
|---|---|---|
| Artwork is the primary visual object | PASS | Rank, area and unobstructed placement make Artwork observably dominant. |
| Artwork visual integrity is preserved | PASS | Complete boundary, exact aspect ratio, contain fit, no crop, no transform, no filter and no overlap are demonstrated. |

Both Required Outcomes that were Not Demonstrated during the first Hero Slide Type review cycle are demonstrated by this controlled fixture.

## 8. Overall Result Rationale

The authorized plan defines Overall `FAIL` when any observable mandatory condition is violated. `HERO-T04` has an observable violation: the browser exposes a `900 × 1200 px` DOM viewport and canvas but captures a `900 × 1061 px` PNG. Therefore the overall result is `FAIL` even though:

- both target Hero Required Outcomes pass;
- identity and responsibility boundaries pass;
- final Render A and Render B are byte-identical;
- no Artwork integrity violation exists.

This is a renderer-output-baseline failure, not a failure of Artwork primacy or Artwork integrity.

## 9. Preflight Record

The following preflight conditions were detected before the final pair was selected:

- direct `file://` navigation was unavailable;
- full-page and oversized clip capture were unavailable in the selected browser surface;
- viewport override had to be applied after each clean tab creation;
- non-final captures with mismatched viewport state were discarded and replaced;
- the preserved final pair was produced by two clean tabs with observed DOM viewport `900 × 1200 px` and matching source load.

No test criterion, fixture meaning, source Artwork or approved artifact was changed to obtain the final pair.

## 10. Result Boundary

This result does not:

- approve Hero Slide Type Definition;
- approve or record `TPL-0001` as a Hero Layout;
- validate a permanent Hero output size;
- create or approve a Hero Prompt;
- register or approve `525.jpeg` as Media;
- authorize publication;
- alter the first Hero review-cycle result;
- permit the overall `FAIL` to be reported as `PASS` or `PARTIAL PASS`.

## 11. Reconsideration Condition

A retest may be considered only after one of the following is separately established:

1. an authorized browser environment can capture the declared `900 × 1200 px` output exactly; or
2. a separately reviewed Testing Plan revision establishes a different justified output-capture baseline without changing the two Hero Required Outcomes.

The current result must remain preserved regardless of any future retest.

## 12. Final State

```text
Testing Execution
Completed

Hero Required Outcomes
PASS / PASS

Output Technical Baseline
FAIL

Overall Testing Result
FAIL

Hero Slide Type Definition
Testing — Unchanged

TPL-0001 Approved Layout Status
Unchanged
```
