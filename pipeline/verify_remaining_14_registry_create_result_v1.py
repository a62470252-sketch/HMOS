"""Verify the completed, user-authorized remaining-14 Registry Create result."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "pipeline" / "remaining_14_registry_create_result_v1.json"
REGISTRY = ROOT / "HOLSTORY_AI_KNOWLEDGE" / "08_PRODUCT_DATA" / "Approved" / "HMOS_Product_Master_Registry_v1.1.xlsx"
EXPECTED_HASHES = {
    REGISTRY: "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ROOT / "decisions" / "2026-08-23-remaining-14-official-registry-create.md": "ce4f463f38ed3a2f13a9e62e2f45c80b9d0a5a7db06c96cc7ee426cc9646e9a0",
    ROOT / "pipeline" / "remaining_14_registry_create_authority_v1.json": "a908c94bc93e2237f7f6008305dccb7ab853ef747c26ba7c2d3540dbddd56058",
    ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json": "aad08c51965aa2d27bb413310f77a4d75bc640d76abb4167522067bd949a6890",
    ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json": "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0",
    ROOT / "outputs" / "019fe660-1c60-7011-b0c0-76c840d95014" / "registry_create_remaining_14" / "HMOS_Product_Master_Registry_v1.1_registered_candidate_2026-08-23.xlsx": "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ROOT / "outputs" / "019fe660-1c60-7011-b0c0-76c840d95014" / "registry_create_remaining_14" / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx": "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
}
CREATE_ORDER = (
    "1048", "1047", "1050", "1043", "518", "510", "525", "512",
    "966", "1101", "2008", "1136", "396", "598",
)


class ResultError(ValueError):
    def __init__(self) -> None:
        self.code = "R14R001_REGISTRY_CREATE_RESULT_INVALID"
        super().__init__(self.code)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ResultError()
        result[key] = value
    return result


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    except ResultError:
        raise
    except Exception:
        raise ResultError() from None
    if type(value) is not dict:
        raise ResultError()
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise ResultError() from None
    return digest.hexdigest()


def _require(condition: object) -> None:
    if condition is not True:
        raise ResultError()


def verify_result(result_path: Path = RESULT) -> dict[str, object]:
    for path, expected in EXPECTED_HASHES.items():
        _require(_sha256(path) == expected)
    result = _load(result_path)
    _require(result.get("schema") == "hmos.remaining-14-registry-create-result.v1")
    _require(result.get("status") == "PASS_OFFICIAL_REGISTRY_CREATE_COMPLETED")
    _require(result.get("date") == "2026-08-23")
    _require(tuple(result.get("exact_create_order", ())) == CREATE_ORDER)
    _require(result.get("created") == {
        "products": 14, "passports": 14, "skus": 84,
        "variant_codes": 84, "ledger_entries": 112, "change_events": 126,
    })
    _require(result.get("registry_totals") == {
        "products": 16, "passports": 16, "skus": 90,
        "variant_codes": 90, "corporate_objects": 122,
        "ledger_entries": 122, "change_events": 138,
        "registry_ready_artworks": 15,
    })
    _require(result.get("allocated_ranges") == {
        "products": ["PROD-000003", "PROD-000016"],
        "passports": ["PASS-000003", "PASS-000016"],
        "skus": ["SKU-000007", "SKU-000090"],
        "ledger_entries": ["LED-000011", "LED-000122"],
        "change_events": ["CHG-000013", "CHG-000138"],
        "variant_codes_per_product": ["VAR-0001", "VAR-0006"],
    })
    _require(result.get("next_unreserved_candidates") == {
        "product": "PROD-000017", "passport": "PASS-000017",
        "sku": "SKU-000091", "variant_per_registered_product": "VAR-0007",
        "state": "NOT RESERVED",
    })
    identity = result.get("marketplace_identity_preservation")
    _require(type(identity) is dict)
    _require(identity.get("seller_articles_registered_exactly") == 84)
    _require(identity.get("existing_wb_article_barcode_pairs_preserved_in_bound_matrix") == 13)
    _require(identity.get("missing_wb_article_barcode_pairs_left_empty") == 71)
    _require(identity.get("wb_identities_invented") == 0)
    _require(identity.get("barcodes_invented") == 0)
    validation = result.get("validation")
    _require(type(validation) is dict)
    _require(validation.get("artifact_tool_formula_checks") == 14)
    _require(validation.get("artifact_tool_formula_pass") == 14)
    _require(validation.get("artifact_tool_formula_fail") == 0)
    _require(validation.get("formula_errors") == 0)
    _require(validation.get("visual_qa_render_count") == 16)
    _require(validation.get("overall") == validation.get("visual_qa_result") == "PASS")
    generator_state = result.get("generator_state_after_registry_create")
    _require(type(generator_state) is dict)
    _require(generator_state.get("registry_ready_artworks") == 15)
    _require(generator_state.get("registry_to_stage_bound_artworks") == 1)
    _require(generator_state.get("manual_visual_ready_artworks") == 1)
    scope = result.get("scope")
    _require(type(scope) is dict and len(scope) > 0)
    _require(all(value is False for value in scope.values()))
    return {
        "status": "PASS_OFFICIAL_REGISTRY_CREATE_COMPLETED",
        "registry_sha256": EXPECTED_HASHES[REGISTRY],
        "products_created": 14,
        "passports_created": 14,
        "skus_created": 84,
        "variant_codes_assigned": 84,
        "registry_ready_artworks": 15,
        "registry_to_stage_bound_artworks": 1,
        "validation": "14/14 PASS",
        "artwork_preview_executed": False,
        "push_executed": False,
    }


def main() -> int:
    print(json.dumps(verify_result(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
