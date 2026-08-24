# Decision: Prepare the exact KИ1042 marketplace-copy correction request

Date: 2026-08-22

Status: `ACCEPTED`

## Decision

The consumed current-R2 Preview proves that the artwork composition and layout
are technically clean, but slides `01`, `06` and `07` still contain stale or
unresolved copy. The exact preparation-only request is
`pipeline/artwork_1042_marketplace_copy_correction_request_v1.json`.
Its SHA-256 is
`7aec87b460e6b8ddeef8e12a07b1b8fbb123db06d1eaad32993feffa6839e858`.

Confirmed facts may now be separated from owner-review copy:

- the internal Registry name remains `Интерьерная картина КИ1042`; it is an
  internal product name, not finished Wildberries or infographic copy;
- the selected seller article is exactly `КИ1042(28х35)`; its WB article is
  not assigned and must not be invented;
- Approved Registry and production rules support the three baked slide-`07`
  statements: canvas with digital printing, canvas on a stretcher frame, and
  gallery wrap;
- the current R2 image visibly shows a stylized city street with tall
  buildings, cars, people and reflections on a wet road;
- no recovered SEO workbook contains an individual SEO Passport for KИ1042.

## Owner-review proposal

The request proposes, but does not approve or activate:

- slide `01`: title `Интерьерная картина`, subtitle `Городская улица`, and the
  four verified feature labels already supported by the Registry/rules;
- Wildberries name for the selected size:
  `Картина на стену Городская улица на холсте 28×35 см` (`51` characters);
- WB `Рисунок картины`: `города и страны`;
- slide `06`: replace the stale post-registration note with
  `Артикул продавца: КИ1042(28х35)`;
- slide `09`: retain only the neutral title `Подарок`.

## Approval boundary

The material facts and seller article no longer require fact discovery. The
plot wording, marketplace name, WB plot category, display of the seller article
on slide `06`, and neutral Gift positioning still require direct owner
approval before active configuration changes.

No active project, Registry, certificate, source, Preview output or execution
lock is changed by this preparation record. No Preview, render, fast worker,
WB action, Release, publication, network upload or push is authorized.
