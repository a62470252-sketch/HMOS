"""Verify the locked, no-write transaction projection for 14 Artworks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_remaining_14_registry_create_request_v1 as request_verifier


ROOT = Path(__file__).resolve().parents[1]
PROJECTION = ROOT / "pipeline" / "remaining_14_registry_transaction_projection_v1.json"
REQUEST = ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json"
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
EXPECTED_HASHES = {
    REQUEST: "aad08c51965aa2d27bb413310f77a4d75bc640d76abb4167522067bd949a6890",
    REGISTRY: "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
    DEFINITION: "459672a9b8585cf5b5ce40415be078316536ce5d3d4f204d973e95ed5e5417cc",
}
CREATE_ORDER = (
    "1048", "1047", "1050", "1043", "518", "510", "525", "512",
    "966", "1101", "2008", "1136", "396", "598",
)
CURRENT = {
    "products": 2,
    "passports": 2,
    "skus": 6,
    "corporate_objects": 10,
    "id_ledger_rows": 10,
    "change_history_rows": 12,
    "assigned_variant_codes": 6,
    "validation_pass": 14,
    "validation_fail": 0,
}
DELTA = {
    "products": 14,
    "passports": 14,
    "skus": 84,
    "corporate_objects": 112,
    "id_ledger_rows": 112,
    "change_history_rows": 126,
    "assigned_variant_codes": 84,
}
PROJECTED = {
    "products": 16,
    "passports": 16,
    "skus": 90,
    "corporate_objects": 122,
    "id_ledger_rows": 122,
    "change_history_rows": 138,
    "assigned_variant_codes": 90,
    "validation_pass": 14,
    "validation_fail": 0,
}
APPEND_RANGES = {
    "Products": "A7:J20",
    "Product Passports": "A7:W20",
    "SKUs": "A11:P94",
    "ID Ledger": "A15:I126",
    "Change History": "A17:N142",
    "Variant Code Control": "A7:F20",
}
IDENTIFIER_RANGES = {
    "products": ["PROD-000003", "PROD-000016"],
    "passports": ["PASS-000003", "PASS-000016"],
    "skus": ["SKU-000007", "SKU-000090"],
    "ledger_events": ["LED-000011", "LED-000122"],
    "change_events": ["CHG-000013", "CHG-000138"],
    "variants_per_new_product": ["VAR-0001", "VAR-0006"],
}
SCOPE_KEYS = {
    "approved_registry_changed",
    "identifiers_reserved",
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


class ProjectionError(ValueError):
    def __init__(self) -> None:
        self.code = "R14T001_TRANSACTION_PROJECTION_INVALID"
        super().__init__(self.code)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ProjectionError()
        result[key] = value
    return result


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique,
        )
    except ProjectionError:
        raise
    except Exception:
        raise ProjectionError() from None
    if type(value) is not dict:
        raise ProjectionError()
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise ProjectionError() from None
    return digest.hexdigest()


def _require(condition: object) -> None:
    if condition is not True:
        raise ProjectionError()


def verify_projection(projection_path: Path = PROJECTION) -> dict[str, object]:
    """Verify arithmetic, ranges and the no-authority boundary."""

    try:
        request_verifier.verify_request()
    except Exception:
        raise ProjectionError() from None
    for path, expected in EXPECTED_HASHES.items():
        _require(_sha256(path) == expected)

    projection = _load(projection_path)
    _require(
        projection.get("schema")
        == "hmos.remaining-14-registry-transaction-projection.v1"
    )
    _require(projection.get("status") == "PREPARED_LOCKED_NO_RESERVATION_NO_WRITE")
    _require(projection.get("date") == "2026-08-23")
    _require(projection.get("create_order") == list(CREATE_ORDER))

    bound = projection.get("bound_inputs")
    _require(type(bound) is dict and bound == {
        "registry_create_request": {
            "path": "pipeline/remaining_14_registry_create_request_v1.json",
            "sha256": EXPECTED_HASHES[REQUEST],
        },
        "approved_registry": {
            "path": (
                "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
                "HMOS_Product_Master_Registry_v1.1.xlsx"
            ),
            "sha256": EXPECTED_HASHES[REGISTRY],
        },
        "registration_definition": {
            "path": (
                "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
                "HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md"
            ),
            "sha256": EXPECTED_HASHES[DEFINITION],
        },
    })
    _require(projection.get("workbook_state_before") == CURRENT)
    _require(projection.get("transaction_delta") == DELTA)
    _require(projection.get("projected_state_after") == PROJECTED)
    for key in DELTA:
        _require(CURRENT[key] + DELTA[key] == PROJECTED[key])
    _require(PROJECTED["validation_pass"] == CURRENT["validation_pass"])
    _require(PROJECTED["validation_fail"] == CURRENT["validation_fail"])

    _require(projection.get("append_ranges") == APPEND_RANGES)
    _require(projection.get("identifier_ranges") == IDENTIFIER_RANGES)
    event_model = projection.get("event_model")
    _require(type(event_model) is dict and event_model == {
        "per_artwork_change_events": 9,
        "per_artwork_ledger_entries": 8,
        "change_events": {
            "product_create": 14,
            "passport_create": 14,
            "passport_status_transition": 14,
            "sku_create_or_variant": 84,
            "total": 126,
        },
        "ledger_entries": {
            "product": 14,
            "passport": 14,
            "sku": 84,
            "total": 112,
        },
    })
    _require(event_model["per_artwork_change_events"] * 14 == DELTA["change_history_rows"])
    _require(event_model["per_artwork_ledger_entries"] * 14 == DELTA["id_ledger_rows"])

    gates = projection.get("required_prewrite_gates")
    _require(type(gates) is list and len(gates) == 7)
    _require(gates[0].startswith("Exact user confirmation"))
    contract = projection.get("transaction_contract")
    _require(type(contract) is dict and contract == {
        "mode": "single_local_append_only_transaction",
        "approved_registry_write_authority": False,
        "identifiers_reserved": False,
        "partial_commit_allowed": False,
        "replace_approved_registry_only_after_full_validation": True,
        "rollback_on_any_failure": True,
    })
    scope = projection.get("scope")
    _require(type(scope) is dict and set(scope) == SCOPE_KEYS)
    _require(all(value is False for value in scope.values()))

    return {
        "status": "PASS_LOCKED_TRANSACTION_PROJECTION_NO_WRITE",
        "artworks": 14,
        "projected_products": 16,
        "projected_passports": 16,
        "projected_skus": 90,
        "projected_ledger_rows": 122,
        "projected_change_history_rows": 138,
        "prewrite_gates": 7,
        "registry_changed": False,
        "write_authority": False,
    }


def main() -> int:
    print(json.dumps(verify_projection(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
