"""Pure no-I/O authority for five Artwork-1042 size-slide article lines."""

from __future__ import annotations

import hashlib
import json


VERSION = "1.0"
SCHEMA = "hmos.size-slide-seller-article-approval.v1"
STATUS = "USER_CONFIRMED"
PLAN_SCHEMA = "hmos.size-slide-seller-article-plan.v1"
PLAN_STATUS = "APPROVED_SIZE_SLIDE_ARTICLES_NO_EXECUTION"
EXPECTED_ARTWORK_ID = "1042"
EXPECTED_DECISION_PATH = (
    "decisions/2026-08-23-artwork-1042-five-size-slide-seller-articles.md"
)
EXPECTED_DECISION_SHA256 = (
    "e5e3664e4c19f7ae04a38e6f22704c7615b86cbf1ff0adf95a603b3f2e3d25f5"
)
EXPECTED_REGISTRY_PATH = (
    "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
    "HMOS_Product_Master_Registry_v1.1.xlsx"
)
EXPECTED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_VARIANTS = (
    ("28×35", "КИ1042(28х35)"),
    ("35×44", "КИ1042(35х44)"),
    ("44×55", "КИ1042(44х55)"),
    ("55×70", "КИ1042(55х70)"),
    ("80×100", "КИ1042(80х100)"),
    ("100×120", "КИ1042(100х120)"),
)
EXPECTED_BINDINGS = (
    (
        "06-35x44",
        "35×44",
        "КИ1042(35х44)",
        "Артикул продавца: КИ1042(35х44)",
    ),
    (
        "06-44x55",
        "44×55",
        "КИ1042(44х55)",
        "Артикул продавца: КИ1042(44х55)",
    ),
    (
        "06-55x70",
        "55×70",
        "КИ1042(55х70)",
        "Артикул продавца: КИ1042(55х70)",
    ),
    (
        "06-80x100",
        "80×100",
        "КИ1042(80х100)",
        "Артикул продавца: КИ1042(80х100)",
    ),
    (
        "06-100x120",
        "100×120",
        "КИ1042(100х120)",
        "Артикул продавца: КИ1042(100х120)",
    ),
)
EXPECTED_EXISTING_STATUS = {
    "КИ1042(28х35)": "Артикул продавца: КИ1042(28х35)",
}
EXPECTED_STATUS_BY_ARTICLE = {
    seller_article: f"Артикул продавца: {seller_article}"
    for _, seller_article in EXPECTED_VARIANTS
}
EXPECTED_SCOPE = {
    "active_configuration_changed": True,
    "source_pixels_read": False,
    "decode_executed": False,
    "preview_executed": False,
    "render_executed": False,
    "fast_workers_executed": False,
    "wb_action_executed": False,
    "release_executed": False,
    "publication_executed": False,
    "push_executed": False,
}


class SizeSlideSellerArticleAuthorityError(ValueError):
    """One fixed-code failure for malformed or mismatched authority."""

    def __init__(self) -> None:
        self.code = "SSSA001_SIZE_SLIDE_SELLER_ARTICLE_AUTHORITY_INVALID"
        super().__init__(self.code)


def _error() -> SizeSlideSellerArticleAuthorityError:
    return SizeSlideSellerArticleAuthorityError()


def _binding_objects() -> list[dict[str, str]]:
    return [
        {
            "output_id": output_id,
            "size": size,
            "seller_article": seller_article,
            "slide06_status": slide06_status,
        }
        for output_id, size, seller_article, slide06_status in EXPECTED_BINDINGS
    ]


def _commitment(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def _validate_product_variants(product: object) -> None:
    if type(product) is not dict or product.get("artwork_id") != EXPECTED_ARTWORK_ID:
        raise _error()
    variants = product.get("size_variants")
    if type(variants) is not list or len(variants) != len(EXPECTED_VARIANTS):
        raise _error()
    actual: dict[str, str] = {}
    for variant in variants:
        if (
            type(variant) is not dict
            or variant.get("verified") is not True
            or type(variant.get("size")) is not str
            or type(variant.get("seller_article")) is not str
            or variant["size"] in actual
        ):
            raise _error()
        actual[variant["size"]] = variant["seller_article"]
    if actual != dict(EXPECTED_VARIANTS):
        raise _error()


def _plan_payload() -> dict[str, object]:
    return {
        "schema": PLAN_SCHEMA,
        "version": VERSION,
        "status": PLAN_STATUS,
        "artwork_id": EXPECTED_ARTWORK_ID,
        "bindings": _binding_objects(),
        "status_by_seller_article": dict(EXPECTED_STATUS_BY_ARTICLE),
        "scope": dict(EXPECTED_SCOPE),
    }


def validate_size_slide_seller_article_plan(plan: object) -> dict[str, object]:
    try:
        if type(plan) is not dict or set(plan) != {
            "schema",
            "version",
            "status",
            "artwork_id",
            "bindings",
            "status_by_seller_article",
            "scope",
            "_commitment_sha256",
        }:
            raise _error()
        expected = _plan_payload()
        valid = (
            {key: plan.get(key) for key in expected} == expected
            and plan.get("_commitment_sha256") == _commitment(expected)
        )
    except SizeSlideSellerArticleAuthorityError:
        raise
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return plan


def prepare_size_slide_seller_article_plan(
    approval: object,
    product: object,
    existing_status_by_seller_article: object,
) -> dict[str, object]:
    """Validate the exact five bindings against six verified Product variants."""

    try:
        if type(approval) is not dict or set(approval) != {
            "schema",
            "version",
            "status",
            "artwork_id",
            "bindings",
            "authority",
            "scope",
        }:
            raise _error()
        authority = approval.get("authority")
        valid_authority = (
            type(authority) is dict
            and set(authority) == {
                "user_confirmed",
                "decision_path",
                "decision_sha256",
                "approved_registry_path",
                "approved_registry_sha256",
            }
            and authority.get("user_confirmed") is True
            and authority.get("decision_path") == EXPECTED_DECISION_PATH
            and authority.get("decision_sha256") == EXPECTED_DECISION_SHA256
            and authority.get("approved_registry_path") == EXPECTED_REGISTRY_PATH
            and authority.get("approved_registry_sha256")
            == EXPECTED_REGISTRY_SHA256
        )
        if (
            approval.get("schema") != SCHEMA
            or approval.get("version") != VERSION
            or approval.get("status") != STATUS
            or approval.get("artwork_id") != EXPECTED_ARTWORK_ID
            or approval.get("bindings") != _binding_objects()
            or approval.get("scope") != EXPECTED_SCOPE
            or not valid_authority
            or existing_status_by_seller_article != EXPECTED_EXISTING_STATUS
        ):
            raise _error()
        _validate_product_variants(product)
        payload = _plan_payload()
        return validate_size_slide_seller_article_plan(
            {**payload, "_commitment_sha256": _commitment(payload)}
        )
    except SizeSlideSellerArticleAuthorityError:
        raise
    except Exception:
        raise _error() from None


def validate_applied_size_slide_seller_articles(product: object) -> None:
    """Recheck exact Product variants, plan, and all six status lines."""

    try:
        _validate_product_variants(product)
        if type(product) is not dict:
            raise _error()
        plan = validate_size_slide_seller_article_plan(
            product.get("size_slide_seller_article_plan")
        )
        valid = (
            product.get("size_slide_seller_articles_authorized") is True
            and product.get("slide06_status_by_seller_article")
            == plan.get("status_by_seller_article")
        )
    except SizeSlideSellerArticleAuthorityError:
        raise
    except Exception:
        valid = False
    if not valid:
        raise _error()


def safe_size_slide_seller_article_summary(plan: object) -> dict[str, object]:
    """Return a path-free, non-executable summary of the exact plan."""

    validated = validate_size_slide_seller_article_plan(plan)
    return {
        "status": validated["status"],
        "artwork_id": validated["artwork_id"],
        "new_binding_count": len(validated["bindings"]),
        "total_size_status_count": len(validated["status_by_seller_article"]),
        "active_configuration_changed": True,
        "source_pixels_read": False,
        "preview_executed": False,
        "render_executed": False,
        "fast_workers_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "publication_executed": False,
        "push_executed": False,
    }
