# HOLSTORY Project Continuity Manifest v1.14

Status: Active canonical control

Date: 2026-07-29

Baseline: HOLSTORY Project Continuity Manifest v1.13

Scope: Activation of user-approved SEO decisions SEO-DEC-001–SEO-DEC-005.

## 1. Purpose

This manifest:

- preserves every non-conflicting rule and loading instruction from v1.13;
- activates the corrective SEO, Production and Card QA revisions;
- keeps all replaced versions unchanged for traceability;
- does not approve unfinished exact SEO dictionaries or templates;
- records the completed recovery of WB filters and historical analytics.

Load Manifest v1.13 as the full baseline, then v1.14. Where they conflict,
v1.14 controls.

## 2. Active loading order

### 2.1 Production Rules

Load in order:

1. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.8.md`
2. `01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.9.md`

Version 1.8 remains the complete baseline. Version 1.9 is the active corrective
SEO revision.

### 2.2 Layout authority

Unchanged from Manifest v1.13:

- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.14.docx`
- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Category_Layout_Flowers_v1.1.docx`
- `02_LAYOUT_LIBRARY/Approved/HOLSTORY_Glass_Utility_Visual_Specification_v1.1.md`

### 2.3 Prompt authority

Unchanged from Manifest v1.13:

- `03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_Library_Standard_v1.4.md`
- applicable Approved Prompt Object;
- one selected Approved Collection Profile.

### 2.4 SEO authority

Load in order:

1. `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.3.md`
2. `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.4.md`

Version 1.3 remains the architectural baseline. Version 1.4 replaces all
conflicting legacy wording identified in its precedence section.

### 2.5 Card QA

Load in order:

1. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.4.md`
2. `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.5.md`

All checks must pass.

### 2.6 Size QA

Unchanged:

`06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.3.md`

### 2.7 Start Context and Product Data

Use the same cumulative Start Context and Product Data order defined by
Manifest v1.13. Only confirmed Product Data may be used.

## 3. Activated SEO decisions

### SEO-DEC-001

- Exact WB field name: `Повод`.
- `Праздники` is not used as a field name.
- Existing occasion values remain an internal controlled HOLSTORY list pending
  value-by-value revalidation.

### SEO-DEC-002

- Replace the legacy 37-value `Рисунок картины` list with the 40-value union in
  SEO Standard v1.4.
- Use one exact value `цветы и растения`.
- Add `динозавры`, `карты игральные`, `компьютерные игры`, `юмор`.
- Select exactly one most accurate factual value per Seller SKU.

### SEO-DEC-003

- Treat the union as an internal controlled HOLSTORY evidence dictionary.
- Do not call it an immutable official WB closed list.
- Retain source, date and screenshots.
- Verify the field for the actual category.

### SEO-DEC-004

- Keep the keyword block inside the SEO Passport.
- Do not upload it to WB as a list.
- Distribute only relevant natural semantics across Name, Characteristics and
  Description.

### SEO-DEC-005

- Preserve June–July 2026 WB, MPSTATS and MarketGuru analytics as dated
  historical baseline evidence.
- Use official WB analytics for regular checks at 7, 14 and 30 days, then
  monthly.
- Use MPSTATS and MarketGuru only when paid, trial or one-time access exists.
- Monthly external-service access is not required.

## 4. Confirmed evidence

### Historical analytics

- 30 official WB query rows for four product branches;
- MPSTATS and MarketGuru cross-checks;
- official WB current-assortment snapshot;
- preserved periods and source labels.

Primary files:

- `outputs/HOLSTORY_SEO_Research_20260728/HOLSTORY_WB_SEO_Research_v1.0_DRAFT.md`
- `outputs/019faa63-6c8d-7ce2-89b6-1a0df42da2af/HOLSTORY_SEO_Working_Package_v0.3_2026-07-29.xlsx`

### WB filters

- sections analysed: 22;
- screenshots: 201;
- unique screenshots: 199;
- confirmed global `Рисунок картины` union: 40 values.

Primary file:

`RECOVERY_Проверить_доступ_к_чату/WB_FILTERS_RECOVERY_MASTER_2026-07-29.md`

## 5. Resolved conflicts

The following conflicts from Manifest v1.13 are resolved:

- `Праздники` versus `Повод`;
- legacy 37 values versus evidence 40;
- separate `Цветы` / `Растения` versus `цветы и растения`;
- official immutable-list wording versus controlled evidence-dictionary wording;
- public keyword-list interpretation versus internal SEO Passport block;
- missing-frequency wording versus restored historical baseline;
- monthly paid-service requirement versus WB-led regular monitoring.

## 6. Controlled unfinished work

Still unfinished and not implicitly Approved:

- exact dictionaries for all four product branches;
- exact subject, style, room, recipient, occasion, color, mood, construction and
  completeness dictionaries;
- final Name and Description templates;
- proposed query-scoring formulas;
- completed SEO Passports for real Seller SKUs;
- monitoring results for newly published painting cards;
- exact Category Layouts already listed as pending in Manifest v1.13.

## 7. Decision and audit evidence

- `outputs/019faa63-6c8d-7ce2-89b6-1a0df42da2af/HOLSTORY_SEO_CHAT_AUDIT_AND_ROADMAP_v1.0_2026-07-29.md`
- `RECOVERY_Проверить_доступ_к_чату/extracted/messages.jsonl`
- `RECOVERY_Проверить_доступ_к_чату/extracted/user_assistant_turns.md`

## 8. Historical versions

Keep unchanged and exclude from default control where superseded:

- Project Continuity Manifest v1.13 and earlier;
- Production Rules v1.8 and earlier as standalone control;
- SEO Standard v1.3 and earlier as standalone control;
- Card QA Checklist v1.4 and earlier as standalone control.

The baseline files remain required dependencies of their corrective revisions.

## 9. Knowledge Index

Knowledge Index v1.9 points to this manifest and is active.

## 10. Changelog

- Activated Production Rules v1.9.
- Activated SEO Standard v1.4.
- Activated Card QA Checklist v1.5.
- Activated SEO-DEC-001–SEO-DEC-005.
- Preserved all non-SEO authorities from Manifest v1.13.
- Recorded completed WB-filter recovery and historical analytics.
