# Hero Slide Type Definition — Approved Authorization Reconsideration

Document Type: Temporary Engineering Authorization Record

Decision Date: `2026-07-14`

Engineering Object: `Hero Slide Type Definition`

Current Object Status: `Testing`

Procedure Status: `Completed`

Authorization Decision: `Authorized`

Approved Transition: `Authorized — Not Executed`

## 1. Authorization Question

Should authorization now be granted to transition the Hero Slide Type Definition from `Testing` to `Approved` after the recorded Reconsideration Trigger has been satisfied by the Renderer-Compatible Retest?

## 2. Evidence Sources

| Source | Role | SHA-256 |
|---|---|---|
| `development/engineering/Hero_Slide_Type_Lifecycle_Review.md` | Closed first review cycle, definition, first decision and trigger | `746697BDCB0D6A417F55B5506410113E98D4BFD787F1E7A0AD6152E9991689AA` |
| `TPL-0001_Hero_Retest_v0.1_QA.md` | New practical retest evidence | `79A3F05CE1B28A5EB7455909A72768BB758FFBE899395B800BC0AB2C44B78E4E` |
| `TPL-0001_Hero_Retest_Result_Evaluation_v0.1.md` | Reconsideration Trigger evaluation | `239BB0010430BB3E62070FA316BC1F69792E0B465FE95A3AF6833622E69EEE57` |
| `TPL-0001_Hero_Compatible_Fixture_v0.2.md` | Concrete controlled fixture | `AE1A031B38A3D84AD86F1851AB3F735DB60B1E665AFCE21599AF947E574AE33E` |
| `TPL-0001_Hero_Test_v0.1.html` | Unchanged deterministic implementation | `64301F7F850DB4D18F43EE7F05B697464F7B994329363C545F4A4D5FEE61081F` |
| Retest Render A | Exact independent output | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |
| Retest Render B | Exact independent output | `4B448AD240011F9E7E576E3E93506A18D5CE672D757B52C4A55FBB83935A330F` |

## 3. Preserved Prior Decision

```text
First Approved Authorization
Completed — Not Authorized

Decision Basis at That Time
Two Hero Required Outcomes were Not Demonstrated
```

The first decision remains historically correct and unchanged. This reconsideration is a new decision based on new independently traceable evidence that did not exist during the first review cycle.

## 4. Reconsideration Preconditions

| Precondition | Evidence | Result |
|---|---|---|
| Recorded Reconsideration Trigger exists | Closed lifecycle record states two explicit evidence conditions | PASS |
| New evidence is independently traceable | Fixture, HTML, Artwork, Product data, render pair and QA are separately identified and hashed | PASS |
| Artwork is the primary visual object | `HERO-T05` and `HERO-T13` PASS; observable hierarchy and area evidence | PASS |
| Artwork visual integrity is preserved | `HERO-T06` through `HERO-T11` PASS; exact aspect ratio, complete boundaries and prohibited transformations absent | PASS |
| Technical baseline is satisfied | Both PNG files are exactly `900 × 1200 px` | PASS |
| Deterministic reproduction is demonstrated | Render A and Render B are byte-identical | PASS |
| Identity preservation remains demonstrated | `TPL-0001` ID, Name, Category and Registry Status are unchanged | PASS |
| Responsibility boundary remains demonstrated | Slide Type, Layout, Hero Prompt and output-media responsibilities remain separate | PASS |
| Approved project artifacts remain unchanged | Retest and evaluation created only temporary engineering evidence | PASS |

## 5. Complete Hero Required Outcome Evidence

| Required Outcome | First Review | New Evidence | Current Evaluation Basis |
|---|---|---|---|
| Artwork is the primary visual object | Not Demonstrated | Renderer-Compatible Retest PASS | PASS |
| Artwork preserves its visual integrity | Not Demonstrated | Renderer-Compatible Retest PASS | PASS |
| Artwork remains visually legible | PASS | No contradiction; exact render remains visibly legible | PASS |
| Slide is suitable as the main or first visual representation | PASS | No contradiction; controlled first-card render produced | PASS |

All four Required Outcomes now have supporting evidence. The first review table remains unchanged; this table records the evidence basis available to the reconsideration decision.

## 6. Responsibility and Semantic Evaluation

The candidate definition remains limited to an existing `Slide Type` field value:

- `Hero` identifies the primary marketplace visual role;
- Layout owns Composition, Visual Hierarchy, Required Objects, Optional Objects, Forbidden Objects and compatible modules;
- Hero Prompt combines the selected Layout and approved inputs for generation;
- generated media is classified independently under the applicable HMOS image type;
- first-card generated media remains independently classifiable as `IMG-0001`;
- Hero does not become a Layout ID, Prompt object, Media type or compatible module.

No architecture change, new corporate entity or responsibility transfer is required.

## 7. Limiting Evidence and Consequence Evaluation

### Controlled Fixture Is Not Approved

The fixture is an instrument of falsifiable Testing, not the definition being approved. Its non-approved status prevents production selection of that fixture but does not invalidate the observable evidence it produced under a controlled, hashed and reproducible test.

Result: Does not block authorization of the Slide Type Definition; continues to block fixture production authority.

### TPL-0001 Is Not an Approved Hero Layout

The candidate definition explicitly does not select or approve a Layout. Approval of the field value can remain independent from the later selection, testing and approval of a concrete Hero Layout.

Result: Does not block authorization of the Slide Type Definition; continues to block production use of `TPL-0001` as an approved Hero Layout.

### Artwork Is Not Registered Approved Media

The source is a fixed controlled test input with verified hash and dimensions. The test validates Slide Type outcomes without assigning production Media authority.

Result: Does not block authorization of the Slide Type Definition; continues to block Media registration and publication.

### Hero Prompt Does Not Exist as an Approved Object

Hero Prompt is explicitly outside the Slide Type responsibility. Its absence prevents an approved production Prompt Package but is not missing evidence for the meaning or boundary of the Slide Type value.

Result: Does not block authorization of the Slide Type Definition; continues to block prompt-driven production.

### Cross-Renderer Equivalence Is Not Demonstrated

The definition does not require cross-renderer identity. The authorized test required deterministic evidence in one recorded renderer, and that condition passed.

Result: Does not block authorization within the tested environment; no cross-renderer claim is granted.

## 8. Decision

```text
Approved Authorization Reconsideration
Completed — Authorized
```

Authorization is granted to perform a separate Approved Transition of the Hero Slide Type Definition from `Testing` to `Approved`.

### Decision Rationale

- the recorded Reconsideration Trigger is satisfied;
- both previously missing Required Outcomes now have direct observable PASS evidence;
- all four Hero Required Outcomes are supported without contradiction;
- identity and responsibility boundaries remain intact;
- deterministic exact-size reproduction is demonstrated;
- remaining limitations belong to downstream Layout, Prompt, Media and publication lifecycles rather than to the Hero Slide Type Definition;
- no architecture or approved-artifact modification is required to authorize the status transition.

## 9. Authorized

- one separate technical Approved Transition for the Hero Slide Type Definition;
- preparation of a transition record that preserves the exact approved definition meaning;
- status change from `Testing` to `Approved` only after that separate transition is executed;
- subsequent independent planning of minimum recording or knowledge-integration placement after transition.

## 10. Not Authorized

- automatic status transition by this authorization decision;
- modification of the closed first lifecycle review record;
- alteration or expansion of the Hero Slide Type Definition;
- approval, selection or Layout Library recording of `TPL-0001`;
- approval of the controlled fixture;
- creation or approval of a Hero Prompt or Prompt Component;
- registration or approval of `525.jpeg` as Media;
- generation or publication authority;
- modification of the Layout Library, Production Rules, Product Registry, HMOS or other approved project artifact;
- automatic integration into mandatory project knowledge.

## 11. State After Decision

```text
First Approved Authorization
Completed — Not Authorized — Preserved

Renderer-Compatible Retest
Completed — PASS

Reconsideration Trigger
Satisfied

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
