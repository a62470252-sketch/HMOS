from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType


class DataAuthorityError(ValueError):
    """Raised when an input would weaken the accepted data-authority rules."""


EXPECTED_BINDING_CONTRACT = MappingProxyType({
    "version": "1.0",
    "status": "ACCEPTED_MATRIX_BOUND",
    "matrix_sha256": "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0",
    "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
    "wb_identity_source": "WB_CABINET_EXPORT",
    "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
    "release_execution_allowed": False,
})

FORMAT_CONTRACT = MappingProxyType({
    "VERTICAL": ("vertical", "Portrait"),
    "SQUARE": ("square", "Square"),
    "HORIZONTAL": ("horizontal", "Landscape"),
})

BOUND_VARIANT_SOURCE = "AUTHORITATIVE_UPLOAD_EXCEL_AND_EXACT_WB_JOIN"


@dataclass(frozen=True)
class PhysicalFormatPlan:
    """Immutable, renderer-free physical-format authority for one artwork."""

    version: str
    status: str
    matrix_sha256: str
    artwork_id: str
    group_profile_id: str
    format_code: str
    scene_key: str
    orientation: str
    sizes_cm: tuple[tuple[int, int], ...]
    selected_size_cm: tuple[int, int]
    release_execution_allowed: bool


def unique_json_object(pairs: Iterable[tuple[str, object]]) -> dict[str, object]:
    """Build one JSON object while rejecting duplicate keys without echoing them."""

    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise DataAuthorityError("product data contains a duplicate JSON key")
        result[key] = value
    return result


def _bound_text(value: object, message: str) -> str:
    if not isinstance(value, str) or value == "" or value.isspace():
        raise DataAuthorityError(message)
    return value


def _bound_dimension(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise DataAuthorityError("bound physical dimensions must be positive integers")
    return value


def _geometric_format(width_cm: int, height_cm: int) -> str:
    if height_cm > width_cm:
        return "VERTICAL"
    if height_cm == width_cm:
        return "SQUARE"
    return "HORIZONTAL"


def validate_physical_format_plan(value: object) -> PhysicalFormatPlan:
    """Strictly validate a transported plan before comparison or consumption."""

    if type(value) is not PhysicalFormatPlan:
        raise DataAuthorityError("physical format plan is missing or invalid")
    plan = value
    if (
        type(plan.version) is not str
        or type(plan.status) is not str
        or type(plan.matrix_sha256) is not str
        or plan.version != EXPECTED_BINDING_CONTRACT["version"]
        or plan.status != EXPECTED_BINDING_CONTRACT["status"]
        or plan.matrix_sha256 != EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        or plan.release_execution_allowed is not False
    ):
        raise DataAuthorityError("physical format plan contract is invalid")
    if (
        type(plan.artwork_id) is not str
        or not plan.artwork_id
        or plan.artwork_id.isspace()
        or type(plan.group_profile_id) is not str
        or not plan.group_profile_id
        or plan.group_profile_id.isspace()
    ):
        raise DataAuthorityError("physical format plan identity is invalid")

    if type(plan.format_code) is not str:
        raise DataAuthorityError("physical format plan routing is invalid")
    format_contract = FORMAT_CONTRACT.get(plan.format_code)
    if format_contract is None:
        raise DataAuthorityError("physical format plan routing is invalid")
    expected_scene_key, expected_orientation = format_contract
    if (
        type(plan.scene_key) is not str
        or type(plan.orientation) is not str
        or plan.scene_key != expected_scene_key
        or plan.orientation != expected_orientation
    ):
        raise DataAuthorityError("physical format plan routing is invalid")

    if type(plan.sizes_cm) is not tuple or len(plan.sizes_cm) != 6:
        raise DataAuthorityError("physical format plan sizes are invalid")
    validated_sizes: list[tuple[int, int]] = []
    for size in plan.sizes_cm:
        if type(size) is not tuple or len(size) != 2:
            raise DataAuthorityError("physical format plan sizes are invalid")
        width_cm, height_cm = size
        if (
            type(width_cm) is not int
            or type(height_cm) is not int
            or width_cm <= 0
            or height_cm <= 0
            or _geometric_format(width_cm, height_cm) != plan.format_code
        ):
            raise DataAuthorityError("physical format plan sizes are invalid")
        validated_sizes.append((width_cm, height_cm))
    canonical_sizes = tuple(sorted(validated_sizes))
    if len(set(validated_sizes)) != 6 or tuple(validated_sizes) != canonical_sizes:
        raise DataAuthorityError("physical format plan sizes are invalid")

    selected = plan.selected_size_cm
    if type(selected) is not tuple or len(selected) != 2:
        raise DataAuthorityError("selected physical dimensions are invalid")
    selected_width_cm, selected_height_cm = selected
    if (
        type(selected_width_cm) is not int
        or type(selected_height_cm) is not int
        or selected_width_cm <= 0
        or selected_height_cm <= 0
        or (selected_width_cm, selected_height_cm) not in validated_sizes
        or _geometric_format(selected_width_cm, selected_height_cm)
        != plan.format_code
    ):
        raise DataAuthorityError("selected physical dimensions are invalid")
    return plan


def plan_physical_format(
    product: Mapping[str, object],
    *,
    artwork_id: object,
) -> PhysicalFormatPlan:
    """Validate one accepted binding and return its no-write format plan.

    The function intentionally accepts no path, environment, project override,
    image, or aspect-ratio input. Source-image geometry therefore cannot become
    product-format authority through this interface.
    """

    if not isinstance(product, Mapping) or not product:
        raise DataAuthorityError("bound artwork product must be a non-empty object")
    if not isinstance(artwork_id, str) or product.get("artwork_id") != artwork_id:
        raise DataAuthorityError("bound artwork identity does not match its catalog key")

    contract = product.get("binding_contract")
    if (
        not isinstance(contract, Mapping)
        or dict(contract) != EXPECTED_BINDING_CONTRACT
        or contract.get("release_execution_allowed") is not False
    ):
        raise DataAuthorityError("product binding contract is missing or invalid")
    if product.get("binding_verified") is not True:
        raise DataAuthorityError("product binding is not verified")

    group_profile_id = _bound_text(
        product.get("group_profile_id"),
        "product binding has no exact group profile identity",
    )
    format_code = product.get("artwork_format")
    if not isinstance(format_code, str) or format_code not in FORMAT_CONTRACT:
        raise DataAuthorityError("product binding has no accepted exact format")
    if product.get("format") != format_code:
        raise DataAuthorityError("product format aliases do not match exactly")
    scene_key, expected_orientation = FORMAT_CONTRACT[format_code]
    if product.get("orientation") != expected_orientation:
        raise DataAuthorityError("product orientation conflicts with its exact format")
    if product.get("release_execution_allowed") is not False:
        raise DataAuthorityError("bound product must remain release-blocked")

    variants = product.get("size_variants")
    if not isinstance(variants, list) or len(variants) != 6:
        raise DataAuthorityError("product binding must contain exactly six size variants")

    dimensions: list[tuple[int, int]] = []
    size_identities: set[str] = set()
    seller_identities: set[str] = set()
    variants_by_size: dict[str, Mapping[str, object]] = {}
    for variant in variants:
        if not isinstance(variant, Mapping):
            raise DataAuthorityError("each bound size variant must be an object")
        width_cm = _bound_dimension(variant.get("width_cm"))
        height_cm = _bound_dimension(variant.get("height_cm"))
        size_identity = f"{width_cm}\u00d7{height_cm}"
        source_size = f"{width_cm}\u0445{height_cm}"
        if variant.get("size") != size_identity:
            raise DataAuthorityError("bound size identity is not canonical")
        if variant.get("source_size") != source_size:
            raise DataAuthorityError("bound source-size identity is not exact")
        if variant.get("format") != format_code:
            raise DataAuthorityError("bound size format conflicts with the product format")
        if _geometric_format(width_cm, height_cm) != format_code:
            raise DataAuthorityError("bound dimensions conflict with the product format")
        if variant.get("source") != BOUND_VARIANT_SOURCE:
            raise DataAuthorityError("bound size variant has invalid source authority")
        if variant.get("verified") is not True:
            raise DataAuthorityError("bound size variant is not verified")
        if variant.get("release_allowed") is not False:
            raise DataAuthorityError("bound size variant must remain release-blocked")

        seller_article = _bound_text(
            variant.get("seller_article"),
            "bound size variant has no exact seller identity",
        )
        if size_identity in size_identities:
            raise DataAuthorityError("product binding contains a duplicate physical size")
        if seller_article in seller_identities:
            raise DataAuthorityError("product binding contains a duplicate seller identity")

        wb_article = variant.get("wb_article")
        barcode = variant.get("barcode")
        if (wb_article is None) != (barcode is None):
            raise DataAuthorityError("WB article and barcode must be assigned as one pair")
        if wb_article is not None:
            _bound_text(wb_article, "assigned WB identity must be a non-empty string")
            _bound_text(barcode, "assigned barcode must be a non-empty string")

        dimensions.append((width_cm, height_cm))
        size_identities.add(size_identity)
        seller_identities.add(seller_article)
        variants_by_size[size_identity] = variant

    expected_available_sizes = [
        f"{width_cm}\u00d7{height_cm}" for width_cm, height_cm in dimensions
    ]
    if product.get("available_sizes") != expected_available_sizes:
        raise DataAuthorityError(
            "available physical sizes conflict with the exact bound variants"
        )
    selected_size = product.get("selected_size")
    if not isinstance(selected_size, str) or selected_size not in variants_by_size:
        raise DataAuthorityError("selected physical size has no exact bound variant")
    selected_seller = _bound_text(
        product.get("seller_article"),
        "selected product has no exact seller identity",
    )
    if variants_by_size[selected_size].get("seller_article") != selected_seller:
        raise DataAuthorityError("selected seller identity conflicts with selected size")

    selected_variant = variants_by_size[selected_size]
    if (
        product.get("wb_article") != selected_variant.get("wb_article")
        or product.get("barcode") != selected_variant.get("barcode")
    ):
        raise DataAuthorityError(
            "selected WB identity pair conflicts with the selected size"
        )
    selected_dimensions = (
        int(selected_variant["width_cm"]),
        int(selected_variant["height_cm"]),
    )
    return validate_physical_format_plan(
        PhysicalFormatPlan(
            version=str(contract["version"]),
            status=str(contract["status"]),
            matrix_sha256=str(contract["matrix_sha256"]),
            artwork_id=artwork_id,
            group_profile_id=group_profile_id,
            format_code=format_code,
            scene_key=scene_key,
            orientation=expected_orientation,
            sizes_cm=tuple(sorted(dimensions)),
            selected_size_cm=selected_dimensions,
            release_execution_allowed=False,
        )
    )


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
PROTECTED_REGISTRY_FACT_FIELDS = frozenset(
    {
        "materials_verified",
        "material_claims_authorized",
        "canvas_feature",
        "canvas_feature_verified",
        "stretch_feature",
        "stretch_feature_verified",
        "print_feature",
        "print_feature_verified",
        "package_contents",
        "package_contents_authorized",
        "package_contents_verified",
        "mounting_feature",
        "mounting_feature_verified",
        "registry_sync",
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
    for artwork_id, record in artworks.items():
        if not isinstance(record, dict):
            raise DataAuthorityError("each product artwork must be a JSON object")
        plan_physical_format(record, artwork_id=artwork_id)
        records.append(record)
    for record in records:
        if PROTECTED_REGISTRY_FACT_FIELDS.intersection(record):
            raise DataAuthorityError(
                "product catalog cannot supply protected registry facts"
            )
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
