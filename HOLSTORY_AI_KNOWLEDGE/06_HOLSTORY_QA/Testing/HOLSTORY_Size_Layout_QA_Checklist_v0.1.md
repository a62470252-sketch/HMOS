# HOLSTORY Size Layout QA Checklist

Version: 0.1

Status: Approved

Scope: Size Layout only

Authority: Required QA Reference for Size Layout

Testing Status: Completed — PASS

Approved: Yes

## 1. Purpose

Define a reusable method for validating a Size Layout independently of a specific product, renderer and individual QA execution report.

## 2. Applicable Requirements

- HOLSTORY Layout Object Model.
- PR-20-002.
- PR-20-005.
- PR-30-001.
- Applicable version of the HOLSTORY Glass Utility Visual Specification.

## 3. Mandatory Inputs

- Layout ID.
- Layout Version.
- Product ID.
- Authoritative product-dimension source.
- Width.
- Height.
- Unit.
- Rendered output.
- Reproducible source or generation instructions.
- Applicable Production Rule references.
- Applicable Glass Utility Visual Specification reference.
- Compatible Modules or explicit `None` values.
- Renderer and execution environment.

## 4. Required Checks

| ID | Check | Requirement Source | Mandatory Evidence |
| --- | --- | --- | --- |
| QA-SIZE-01 | Layout has an ID and Version. | Layout Object Model | Layout definition |
| QA-SIZE-02 | PR-20-002, PR-20-005 and PR-30-001 are referenced. | Layout Object Model | Production Rules field |
| QA-SIZE-03 | Width and height are traceable to an authoritative source. | Product data responsibility | Product Passport or another approved source |
| QA-SIZE-04 | Rendered values and units are unchanged. | PR-20-002 | Source-data to rendered-text comparison |
| QA-SIZE-05 | Diagram proportion corresponds to width divided by height. | PR-20-002 | Measured diagram geometry |
| QA-SIZE-06 | Working size is visually highlighted. | PR-20-002 | Rendered output |
| QA-SIZE-07 | Artwork is absent. | PR-20-002 and PR-20-005 | Visual inspection or object scan |
| QA-SIZE-08 | Forbidden and unverified objects are absent. | PR-20-002 | Visual inspection and object list |
| QA-SIZE-09 | No unverified scale comparison is present. | Responsibility boundary | Rendered output |
| QA-SIZE-10 | All required text is legible. | Layout purpose | Rendered output |
| QA-SIZE-11 | Contrast satisfies the applicable specification. | Glass Utility Visual Specification | Contrast calculation |
| QA-SIZE-12 | All visible elements remain inside the safe margin. | Glass Utility Visual Specification | Geometry measurement |
| QA-SIZE-13 | Grid and spacing satisfy the applicable specification. | Glass Utility Visual Specification | Source inspection |
| QA-SIZE-14 | Glass Surface satisfies the applicable specification version. | Glass Utility Visual Specification | Source values and rendered output |
| QA-SIZE-15 | Compatible Modules contain approved IDs or explicit `None`. | Layout Object Model | Layout definition |
| QA-SIZE-16 | No Prompt Component is assumed without an approved ID. | Layout Object Model | Prompt Components field |
| QA-SIZE-17 | The result is reproducible. | Engineering requirement | Two renders and SHA-256 hashes |
| QA-SIZE-18 | Renderer and environment are recorded. | Reproducibility requirement | QA execution metadata |
| QA-SIZE-19 | The result is limited to the tested Layout version. | Lifecycle discipline | QA Report header |
| QA-SIZE-20 | The result is not extended to other Slide Types. | Scope discipline | QA Report scope statement |

## 5. Measurement Rules

### 5.1 Dimension Accuracy

- Rendered width must equal source width.
- Rendered height must equal source height.
- Unit must equal the source unit or use a documented conversion.
- Undocumented rounding is forbidden.

### 5.2 Diagram Proportion

```text
Expected Ratio = source width / source height
Observed Ratio = diagram width / diagram height
```

Candidate tolerance:

```text
Absolute relative deviation ≤ 1%
```

The tolerance remains a candidate value until Checklist Testing.

### 5.3 Safe Margin

Every visible object must remain inside the safe margin defined by the applicable Glass Utility Visual Specification version.

### 5.4 Reproducibility

Two deterministic renders produced from the same source and environment configuration must have identical SHA-256 hashes.

When an authorized production renderer is intentionally stochastic, alternative tolerances must be defined before execution. This Draft does not define those tolerances.

## 6. Result Semantics

- PASS: All mandatory checks are supported by evidence.
- FAIL: Observable evidence contradicts a requirement.
- PARTIAL PASS: Part of the mandatory chain is supported, but required evidence is missing without a demonstrated contradiction.
- N/A: The check is explicitly inapplicable and the reason is recorded.
- Not Testable: The check cannot be executed or measured in the available environment.
- Not Demonstrated: Required evidence was not provided.

Not Demonstrated is a check result and is not an automatic FAIL.

## 7. Evidence Boundary

The Checklist:

- defines what must be checked;
- defines mandatory evidence;
- does not store a specific execution result.

A QA Report:

- records one execution;
- references a Checklist version;
- does not change the Checklist.

## 8. Explicit Exclusions

This Draft does not define:

- Product Passport data;
- product dimensions;
- Layout Composition;
- Glass Utility visual values;
- Production Rules;
- a mandatory renderer;
- checks for other Slide Types;
- Layout approval decisions.

## 9. Current Engineering Evidence

- First Size test: `../development/engineering/testing/glass-utility-v0.1/Size_Test_v0.1_QA.md` — FAIL preserved.
- Corrected Size retest: `../development/engineering/testing/glass-utility-v0.1/Size_Test_v0.1-R1_QA.md` — PASS.
- Authoritative source for `35 × 44 см`: Not Demonstrated.

The existing reports are execution evidence and are not this Checklist's approval evidence.

## 10. Known Limitations

- The candidate tolerance of 1% has not been tested as a Checklist rule.
- An authoritative source for the current 35 × 44 cm dimensions is not demonstrated.
- Glass Utility Visual Specification v0.1 remains in Testing.
- The Checklist has not been tested on an independent Size Layout.
- Candidate Size Layout is not recorded.
- This Draft is not an approved QA Reference.

## 11. Lifecycle State

- Draft Definition: Recorded.
- Testing Transition: Completed.
- Testing: Completed — PASS.
- Approved Transition: Completed.
- Approved: Yes.
- Mandatory Knowledge: Required for Size Layout QA.

## 12. Version History

| Version | Status | Change |
| --- | --- | --- |
| 0.1 | Draft | Initial non-binding Size-only QA Checklist definition. |
| 0.1 | Testing | Technical status transition authorized for execution of the Checklist Testing Plan; checks, tolerance and Scope unchanged. |
| 0.1 | Testing | Checklist Testing completed with PASS; Package A classified FAIL, Package B classified PARTIAL PASS, and all tolerance controls matched expected results. See `../development/engineering/testing/size-layout-qa-checklist-v0.1/Size_Layout_QA_Checklist_v0.1_Test_Report.md`. |
| 0.1 | Approved | Approved Transition completed for Size Layout QA only; checks, tolerance and Scope unchanged. |
