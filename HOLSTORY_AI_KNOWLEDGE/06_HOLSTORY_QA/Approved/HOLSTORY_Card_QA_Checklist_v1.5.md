# HOLSTORY Card QA Checklist

Version: 1.5

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.14

Date: 2026-07-29

Baseline: HOLSTORY Card QA Checklist v1.4

Authority: Approved SEO corrective companion checklist.

## Revision precedence

Load Card QA Checklist v1.4 first, then v1.5.

All non-conflicting v1.4 checks remain active. The former SEO section is
corrected by the checks below.

## SEO-QA-001 — field names

- The exact WB field name is `Повод`.
- `Праздники` is not used as a field name.
- Occasion values come from the internal controlled HOLSTORY list until
  value-by-value revalidation is complete.

## SEO-QA-002 — `Рисунок картины`

- Exactly one most accurate factual value is selected per Seller SKU.
- The value belongs to the 40-value union in SEO Standard v1.4.
- `цветы и растения` is used as one exact value.
- Separate `Цветы` and `Растения` values are absent.
- `динозавры`, `карты игральные`, `компьютерные игры` and `юмор` are permitted
  only when factually present.
- The field is available for the actual WB category.

## SEO-QA-003 — evidence status

- The dictionary is described as an internal controlled HOLSTORY evidence
  dictionary, not an immutable official WB closed list.
- Source, date, WB section and screenshot evidence are retained.
- A new value has WB evidence and explicit approval.
- Category-specific fields are not merged into one flat list.

## SEO-QA-004 — internal keyword block

- The SEO Passport contains primary, additional, low-frequency and prohibited
  queries.
- Available metrics, source, period, date and intended WB field are recorded.
- The keyword block is absent from public WB fields as a list.
- Name is not a keyword chain.
- Description is natural Russian text without comma-separated keywords,
  mechanical repetition or stuffing.
- Characteristics contain only factual values available for the category.

## SEO-QA-005 — analytics freshness

- Historical WB, MPSTATS and MarketGuru data is labelled with its original
  period.
- Historical external metrics are not presented as current.
- Regular monitoring uses official WB analytics.
- New cards have checkpoints at 7, 14 and 30 days, then monthly.
- MPSTATS or MarketGuru is requested only when access is available; monthly paid
  access is not a release requirement.
- An SEO change records the old value, new value, reason, source, period, date
  and later result.

## Release outcome

- **Pass:** all v1.4 checks and SEO-QA-001–SEO-QA-005 pass.
- **Revise:** a correctable SEO, evidence or freshness issue exists.
- **Blocked:** the product category, factual characteristic or required
  product data cannot be confirmed.

## Changelog

- Corrected `Праздники` to `Повод`.
- Added QA for the 40-value evidence dictionary.
- Added evidence and category-field checks.
- Made the keyword block strictly internal.
- Added historical/current analytics separation and WB-led monitoring.
