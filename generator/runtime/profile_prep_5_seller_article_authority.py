"""Pure no-I/O authority for 24 exact PROFILE_PREP_5 slide-06 articles."""

from __future__ import annotations

import hashlib
import json


VERSION = "1.0"
SCHEMA = "hmos.profile-prep-5-seller-article-approval.v1"
STATUS = "USER_CONFIRMED"
STAGE = "PROFILE_PREP_5"
PLAN_SCHEMA = "hmos.profile-prep-5-seller-article-plan.v1"
PLAN_STATUS = "APPROVED_EXACT_SLIDE06_ARTICLES_NO_EXECUTION"
EXPECTED_ARTWORK_IDS = ("1048", "1047", "1050", "1043")
EXPECTED_DECISION_PATH = (
    "decisions/2026-08-23-profile-prep-5-controlled-execution.md"
)
EXPECTED_DECISION_SHA256 = (
    "74dddfcc51e87ec0136a21600ba03001b19bdc4f99952f285ce810a9e8897b1b"
)
EXPECTED_PRODUCT_DATA_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
EXPECTED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_PROFILE_PROJECTION_DIGEST = (
    "7e142f31ca65c3d6ef9c9123ff90bc976a48364e767739895607c5b040357319"
)
EXPECTED_SIZES = (
    ("28×35", "28x35"),
    ("35×44", "35x44"),
    ("44×55", "44x55"),
    ("55×70", "55x70"),
    ("80×100", "80x100"),
    ("100×120", "100x120"),
)
EXPECTED_PRODUCTS = {
    "1048": (
        "PROD-000003",
        "PASS-000003",
        (
            ("КИ1048(28х35)", "SKU-000007", "VAR-0001"),
            ("КИ1048(35х44)", "SKU-000008", "VAR-0002"),
            ("КИ1048(44х55)", "SKU-000009", "VAR-0003"),
            ("КИ1048(55х70)", "SKU-000010", "VAR-0004"),
            ("КИ1048(80х100)", "SKU-000011", "VAR-0005"),
            ("КИ1048(100х120)", "SKU-000012", "VAR-0006"),
        ),
    ),
    "1047": (
        "PROD-000004",
        "PASS-000004",
        (
            ("КИ1047(28х35)", "SKU-000013", "VAR-0001"),
            ("КИ1047(35х44)", "SKU-000014", "VAR-0002"),
            ("КИ1047(44х55)", "SKU-000015", "VAR-0003"),
            ("КИ1047(55х70)", "SKU-000016", "VAR-0004"),
            ("КИ1047(80х100)", "SKU-000017", "VAR-0005"),
            ("КИ1047(100х120)", "SKU-000018", "VAR-0006"),
        ),
    ),
    "1050": (
        "PROD-000005",
        "PASS-000005",
        (
            ("КИ1050(28х35)", "SKU-000019", "VAR-0001"),
            ("КИ1050(35х44)", "SKU-000020", "VAR-0002"),
            ("КИ1050(44х55)", "SKU-000021", "VAR-0003"),
            ("КИ1050(55х70)", "SKU-000022", "VAR-0004"),
            ("КИ1050(80х100)", "SKU-000023", "VAR-0005"),
            ("КИ1050(100х120)", "SKU-000024", "VAR-0006"),
        ),
    ),
    "1043": (
        "PROD-000006",
        "PASS-000006",
        (
            ("КИ1043(28х35)", "SKU-000025", "VAR-0001"),
            ("КИ1043(35х44)", "SKU-000026", "VAR-0002"),
            ("КИ1043(44х55)", "SKU-000027", "VAR-0003"),
            ("КИ1043(55х70)", "SKU-000028", "VAR-0004"),
            ("КИ1043(80х100)", "SKU-000029", "VAR-0005"),
            ("КИ1043(100х120)", "SKU-000030", "VAR-0006"),
        ),
    ),
}
EXPECTED_SCOPE = {
    "active_configuration_changed": True,
    "binding_count": 24,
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


class ProfilePrep5SellerArticleAuthorityError(ValueError):
    def __init__(self) -> None:
        self.code = "PP5A001_PROFILE_PREP_5_SELLER_ARTICLE_AUTHORITY_INVALID"
        super().__init__(self.code)


def _error() -> ProfilePrep5SellerArticleAuthorityError:
    return ProfilePrep5SellerArticleAuthorityError()


def _commitment(payload: dict[str, object]) -> str:
    content = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(content).hexdigest()


def _expected_bindings() -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for artwork_id in EXPECTED_ARTWORK_IDS:
        product_id, passport_id, variants = EXPECTED_PRODUCTS[artwork_id]
        for (size, slug), (seller_article, sku_id, variant_code) in zip(
            EXPECTED_SIZES,
            variants,
            strict=True,
        ):
            result.append(
                {
                    "artwork_id": artwork_id,
                    "product_id": product_id,
                    "passport_id": passport_id,
                    "sku_id": sku_id,
                    "variant_code": variant_code,
                    "output_id": f"06-{slug}",
                    "size": size,
                    "seller_article": seller_article,
                    "slide06_status": f"Артикул продавца: {seller_article}",
                }
            )
    return result


def _validate_approval(approval: object) -> dict[str, object]:
    try:
        if type(approval) is not dict or set(approval) != {
            "schema",
            "version",
            "status",
            "stage",
            "artwork_ids",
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
                "product_data_sha256",
                "approved_registry_sha256",
                "profile_projection_digest",
            }
            and authority.get("user_confirmed") is True
            and authority.get("decision_path") == EXPECTED_DECISION_PATH
            and authority.get("decision_sha256") == EXPECTED_DECISION_SHA256
            and authority.get("product_data_sha256")
            == EXPECTED_PRODUCT_DATA_SHA256
            and authority.get("approved_registry_sha256")
            == EXPECTED_REGISTRY_SHA256
            and authority.get("profile_projection_digest")
            == EXPECTED_PROFILE_PROJECTION_DIGEST
        )
        valid = (
            approval.get("schema") == SCHEMA
            and approval.get("version") == VERSION
            and approval.get("status") == STATUS
            and approval.get("stage") == STAGE
            and approval.get("artwork_ids") == list(EXPECTED_ARTWORK_IDS)
            and approval.get("bindings") == _expected_bindings()
            and approval.get("scope") == EXPECTED_SCOPE
            and valid_authority
        )
    except ProfilePrep5SellerArticleAuthorityError:
        raise
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return approval


def _validate_product(product: object, artwork_id: str) -> None:
    try:
        product_id, passport_id, expected_variants = EXPECTED_PRODUCTS[artwork_id]
        variants = product.get("size_variants") if type(product) is dict else None
        if (
            type(product) is not dict
            or product.get("artwork_id") != artwork_id
            or product.get("product_id") != product_id
            or product.get("passport_id") != passport_id
            or type(variants) is not list
            or len(variants) != 6
        ):
            raise _error()
        actual = tuple(
            (
                variant.get("size"),
                variant.get("seller_article"),
                variant.get("sku_id"),
                variant.get("variant_code"),
                variant.get("verified"),
            )
            for variant in variants
            if type(variant) is dict
        )
        expected = tuple(
            (size, seller_article, sku_id, variant_code, True)
            for (size, _slug), (seller_article, sku_id, variant_code) in zip(
                EXPECTED_SIZES,
                expected_variants,
                strict=True,
            )
        )
        if actual != expected:
            raise _error()
    except ProfilePrep5SellerArticleAuthorityError:
        raise
    except Exception:
        raise _error() from None


def _plan_payload(artwork_id: str) -> dict[str, object]:
    product_id, passport_id, _variants = EXPECTED_PRODUCTS[artwork_id]
    bindings = [
        binding
        for binding in _expected_bindings()
        if binding["artwork_id"] == artwork_id
    ]
    return {
        "schema": PLAN_SCHEMA,
        "version": VERSION,
        "status": PLAN_STATUS,
        "stage": STAGE,
        "artwork_id": artwork_id,
        "product_id": product_id,
        "passport_id": passport_id,
        "bindings": bindings,
        "status_by_seller_article": {
            binding["seller_article"]: binding["slide06_status"]
            for binding in bindings
        },
        "scope": dict(EXPECTED_SCOPE),
    }


def validate_profile_prep_5_seller_article_plan(
    plan: object,
) -> dict[str, object]:
    try:
        if type(plan) is not dict or set(plan) != {
            "schema",
            "version",
            "status",
            "stage",
            "artwork_id",
            "product_id",
            "passport_id",
            "bindings",
            "status_by_seller_article",
            "scope",
            "_commitment_sha256",
        }:
            raise _error()
        artwork_id = plan.get("artwork_id")
        if artwork_id not in EXPECTED_ARTWORK_IDS:
            raise _error()
        expected = _plan_payload(artwork_id)
        valid = (
            {key: plan.get(key) for key in expected} == expected
            and plan.get("_commitment_sha256") == _commitment(expected)
        )
    except ProfilePrep5SellerArticleAuthorityError:
        raise
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return plan


def prepare_profile_prep_5_seller_article_plan(
    approval: object,
    product: object,
) -> dict[str, object]:
    validated = _validate_approval(approval)
    artwork_id = product.get("artwork_id") if type(product) is dict else None
    if artwork_id not in validated["artwork_ids"]:
        raise _error()
    _validate_product(product, artwork_id)
    payload = _plan_payload(artwork_id)
    return validate_profile_prep_5_seller_article_plan(
        {**payload, "_commitment_sha256": _commitment(payload)}
    )


def validate_applied_profile_prep_5_seller_articles(product: object) -> None:
    try:
        if type(product) is not dict:
            raise _error()
        artwork_id = product.get("artwork_id")
        if artwork_id not in EXPECTED_ARTWORK_IDS:
            raise _error()
        _validate_product(product, artwork_id)
        plan = validate_profile_prep_5_seller_article_plan(
            product.get("profile_prep_5_seller_article_plan")
        )
        valid = (
            product.get("profile_prep_5_seller_articles_authorized") is True
            and product.get("slide06_status_by_seller_article")
            == plan["status_by_seller_article"]
        )
    except ProfilePrep5SellerArticleAuthorityError:
        raise
    except Exception:
        valid = False
    if not valid:
        raise _error()


def safe_profile_prep_5_seller_article_summary(
    plans: object,
) -> dict[str, object]:
    if type(plans) is not list or len(plans) != 4:
        raise _error()
    validated = [validate_profile_prep_5_seller_article_plan(plan) for plan in plans]
    if tuple(plan["artwork_id"] for plan in validated) != EXPECTED_ARTWORK_IDS:
        raise _error()
    return {
        "status": PLAN_STATUS,
        "stage": STAGE,
        "artwork_count": 4,
        "binding_count": 24,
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
