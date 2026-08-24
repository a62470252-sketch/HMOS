"""Verify the exact no-write Registry preparation for the remaining 14 Artworks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "pipeline" / "unregistered_14_registry_preparation_v1.json"
MATRIX = ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json"
SOURCE_PREPARATION = (
    ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v2.json"
)
STAGE_PROJECTION = ROOT / "pipeline" / "all_15_batch_stage_projection_v3.json"
# This preparation is an immutable pre-transaction snapshot.  After the
# authorized 2026-08-23 Create, verify its bound Registry bytes through the
# retained non-authoritative before-copy rather than the live Approved file.
APPROVED_REGISTRY = (
    ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "registry_create_remaining_14"
    / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx"
)
REGISTERED_1042 = (
    ROOT / "pipeline" / "artwork_1042_production_registry_readiness_v3.json"
)
PRODUCTION_RULES = (
    ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "01_PRODUCTION_RULES"
    / "Approved"
    / "HOLSTORY_Production_Rules_v1.8.md"
)
OFFICIAL_CREATE_DECISION = (
    ROOT / "decisions" / "2026-08-22-artwork-1042-official-registry-create.md"
)
PRODUCT_DEPTH_DECISION = (
    ROOT / "decisions" / "2026-08-11-product-depth-one-cm-correction.md"
)

EXPECTED_MATRIX_ORDER = (
    "518", "510", "525", "512", "966", "1101", "2008", "1136",
    "396", "598", "1048", "1042", "1047", "1050", "1043",
)
EXPECTED_UNREGISTERED_ORDER = tuple(
    value for value in EXPECTED_MATRIX_ORDER if value != "1042"
)
EXPECTED_PROFILE_ORDER = ("1048", "1042", "1047", "1050", "1043")
EXPECTED_PROFILE_UNREGISTERED = ("1048", "1047", "1050", "1043")
EXPECTED_SIZES = ("28х35", "35х44", "44х55", "55х70", "80х100", "100х120")
EXPECTED_GROUPS = {
    **{value: "GP-CEREMONIAL-FIGURE-01" for value in ("518", "510", "525", "512", "966")},
    **{value: "GP-LIGHT-LARGE-FLORAL-01" for value in ("1101", "2008", "1136", "396", "598")},
    **{value: "GP-URBAN-REFLECTIONS-01" for value in ("1048", "1047", "1050", "1043")},
}
EXPECTED_HASHES = {
    MATRIX: "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0",
    SOURCE_PREPARATION: "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f",
    STAGE_PROJECTION: "4993baa241b9d744c71380df498802ef68a1523f91750772e228abc0facec758",
    APPROVED_REGISTRY: "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
    REGISTERED_1042: "f20d47a04bef5f8557a77082dac175999476b0ee01751b9bb0815c71aef98ce3",
    PRODUCTION_RULES: "d548d2aef65054b9258d9c64e3ad455d5c111fa338f4c2625293c20cb01bdb38",
    OFFICIAL_CREATE_DECISION: "75a83b1359484f080bd38ca488569c86016d4db6364e395d8a1ae587a6628be1",
    PRODUCT_DEPTH_DECISION: "9c96fe7bb5a3e23bf8a89c897fa8cbeb93bade09c3573670c290541a65b792f0",
}
SCOPE_KEYS = {
    "approved_registry_changed",
    "identifiers_allocated",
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


class PreparationError(ValueError):
    def __init__(self) -> None:
        super().__init__("U14R001_PREPARATION_INVALID")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise PreparationError()
        result[key] = value
    return result


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
        )
    except (OSError, UnicodeError, json.JSONDecodeError, PreparationError):
        raise PreparationError() from None
    if type(value) is not dict:
        raise PreparationError()
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise PreparationError() from None
    return digest.hexdigest()


def _require(condition: object) -> None:
    if condition is not True:
        raise PreparationError()


def verify_preparation(request_path: Path = REQUEST) -> dict[str, object]:
    """Verify exact tracked facts without allocating or writing identifiers."""

    request = _load(request_path)
    matrix = _load(MATRIX)
    source = _load(SOURCE_PREPARATION)
    stage = _load(STAGE_PROJECTION)
    registered = _load(REGISTERED_1042)

    for path, expected in EXPECTED_HASHES.items():
        _require(_sha256(path) == expected)

    _require(request.get("schema") == "hmos.unregistered-14-registry-preparation.v1")
    _require(request.get("status") == "PREPARED_NO_IDENTIFIERS_NO_REGISTRY_WRITE")
    _require(request.get("date") == "2026-08-22")

    evidence = request.get("bound_evidence")
    _require(type(evidence) is dict and len(evidence) == 8)
    evidence_expectations = {
        "accepted_matrix": ("pipeline/selected_15_format_size_wb_matrix_v1.0.json", EXPECTED_HASHES[MATRIX]),
        "current_source_preparation": ("pipeline/all_15_local_source_preparation_receipt_v2.json", EXPECTED_HASHES[SOURCE_PREPARATION]),
        "current_stage_projection": ("pipeline/all_15_batch_stage_projection_v3.json", EXPECTED_HASHES[STAGE_PROJECTION]),
        "approved_registry": ("HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx", EXPECTED_HASHES[APPROVED_REGISTRY]),
        "registered_ki1042_readiness": ("pipeline/artwork_1042_production_registry_readiness_v3.json", EXPECTED_HASHES[REGISTERED_1042]),
        "production_rules": ("HOLSTORY_AI_KNOWLEDGE/01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.8.md", EXPECTED_HASHES[PRODUCTION_RULES]),
        "artwork_1042_official_create_decision": ("decisions/2026-08-22-artwork-1042-official-registry-create.md", EXPECTED_HASHES[OFFICIAL_CREATE_DECISION]),
        "product_depth_decision": ("decisions/2026-08-11-product-depth-one-cm-correction.md", EXPECTED_HASHES[PRODUCT_DEPTH_DECISION]),
    }
    for key, (path_value, digest) in evidence_expectations.items():
        item = evidence.get(key)
        _require(type(item) is dict and item == {"path": path_value, "sha256": digest})

    scopes = request.get("stage_scopes")
    _require(type(scopes) is dict)
    _require(tuple(scopes.get("source_prep_1_registered", ())) == ("1042",))
    _require(tuple(scopes.get("profile_prep_5_order", ())) == EXPECTED_PROFILE_ORDER)
    _require(tuple(scopes.get("profile_prep_5_registration_required", ())) == EXPECTED_PROFILE_UNREGISTERED)
    _require(tuple(scopes.get("matrix_prep_15_order", ())) == EXPECTED_MATRIX_ORDER)
    _require(tuple(scopes.get("matrix_prep_15_registration_required", ())) == EXPECTED_UNREGISTERED_ORDER)

    source_stages = source.get("stages")
    _require(type(source_stages) is dict)
    _require(tuple(source_stages.get("SOURCE_PREP_1", ())) == ("1042",))
    _require(tuple(source_stages.get("PROFILE_PREP_5", ())) == EXPECTED_PROFILE_ORDER)
    _require(tuple(source_stages.get("MATRIX_PREP_15", ())) == EXPECTED_MATRIX_ORDER)
    _require(stage.get("status") == "PASS_NO_DECODE_NO_RENDER")
    _require(registered.get("status") == "READY_NO_RENDER")
    _require(registered.get("artwork_id") == "1042")
    _require(registered.get("approved_registry", {}).get("sha256") == EXPECTED_HASHES[APPROVED_REGISTRY])

    size_contract = request.get("canonical_sizes")
    _require(type(size_contract) is dict)
    _require(tuple(size_contract.get("matrix_values", ())) == EXPECTED_SIZES)
    _require(size_contract.get("new_size_ids_required") is False)

    matrix_artworks = matrix.get("artworks")
    _require(type(matrix_artworks) is list and len(matrix_artworks) == 15)
    by_artwork = {
        str(item.get("artwork_id")): item
        for item in matrix_artworks
        if type(item) is dict
    }
    _require(tuple(str(item.get("artwork_id")) for item in matrix_artworks) == EXPECTED_MATRIX_ORDER)

    records = request.get("records")
    _require(type(records) is list and len(records) == 14)
    _require(tuple(item.get("artwork_id") for item in records if type(item) is dict) == EXPECTED_UNREGISTERED_ORDER)
    assigned_wb = 0
    assigned_barcode = 0
    for record in records:
        _require(type(record) is dict and set(record) == {
            "artwork_id", "group_profile_id", "seller_type", "format",
            "size_count", "seller_article_count", "identifiers_allocated",
            "variant_codes_allocated",
        })
        artwork_id = record.get("artwork_id")
        _require(type(artwork_id) is str and artwork_id in EXPECTED_GROUPS)
        _require(record.get("group_profile_id") == EXPECTED_GROUPS[artwork_id])
        _require(record.get("seller_type") == "КИ")
        _require(record.get("format") == "VERTICAL")
        _require(record.get("size_count") == 6 and record.get("seller_article_count") == 6)
        _require(record.get("identifiers_allocated") == 0 and record.get("variant_codes_allocated") == 0)

        matrix_record = by_artwork.get(artwork_id)
        _require(type(matrix_record) is dict)
        _require(matrix_record.get("group_profile_id") == EXPECTED_GROUPS[artwork_id])
        _require(matrix_record.get("seller_type") == "КИ")
        _require(matrix_record.get("confirmed_formats") == ["VERTICAL"])
        sizes = matrix_record.get("size_records")
        _require(type(sizes) is list and len(sizes) == 6)
        _require(tuple(item.get("size_cm") for item in sizes if type(item) is dict) == EXPECTED_SIZES)
        for size in sizes:
            _require(type(size) is dict)
            size_value = size.get("size_cm")
            _require(size.get("seller_article") == f"КИ{artwork_id}({size_value})")
            if size.get("wb_article") not in (None, ""):
                assigned_wb += 1
            if size.get("barcode") not in (None, ""):
                assigned_barcode += 1

    counts = request.get("required_create_records")
    _require(type(counts) is dict and counts == {
        "product_count": 14,
        "product_passport_count": 14,
        "sku_count": 84,
        "variant_code_count": 84,
        "corporate_identifier_count": 112,
        "exact_seller_article_count": 84,
        "existing_wb_article_count": 13,
        "existing_barcode_count": 13,
        "wb_article_not_assigned_count": 71,
    })
    _require(assigned_wb == 13 and assigned_barcode == 13)

    common = request.get("already_authoritative_common_facts")
    _require(type(common) is dict)
    _require(common.get("seller_type") == "КИ")
    _require(common.get("format") == "VERTICAL")
    _require(common.get("size_variant_count_per_product") == 6)
    _require(common.get("seller_article_format") == "КИ<Artwork Number>(<Width>х<Height>)")
    _require(common.get("gallery_wrap_required_for_all_holstory_paintings") is True)
    _require(common.get("moisture_resistant_surface_for_all_holstory_paintings") is True)
    _require(common.get("product_depth_cm") == 1)
    _require(common.get("rear_construction_when_shown") == {
        "pine_stretcher": True,
        "central_metal_mount": True,
        "perimeter_staples": True,
        "gallery_wrapped_edges": True,
    })
    _require(common.get("group_profile_assignments_are_visual_only") is True)

    not_transferable = request.get("not_transferable_from_ki1042_without_direct_decision")
    _require(type(not_transferable) is dict and not_transferable == {
        "brand_assignment": "BR-0001 — HOLSTORY",
        "category_assignment": "CAT-0002 — Картины",
        "internal_name_pattern": "Интерьерная картина КИ<Artwork Number>",
        "material_base": "синтетический холст",
        "canvas_material": "полиэстер",
        "print_technique": "цифровая печать",
        "country_of_origin": "Россия",
        "package_contents": "Картина на подрамнике; комплект для крепления; защитная упаковка",
    })
    create_order = request.get("recommended_controlled_create_order")
    _require(type(create_order) is dict)
    _require(tuple(create_order.get("first_create_scope_after_pilot_content_approval", ())) == EXPECTED_PROFILE_UNREGISTERED)
    _require(tuple(create_order.get("second_create_scope_after_stage_5_pass", ())) == (
        "518", "510", "525", "512", "966", "1101", "2008", "1136", "396", "598",
    ))
    _require(create_order.get("recommendation_is_create_authority") is False)

    identity = request.get("identity_rules")
    _require(type(identity) is dict)
    _require(identity.get("seller_article_is_corporate_identifier") is False)
    _require(identity.get("wb_article_is_corporate_identifier") is False)
    _require(identity.get("seller_articles_must_be_copied_exactly_from_matrix") is True)
    _require(identity.get("existing_wb_articles_and_barcodes_must_be_preserved_exactly") is True)
    _require(identity.get("missing_wb_articles_or_barcodes_may_be_invented") is False)
    _require(identity.get("corporate_identifiers_or_variant_codes_may_be_invented") is False)

    scope = request.get("scope")
    _require(type(scope) is dict and set(scope) == SCOPE_KEYS)
    _require(all(value is False for value in scope.values()))
    unresolved = request.get("unresolved_authoritative_inputs")
    _require(type(unresolved) is list and len(unresolved) == 11)
    _require(len(set(unresolved)) == 11 and all(type(value) is str and value for value in unresolved))

    return {
        "status": "PASS_NO_REGISTRY_WRITE",
        "unregistered_artwork_count": 14,
        "profile_stage_additional_registration_count": 4,
        "product_count": 14,
        "passport_count": 14,
        "sku_count": 84,
        "variant_code_count": 84,
        "exact_seller_article_count": 84,
        "existing_wb_article_count": assigned_wb,
        "identifiers_allocated": 0,
        "registry_changed": False,
        "render_executed": False,
        "push_executed": False,
    }


def main() -> int:
    try:
        result = verify_preparation()
    except PreparationError as exc:
        print(json.dumps({"status": "BLOCKED", "code": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
