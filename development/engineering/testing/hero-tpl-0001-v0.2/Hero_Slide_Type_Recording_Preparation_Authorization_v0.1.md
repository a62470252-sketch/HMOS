# Hero Slide Type Definition — Recording Preparation Authorization

Document Type: Temporary Engineering Authorization Record

Decision Date: `2026-07-14`

Engineering Object: `Approved Hero Slide Type Definition`

Target Artifact Candidate: `HOLSTORY Layout Library update candidate`

Procedure Status: `Completed`

Authorization Decision: `Authorized`

Candidate Preparation: `Authorized — Not Executed`

## 1. Authorization Question

Should preparation of a minimum semantic-preserving HOLSTORY Layout Library update candidate be authorized for the Approved Hero Slide Type Definition?

## 2. Evidence Considered

### Approved Definition

- Approved Transition record: `Hero_Slide_Type_Approved_Transition_v0.1.md`.
- Approved Transition record SHA-256: `A0845C66E7A66B21A1317E49DDAB9296FC315EDCB40C87C56C7275DDB01BA5F4`.
- Hero Slide Type Definition status: `Approved`.

### Recording Planning

- Planning record: `Hero_Slide_Type_Recording_Integration_Planning_v0.1.md`.
- Planning record SHA-256: `F2BAA51F72977FC37F44D3EA315148CD2E849CB40C05C334416F2FABEFB19047`.
- Preferred existing artifact: `HOLSTORY Layout Library v1.1`.
- Minimum form: one `Approved Slide Type Values` subsection adjacent to the `Slide Type` field.

### Current Approved Target Baseline

- Path: `knowledge/HOLSTORY_Layout_Library_v1.1.docx`.
- Version: `1.1`.
- Status: `Approved`.
- Canonical Scope: `Layout Library`.
- SHA-256: `BC432FF5CBE585F625533329BA18A3448DD4B6656249EE68FC219932744242DD`.

## 3. Decision Basis

- the Hero definition has completed its own engineering lifecycle through Approved;
- the Layout Library is the existing canonical owner of the Layout Object Model and `Slide Type` field;
- the previous Draft-recording ambiguity no longer applies because the value is Approved;
- an isolated candidate can test semantic fit and document structure without modifying current knowledge;
- no existing Layout definition needs to change;
- candidate preparation is reversible and creates no production or Knowledge authority;
- version assignment, testing, recording and integration can remain separate later decisions.

## 4. Decision

```text
Recording Preparation Authorization
Completed — Authorized
```

Preparation of one isolated non-binding Layout Library update candidate is authorized.

## 5. Authorized

- copy the exact current Approved `HOLSTORY_Layout_Library_v1.1.docx` into the existing temporary engineering testing area as a non-binding candidate;
- give the candidate an explicit non-operational identity that cannot be confused with the current Approved v1.1 artifact;
- mark candidate version assignment as pending rather than claiming a final version;
- retain the existing Library purpose, canonical scope and all Layout Object Model fields;
- retain every existing approved Layout definition without semantic or formatting change;
- insert one `Approved Slide Type Values` subsection adjacent to the existing `Slide Type` field;
- insert only the Approved `Hero` definition from the Approved Transition snapshot;
- preserve Purpose, Required Outcomes, Responsibility Boundary, Explicit Exclusions and Usage Constraint;
- prepare a semantic comparison against the current v1.1 baseline;
- render the complete candidate for visual verification;
- record candidate and rendered-evidence hashes.

## 6. Required Candidate Identity

The prepared file must not use the operational filename or claim to be an Approved Library version.

Preferred temporary identity:

```text
HOLSTORY_Layout_Library_Hero_Slide_Type_Candidate_vNext.docx
```

Required candidate header state:

```text
Version: Candidate — Not Assigned
Status: Prepared — Non-binding
Based On: Approved HOLSTORY Layout Library v1.1
```

This header is temporary engineering metadata and is not a new permanent document type or final version.

## 7. Candidate Content Boundary

The candidate may add only:

```text
Approved Slide Type Values

Hero
- Purpose
- Required Outcomes
- Responsibility Boundary
- Explicit Exclusions
- Usage Constraint
```

The candidate must not:

- add a Hero Layout definition;
- assign `Hero` to `TPL-0001`, `LAY-SIZE-001` or another Layout;
- change `LAY-SIZE-001`;
- copy fixture, renderer, Artwork, product or retest evidence into canonical content;
- create a Hero Prompt or Prompt Component;
- duplicate complete Production Rule text;
- alter Layout Object Model field responsibilities;
- change architecture or HMOS.

## 8. Not Authorized

- replacing or modifying `knowledge/HOLSTORY_Layout_Library_v1.1.docx`;
- assigning a final Layout Library version;
- approving the update candidate;
- conducting candidate Testing automatically;
- recording the candidate into `knowledge/`;
- modifying `HOLSTORY_AI_KNOWLEDGE_INDEX.xlsx`;
- changing Project Start Prompt or ChatGPT Project sources;
- integrating the candidate into mandatory Knowledge;
- approving or selecting `TPL-0001`;
- granting Media, Prompt, generation or publication authority;
- committing or pushing repository changes.

## 9. Completion Criteria for Candidate Preparation

Preparation is complete only if:

- the baseline v1.1 hash is reverified before copying;
- the candidate has an unmistakable non-binding header;
- the Approved Hero definition is inserted without semantic drift;
- all original Layout Object Model text and Layout definitions remain present;
- the only semantic addition is the Approved Hero Slide Type definition;
- the complete DOCX is rendered and visually inspected;
- no clipping, duplicated headings, broken lists or pagination defects are observed;
- source candidate and visual-evidence hashes are recorded;
- the operational v1.1 artifact hash remains unchanged.

## 10. State After Decision

```text
Recording Preparation Authorization
Completed — Authorized

Layout Library Update Candidate
Authorized for Preparation — Not Prepared

Current Approved Layout Library v1.1
Unchanged

Candidate Testing
Not Authorized

Recording
Not Authorized — Not Conducted

Knowledge Integration
Not Authorized — Not Conducted
```
