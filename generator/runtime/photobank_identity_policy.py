"""Pure full-key and search-priority policy for photobank Artwork sources."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Mapping

import data_authority


VERSION = "2.0"
STATUS = "FULL_SELLER_TYPE_FAMILY_NUMBER_IDENTITY_REQUIRED"

HISTORICAL_PRIMARY_PHOTOBANK_FOLDERS_V1 = (
    "ки по горизонтали",
    "КИ прямоуг. 1 - 1000",
    "КИ прямоуг. 1000 - 2000",
    "КИ прямоуг. 2000 - 3000",
    "КИ прямоуг. 3000-4000",
    "КИ прямоуг. 4000-5000 (1)",
)
HISTORICAL_EDITED_FALLBACK_FOLDER_V1 = "РЕДАКТИРОВАННЫЕ"
HISTORICAL_UNEDITED_FALLBACK_FOLDER_V1 = "НЕРЕДАКТИРОВАННЫЕ"

EDITED_PRIMARY_FOLDER = "РЕДАКТИРОВАННЫЕ"
UNEDITED_FALLBACK_FOLDER = "НЕРЕДАКТИРОВАННЫЕ"
ACTIVE_SEARCH_FOLDERS = (EDITED_PRIMARY_FOLDER, UNEDITED_FALLBACK_FOLDER)

FORMAT_FAMILY = {
    "VERTICAL": "RECT",
    "HORIZONTAL": "RECT",
    "SQUARE": "SQUARE",
}

IDENTITY_INVALID = "PIP001_IDENTITY_INVALID"
PRODUCT_INVALID = "PIP002_PRODUCT_INVALID"

_SELLER_ARTICLE = re.compile(
    r"^(?P<seller_type>[^0-9()|]+)(?P<artwork_number>[0-9]+)"
    r"\((?P<width>[1-9][0-9]*)х(?P<height>[1-9][0-9]*)\)$"
)


class PhotobankIdentityPolicyError(ValueError):
    """Fixed, value-free failure for one full photobank identity."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class CatalogArtworkIdentity:
    version: str
    status: str
    seller_type: str
    family: str
    artwork_number: str
    full_key: str
    format_code: str
    seller_articles: tuple[str, ...]


def _error(code: str) -> PhotobankIdentityPolicyError:
    return PhotobankIdentityPolicyError(code)


def _parse_seller_article(value: object) -> tuple[str, str, int, int]:
    if type(value) is not str or not value or value != value.strip():
        raise _error(IDENTITY_INVALID)
    match = _SELLER_ARTICLE.fullmatch(value)
    if match is None:
        raise _error(IDENTITY_INVALID)
    seller_type = match.group("seller_type")
    if (
        seller_type != seller_type.strip()
        or not seller_type.isprintable()
        or any(character.isspace() for character in seller_type)
    ):
        raise _error(IDENTITY_INVALID)
    return (
        seller_type,
        match.group("artwork_number"),
        int(match.group("width")),
        int(match.group("height")),
    )


def catalog_artwork_identity(
    product: Mapping[str, object],
    *,
    artwork_id: object,
) -> CatalogArtworkIdentity:
    """Bind seller type + shape family + number from six exact upload articles."""

    if type(artwork_id) is not str or not artwork_id or not artwork_id.isascii():
        raise _error(IDENTITY_INVALID)
    if not artwork_id.isdigit() or (len(artwork_id) > 1 and artwork_id[0] == "0"):
        raise _error(IDENTITY_INVALID)
    try:
        physical = data_authority.plan_physical_format(
            product,
            artwork_id=artwork_id,
        )
    except Exception:
        raise _error(PRODUCT_INVALID) from None
    family = FORMAT_FAMILY.get(physical.format_code)
    variants = product.get("size_variants")
    if family is None or type(variants) is not list or len(variants) != 6:
        raise _error(PRODUCT_INVALID)

    seller_type: str | None = None
    articles: list[str] = []
    for variant in variants:
        if type(variant) is not dict:
            raise _error(PRODUCT_INVALID)
        article = variant.get("seller_article")
        parsed_type, parsed_number, width, height = _parse_seller_article(article)
        if (
            parsed_number != artwork_id
            or variant.get("source_size") != f"{width}х{height}"
            or variant.get("width_cm") != width
            or variant.get("height_cm") != height
        ):
            raise _error(IDENTITY_INVALID)
        if seller_type is None:
            seller_type = parsed_type
        elif seller_type != parsed_type:
            raise _error(IDENTITY_INVALID)
        articles.append(article)

    if seller_type is None:
        raise _error(IDENTITY_INVALID)
    full_key = f"{seller_type}|{family}|{artwork_id}"
    return CatalogArtworkIdentity(
        version=VERSION,
        status=STATUS,
        seller_type=seller_type,
        family=family,
        artwork_number=artwork_id,
        full_key=full_key,
        format_code=physical.format_code,
        seller_articles=tuple(articles),
    )


def photobank_search_priority() -> tuple[tuple[str, ...], ...]:
    """Return the exact user-confirmed search tiers; no filesystem access."""

    return (
        (EDITED_PRIMARY_FOLDER,),
        (UNEDITED_FALLBACK_FOLDER,),
    )
