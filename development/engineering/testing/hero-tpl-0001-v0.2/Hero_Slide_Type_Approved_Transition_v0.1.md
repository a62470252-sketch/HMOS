# Hero Slide Type Definition — Approved Transition

Document Type: Temporary Engineering Status Transition Record

Transition Date: `2026-07-14`

Engineering Object: `Hero Slide Type Definition`

Transition Result: `Completed`

Previous Status: `Testing`

Current Status: `Approved`

Knowledge Integration Status: `Not Conducted`

## 1. Transition Authority

Authorization Source: `Hero_Slide_Type_Approved_Authorization_Reconsideration_v0.1.md`

Authorization Decision: `Completed — Authorized`

Authorization Source SHA-256: `165B6F8BFD196CA44418EA970145FCFE42E219AF39CB5DCE1522664539574A8E`

The authorization permits one separate status transition of the Hero Slide Type Definition from `Testing` to `Approved` without changing its meaning and without approving any downstream Layout, Prompt, Media or publication object.

## 2. Preconditions Verified

| Precondition | Result |
|---|---|
| First review cycle remains closed and preserved | PASS |
| First Approved Authorization `Not Authorized` remains preserved | PASS |
| Renderer-Compatible Retest completed | PASS |
| Retest Overall Result | PASS |
| Reconsideration Trigger satisfied | PASS |
| Approved Authorization Reconsideration completed | PASS |
| Approved Authorization Reconsideration decision | Authorized |
| Definition meaning unchanged | PASS |
| No approved downstream object must change during transition | PASS |

## 3. State Transition

```text
Hero Slide Type Definition
Testing

↓

Hero Slide Type Definition
Approved
```

The transition changes only the engineering lifecycle status of the definition.

## 4. Approved Definition Snapshot

### Slide Type Value

`Hero`

### Status

`Approved`

### Purpose

Identifies a slide whose production role is to provide the primary visual presentation of the product and Artwork for the marketplace card.

### Required Outcomes

- Artwork is the primary visual object.
- Artwork preserves its visual integrity.
- Artwork remains visually legible.
- The slide is suitable for use as the main or first visual representation of the product.

### Responsibility Boundary

- A Layout assigned to Slide Type `Hero` defines Composition, Visual Hierarchy, Required Objects, Optional Objects, Forbidden Objects and compatible modules.
- A Hero Prompt combines the selected Layout, approved Prompt Components, product data, Artwork and applicable Production Rules for generation.
- Generated media is classified independently under the applicable HMOS image type.
- When generated media is used as the first image of the marketplace card, its applicable HMOS image type is `IMG-0001 — Главное изображение`.

### Explicit Exclusions

`Hero`:

- is not a Layout ID;
- does not select a Layout;
- does not define Composition;
- does not contain prompt wording;
- is not a Prompt Component;
- is not a Hero Prompt;
- is not an HMOS image type;
- does not replace `IMG-0001`;
- does not define Camera, Lighting, Interior, Color or Typography parameters;
- does not authorize generation, publication or approval of downstream objects.

### Usage Constraint

The value `Hero` may be used only by a Layout definition that separately satisfies every required field of the HOLSTORY Layout Object Model.

### Knowledge Constraint

The definition has completed its engineering lifecycle through `Approved`. It is not yet integrated into the approved HOLSTORY knowledge-loading system and must not be treated as available mandatory project knowledge until a separate recording or knowledge-integration lifecycle is completed.

## 5. Semantic Preservation Check

| Definition Element | Testing Definition | Approved Snapshot | Result |
|---|---|---|---|
| Slide Type Value | Hero | Hero | PASS |
| Purpose | Primary visual presentation of product and Artwork | Unchanged | PASS |
| Four Required Outcomes | Four recorded outcomes | Unchanged | PASS |
| Layout responsibility | Composition and Layout Object Model fields | Unchanged | PASS |
| Hero Prompt responsibility | Combines selected Layout and approved inputs | Unchanged | PASS |
| Media responsibility | Independent HMOS image type; first image IMG-0001 | Unchanged | PASS |
| Explicit exclusions | No Layout, Composition, Prompt, Module or Media-type ownership | Unchanged | PASS |
| Usage constraint | Only a complete Layout definition may use the value | Unchanged | PASS |

Only lifecycle metadata changed from `Testing` to `Approved`. The phrase `does not authorize generation, publication or approval` is clarified as `does not authorize generation, publication or approval of downstream objects` so that the definition's own completed Approved transition does not create a self-contradiction; no downstream authority is added.

## 6. Evidence Basis

- Identity Preservation: PASS.
- Responsibility Boundary: PASS.
- Artwork is the primary visual object: PASS.
- Artwork visual integrity is preserved: PASS.
- Artwork remains visually legible: PASS.
- Suitability as the main or first visual representation: PASS.
- Exact `900 × 1200 px` output baseline: PASS.
- Deterministic independent render pair: PASS.
- Reconsideration Trigger: Satisfied.
- Approved Authorization Reconsideration: Authorized.

## 7. Transition Boundary

This transition does not:

- modify `development/engineering/Hero_Slide_Type_Lifecycle_Review.md`;
- rewrite its first Testing result or first Approved Authorization decision;
- approve, select or record `TPL-0001` as a Hero Layout;
- approve the controlled fixture;
- create or approve a Hero Prompt or Prompt Component;
- register or approve `525.jpeg` as Media;
- authorize marketplace generation or publication;
- modify the Layout Library, Production Rules, Product Registry, HMOS or other approved artifact;
- integrate the definition into mandatory project knowledge;
- establish cross-renderer equivalence.

## 8. Result

```text
Approved Transition
Completed

Hero Slide Type Definition
Approved

Knowledge Integration
Not Conducted

TPL-0001 Hero Layout Approval
Not Granted

Production / Publication Authority
Not Granted
```

## 9. Next Lifecycle Gate

```text
Hero Slide Type Recording / Knowledge Integration Planning
Ready — Not Conducted
```

The next procedure must determine the minimum existing approved artifact capable of containing the Approved definition without changing architecture or creating an unnecessary document. No recording target is selected by this transition.
