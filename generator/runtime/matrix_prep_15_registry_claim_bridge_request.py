"""Validate the inactive common-claim bridge request for 14 Artworks."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json


VERSION = "1.0"
SCHEMA = "hmos.matrix-prep-15-registry-claim-bridge-request.v1"
STATUS = "AWAITING_USER_CONFIRMATION"
STAGE = "MATRIX_PREP_15"
PLAN_SCHEMA = "hmos.matrix-prep-15-registry-claim-bridge-candidate.v1"
PLAN_STATUS = "INACTIVE_AWAITING_USER_CONFIRMATION"
REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_PRODUCTS = {
    "1048": ("PROD-000003", "PASS-000003", 7),
    "1047": ("PROD-000004", "PASS-000004", 13),
    "1050": ("PROD-000005", "PASS-000005", 19),
    "1043": ("PROD-000006", "PASS-000006", 25),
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
EXPECTED_SIZES = (
    ("28×35", "28х35", "28 × 35 см", "VAR-0001"),
    ("35×44", "35х44", "35 × 44 см", "VAR-0002"),
    ("44×55", "44х55", "44 × 55 см", "VAR-0003"),
    ("55×70", "55х70", "55 × 70 см", "VAR-0004"),
    ("80×100", "80х100", "80 × 100 см", "VAR-0005"),
    ("100×120", "100х120", "100 × 120 см", "VAR-0006"),
)
PACKAGE_CONTENTS = (
    "Картина на подрамнике; комплект для крепления; защитная упаковка"
)
EXPECTED_FACTS = {
    "brand": "BR-0001 — HOLSTORY",
    "category": "CAT-0002 — Картины",
    "material": "MAT-0001 — Холст синтетический",
    "material_detail": "полиэстер",
    "print_technique": "цифровая печать",
    "country_of_origin": "CTR-0001 — Россия",
    "package_contents": PACKAGE_CONTENTS,
    "gallery_wrap": True,
}
EXPECTED_VISIBLE_CLAIMS = {
    "canvas_feature": "Холст на подрамнике",
    "stretch_feature": "Галерейная натяжка",
    "print_feature": "Цифровая печать",
    "mounting_feature": "Крепление в комплекте",
}
EXPECTED_AUTHORITY = {
    "user_activation_authority_present": False,
    "matrix_prep_15_execution_authority_present": False,
    "approved_registry_sha256": REGISTRY_SHA256,
    "registry_create_result_sha256": (
        "a1afbc73f44893edb0fa0f7abe400d735de935913a0634fe31f350ff38ce8ae2"
    ),
    "registry_create_decision_sha256": (
        "ce4f463f38ed3a2f13a9e62e2f45c80b9d0a5a7db06c96cc7ee426cc9646e9a0"
    ),
    "common_geometry_decision_sha256": (
        "32c54cfa095d7c40343d708362ecc89fc8524cc308afd2f8256bbf0b3faab614"
    ),
    "remaining_14_preparation_sha256": (
        "85bb0f6b518d5023ff7b814bf382546658abf7a7a8cc604137100550946f15ec"
    ),
    "remaining_14_preparation_decision_sha256": (
        "51bfcc06a59964a6d58e832148cbbb1df45ecf6e7c364e479961703921ca972a"
    ),
}
EXPECTED_RULES = {
    "require_exact_current_registry_hash": True,
    "require_exact_product_passport_and_six_sku_chain": True,
    "require_verified_registry_rows": True,
    "require_identical_package_contents_in_passport_and_all_skus": True,
    "reject_changed_material_description_or_identity": True,
    "grant_no_individual_title_subject_seo_or_marketplace_copy": True,
    "grant_no_execution_capability": True,
}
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
EXPECTED_PURPOSE = (
    "Prepare a fail-closed no-render bridge from exact accepted common "
    "authorities and current Approved Registry rows to visible shared-slide "
    "claims for the remaining 14 artworks."
)
EXPECTED_CONFIRMATION_TEXT = (
    "Разрешаю без рендера исправить передачу уже подтверждённых общих "
    "характеристик из текущего Approved Registry на общие слайды для картин "
    "1048, 1047, 1050, 1043, 518, 510, 525, 512, 966, 1101, 2008, 1136, "
    "396 и 598. Использовать только подтверждённые значения: холст на "
    "подрамнике, галерейная натяжка, цифровая печать и крепление в комплекте. "
    "Индивидуальные названия, сюжеты, SEO и другие сведения не добавлять. "
    "Пиксели не читать; Preview, render, fast workers, мобильные файлы, WB, "
    "Release, публикацию и push не запускать."
)


class MatrixPrep15RegistryClaimBridgeRequestError(ValueError):
    def __init__(self) -> None:
        self.code = "MP15C001_REGISTRY_CLAIM_BRIDGE_REQUEST_INVALID"
        super().__init__(self.code)


def _error() -> MatrixPrep15RegistryClaimBridgeRequestError:
    return MatrixPrep15RegistryClaimBridgeRequestError()


def expected_registry_identities() -> list[dict[str, str]]:
    return [
        {
            "artwork_id": artwork_id,
            "product_id": product_id,
            "passport_id": passport_id,
            "first_sku_id": f"SKU-{first_sku:06d}",
        }
        for artwork_id, (product_id, passport_id, first_sku) in EXPECTED_PRODUCTS.items()
    ]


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
                "registry_identities",
                "exact_common_facts",
                "proposed_visible_claims",
                "authority",
                "fail_closed_rules",
                "recommended_confirmation_text",
                "scope",
            }
            and request.get("schema") == SCHEMA
            and request.get("version") == VERSION
            and request.get("status") == STATUS
            and request.get("date") == "2026-08-23"
            and request.get("stage") == STAGE
            and request.get("purpose") == EXPECTED_PURPOSE
            and request.get("artwork_ids") == list(EXPECTED_PRODUCTS)
            and request.get("registry_identities") == expected_registry_identities()
            and request.get("exact_common_facts") == EXPECTED_FACTS
            and request.get("proposed_visible_claims") == EXPECTED_VISIBLE_CLAIMS
            and request.get("authority") == EXPECTED_AUTHORITY
            and request.get("fail_closed_rules") == EXPECTED_RULES
            and request.get("recommended_confirmation_text")
            == EXPECTED_CONFIRMATION_TEXT
            and request.get("scope") == EXPECTED_SCOPE
        )
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return request


def _one_row(rows: object, key: str, value: str) -> dict[str, object]:
    selected = [
        row
        for row in rows
        if type(row) is dict and row.get(key) == value
    ] if type(rows) is list else []
    if len(selected) != 1:
        raise _error()
    return selected[0]


def _expected_description(artwork_id: str) -> str:
    return (
        f"Интерьерная картина КИ{artwork_id}. Выпускается в шести размерах: "
        "28 × 35, 35 × 44, 44 × 55, 55 × 70, 80 × 100 и 100 × 120 см."
    )


def _validate_registry_chain(
    product: dict[str, object],
    registry: dict[str, object],
    artwork_id: str,
) -> None:
    product_id, passport_id, first_sku = EXPECTED_PRODUCTS[artwork_id]
    if registry.get("_source") != [
        {
            "path": (
                "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
                "HMOS_Product_Master_Registry_v1.1.xlsx"
            ),
            "sha256": REGISTRY_SHA256,
        }
    ]:
        raise _error()
    if (
        product.get("artwork_id") != artwork_id
        or product.get("product_id") != product_id
        or product.get("passport_id") != passport_id
    ):
        raise _error()
    product_row = _one_row(registry.get("Products"), "Product ID", product_id)
    passport_row = _one_row(
        registry.get("Product Passports"), "Passport ID", passport_id
    )
    if not (
        product_row.get("Internal Name") == f"Интерьерная картина КИ{artwork_id}"
        and product_row.get("Verification State") == "PASS"
        and passport_row.get("Product ID") == product_id
        and passport_row.get("Internal Name")
        == f"Интерьерная картина КИ{artwork_id}"
        and passport_row.get("Brand") == EXPECTED_FACTS["brand"]
        and passport_row.get("Category") == EXPECTED_FACTS["category"]
        and passport_row.get("Material") == EXPECTED_FACTS["material"]
        and passport_row.get("Country of Origin")
        == EXPECTED_FACTS["country_of_origin"]
        and passport_row.get("Package Contents") == PACKAGE_CONTENTS
        and passport_row.get("Base Description")
        == _expected_description(artwork_id)
        and passport_row.get("Verification Result") == "PASS"
        and passport_row.get("Passport Status") == "Проверен"
    ):
        raise _error()

    variants = product.get("size_variants")
    if type(variants) is not list or len(variants) != 6:
        raise _error()
    for offset, (size, article_size, registry_size, variant_code) in enumerate(
        EXPECTED_SIZES
    ):
        seller_article = f"КИ{artwork_id}({article_size})"
        sku_id = f"SKU-{first_sku + offset:06d}"
        variant = variants[offset]
        sku_row = _one_row(registry.get("SKUs"), "SKU ID", sku_id)
        if not (
            type(variant) is dict
            and variant.get("size") == size
            and variant.get("seller_article") == seller_article
            and variant.get("sku_id") == sku_id
            and variant.get("variant_code") == variant_code
            and variant.get("verified") is True
            and sku_row.get("Product ID") == product_id
            and sku_row.get("Passport ID") == passport_id
            and sku_row.get("Engineering Alias") == seller_article
            and sku_row.get("Size") == registry_size
            and sku_row.get("Variant Code") == variant_code
            and sku_row.get("Package Contents") == PACKAGE_CONTENTS
            and sku_row.get("Verification State") == "PASS"
            and sku_row.get("SKU Status") == "Создан"
        ):
            raise _error()


def prepare_inactive_candidate(
    request: object,
    product: object,
    registry: object,
) -> dict[str, object]:
    validate_request(request)
    try:
        if type(product) is not dict or type(registry) is not dict:
            raise _error()
        artwork_id = product.get("artwork_id")
        if type(artwork_id) is not str or artwork_id not in EXPECTED_PRODUCTS:
            raise _error()
        _validate_registry_chain(product, registry, artwork_id)
        payload: dict[str, object] = {
            "schema": PLAN_SCHEMA,
            "version": VERSION,
            "status": PLAN_STATUS,
            "stage": STAGE,
            "artwork_id": artwork_id,
            "proposed_overlay": {
                "material": "Холст синтетический",
                "materials_verified": True,
                **deepcopy(EXPECTED_VISIBLE_CLAIMS),
                "canvas_feature_verified": True,
                "stretch_feature_verified": True,
                "print_feature_verified": True,
                "mounting_feature_verified": True,
                "material_claims_authorized": True,
            },
            "individual_copy_authorized": False,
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
    except MatrixPrep15RegistryClaimBridgeRequestError:
        raise
    except Exception:
        raise _error() from None
