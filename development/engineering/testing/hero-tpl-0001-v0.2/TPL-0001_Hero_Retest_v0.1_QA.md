# TPL-0001 Hero-Compatible Fixture — Renderer-Compatible Retest Report

Document Type: Temporary Engineering Retest Report

Retest Date: `2026-07-14`

Test Object: `TPL-0001 Hero-Compatible Controlled Fixture v0.2`

Controlling Plan: `TPL-0001_Hero_Renderer_Compatible_Retest_Plan_v0.1.md`

Prior Testing Result: `FAIL — Preserved`

Retest Execution Status: `Completed`

Overall Retest Result: `PASS`

## 1. Engineering Question

Can the unchanged Hero-compatible fixture pass all previously declared `HERO-T01` through `HERO-T17` checks when the output is captured by the existing renderer already demonstrated to produce deterministic `900 × 1200 px` renders?

## 2. Evidence Integrity

| Artifact | Role | SHA-256 |
|---|---|---|
| `TPL-0001_Hero_Compatible_Fixture_v0.2.md` | Unchanged controlled fixture definition | `AE1A031B38A3D84AD86F1851AB3F735DB60B1E665AFCE21599AF947E574AE33E` |
| `TPL-0001_Hero_Fixture_Testing_Plan_v0.1.md` | Original 17-check plan and result model | `2B30CEAC2198FAEFFF214EAFF6CDCF00933354F85889BDB2A386F36670B6C873` |
| `TPL-0001_Hero_Test_v0.1_QA.md` | First Testing report — Overall FAIL | `F0B758AD3E8224F8BDD6BA5963105B128F775D578A6BE8DF2DDD9C493D04553A` |
| `TPL-0001_Hero_Test_v0.1.html` | Unchanged deterministic render source | `64301F7F850DB4D18F43EE7F05B697464F7B994329363C545F4A4D5FEE61081F` |
| Renderer-Compatible Retest Plan | Controlling state immediately before execution | `D7F46757612523C3F60DE2BBB6D3F6A26DFB8F4115506820B284FB12340D7017` |
| `525.jpeg` | Controlled Artwork input | `8C751A6858FE9C22084EE6FBDC8C10C97E0B8432C565833165739D8C4B92FB7E` |
| `HMOS_Product_Master_Registry_v1.1.xlsx` | Product, Passport and SKU authority | `9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9` |
| `TPL-0001_Hero_Retest_v0.1_Render_A.png` | Independent retest render A | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |
| `TPL-0001_Hero_Retest_v0.1_Render_B.png` | Independent retest render B | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |

## 3. Renderer Environment

- Renderer: Microsoft Edge `150.0.4078.65`.
- Mode: headless.
- Device scale factor: `1`.
- Requested window: `900 × 1200 px`.
- Screenshot format: PNG.
- Render A dimensions: `900 × 1200 px`.
- Render B dimensions: `900 × 1200 px`.
- Execution isolation: separate unique browser profile directory for each render.
- Network boundary: temporary read-only loopback at `127.0.0.1`; no external network asset.
- Loopback server state after each capture: stopped.

## 4. Reproduction Evidence

| Output | Dimensions | File Size | SHA-256 |
|---|---:|---:|---|
| Render A | `900 × 1200 px` | `1,127,817 bytes` | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |
| Render B | `900 × 1200 px` | `1,127,817 bytes` | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |

Byte-identical comparison: `PASS`.

## 5. Observable Composition and Geometry

The unchanged render source declares:

| Object | X | Y | Width | Height | Area |
|---|---:|---:|---:|---:|---:|
| Canvas | 0 | 0 | 900 | 1200 | 1,080,000 |
| Artwork | 120 | 40 | 660 | 825 | 544,500 |
| Product Copy | 64 | 899 | 772 | 90.2 | 69,634.4 |

Observed and source-backed properties:

- Artwork is first in the hierarchy and is the largest uninterrupted visual object.
- All four Artwork boundaries are visible.
- Source aspect ratio: `800 / 1000 = 0.8`.
- Rendered Artwork aspect ratio: `660 / 825 = 0.8`.
- Relative aspect-ratio deviation: `0%`.
- Artwork/Product Copy overlap: `0 px²`.
- Product Copy begins below the Artwork boundary.
- Required product text is visible within the exact `900 × 1200 px` output.

## 6. Authored Artwork Controls

```text
object-fit: contain
object-position: center center
transform: none
filter: none
opacity: 1
```

The rendered image is loaded from the unchanged declared JPEG. No crop, generated fill, replacement, removal, overlay, rotation, mirroring, perspective transform or non-uniform scale is authored.

## 7. Product-Data Traceability

The current Product Master Registry was inspected without modification.

| Registry Sheet | Record | Confirmed Values |
|---|---|---|
| Products | `PROD-000001` | Internal Name: «Египетская кошка»; Verification State: PASS |
| Product Passports | `PASS-000001` | Product `PROD-000001`; Material `MAT-0001 — Холст синтетический`; Size `SIZE-0004 — 35 × 44 см`; Status `Утверждён`; Version `v1.2`; Verification Result `PASS` |
| SKUs | `SKU-000001` | Product `PROD-000001`; Passport `PASS-000001`; Size `SIZE-0004 — 35 × 44 см`; Verification State `PASS` |

The name, material and size rendered by the unchanged HTML source correspond to the current authoritative registry records.

## 8. Retest Matrix

| Test ID | Result | Evidence |
|---|---|---|
| HERO-T01 | PASS | HTML identity remains `TPL-0001`, `Универсальный`, `Базовый`, `Активен`; Slide Type remains isolated as Testing-only Hero. |
| HERO-T02 | PASS | Fixture hash is recorded and matches the unchanged controlled fixture used by the retest. |
| HERO-T03 | PASS | Artwork matches the declared SHA-256, JPEG format and `800 × 1000 px` dimensions. |
| HERO-T04 | PASS | Both independent outputs are PNG and exactly `900 × 1200 px`. |
| HERO-T05 | PASS | Artwork is hierarchy rank 1 and its `544,500 px²` region is substantially larger than the secondary Product Copy region. |
| HERO-T06 | PASS | All four Artwork boundaries are visible in both byte-identical outputs. |
| HERO-T07 | PASS | Rendered Artwork ratio is exactly `660 / 825 = 0.8`; relative deviation from source is `0%`. |
| HERO-T08 | PASS | `object-fit: contain`; source and render ratios match; no source region is excluded. |
| HERO-T09 | PASS | `transform: none`; no non-uniform scale, rotation, mirroring or perspective transform is authored. |
| HERO-T10 | PASS | Unchanged JPEG is loaded directly; no generated fill, content replacement, removal or image filter is applied. |
| HERO-T11 | PASS | No text, icon, badge or decorative object intersects the Artwork boundary; overlap is `0 px²`. |
| HERO-T12 | PASS | Name matches Product; material and size match Approved `PASS-000001`; SKU linkage is verified. |
| HERO-T13 | PASS | Artwork is first and dominant; Product Copy remains secondary and below it. |
| HERO-T14 | PASS | Composition remains owned only by the controlled fixture; Hero contains no composition, prompt or module parameters. |
| HERO-T15 | PASS | Expected output role remains `IMG-0001`; no Media ID was assigned and no Media registration occurred. |
| HERO-T16 | PASS | Render A and Render B are byte-identical and share the same SHA-256. |
| HERO-T17 | PASS | Execution created only the declared temporary retest evidence; no approved or permanent project artifact was changed. |

## 9. Required Outcome Results

| Hero Required Outcome | Result | Evidence |
|---|---|---|
| Artwork is the primary visual object | PASS | Hierarchy, uninterrupted area and visual placement make Artwork observably dominant. |
| Artwork visual integrity is preserved | PASS | Complete boundaries, exact aspect ratio, contain fit, unchanged source, no transform, no filter and no overlap are demonstrated. |

## 10. Overall Result

```text
Renderer-Compatible Retest
Completed

HERO-T01 through HERO-T17
PASS / 17 of 17

Overall Retest Result
PASS
```

The retest satisfies the unchanged Overall PASS condition because every mandatory check passes. The known renderer-output failure is absent in the selected Edge environment: `HERO-T04` now has direct observable PASS evidence.

## 11. First-Test Preservation

```text
First Hero Testing Execution
Completed — FAIL

Renderer-Compatible Retest
Completed — PASS
```

The retest does not convert, overwrite, remove or relabel the first Overall `FAIL`. The two executions remain separate evidence with different recorded browser-output environments.

## 12. Preflight Record

Before final Render A was accepted, one non-final capture produced an Edge `ERR_CONNECTION_REFUSED` page because the initial wrapper returned before the detached browser process completed and the loopback server stopped. The file was visually inspected, classified as non-test evidence and removed before either final independent render was produced.

The execution method was corrected only by explicitly waiting for Edge process completion. No fixture, HTML, Artwork, test criterion, PASS condition or result rule was changed.

## 13. Result Boundary

This PASS confirms only the controlled Hero fixture in Microsoft Edge `150.0.4078.65` under the authorized retest conditions.

It does not:

- approve Hero Slide Type Definition;
- approve or record `TPL-0001` as a Hero Layout;
- create or approve a Hero Prompt or Prompt Component;
- register `525.jpeg` or assign a Media ID;
- approve a permanent Hero canvas, typography or production standard;
- authorize marketplace publication;
- alter any approved Layout, Production Rule, registry object or permanent knowledge artifact;
- establish cross-renderer equivalence;
- supersede the first Hero Testing `FAIL`.

## 14. Final State

```text
First Hero Testing
Completed — FAIL — Preserved

Renderer-Compatible Retest
Completed — PASS

Hero Required Outcomes
PASS / PASS

Hero Slide Type Definition
Testing — Unchanged

TPL-0001 Approved Layout Status
Unchanged

Retest Result Evaluation
Ready — Not Conducted
```
