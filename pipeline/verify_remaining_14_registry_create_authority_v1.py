"""Verify the exact user-confirmed authority for remaining-14 Registry Create."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_remaining_14_registry_create_request_v1 as request_verifier
import verify_remaining_14_registry_transaction_projection_v1 as projection_verifier


ROOT = Path(__file__).resolve().parents[1]
AUTHORITY = ROOT / "pipeline" / "remaining_14_registry_create_authority_v1.json"
DECISION = ROOT / "decisions" / "2026-08-23-remaining-14-official-registry-create.md"
REGISTRY = (
    ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HMOS_Product_Master_Registry_v1.1.xlsx"
)
REQUEST = ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json"
EXPECTED_DECISION_SHA256 = "ce4f463f38ed3a2f13a9e62e2f45c80b9d0a5a7db06c96cc7ee426cc9646e9a0"
EXPECTED_AUTHORITY_SHA256 = "a908c94bc93e2237f7f6008305dccb7ab853ef747c26ba7c2d3540dbddd56058"
EXPECTED_REQUEST_SHA256 = "aad08c51965aa2d27bb413310f77a4d75bc640d76abb4167522067bd949a6890"
EXPECTED_REGISTRY_SHA256 = "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"
CREATE_ORDER = (
    "1048", "1047", "1050", "1043", "518", "510", "525", "512",
    "966", "1101", "2008", "1136", "396", "598",
)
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
    "collection": None,
}


class AuthorityError(ValueError):
    def __init__(self) -> None:
        self.code = "R14A001_CREATE_AUTHORITY_INVALID"
        super().__init__(self.code)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise AuthorityError() from None
    return digest.hexdigest()


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        raise AuthorityError() from None
    if type(value) is not dict:
        raise AuthorityError()
    return value


def _require(condition: object) -> None:
    if condition is not True:
        raise AuthorityError()


def verify_authority(authority_path: Path = AUTHORITY) -> dict[str, object]:
    """Verify direct authority and pre-write Registry state without mutation."""

    try:
        request_verifier.verify_request()
        projection_verifier.verify_projection()
    except Exception:
        raise AuthorityError() from None
    _require(_sha256(REQUEST) == EXPECTED_REQUEST_SHA256)
    _require(_sha256(DECISION) == EXPECTED_DECISION_SHA256)
    _require(_sha256(REGISTRY) == EXPECTED_REGISTRY_SHA256)
    if authority_path == AUTHORITY:
        _require(_sha256(AUTHORITY) == EXPECTED_AUTHORITY_SHA256)

    authority = _load(authority_path)
    _require(authority.get("schema") == "hmos.remaining-14-registry-create-authority.v1")
    _require(authority.get("status") == "USER_CONFIRMED_AUTHORIZED_PENDING_EXECUTION")
    _require(authority.get("date") == "2026-08-23")
    _require(authority.get("decision") == "decisions/2026-08-23-remaining-14-official-registry-create.md")
    _require(authority.get("decision_sha256") == EXPECTED_DECISION_SHA256)
    _require(authority.get("bound_request") == {
        "path": "pipeline/remaining_14_registry_create_request_v1.json",
        "sha256": EXPECTED_REQUEST_SHA256,
    })
    _require(authority.get("bound_registry_before") == {
        "path": (
            "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
            "HMOS_Product_Master_Registry_v1.1.xlsx"
        ),
        "sha256": EXPECTED_REGISTRY_SHA256,
    })
    _require(authority.get("confirmed_common_fields") == COMMON_FIELDS)
    _require(authority.get("authorized_scope") == {
        "create_order": list(CREATE_ORDER),
        "products": 14,
        "passports": 14,
        "skus": 84,
        "variant_codes": 84,
        "existing_wb_pairs_to_preserve": 13,
        "missing_wb_pairs_to_leave_empty": 71,
    })
    _require(authority.get("transaction_rules") == {
        "append_only": True,
        "single_transaction": True,
        "partial_commit_allowed": False,
        "replace_only_after_full_validation": True,
        "rollback_on_any_failure": True,
        "candidate_identifiers_must_be_rechecked": True,
    })
    prohibited = authority.get("prohibited_actions")
    _require(type(prohibited) is dict and len(prohibited) == 8)
    _require(all(value is False for value in prohibited.values()))

    return {
        "status": "PASS_USER_CONFIRMED_REGISTRY_CREATE_AUTHORITY",
        "products": 14,
        "passports": 14,
        "skus": 84,
        "variant_codes": 84,
        "registry_before_sha256": EXPECTED_REGISTRY_SHA256,
        "registry_write_authorized": True,
        "preview_authorized": False,
        "render_authorized": False,
        "push_authorized": False,
    }


def main() -> int:
    print(json.dumps(verify_authority(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
