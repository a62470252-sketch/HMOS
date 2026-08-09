from __future__ import annotations

from collections.abc import Iterable, Mapping


class DataAuthorityError(ValueError):
    """Raised when an input would weaken the accepted data-authority rules."""


REGISTRY_VARIANT_AUTHORITY_FIELDS = frozenset(
    {
        "available_sizes",
        "current_size_variant",
        "selected_size",
        "seller_article",
        "size",
        "size_article",
        "size_variants",
    }
)


def exact_seller_article(value: object) -> str | None:
    """Return a seller article without changing any identity code point.

    Leading and trailing whitespace, case, and the distinction between Cyrillic
    ``х``, Latin ``x``, and the multiplication sign are authoritative.  Empty
    values are absent; whitespace-only identities are rejected rather than
    silently converted into an empty or different identity.
    """

    if value is None:
        return None
    identity = value if isinstance(value, str) else str(value)
    if identity == "":
        return None
    if identity.isspace():
        raise DataAuthorityError("seller article cannot contain only whitespace")
    return identity


def first_exact_seller_article(
    row: Mapping[object, object], names: Iterable[str]
) -> str | None:
    """Read a seller article by header alias while preserving its exact value."""

    lookup = {str(key).strip().casefold(): value for key, value in row.items()}
    for name in names:
        key = str(name).casefold()
        if key not in lookup:
            continue
        identity = exact_seller_article(lookup[key])
        if identity is not None:
            return identity
    return None


def merge_exact_seller_article(existing: object, incoming: object) -> str | None:
    """Merge one same-size identity or fail on two distinct exact identities."""

    existing_identity = exact_seller_article(existing)
    incoming_identity = exact_seller_article(incoming)
    if (
        existing_identity is not None
        and incoming_identity is not None
        and existing_identity != incoming_identity
    ):
        raise DataAuthorityError(
            "same normalized size has conflicting exact seller-article identities"
        )
    return incoming_identity if incoming_identity is not None else existing_identity


def assert_registry_overlay_has_no_variant_authority(
    overlay: Mapping[str, object],
) -> None:
    """Keep the corporate Registry limited to linkage and verification facts."""

    if REGISTRY_VARIANT_AUTHORITY_FIELDS.intersection(overlay):
        raise DataAuthorityError(
            "corporate Registry cannot supply size or seller-article authority"
        )


def validate_product_catalog(value: object) -> dict:
    """Validate the minimum product-data shape before any runtime write."""

    if not isinstance(value, dict):
        raise DataAuthorityError("product data must contain one JSON object")
    default = value.get("default", {})
    artworks = value.get("artworks", {})
    if not isinstance(default, dict):
        raise DataAuthorityError("product data default must be a JSON object")
    if not isinstance(artworks, dict):
        raise DataAuthorityError("product data artworks must be a JSON object")
    records = [default]
    for record in artworks.values():
        if not isinstance(record, dict):
            raise DataAuthorityError("each product artwork must be a JSON object")
        records.append(record)
    for record in records:
        exact_seller_article(record.get("seller_article"))
        variants = record.get("size_variants", [])
        if not isinstance(variants, list):
            raise DataAuthorityError("product size_variants must be a JSON array")
        available_sizes = record.get("available_sizes", [])
        if not isinstance(available_sizes, list):
            raise DataAuthorityError("product available_sizes must be a JSON array")
        for variant in variants:
            if isinstance(variant, str):
                continue
            if not isinstance(variant, dict):
                raise DataAuthorityError(
                    "each product size variant must be a string or JSON object"
                )
            exact_seller_article(variant.get("seller_article"))
    return value
