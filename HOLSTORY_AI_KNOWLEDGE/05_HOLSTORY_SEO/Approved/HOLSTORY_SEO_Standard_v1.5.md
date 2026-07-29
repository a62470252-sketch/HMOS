# HOLSTORY SEO Standard

Version: 1.5

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.16

Date: 2026-07-29

Baseline: HOLSTORY SEO Standard v1.3 and corrective revision v1.4

## 1. Revision precedence

Load SEO Standard v1.3, then v1.4, then v1.5. All non-conflicting rules remain
active. Where wording conflicts, v1.5 controls.

## 2. SEO-DEC-006 — no unvalidated weighted scoring

- Do not use the proposed `35/25/20/10/10` or `45/25/20/10` formulas as an
  Approved production rule.
- First exclude queries that are not factually relevant to the Seller SKU.
- Analyze remaining queries using dated frequency, position, impressions,
  clicks, CTR, carts, orders, conversion and seasonality without artificial
  fixed percentages.
- Do not treat metrics from different periods or sources as equivalent.
- Future weights require validation on accumulated HOLSTORY card performance
  and separate approval.

## 3. SEO-DEC-007 — Google Trends boundary

Google Trends is supplementary evidence for seasonality and external interest.
It never selects the primary Wildberries query alone. Actual product relevance
and current WB data take priority. Record source, region, period and check date
in the SEO Passport.

## 4. Official WB public-field requirements

Primary source:
`https://seller.wildberries.ru/instructions/ru/am/material/how-to-create-card`
(observed update 2026-07-28). Recheck before a major release or when WB changes
validation.

- Name is no longer than 60 characters including spaces; the limit is blocking.
- Put the most important factual product and subject words first.
- Do not use the Name for synonyms, repetitions, irrelevant words, evaluative
  claims, links, contacts, emoji or keyword stuffing; keep brand in its field.
- Use exact category fields and factual values; enter multiple values
  separately and do not duplicate values across fields.
- Do not use filler values such as `нет`, `не указано` or a dash.
- Description is concise, truthful and natural, not a tag/keyword list.
- Use one to five factual basic WB colors, preferably one primary; the previous
  exactly-five rule is cancelled.
- `Назначение` has no more than three factual values where present.
- `Комплектация` has no more than twelve separate received objects/quantities
  and contains no advertising claims or product properties.

Final universal and branch-specific Name formulas remain deferred.

## 5. Evidence package

- `outputs/019faa63-6c8d-7ce2-89b6-1a0df42da2af/HOLSTORY_SEO_Working_Package_v0.4_2026-07-29.xlsx`
- `outputs/019faa63-6c8d-7ce2-89b6-1a0df42da2af/HOLSTORY_SEO_CHAT_AUDIT_AND_ROADMAP_v1.0_2026-07-29.md`
- `RECOVERY_Проверить_доступ_к_чату/WB_FILTERS_RECOVERY_MASTER_2026-07-29.md`

These files are evidence and working data; they do not override Approved rules.

## Changelog

- Rejected unvalidated fixed query weights.
- Defined Google Trends as supplementary evidence only.
- Activated the approved official WB public-field rules.
- Corrected the working-package evidence reference to v0.4.
