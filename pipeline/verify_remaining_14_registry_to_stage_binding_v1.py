#!/usr/bin/env python3
"""Verify the exact remaining-14 Registry-to-stage binding, without writes."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import apply_remaining_14_registry_to_stage_binding_v1 as binding


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "generator" / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import data_authority

RESULT = ROOT / "pipeline" / "remaining_14_registry_to_stage_binding_result_v1.json"
EXPECTED_PRODUCT_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
EXPECTED_STAGE_SHA256 = (
    "93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd"
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise binding.BindingError(message)


def verify() -> dict[str, object]:
    (
        product_bytes,
        stage_product_bytes,
        stage_bytes,
        candidate,
        stage,
        summaries,
        registry,
    ) = binding._preflight()
    _require(RESULT.is_file(), "Binding result missing")
    result = binding._load_json(RESULT)
    product_sha = binding._sha256_bytes(product_bytes)
    stage_product_sha = binding._sha256_bytes(stage_product_bytes)
    stage_sha = binding._sha256_bytes(stage_bytes)
    _require(product_sha == EXPECTED_PRODUCT_SHA256, "Bound Product Data hash mismatch")
    _require(stage_product_sha == EXPECTED_PRODUCT_SHA256, "Bound stage Product Data hash mismatch")
    _require(stage_sha == EXPECTED_STAGE_SHA256, "Bound source-stage hash mismatch")
    _require(candidate == json.loads(product_bytes.decode("utf-8")), "Current Product Data is not the exact candidate")
    validated_catalog = data_authority.validate_product_catalog(candidate)
    _require(
        set(validated_catalog.get("artworks", {})) == binding.EXPECTED_ALL_ARTWORK_IDS,
        "Runtime Product Data schema validation failed",
    )
    binding._verify_all_15_bound(candidate, registry)
    binding._verify_stage_locks(stage)
    _require(stage.get("product_data_sha256") == EXPECTED_PRODUCT_SHA256, "Stage Product Data binding mismatch")
    _require(result.get("schema") == "hmos.remaining-14-registry-to-stage-binding-result.v1", "Result schema mismatch")
    _require(result.get("status") == "PASS_CONFIG_BOUND_NO_RENDER", "Result status mismatch")
    transaction = result.get("transaction")
    _require(type(transaction) is dict, "Result transaction missing")
    _require(transaction.get("approved_registry_changed") is False, "Registry mutation claim invalid")
    _require(transaction.get("non_registry_product_facts_changed") is False, "Non-Registry fact claim invalid")
    _require(transaction.get("product_data", {}).get("sha256_after") == EXPECTED_PRODUCT_SHA256, "Result Product Data hash mismatch")
    _require(transaction.get("stage_product_data", {}).get("sha256_after") == EXPECTED_PRODUCT_SHA256, "Result stage Product Data hash mismatch")
    _require(transaction.get("source_stage_index", {}).get("sha256_after") == EXPECTED_STAGE_SHA256, "Result source-stage hash mismatch")
    backups = transaction.get("recoverable_backups")
    _require(type(backups) is list and len(backups) == 3, "Three backups required")
    for record in backups:
        _require(type(record) is dict, "Malformed backup record")
        path = ROOT / record.get("path", "")
        _require(path.is_file(), f"Backup missing: {path}")
        _require(binding._sha256_file(path) == record.get("sha256"), f"Backup hash mismatch: {path}")
    backup_product = binding._load_json(ROOT / backups[0]["path"])
    _require(
        binding._without_binding_fields(backup_product)
        == binding._without_binding_fields(candidate),
        "Non-Registry Product Data facts changed",
    )
    bound = result.get("binding")
    _require(type(bound) is dict, "Binding totals missing")
    expected_totals = {
        "newly_bound_artworks": 14,
        "newly_bound_products": 14,
        "newly_bound_passports": 14,
        "newly_bound_skus": 84,
        "newly_bound_variant_codes": 84,
        "registry_to_stage_bound_artworks_total": 15,
        "bound_products_total": 15,
        "bound_passports_total": 15,
        "bound_skus_total": 90,
    }
    for key, expected in expected_totals.items():
        _require(bound.get(key) == expected, f"Binding total mismatch: {key}")
    _require(bound.get("artworks") == summaries, "Per-Artwork result mismatch")
    scope = result.get("scope")
    _require(type(scope) is dict and scope, "Result scope missing")
    _require(all(value is False for value in scope.values()), "A prohibited action was marked executed")
    _require(binding._sha256_file(binding.REGISTRY) == binding.EXPECTED_REGISTRY_SHA256, "Approved Registry hash changed")
    return {
        "status": "PASS_REMAINING_14_REGISTRY_TO_STAGE_BINDING",
        "registry_to_stage_bound_artworks": 15,
        "bound_products": 15,
        "bound_passports": 15,
        "bound_skus": 90,
        "newly_bound_artworks": 14,
        "newly_bound_skus": 84,
        "product_data_sha256": product_sha,
        "source_stage_sha256": stage_sha,
        "approved_registry_changed": False,
        "non_registry_product_facts_changed": False,
        "execution_lock_opened": False,
        "decode": False,
        "preview": False,
        "render": False,
        "wb": False,
        "release": False,
        "publication": False,
        "push": False,
    }


def main() -> int:
    print(json.dumps(verify(), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
