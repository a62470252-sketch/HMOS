# Hero Slide Type Definition — Recording / Knowledge Integration Planning

Document Type: Temporary Engineering Planning Record

Planning Date: `2026-07-14`

Planning Status: `Completed`

Engineering Object: `Approved Hero Slide Type Definition`

Recording Status: `Not Conducted`

Knowledge Integration Status: `Not Conducted`

## 1. Objective

Determine the minimum existing approved HOLSTORY artifact capable of containing the Approved Hero Slide Type Definition without changing architecture, creating an unnecessary document or granting downstream production authority.

## 2. Planning Question

Which existing approved artifact should contain the Approved `Hero` value and its responsibility definition so that the value can become available through the existing HOLSTORY knowledge model?

## 3. Current Approved Definition State

```text
Hero Slide Type Definition
Approved

Approved Transition
Completed

Knowledge Integration
Not Conducted
```

Approved Transition source:

- `Hero_Slide_Type_Approved_Transition_v0.1.md`;
- SHA-256 `A0845C66E7A66B21A1317E49DDAB9296FC315EDCB40C87C56C7275DDB01BA5F4`.

## 4. Existing Artifact Evaluation

### Candidate A — HOLSTORY Layout Library v1.1

Current artifact:

```text
knowledge/HOLSTORY_Layout_Library_v1.1.docx
```

Observed authority:

- Version: `1.1`.
- Status: `Approved`.
- Type: `HOLSTORY Knowledge Document`.
- Canonical Scope: `Layout Library`.
- Defines the HOLSTORY Layout Object Model.
- Contains approved HOLSTORY Layout definitions.
- Owns the required `Slide Type` field.
- Defines `Slide Type` as the specific approved slide type where a Layout may be used.
- Prohibits new Slide Type values without approval.

Fit evaluation:

- the object being recorded is an Approved value of the existing `Slide Type` field;
- the artifact already owns the field semantics and its fill rule;
- recording the value here creates no new architecture layer or document type;
- Layout definitions can reference the value without duplicating its meaning;
- the definition's explicit exclusions preserve Layout, Prompt and Media responsibilities.

Result: `Preferred Existing Artifact`.

### Candidate B — HOLSTORY Production Rules

Observed authority:

- owns production requirements and operational constraints;
- contains individual Production Rule lifecycles;
- may reference Hero behavior and responsibility boundaries.

Why less preferred:

- `Hero` is not a Production Rule;
- the object is a controlled value of the Layout Object Model field `Slide Type`;
- recording the complete value definition in Production Rules would move vocabulary ownership away from the canonical Layout Object Model;
- responsibility text could duplicate, rather than reference, existing Production Rules.

Result: `Not Preferred as Primary Recording Artifact`.

### Candidate C — HOLSTORY Project Start Prompt

Observed authority:

- provides project loading context and high-level operating constraints;
- points to the canonical Layout Library.

Why less preferred:

- it is not the owner of Layout Object Model vocabulary;
- adding the full definition would duplicate canonical knowledge;
- bootstrap context should reference canonical artifacts rather than contain detailed object definitions.

Result: `Not Preferred`.

### Candidate D — HOLSTORY AI Knowledge Index

Observed authority:

- controls knowledge inventory, loading and synchronization;
- does not own detailed semantic definitions.

Why less preferred:

- it can index a changed approved Library version but should not contain the full `Hero` definition;
- using it as the semantic source would mix inventory responsibility with Layout vocabulary responsibility.

Result: `Downstream Integration Control Only`.

### Candidate E — Engineering Transition / Retest Records

Observed authority:

- preserve evidence, decisions, hashes and lifecycle history;
- provide the current engineering-status authority before knowledge integration.

Why less preferred:

- temporary engineering records are evidence, not the permanent canonical knowledge location;
- Layout authors and production processes should not reconstruct an approved Slide Type from review history.

Result: `Evidence Source Only`.

### Candidate F — Product Master Registry or HMOS Product Documents

Why less preferred:

- Product, Product Passport and SKU artifacts own master product data;
- `Hero` is not a Product, Passport, SKU or product characteristic;
- recording it there would violate object responsibility boundaries.

Result: `Not Applicable`.

## 5. Preferred Existing Artifact

```text
Preferred Existing Artifact
HOLSTORY Layout Library

Current Approved Instance
knowledge/HOLSTORY_Layout_Library_v1.1.docx

Current Approved Instance SHA-256
BC432FF5CBE585F625533329BA18A3448DD4B6656249EE68FC219932744242DD

Selection Basis
Canonical owner of the Layout Object Model and its Slide Type field
```

## 6. Why the Previous Recording Block No Longer Applies

The first lifecycle record refused to record the Draft Hero definition in the Layout Library because the artifact had no per-value lifecycle status fields. A Draft or Testing value would therefore have appeared indistinguishable from approved knowledge.

Current state:

- the Hero Slide Type Definition has completed Approved Authorization Reconsideration;
- the Approved Transition has been completed;
- the definition now has status `Approved`;
- no Draft or Testing value would be inserted into the approved Library.

Therefore the original status-ambiguity reason is no longer present. This does not itself authorize recording.

## 7. Minimum Candidate Recording Form

The minimum semantic-preserving change to the existing Layout Library is:

1. retain the existing `Slide Type` field definition and fill rule;
2. add one compact `Approved Slide Type Values` subsection adjacent to the `Slide Type` field in the Layout Object Model;
3. add only the Approved value `Hero` with:
   - Purpose;
   - Required Outcomes;
   - Responsibility Boundary;
   - Explicit Exclusions;
   - Usage Constraint;
4. do not add or modify any Layout definition;
5. do not assign `Hero` to `TPL-0001` or `LAY-SIZE-001`;
6. do not duplicate complete Production Rule text;
7. do not include fixture, renderer or product-specific test data in the canonical definition;
8. preserve the exact meaning of the Approved Transition snapshot.

This is a candidate recording form only. No document edit or version assignment is performed by this planning result.

## 8. Version and Synchronization Boundary

Not determined by this planning procedure:

- final Layout Library version identifier;
- whether an editable source representation must first be established for v1.1;
- DOCX generation and visual-verification method;
- Knowledge Index version update;
- ChatGPT Project source replacement;
- recording date or changelog entry;
- Knowledge status transition.

These matters require separate authorized preparation and integration procedures.

## 9. Planning Result

```text
Recording / Knowledge Integration Planning
Completed

Preferred Existing Artifact
HOLSTORY Layout Library v1.1

Minimum Recording Form
Approved Slide Type Values subsection in the existing Layout Object Model

Layout Definitions
No Change

Recording
Not Authorized — Not Conducted

Knowledge Integration
Not Authorized — Not Conducted
```

## 10. Next Lifecycle Gate

```text
Hero Slide Type Recording Preparation Authorization
Ready — Not Conducted
```

The next procedure must answer only:

> Should preparation of a minimum semantic-preserving HOLSTORY Layout Library update candidate be authorized for the Approved Hero Slide Type Definition?

## 11. Explicit Boundaries

This planning result does not:

- modify `HOLSTORY_Layout_Library_v1.1.docx`;
- create a new permanent knowledge document;
- assign a new Library version;
- modify the Knowledge Index or Project Start Prompt;
- record `Hero` in canonical knowledge;
- approve, select or modify `TPL-0001`;
- approve the controlled fixture;
- create a Hero Prompt or Prompt Component;
- register Artwork as Media;
- authorize generation or publication;
- change architecture, Production Rules, HMOS or Product Registry objects.

## 12. Current State

```text
Hero Slide Type Definition
Approved

Preferred Existing Artifact
HOLSTORY Layout Library v1.1

Recording Preparation Authorization
Ready — Not Conducted

Recording
Not Conducted

Knowledge Integration
Not Conducted

Production / Publication Authority
Not Granted
```
