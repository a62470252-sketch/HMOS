# HOLSTORY Production Rules v1.9

Status: Approved

Active: Yes, when selected by Project Continuity Manifest v1.14

Date: 2026-07-29

Baseline: HOLSTORY Production Rules v1.8

Authority: Approved corrective companion revision for SEO-DEC-001–SEO-DEC-005.

## PR-40-004 — SEO evidence and analytics lifecycle

### Revision precedence

Load Production Rules v1.8 first, then v1.9.

All non-conflicting v1.8 rules remain active. PR-40-004 replaces conflicting
wording in PR-40-001 and PR-40-003 concerning:

- `Праздники`;
- the legacy `Рисунок картины` list;
- official/closed-list status;
- public delivery of a keyword list;
- frequency availability and external-service monitoring.

### Exact occasion field

- Use `Повод` as the exact WB field name.
- Do not use `Праздники` as a field name.
- Existing occasion values remain an internal controlled HOLSTORY list pending
  separate value-by-value verification.

### `Рисунок картины`

- Use the 40-value union defined in SEO Standard v1.4.
- `Цветы` and `Растения` are replaced by one exact value:
  `цветы и растения`.
- Add confirmed values `динозавры`, `карты игральные`,
  `компьютерные игры` and `юмор`.
- Select exactly one most accurate factual value for one Seller SKU.
- Absence in one WB section does not remove a value from the global evidence
  union.

### Dictionary status

- The union is an internal controlled evidence dictionary of HOLSTORY.
- Do not call it an immutable official WB closed list.
- Preserve source, date and screenshot evidence.
- Verify field availability for the actual WB category.
- Add new values only after WB evidence and user approval.
- Never merge category-specific fields into one flat dictionary.

### Internal keyword block

- Keep primary, additional, low-frequency and prohibited queries inside the
  SEO Passport.
- Keep source, period, date, metrics and intended WB field.
- Do not upload the block to Wildberries as a list.
- Name, Characteristics and Description remain separate.
- Public text must be natural, relevant and free of keyword stuffing.

### Analytics lifecycle

- Historical WB, MPSTATS and MarketGuru values from June–July 2026 remain dated
  baseline evidence.
- Official WB seller analytics is the regular monitoring source.
- Check new cards at 7, 14 and 30 days, then monthly using WB data.
- MPSTATS and MarketGuru are used only when a paid subscription, trial or
  one-time export is available.
- External services are not mandatory monthly.
- Historical external metrics do not automatically change SEO.

### QA

Before release verify:

1. the field is named `Повод`;
2. `Рисунок картины` uses one exact value from the 40-value evidence union;
3. the value is factual for the Artwork and available for the category;
4. source and date are retained;
5. the internal keyword block is not pasted into public WB fields;
6. historical and current metrics are not mixed;
7. the monitoring schedule relies on official WB analytics;
8. no unavailable paid-service export is treated as mandatory.

## Controlled unfinished work

Exact dictionaries and final templates for all four product branches remain
unfinished controlled work. This revision does not approve the proposed query
scoring formulas.

## Changelog

- Added PR-40-004.
- Activated SEO-DEC-001–SEO-DEC-005.
- Preserved Production Rules v1.8 as the complete baseline.
