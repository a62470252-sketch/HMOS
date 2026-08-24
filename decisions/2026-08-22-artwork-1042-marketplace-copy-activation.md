# Decision: activate the exact Artwork 1042 marketplace copy without render

Date: 2026-08-22

Status: `USER_CONFIRMED`

## Direct user authority

The user directly confirms the following exact copy for Artwork `1042`,
selected size `28×35`:

- Artwork title: `Городская улица`;
- Wildberries name: `Картина на стену Городская улица на холсте 28×35 см`;
- Wildberries `Рисунок картины`: `города и страны`;
- exact seller article shown on slide `06-28x35`:
  `Артикул продавца: КИ1042(28х35)`;
- neutral slide `09` title: `Подарок`.

The confirmed slide `01` title remains `Интерьерная картина`. Its four visible
feature labels may be activated only after the generator has revalidated the
exact Approved Registry Product/Passport/SKU chain and the already confirmed
production facts for the same Product:

- `Холст на подрамнике`;
- `Галерейная натяжка`;
- `Цифровая печать`;
- `Крепление в комплекте`.

## Narrow slide-06 supersession

This decision supersedes the seller-article display prohibition in
`decisions/2026-08-22-artwork-1042-slide-06-activation.md` only for the exact
selected output `06-28x35` and the exact seller article `КИ1042(28х35)`.

It does not authorize display or invention of a WB article, barcode, corporate
SKU ID, Variant Code, lifecycle state or any other identity. The other five
size outputs must not inherit the `28×35` seller-article line.

## Application boundary

The exact approval may be connected to the active generator and active project
configuration in a fail-closed no-render path. Changed candidate bytes,
decision bytes, Approved Registry bytes, Product/SKU identity, seller article,
size, feature facts or copy must fail validation.

No source pixel may be decoded or read for this operation. Preview, render,
fast workers, WB actions, Release, publication, network upload and push remain
prohibited. The changed configuration requires a later separately authorized
Preview and new manual visual review before it can close pilot visual QA.
