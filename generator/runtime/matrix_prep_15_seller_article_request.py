"""Fail-closed validation for the inactive 60-binding Stage-15 request."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json


VERSION = "1.0"
SCHEMA = "hmos.matrix-prep-15-seller-articles-request.v1"
STATUS = "AWAITING_USER_CONFIRMATION"
STAGE = "MATRIX_PREP_15"
PLAN_SCHEMA = "hmos.matrix-prep-15-seller-article-candidate-plan.v1"
PLAN_STATUS = "INACTIVE_AWAITING_USER_CONFIRMATION"
EXPECTED_ARTWORK_IDS = (
    "518",
    "510",
    "525",
    "512",
    "966",
    "1101",
    "2008",
    "1136",
    "396",
    "598",
)
EXPECTED_SIZES = (
    ("28×35", "28х35", "28x35", "VAR-0001"),
    ("35×44", "35х44", "35x44", "VAR-0002"),
    ("44×55", "44х55", "44x55", "VAR-0003"),
    ("55×70", "55х70", "55x70", "VAR-0004"),
    ("80×100", "80х100", "80x100", "VAR-0005"),
    ("100×120", "100х120", "100x120", "VAR-0006"),
)
EXPECTED_PRODUCTS = {
    "518": ("PROD-000007", "PASS-000007", 31),
    "510": ("PROD-000008", "PASS-000008", 37),
    "525": ("PROD-000009", "PASS-000009", 43),
    "512": ("PROD-000010", "PASS-000010", 49),
    "966": ("PROD-000011", "PASS-000011", 55),
    "1101": ("PROD-000012", "PASS-000012", 61),
    "2008": ("PROD-000013", "PASS-000013", 67),
    "1136": ("PROD-000014", "PASS-000014", 73),
    "396": ("PROD-000015", "PASS-000015", 79),
    "598": ("PROD-000016", "PASS-000016", 85),
}
EXPECTED_PURPOSE = (
    "Prepare the exact remaining ten-Artwork slide-06 seller-article display "
    "transaction without activating it."
)
EXPECTED_AUTHORITY = {
    "exact_values_revalidated_from_current_product_data_and_approved_registry": True,
    "user_activation_authority_present": False,
    "matrix_prep_15_execution_authority_present": False,
    "product_data_sha256": (
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
    ),
    "approved_registry_sha256": (
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
    ),
    "selected_matrix_sha256": (
        "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0"
    ),
    "readiness_audit_sha256": (
        "a0504f5fb9b228c4bd751ceadb6cf96a4ff56e78090e15015dca60ee4a3812ad"
    ),
}
EXPECTED_RULES = {
    "exact_existing_seller_articles_only": True,
    "exact_size_output_match_required": True,
    "preserve_cyrillic_x_in_seller_article": True,
    "no_normalization": True,
    "no_identifier_invention": True,
    "six_existing_artwork_1042_bindings_unchanged": True,
    "twenty_four_existing_profile_prep_5_bindings_unchanged": True,
}
EXPECTED_CONFIRMATION_TEXT = (
    "Разрешаю без рендера подключить точные 60 существующих артикулов продавца "
    "для шести размеров картин 518, 510, 525, 512, 966, 1101, 2008, 1136, "
    "396 и 598, сохранив действующие 30 привязок для КИ1048, КИ1042, "
    "КИ1047, КИ1050 и КИ1043. Каждый артикул использовать только для своего "
    "размера. Новые значения и идентификаторы не придумывать. Пиксели не "
    "читать; Preview, render, fast workers, мобильные файлы, WB, Release, "
    "публикацию и push не запускать."
)
EXPECTED_SCOPE = {
    "active_configuration_changed": False,
    "source_pixels_read": False,
    "decode_executed": False,
    "preview_executed": False,
    "render_executed": False,
    "fast_workers_executed": False,
    "mobile_files_created": False,
    "wb_action_executed": False,
    "release_executed": False,
    "publication_executed": False,
    "push_executed": False,
}


class MatrixPrep15SellerArticleRequestError(ValueError):
    def __init__(self) -> None:
        self.code = "MP15R001_SELLER_ARTICLE_REQUEST_INVALID"
        super().__init__(self.code)


def _error() -> MatrixPrep15SellerArticleRequestError:
    return MatrixPrep15SellerArticleRequestError()


def expected_bindings() -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for artwork_id in EXPECTED_ARTWORK_IDS:
        product_id, passport_id, first_sku = EXPECTED_PRODUCTS[artwork_id]
        for offset, (size, article_size, slug, variant_code) in enumerate(
            EXPECTED_SIZES
        ):
            seller_article = f"КИ{artwork_id}({article_size})"
            result.append(
                {
                    "artwork_id": artwork_id,
                    "product_id": product_id,
                    "passport_id": passport_id,
                    "sku_id": f"SKU-{first_sku + offset:06d}",
                    "variant_code": variant_code,
                    "output_id": f"06-{slug}",
                    "size": size,
                    "seller_article": seller_article,
                    "slide06_status": f"Артикул продавца: {seller_article}",
                }
            )
    return result


def validate_request(request: object) -> dict[str, object]:
    try:
        valid = (
            type(request) is dict
            and set(request) == {
                "schema",
                "version",
                "status",
                "date",
                "stage",
                "purpose",
                "artwork_ids",
                "binding_count",
                "bindings",
                "authority",
                "immutable_rules",
                "recommended_confirmation_text",
                "scope",
            }
            and request.get("schema") == SCHEMA
            and request.get("version") == VERSION
            and request.get("status") == STATUS
            and request.get("date") == "2026-08-23"
            and request.get("stage") == STAGE
            and request.get("purpose") == EXPECTED_PURPOSE
            and request.get("artwork_ids") == list(EXPECTED_ARTWORK_IDS)
            and request.get("binding_count") == 60
            and request.get("bindings") == expected_bindings()
            and request.get("authority") == EXPECTED_AUTHORITY
            and request.get("immutable_rules") == EXPECTED_RULES
            and request.get("recommended_confirmation_text")
            == EXPECTED_CONFIRMATION_TEXT
            and request.get("scope") == EXPECTED_SCOPE
        )
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return request


def _exact_product_variants(product: dict[str, object], artwork_id: str) -> bool:
    product_id, passport_id, _first_sku = EXPECTED_PRODUCTS[artwork_id]
    variants = product.get("size_variants")
    if (
        product.get("artwork_id") != artwork_id
        or product.get("product_id") != product_id
        or product.get("passport_id") != passport_id
        or type(variants) is not list
        or len(variants) != 6
    ):
        return False
    expected = [
        binding
        for binding in expected_bindings()
        if binding["artwork_id"] == artwork_id
    ]
    actual = [
        {
            "size": variant.get("size"),
            "seller_article": variant.get("seller_article"),
            "sku_id": variant.get("sku_id"),
            "variant_code": variant.get("variant_code"),
            "verified": variant.get("verified"),
        }
        for variant in variants
        if type(variant) is dict
    ]
    required = [
        {
            "size": binding["size"],
            "seller_article": binding["seller_article"],
            "sku_id": binding["sku_id"],
            "variant_code": binding["variant_code"],
            "verified": True,
        }
        for binding in expected
    ]
    return actual == required


def prepare_inactive_candidate(
    request: object,
    product: object,
) -> dict[str, object]:
    validated = validate_request(request)
    try:
        if type(product) is not dict:
            raise _error()
        artwork_id = product.get("artwork_id")
        if type(artwork_id) is not str or artwork_id not in EXPECTED_ARTWORK_IDS:
            raise _error()
        if not _exact_product_variants(product, artwork_id):
            raise _error()
        bindings = [
            deepcopy(binding)
            for binding in validated["bindings"]
            if binding["artwork_id"] == artwork_id
        ]
        payload: dict[str, object] = {
            "schema": PLAN_SCHEMA,
            "version": VERSION,
            "status": PLAN_STATUS,
            "stage": STAGE,
            "artwork_id": artwork_id,
            "bindings": bindings,
            "status_by_seller_article": {
                binding["seller_article"]: binding["slide06_status"]
                for binding in bindings
            },
            "active_configuration_changed": False,
            "execution_authority_present": False,
        }
        canonical = json.dumps(
            payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
        payload["commitment_sha256"] = hashlib.sha256(canonical).hexdigest()
        return payload
    except MatrixPrep15SellerArticleRequestError:
        raise
    except Exception:
        raise _error() from None
