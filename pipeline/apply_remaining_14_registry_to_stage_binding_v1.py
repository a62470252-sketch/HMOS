#!/usr/bin/env python3
"""Bind the remaining 14 approved Registry identity chains into local config.

This transaction is deliberately no-render and fail-closed. It reads only JSON
configuration/evidence and the Approved Registry workbook. It never reads image
pixels and never invokes generator execution, Preview, WB, Release, publication,
or push code.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
PRODUCT_DATA = ROOT / "generator" / "runtime" / "product_data.local.json"
STAGE_PRODUCT_DATA = Path(
    r"C:\Users\anna-\Desktop\Все картины\HMOS_CONTROLLED_ALL_15\product_data.local.json"
)
STAGE_INDEX = Path(
    r"C:\Users\anna-\Desktop\Все картины\HMOS_CONTROLLED_TIER1_R2_20260822\stage15.local.json"
)
REGISTRY = (
    ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HMOS_Product_Master_Registry_v1.1.xlsx"
)
REQUEST = ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json"
RESULT = ROOT / "pipeline" / "remaining_14_registry_to_stage_binding_result_v1.json"
DECISION = (
    ROOT
    / "decisions"
    / "2026-08-23-remaining-14-registry-to-stage-binding.md"
)
MATRIX = ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json"
OUTPUT_DIR = (
    ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "registry_to_stage_binding_remaining_14"
)

EXPECTED_PRE_PRODUCT_SHA256 = (
    "fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705"
)
EXPECTED_PRE_STAGE_SHA256 = (
    "c8a6a2eecdb0383d055bb5c13d27f3ba6f927e5f399bbd27b47eb0163b982f09"
)
EXPECTED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_REQUEST_SHA256 = (
    "aad08c51965aa2d27bb413310f77a4d75bc640d76abb4167522067bd949a6890"
)
EXPECTED_DECISION_SHA256 = (
    "93070be7cf5468f89bf1e768205af29c56e00a370c6583eac125fd716f53b8db"
)
EXPECTED_MATRIX_SHA256 = (
    "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0"
)
EXPECTED_ARTWORK_ORDER = (
    "1048",
    "1047",
    "1050",
    "1043",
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
EXPECTED_SIZE_ORDER = (
    "28×35",
    "35×44",
    "44×55",
    "55×70",
    "80×100",
    "100×120",
)
EXPECTED_SOURCE_SIZE_ORDER = (
    "28х35",
    "35х44",
    "44х55",
    "55х70",
    "80х100",
    "100х120",
)
EXPECTED_PACKAGE_CONTENTS = (
    "Картина на подрамнике; комплект для крепления; защитная упаковка"
)
EXPECTED_ALL_ARTWORK_IDS = frozenset((*EXPECTED_ARTWORK_ORDER, "1042"))


class BindingError(RuntimeError):
    """Raised when an exact binding or transaction condition is not met."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BindingError(message)


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    _require(type(value) is dict, f"JSON object required: {path}")
    return value


def _json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def _atomic_write(path: Path, payload: bytes) -> None:
    temporary = path.with_name(f".{path.name}.registry-binding.tmp")
    temporary.write_bytes(payload)
    os.replace(temporary, path)


def _read_registry_rows() -> dict[str, list[dict[str, Any]]]:
    workbook = load_workbook(REGISTRY, read_only=True, data_only=True)
    try:
        result: dict[str, list[dict[str, Any]]] = {}
        for sheet_name in ("Products", "Product Passports", "SKUs"):
            sheet = workbook[sheet_name]
            headers = [cell.value for cell in sheet[4]]
            rows: list[dict[str, Any]] = []
            for values in sheet.iter_rows(min_row=5, values_only=True):
                if not any(value is not None for value in values):
                    continue
                rows.append(
                    {
                        str(header): value
                        for header, value in zip(headers, values)
                        if header is not None
                    }
                )
            result[sheet_name] = rows
        return result
    finally:
        workbook.close()


def _index_unique(rows: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in rows:
        identity = row.get(key)
        if not isinstance(identity, str):
            continue
        _require(identity not in result, f"Duplicate Registry identity: {identity}")
        result[identity] = row
    return result


def _expected_allocations(request: dict[str, Any]) -> dict[str, dict[str, Any]]:
    allocations = request.get("candidate_allocations")
    _require(type(allocations) is list, "Registry request allocations missing")
    _require(
        tuple(item.get("artwork_id") for item in allocations if type(item) is dict)
        == EXPECTED_ARTWORK_ORDER,
        "Registry request Artwork order drift",
    )
    result: dict[str, dict[str, Any]] = {}
    for item in allocations:
        _require(type(item) is dict, "Malformed Registry allocation")
        artwork_id = item.get("artwork_id")
        _require(type(artwork_id) is str, "Malformed allocation Artwork ID")
        _require(artwork_id not in result, f"Duplicate allocation: {artwork_id}")
        sku_ids = item.get("sku_ids")
        variant_codes = item.get("variant_codes")
        _require(type(sku_ids) is list and len(sku_ids) == 6, f"SKU allocation incomplete: {artwork_id}")
        _require(type(variant_codes) is list and len(variant_codes) == 6, f"VAR allocation incomplete: {artwork_id}")
        _require(
            variant_codes == [f"VAR-{number:04d}" for number in range(1, 7)],
            f"VAR order drift: {artwork_id}",
        )
        result[artwork_id] = item
    return result


def _registry_rows_for_artwork(
    artwork_id: str,
    allocation: dict[str, Any],
    registry: dict[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    products = _index_unique(registry["Products"], "Product ID")
    passports = _index_unique(registry["Product Passports"], "Passport ID")
    skus = _index_unique(registry["SKUs"], "SKU ID")
    product_id = allocation["product_id"]
    passport_id = allocation["passport_id"]
    _require(product_id in products, f"Product missing from Registry: {product_id}")
    _require(passport_id in passports, f"Passport missing from Registry: {passport_id}")
    product = products[product_id]
    passport = passports[passport_id]
    _require(product.get("Internal Name") == f"Интерьерная картина КИ{artwork_id}", f"Internal Name mismatch: {artwork_id}")
    _require(product.get("Verification State") == "PASS", f"Product not verified: {artwork_id}")
    _require(passport.get("Product ID") == product_id, f"Passport Product mismatch: {artwork_id}")
    _require(passport.get("Passport Status") == "Проверен", f"Passport status mismatch: {artwork_id}")
    _require(passport.get("Verification Result") == "PASS", f"Passport not verified: {artwork_id}")
    _require(passport.get("Package Contents") == EXPECTED_PACKAGE_CONTENTS, f"Passport package mismatch: {artwork_id}")
    sku_rows: list[dict[str, Any]] = []
    for sku_id in allocation["sku_ids"]:
        _require(sku_id in skus, f"SKU missing from Registry: {sku_id}")
        sku_rows.append(skus[sku_id])
    return product, passport, sku_rows


def _expected_registry_size(variant: dict[str, Any]) -> str:
    width = variant.get("width_cm")
    height = variant.get("height_cm")
    _require(type(width) is int and type(height) is int, "Variant dimensions missing")
    return f"{width} × {height} см"


def _without_binding_fields(product_data: dict[str, Any]) -> dict[str, Any]:
    reduced = copy.deepcopy(product_data)
    artworks = reduced.get("artworks")
    if type(artworks) is not dict:
        return reduced
    for artwork in artworks.values():
        if type(artwork) is not dict:
            continue
        artwork.pop("product_id", None)
        artwork.pop("passport_id", None)
        variants = artwork.get("size_variants")
        if type(variants) is not list:
            continue
        for variant in variants:
            if type(variant) is dict:
                variant.pop("sku_id", None)
                variant.pop("variant_code", None)
    return reduced


def _build_candidate(
    current: dict[str, Any],
    request: dict[str, Any],
    registry: dict[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    candidate = copy.deepcopy(current)
    artworks = candidate.get("artworks")
    _require(type(artworks) is dict, "Product Data artworks object missing")
    _require(set(artworks) == EXPECTED_ALL_ARTWORK_IDS, "Product Data Artwork scope drift")
    allocations = _expected_allocations(request)
    summaries: list[dict[str, Any]] = []
    for artwork_id in EXPECTED_ARTWORK_ORDER:
        allocation = allocations[artwork_id]
        product = artworks.get(artwork_id)
        _require(type(product) is dict, f"Product Data Artwork missing: {artwork_id}")
        variants = product.get("size_variants")
        _require(type(variants) is list and len(variants) == 6, f"Six variants required: {artwork_id}")
        _require(tuple(item.get("size") for item in variants) == EXPECTED_SIZE_ORDER, f"Size order drift: {artwork_id}")
        _require(tuple(item.get("source_size") for item in variants) == EXPECTED_SOURCE_SIZE_ORDER, f"Source size order drift: {artwork_id}")
        _, passport_row, sku_rows = _registry_rows_for_artwork(
            artwork_id, allocation, registry
        )
        product["product_id"] = allocation["product_id"]
        product["passport_id"] = allocation["passport_id"]
        for index, (variant, sku_row) in enumerate(zip(variants, sku_rows)):
            expected_sku = allocation["sku_ids"][index]
            expected_variant = allocation["variant_codes"][index]
            _require(sku_row.get("SKU ID") == expected_sku, f"SKU order mismatch: {artwork_id}")
            _require(sku_row.get("Product ID") == allocation["product_id"], f"SKU Product mismatch: {expected_sku}")
            _require(sku_row.get("Passport ID") == allocation["passport_id"], f"SKU Passport mismatch: {expected_sku}")
            _require(sku_row.get("Variant Code") == expected_variant, f"Variant Code mismatch: {expected_sku}")
            _require(sku_row.get("Size") == _expected_registry_size(variant), f"Registry size mismatch: {expected_sku}")
            _require(sku_row.get("Engineering Alias") == variant.get("seller_article"), f"Seller article mismatch: {expected_sku}")
            _require(sku_row.get("Package Contents") == EXPECTED_PACKAGE_CONTENTS, f"SKU package mismatch: {expected_sku}")
            _require(sku_row.get("SKU Status") == "Создан", f"SKU status mismatch: {expected_sku}")
            _require(sku_row.get("Verification State") == "PASS", f"SKU not verified: {expected_sku}")
            variant["sku_id"] = expected_sku
            variant["variant_code"] = expected_variant
        _require(passport_row.get("Passport ID") == product["passport_id"], f"Passport identity mismatch: {artwork_id}")
        summaries.append(
            {
                "artwork_id": artwork_id,
                "product_id": product["product_id"],
                "passport_id": product["passport_id"],
                "sku_count": 6,
                "variant_code_count": 6,
                "seller_article_count": 6,
                "registry_match": "PASS",
            }
        )
    _require(
        _without_binding_fields(candidate) == _without_binding_fields(current),
        "Candidate modified non-Registry Product Data facts",
    )
    return candidate, summaries


def _verify_all_15_bound(
    product_data: dict[str, Any],
    registry: dict[str, list[dict[str, Any]]],
) -> None:
    products = _index_unique(registry["Products"], "Product ID")
    passports = _index_unique(registry["Product Passports"], "Passport ID")
    skus = _index_unique(registry["SKUs"], "SKU ID")
    artworks = product_data.get("artworks")
    _require(type(artworks) is dict and set(artworks) == EXPECTED_ALL_ARTWORK_IDS, "15-Artwork scope mismatch")
    seen_products: set[str] = set()
    seen_passports: set[str] = set()
    seen_skus: set[str] = set()
    for artwork_id, product in artworks.items():
        _require(type(product) is dict, f"Malformed Product Data Artwork: {artwork_id}")
        product_id = product.get("product_id")
        passport_id = product.get("passport_id")
        _require(isinstance(product_id, str) and product_id in products, f"Product binding missing: {artwork_id}")
        _require(isinstance(passport_id, str) and passport_id in passports, f"Passport binding missing: {artwork_id}")
        _require(product_id not in seen_products, f"Product binding reused: {product_id}")
        _require(passport_id not in seen_passports, f"Passport binding reused: {passport_id}")
        seen_products.add(product_id)
        seen_passports.add(passport_id)
        _require(passports[passport_id].get("Product ID") == product_id, f"Passport linkage mismatch: {artwork_id}")
        variants = product.get("size_variants")
        _require(type(variants) is list and len(variants) == 6, f"Six bound variants required: {artwork_id}")
        for variant in variants:
            _require(type(variant) is dict, f"Malformed variant: {artwork_id}")
            sku_id = variant.get("sku_id")
            variant_code = variant.get("variant_code")
            _require(isinstance(sku_id, str) and sku_id in skus, f"SKU binding missing: {artwork_id}")
            _require(sku_id not in seen_skus, f"SKU binding reused: {sku_id}")
            seen_skus.add(sku_id)
            row = skus[sku_id]
            _require(row.get("Product ID") == product_id, f"SKU Product mismatch: {sku_id}")
            _require(row.get("Passport ID") == passport_id, f"SKU Passport mismatch: {sku_id}")
            _require(row.get("Variant Code") == variant_code, f"SKU VAR mismatch: {sku_id}")
            _require(row.get("Size") == _expected_registry_size(variant), f"SKU size mismatch: {sku_id}")
            _require(row.get("Engineering Alias") == variant.get("seller_article"), f"SKU article mismatch: {sku_id}")
    _require(len(seen_products) == 15, "15 unique Product bindings required")
    _require(len(seen_passports) == 15, "15 unique Passport bindings required")
    _require(len(seen_skus) == 90, "90 unique SKU bindings required")


def _verify_stage_locks(stage: dict[str, Any]) -> None:
    _require(stage.get("stage") == "FIFTEEN_ARTWORK_ACCEPTED_MATRIX", "Source stage identity drift")
    _require(stage.get("status") == "PREPARED_LOCAL_NO_RENDER", "Source stage status drift")
    for field in (
        "preview_execution_allowed",
        "wb_action_allowed",
        "release_allowed",
        "push_allowed",
        "composed_visual_qa_passed",
    ):
        _require(stage.get(field) is False, f"Execution lock must remain false: {field}")
    entries = stage.get("entries")
    _require(type(entries) is list and len(entries) == 15, "15 stage entries required")
    for entry in entries:
        _require(type(entry) is dict, "Malformed stage entry")
        for field in ("preview_execution_allowed", "wb_action_allowed", "release_allowed"):
            _require(entry.get(field) is False, f"Stage entry lock must remain false: {field}")


def _preflight() -> tuple[
    bytes,
    bytes,
    bytes,
    dict[str, Any],
    dict[str, Any],
    list[dict[str, Any]],
    dict[str, list[dict[str, Any]]],
]:
    for path in (
        PRODUCT_DATA,
        STAGE_PRODUCT_DATA,
        STAGE_INDEX,
        REGISTRY,
        REQUEST,
        DECISION,
        MATRIX,
    ):
        _require(path.is_file(), f"Required file missing: {path}")
    _require(STAGE_INDEX.resolve() == Path(str(STAGE_INDEX)).resolve(), "Stage path resolution drift")
    _require(_sha256_file(REGISTRY) == EXPECTED_REGISTRY_SHA256, "Approved Registry hash drift")
    _require(_sha256_file(REQUEST) == EXPECTED_REQUEST_SHA256, "Registry request hash drift")
    _require(_sha256_file(DECISION) == EXPECTED_DECISION_SHA256, "Binding decision hash drift")
    _require(_sha256_file(MATRIX) == EXPECTED_MATRIX_SHA256, "Accepted matrix hash drift")
    product_bytes = PRODUCT_DATA.read_bytes()
    stage_product_bytes = STAGE_PRODUCT_DATA.read_bytes()
    stage_bytes = STAGE_INDEX.read_bytes()
    _require(stage_product_bytes == product_bytes, "Repository and stage Product Data copies drift")
    current = json.loads(product_bytes.decode("utf-8"))
    stage = json.loads(stage_bytes.decode("utf-8"))
    request = _load_json(REQUEST)
    registry = _read_registry_rows()
    candidate, summaries = _build_candidate(current, request, registry)
    _verify_all_15_bound(candidate, registry)
    _verify_stage_locks(stage)
    current_product_sha = _sha256_bytes(product_bytes)
    current_stage_sha = _sha256_bytes(stage_bytes)
    allowed_product_shas = {EXPECTED_PRE_PRODUCT_SHA256, _sha256_bytes(_json_bytes(candidate))}
    _require(current_product_sha in allowed_product_shas, "Current Product Data hash is outside this transaction")
    _require(stage.get("product_data") == str(STAGE_PRODUCT_DATA.resolve()), "Stage Product Data path drift")
    _require(stage.get("product_data_sha256") == current_product_sha, "Stage/Product Data hash mismatch before transaction")
    if current_product_sha == EXPECTED_PRE_PRODUCT_SHA256:
        _require(current_stage_sha == EXPECTED_PRE_STAGE_SHA256, "Pre-transaction stage hash drift")
    return (
        product_bytes,
        stage_product_bytes,
        stage_bytes,
        candidate,
        stage,
        summaries,
        registry,
    )


def _result_payload(
    *,
    old_product_sha: str,
    new_product_sha: str,
    old_stage_sha: str,
    new_stage_sha: str,
    summaries: list[dict[str, Any]],
    backup_product: Path,
    backup_stage_product: Path,
    backup_stage: Path,
) -> dict[str, Any]:
    return {
        "schema": "hmos.remaining-14-registry-to-stage-binding-result.v1",
        "status": "PASS_CONFIG_BOUND_NO_RENDER",
        "date": "2026-08-23",
        "authority": {
            "decision": {"path": str(DECISION.relative_to(ROOT)).replace("\\", "/"), "sha256": EXPECTED_DECISION_SHA256},
            "registry_create_request": {"path": str(REQUEST.relative_to(ROOT)).replace("\\", "/"), "sha256": EXPECTED_REQUEST_SHA256},
            "approved_registry": {"path": str(REGISTRY.relative_to(ROOT)).replace("\\", "/"), "sha256": EXPECTED_REGISTRY_SHA256},
            "accepted_matrix": {"path": str(MATRIX.relative_to(ROOT)).replace("\\", "/"), "sha256": EXPECTED_MATRIX_SHA256},
        },
        "transaction": {
            "product_data": {
                "path": str(PRODUCT_DATA.relative_to(ROOT)).replace("\\", "/"),
                "sha256_before": old_product_sha,
                "sha256_after": new_product_sha,
            },
            "stage_product_data": {
                "path": str(STAGE_PRODUCT_DATA),
                "sha256_before": old_product_sha,
                "sha256_after": new_product_sha,
            },
            "source_stage_index": {
                "path": str(STAGE_INDEX),
                "sha256_before": old_stage_sha,
                "sha256_after": new_stage_sha,
                "changed_field": "product_data_sha256",
            },
            "recoverable_backups": [
                {"path": str(backup_product.relative_to(ROOT)).replace("\\", "/"), "sha256": old_product_sha},
                {"path": str(backup_stage_product.relative_to(ROOT)).replace("\\", "/"), "sha256": old_product_sha},
                {"path": str(backup_stage.relative_to(ROOT)).replace("\\", "/"), "sha256": old_stage_sha},
            ],
            "approved_registry_changed": False,
            "non_registry_product_facts_changed": False,
        },
        "binding": {
            "newly_bound_artworks": 14,
            "newly_bound_products": 14,
            "newly_bound_passports": 14,
            "newly_bound_skus": 84,
            "newly_bound_variant_codes": 84,
            "registry_to_stage_bound_artworks_total": 15,
            "bound_products_total": 15,
            "bound_passports_total": 15,
            "bound_skus_total": 90,
            "artworks": summaries,
        },
        "scope": {
            "source_pixels_read": False,
            "decode_executed": False,
            "preview_executed": False,
            "render_executed": False,
            "fast_workers_executed": False,
            "wb_action_executed": False,
            "release_executed": False,
            "publication_executed": False,
            "push_executed": False,
            "execution_lock_opened": False,
        },
    }


def apply_transaction() -> dict[str, Any]:
    (
        product_bytes,
        stage_product_bytes,
        stage_bytes,
        candidate,
        stage,
        summaries,
        registry,
    ) = _preflight()
    old_product_sha = _sha256_bytes(product_bytes)
    old_stage_sha = _sha256_bytes(stage_bytes)
    candidate_bytes = _json_bytes(candidate)
    new_product_sha = _sha256_bytes(candidate_bytes)
    stage_candidate = copy.deepcopy(stage)
    stage_candidate["product_data_sha256"] = new_product_sha
    stage_candidate_bytes = _json_bytes(stage_candidate)
    new_stage_sha = _sha256_bytes(stage_candidate_bytes)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    backup_product = OUTPUT_DIR / f"product_data.local.before_{old_product_sha[:12]}.json"
    backup_stage_product = OUTPUT_DIR / f"stage_product_data.local.before_{old_product_sha[:12]}.json"
    backup_stage = OUTPUT_DIR / f"stage15.local.before_{old_stage_sha[:12]}.json"
    if not backup_product.exists():
        backup_product.write_bytes(product_bytes)
    if not backup_stage.exists():
        backup_stage.write_bytes(stage_bytes)
    if not backup_stage_product.exists():
        backup_stage_product.write_bytes(stage_product_bytes)
    _require(_sha256_file(backup_product) == old_product_sha, "Product Data backup mismatch")
    _require(_sha256_file(backup_stage_product) == old_product_sha, "Stage Product Data backup mismatch")
    _require(_sha256_file(backup_stage) == old_stage_sha, "Stage backup mismatch")
    try:
        if old_product_sha != new_product_sha:
            _atomic_write(PRODUCT_DATA, candidate_bytes)
            _atomic_write(STAGE_PRODUCT_DATA, candidate_bytes)
        _atomic_write(STAGE_INDEX, stage_candidate_bytes)
        current_product = _load_json(PRODUCT_DATA)
        current_stage_product = _load_json(STAGE_PRODUCT_DATA)
        current_stage = _load_json(STAGE_INDEX)
        _verify_all_15_bound(current_product, registry)
        _verify_all_15_bound(current_stage_product, registry)
        _verify_stage_locks(current_stage)
        _require(_sha256_file(PRODUCT_DATA) == new_product_sha, "Product Data post-write hash mismatch")
        _require(_sha256_file(STAGE_PRODUCT_DATA) == new_product_sha, "Stage Product Data post-write hash mismatch")
        _require(current_stage.get("product_data_sha256") == new_product_sha, "Stage post-write Product Data hash mismatch")
        _require(_sha256_file(REGISTRY) == EXPECTED_REGISTRY_SHA256, "Approved Registry changed during transaction")
        payload = _result_payload(
            old_product_sha=old_product_sha,
            new_product_sha=new_product_sha,
            old_stage_sha=old_stage_sha,
            new_stage_sha=new_stage_sha,
            summaries=summaries,
            backup_product=backup_product,
            backup_stage_product=backup_stage_product,
            backup_stage=backup_stage,
        )
        _atomic_write(RESULT, _json_bytes(payload))
        return payload
    except Exception:
        _atomic_write(PRODUCT_DATA, product_bytes)
        _atomic_write(STAGE_PRODUCT_DATA, stage_product_bytes)
        _atomic_write(STAGE_INDEX, stage_bytes)
        raise


def plan_only() -> dict[str, Any]:
    (
        product_bytes,
        stage_product_bytes,
        stage_bytes,
        candidate,
        stage,
        summaries,
        _,
    ) = _preflight()
    candidate_bytes = _json_bytes(candidate)
    candidate_sha = _sha256_bytes(candidate_bytes)
    stage_candidate = copy.deepcopy(stage)
    stage_candidate["product_data_sha256"] = candidate_sha
    return {
        "status": "PASS_PLAN_ONLY_NO_WRITE",
        "artworks": len(summaries),
        "sku_bindings": sum(item["sku_count"] for item in summaries),
        "product_data_sha256_before": _sha256_bytes(product_bytes),
        "stage_product_data_sha256_before": _sha256_bytes(stage_product_bytes),
        "product_data_sha256_candidate": candidate_sha,
        "source_stage_sha256_before": _sha256_bytes(stage_bytes),
        "source_stage_sha256_candidate": _sha256_bytes(_json_bytes(stage_candidate)),
        "approved_registry_changed": False,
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply-config", action="store_true")
    args = parser.parse_args()
    payload = apply_transaction() if args.apply_config else plan_only()
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
