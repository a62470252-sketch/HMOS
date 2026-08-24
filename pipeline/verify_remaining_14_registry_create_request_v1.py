"""Verify the exact no-reservation Registry Create request for 14 Artworks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_unregistered_14_registry_preparation_v1 as preparation_verifier


ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json"
PREPARATION = ROOT / "pipeline" / "unregistered_14_registry_preparation_v1.json"
MATRIX = ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json"
# Historical prewrite bytes retained by the completed atomic transaction.
REGISTRY = (
    ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "registry_create_remaining_14"
    / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx"
)
DEFINITION = (
    ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md"
)
READINESS = ROOT / "pipeline" / "controlled_1_5_15_readiness_v9.json"
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v8.json"

CREATE_ORDER = (
    "1048", "1047", "1050", "1043", "518", "510", "525", "512",
    "966", "1101", "2008", "1136", "396", "598",
)
STAGE_5_ORDER = CREATE_ORDER[:4]
LATER_ORDER = CREATE_ORDER[4:]
SIZES = ("28х35", "35х44", "44х55", "55х70", "80х100", "100х120")
VARIANTS = tuple(f"VAR-{index:04d}" for index in range(1, 7))
EXPECTED_HASHES = {
    PREPARATION: "85bb0f6b518d5023ff7b814bf382546658abf7a7a8cc604137100550946f15ec",
    MATRIX: "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0",
    REGISTRY: "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
    DEFINITION: "459672a9b8585cf5b5ce40415be078316536ce5d3d4f204d973e95ed5e5417cc",
    READINESS: "c4cc1724a6090cca52272eae20fd965d7011efdaf8e0d0c7055b2bd8c6d54fb7",
    AUDIT: "99721f017bfca01e1b156c34868f014562e8fbcd4fd74c83cfc6034c709f584e",
}
EVIDENCE = {
    "remaining_14_preparation": (
        "pipeline/unregistered_14_registry_preparation_v1.json",
        EXPECTED_HASHES[PREPARATION],
    ),
    "accepted_matrix": (
        "pipeline/selected_15_format_size_wb_matrix_v1.0.json",
        EXPECTED_HASHES[MATRIX],
    ),
    "approved_registry": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx",
        EXPECTED_HASHES[REGISTRY],
    ),
    "registration_definition": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md",
        EXPECTED_HASHES[DEFINITION],
    ),
    "current_readiness": (
        "pipeline/controlled_1_5_15_readiness_v9.json",
        EXPECTED_HASHES[READINESS],
    ),
    "current_completion_audit": (
        "pipeline/hmos_mass_generator_completion_audit_v8.json",
        EXPECTED_HASHES[AUDIT],
    ),
}
COMMON_FIELDS = {
    "brand": "BR-0001 — HOLSTORY",
    "category": "CAT-0002 — Картины",
    "internal_name_pattern": "Интерьерная картина КИ<Artwork Number>",
    "base_description_pattern": (
        "Интерьерная картина КИ<Artwork Number>. Выпускается в шести размерах: "
        "28 × 35, 35 × 44, 44 × 55, 55 × 70, 80 × 100 и 100 × 120 см."
    ),
    "material": "MAT-0001 — Холст синтетический",
    "canvas_material_detail": "полиэстер",
    "print_technique": "цифровая печать",
    "country_of_origin": "CTR-0001 — Россия",
    "package_contents": (
        "Картина на подрамнике; комплект для крепления; защитная упаковка"
    ),
}
RECOMMENDED_CONFIRMATION = (
    "Подтверждаю для перечисленных 14 картин BR-0001 — HOLSTORY, CAT-0002 — "
    "Картины, внутреннее имя «Интерьерная картина КИ<номер>», указанное общее "
    "описание, MAT-0001 — Холст синтетический (полиэстер), цифровую печать, "
    "CTR-0001 — Россия и комплектацию «Картина на подрамнике; комплект для "
    "крепления; защитная упаковка». Collection пока оставить пустой. Разрешаю "
    "после повторной проверки реестра выполнить официальный Registry Create: "
    "14 Product, 14 Passport, 84 SKU и 84 VAR по указанному порядку; существующие "
    "WB-артикулы и штрихкоды сохранить, отсутствующие не придумывать. Preview, "
    "render, fast workers, WB, Release, публикацию и push не запускать."
)
SCOPE_KEYS = {
    "approved_registry_changed",
    "identifiers_reserved",
    "identifiers_allocated",
    "variant_codes_allocated",
    "source_pixels_read",
    "decode_executed",
    "preview_executed",
    "render_executed",
    "fast_workers_executed",
    "wb_action_executed",
    "release_executed",
    "publication_executed",
    "push_executed",
}


class RequestError(ValueError):
    def __init__(self) -> None:
        self.code = "R14C001_REQUEST_INVALID"
        super().__init__(self.code)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise RequestError()
        result[key] = value
    return result


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique,
        )
    except RequestError:
        raise
    except Exception:
        raise RequestError() from None
    if type(value) is not dict:
        raise RequestError()
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise RequestError() from None
    return digest.hexdigest()


def _require(condition: object) -> None:
    if condition is not True:
        raise RequestError()


def verify_request(request_path: Path = REQUEST) -> dict[str, object]:
    """Verify exact candidates and authority boundaries without any mutation."""

    try:
        preparation_verifier.verify_preparation()
    except Exception:
        raise RequestError() from None
    for path, expected in EXPECTED_HASHES.items():
        _require(_sha256(path) == expected)

    request = _load(request_path)
    matrix = _load(MATRIX)
    _require(request.get("schema") == "hmos.remaining-14-registry-create-request.v1")
    _require(request.get("status") == "AWAITING_USER_CONFIRMATION_NO_RESERVATION_NO_WRITE")
    _require(request.get("date") == "2026-08-23")

    evidence = request.get("bound_evidence")
    _require(type(evidence) is dict and set(evidence) == set(EVIDENCE))
    for key, (path_value, digest) in EVIDENCE.items():
        _require(evidence.get(key) == {"path": path_value, "sha256": digest})

    scope = request.get("exact_scope")
    _require(type(scope) is dict)
    _require(scope.get("registered_pilot_artwork_id") == "1042")
    _require(tuple(scope.get("stage_5_create_order", ())) == STAGE_5_ORDER)
    _require(tuple(scope.get("later_stage_15_create_order", ())) == LATER_ORDER)
    _require(tuple(scope.get("all_create_order", ())) == CREATE_ORDER)
    _require(
        (scope.get("product_count"), scope.get("passport_count"),
         scope.get("sku_count"), scope.get("variant_code_count"))
        == (14, 14, 84, 84)
    )

    candidates = request.get("current_registry_candidates")
    _require(type(candidates) is dict and candidates == {
        "next_product_id": "PROD-000003",
        "next_passport_id": "PASS-000003",
        "next_sku_id": "SKU-000007",
        "candidate_state": "NOT_RESERVED",
        "registry_drift_invalidates_all_candidates": True,
    })
    _require(request.get("proposed_common_fields_requiring_user_confirmation") == COMMON_FIELDS)
    _require(request.get("optional_fields_left_unassigned") == {
        "collection": None,
        "storage_conditions": None,
        "manufacturer": None,
        "color": None,
        "execution": None,
        "reason": (
            "Registration Definition v1.1 marks these fields as when-available "
            "or variant-forming; they must not be invented."
        ),
    })

    allocations = request.get("candidate_allocations")
    _require(type(allocations) is list and len(allocations) == 14)
    all_product_ids: list[str] = []
    all_passport_ids: list[str] = []
    all_sku_ids: list[str] = []
    for index, allocation in enumerate(allocations):
        _require(type(allocation) is dict)
        artwork_id = CREATE_ORDER[index]
        product_id = f"PROD-{index + 3:06d}"
        passport_id = f"PASS-{index + 3:06d}"
        sku_start = 7 + index * 6
        sku_ids = tuple(f"SKU-{value:06d}" for value in range(sku_start, sku_start + 6))
        _require(allocation == {
            "artwork_id": artwork_id,
            "product_id": product_id,
            "passport_id": passport_id,
            "internal_name": f"Интерьерная картина КИ{artwork_id}",
            "sku_ids": list(sku_ids),
            "variant_codes": list(VARIANTS),
        })
        all_product_ids.append(product_id)
        all_passport_ids.append(passport_id)
        all_sku_ids.extend(sku_ids)
    _require(len(set(all_product_ids)) == 14)
    _require(len(set(all_passport_ids)) == 14)
    _require(len(set(all_sku_ids)) == 84)

    artworks = matrix.get("artworks")
    _require(type(artworks) is list)
    by_id = {
        str(item.get("artwork_id")): item
        for item in artworks
        if type(item) is dict
    }
    assigned_pairs = 0
    for artwork_id in CREATE_ORDER:
        artwork = by_id.get(artwork_id)
        _require(type(artwork) is dict and artwork.get("seller_type") == "КИ")
        sizes = artwork.get("size_records")
        _require(type(sizes) is list and len(sizes) == 6)
        _require(tuple(item.get("size_cm") for item in sizes) == SIZES)
        for item in sizes:
            size = item.get("size_cm")
            _require(item.get("seller_article") == f"КИ{artwork_id}({size})")
            article_present = item.get("wb_article") not in (None, "")
            barcode_present = item.get("barcode") not in (None, "")
            _require(article_present is barcode_present)
            assigned_pairs += int(article_present)
    _require(assigned_pairs == 13)

    identity = request.get("seller_and_marketplace_identity_rules")
    _require(type(identity) is dict and identity == {
        "seller_articles_copied_exactly_from_matrix": True,
        "sizes_in_order": list(SIZES),
        "existing_wb_article_barcode_pairs_preserved": 13,
        "missing_wb_article_barcode_pairs_left_unassigned": 71,
        "wb_identities_invented": 0,
        "new_size_ids_created": 0,
    })
    confirmation = request.get("minimal_user_confirmation_required")
    _require(type(confirmation) is dict and confirmation == {
        "common_fields_confirmed_for_all_14": False,
        "registry_create_scope_confirmed": False,
        "candidate_allocations_confirmed_after_recheck": False,
        "recommended_confirmation_text": RECOMMENDED_CONFIRMATION,
    })
    scope_flags = request.get("scope")
    _require(type(scope_flags) is dict and set(scope_flags) == SCOPE_KEYS)
    _require(all(value is False for value in scope_flags.values()))

    return {
        "status": "PASS_NO_REGISTRY_WRITE_NO_RESERVATION",
        "artworks": 14,
        "products": 14,
        "passports": 14,
        "skus": 84,
        "variant_codes": 84,
        "candidate_product_range": ["PROD-000003", "PROD-000016"],
        "candidate_passport_range": ["PASS-000003", "PASS-000016"],
        "candidate_sku_range": ["SKU-000007", "SKU-000090"],
        "existing_wb_pairs_preserved": 13,
        "missing_wb_pairs_unassigned": 71,
        "identifiers_reserved": False,
        "registry_changed": False,
    }


def main() -> int:
    print(json.dumps(verify_request(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
