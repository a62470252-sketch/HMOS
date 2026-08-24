from __future__ import annotations

import argparse
import copy
import ctypes
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import traceback
import unicodedata
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from difflib import SequenceMatcher
from html import escape
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree

import cv2
import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps

import hero
import hero_approval_editor
import card_approval_editor
import batch_source_stage_preflight
import controlled_stage_readiness
import data_authority
import generator_source_integration
import geometry_authority
import manual_visual_qa
import matrix_prep_15_no_render_activation_authority
import marketplace_copy_authority
import profile_prep_5_seller_article_authority
import registry_registration_request
import raster_geometry
import remaining_14_marketplace_copy_authority
import runtime_config
import slide_asset_runtime
import slide_geometry_policy
import slide_source_routing
import size_slide_seller_article_authority
import size_slide_followup_candidate
import size_slide_geometry
import source_use_authority


ROOT = Path(__file__).resolve().parent
RUNTIME_ROOT = ROOT / ".runtime"
GENERATOR_VERSION = "9.2.20-source-authority-visual-corrections"
# Source-channel isolation changes the post-render inputs and intentionally
# invalidates earlier fingerprints.
RENDER_VERSION = "9.2.10-source-channel-isolation"
SIZE_RENDER_VERSION = "9.2-size-slide-text-free-r1"
SIZE_SOURCE_CACHE_VERSION = "9.1-project-size-adapter-v1"
NON_ARTWORK_PIXEL_SLIDE_IDS = frozenset({"06", "07", "08", "11"})
SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID = "1042"
MARKETPLACE_COPY_APPROVAL_RELATIVE = (
    "pipeline/artwork_1042_marketplace_copy_approval_v1.json"
)
MARKETPLACE_COPY_APPROVAL_SHA256 = (
    "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d"
)
REMAINING_14_MARKETPLACE_COPY_APPROVAL_RELATIVE = (
    "pipeline/remaining_14_marketplace_copy_approval_v1.json"
)
REMAINING_14_MARKETPLACE_COPY_APPROVAL_SHA256 = (
    "a2be3d9de433b3c156c6c27585cd904ae4847b684395ca2a7d0506b16ecb6641"
)
REMAINING_14_MARKETPLACE_COPY_CANDIDATE_RELATIVE = (
    "pipeline/remaining_14_marketplace_copy_owner_review_v1.json"
)
REMAINING_14_MARKETPLACE_COPY_CANDIDATE_SHA256 = (
    "1f9e755befa0e268a48746fab2e90825ea50f801b931e6c799588aa108356d94"
)
SIZE_SLIDE_SELLER_ARTICLE_APPROVAL_RELATIVE = (
    "pipeline/artwork_1042_five_size_slide_seller_articles_approval_v1.json"
)
SIZE_SLIDE_SELLER_ARTICLE_APPROVAL_SHA256 = (
    "3c56ce1af462a24ce4547903a17b7473e864b72635013459d08400ec0bb5884e"
)
PROFILE_PREP_5_SELLER_ARTICLE_APPROVAL_RELATIVE = (
    "pipeline/profile_prep_5_seller_articles_approval_v1.json"
)
PROFILE_PREP_5_SELLER_ARTICLE_APPROVAL_SHA256 = (
    "a73f43afce1d8ec6ccffbb18c91707bb30fd9175216964f0e15271bef832e0b0"
)
MATRIX_PREP_15_ACTIVATION_APPROVAL_RELATIVE = (
    "pipeline/matrix_prep_15_no_render_activation_approval_v1.json"
)
MATRIX_PREP_15_ACTIVATION_APPROVAL_SHA256 = (
    "662ce9d1400f4185801a7fc952c6f1f44fc2c10fd8a0a96e44ee959626748508"
)
MATRIX_PREP_15_SELLER_REQUEST_RELATIVE = (
    "pipeline/matrix_prep_15_seller_articles_request_v1.json"
)
MATRIX_PREP_15_SELLER_REQUEST_SHA256 = (
    "ca72aa77bb0c7a5587c6f30d9474751883714f31d90a02a49714408f3a6b09e0"
)
MATRIX_PREP_15_CLAIM_REQUEST_RELATIVE = (
    "pipeline/matrix_prep_15_registry_claim_bridge_request_v1.json"
)
MATRIX_PREP_15_CLAIM_REQUEST_SHA256 = (
    "d18848fce2e20a37f7309593a17b401636c9eaee2f1927c8b653e3461daf7ed3"
)
MATRIX_PREP_15_DECISION_RELATIVE = (
    "decisions/2026-08-23-matrix-prep-15-no-render-content-activation.md"
)
MATRIX_PREP_15_DECISION_SHA256 = (
    "1ec4ac0b4b478e5745fb35d061dec151ad6f436f899fe8d8365816d0c1b4aa87"
)
MATRIX_PREP_15_INACTIVE_RECEIPT_RELATIVE = (
    "pipeline/matrix_prep_15_inactive_preparation_receipt_v1.json"
)
MATRIX_PREP_15_INACTIVE_RECEIPT_SHA256 = (
    "645b2e8ebd9c242756d974fe9f7b5437ec065cd1ca40319b041e9c1ce541a6a4"
)
MATRIX_PREP_15_PRODUCT_DATA_RELATIVE = (
    "generator/runtime/product_data.local.json"
)
MATRIX_PREP_15_PRODUCT_DATA_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
MATRIX_PREP_15_ARTWORK_IDS = (
    "518", "510", "525", "512", "966",
    "1101", "2008", "1136", "396", "598",
    "1048", "1042", "1047", "1050", "1043",
)
ARTWORK_1042_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
ARTWORK_1042_PACKAGE_CONTENTS = (
    "Картина на подрамнике; комплект для крепления; защитная упаковка"
)
_IMAGE_CACHE: dict[tuple[str, str], np.ndarray] = {}
_SRGB_PROFILE_BYTES: bytes | None = None
_FAST_WORKER_CONTEXT: dict = {}


def load_rgb_cached(
    handle: slide_asset_runtime.VerifiedSlideAssetHandle,
) -> np.ndarray:
    """Decode only the exact bytes reverified at point of use."""

    runtime_config.enforce_stabilization_execution_lock(
        validate_config_only=False
    )
    try:
        validated = slide_asset_runtime.validate_slide_asset_handle(handle)
        payload = slide_asset_runtime.read_verified_slide_asset_bytes(validated)
    except slide_asset_runtime.SlideAssetError:
        raise runtime_config.ConfigurationError(
            "slide asset changed after no-render preflight"
        ) from None
    key = (payload.role, payload.sha256)
    if key not in _IMAGE_CACHE:
        try:
            _IMAGE_CACHE[key] = hero.load_rgb_bytes(payload.content)
        except Exception:
            raise runtime_config.ConfigurationError(
                "verified slide asset could not be decoded"
            ) from None
    return _IMAGE_CACHE[key].copy()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_product_catalog(path: Path | None) -> dict:
    if path is None:
        return {"default": {}, "artworks": {}}
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(
                handle,
                object_pairs_hook=data_authority.unique_json_object,
            )
        return data_authority.validate_product_catalog(value)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise runtime_config.ConfigurationError(
            "product data could not be read as valid JSON"
        ) from None
    except data_authority.DataAuthorityError:
        raise runtime_config.ConfigurationError(
            "product data failed the accepted authority schema"
        ) from None


def load_marketplace_copy_approval(repository: Path) -> dict[str, object]:
    """Read only the exact tracked USER_CONFIRMED copy approval."""

    try:
        approval_path = runtime_config.resolve_contained_child(
            repository,
            MARKETPLACE_COPY_APPROVAL_RELATIVE,
            "marketplace_copy_approval",
        )
        content = approval_path.read_bytes()
        if hashlib.sha256(content).hexdigest() != MARKETPLACE_COPY_APPROVAL_SHA256:
            raise ValueError("marketplace copy approval hash mismatch")
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=data_authority.unique_json_object,
        )
        if type(value) is not dict:
            raise ValueError("marketplace copy approval is not an object")
        return value
    except Exception:
        raise runtime_config.ConfigurationError(
            "marketplace copy approval failed exact validation"
        ) from None


def load_remaining_14_marketplace_copy_authority(
    repository: Path,
) -> dict[str, dict[str, object]]:
    """Read the exact approval and its byte-pinned owner-review candidate."""

    try:
        result: dict[str, dict[str, object]] = {}
        for key, relative, expected_sha256 in (
            (
                "approval",
                REMAINING_14_MARKETPLACE_COPY_APPROVAL_RELATIVE,
                REMAINING_14_MARKETPLACE_COPY_APPROVAL_SHA256,
            ),
            (
                "candidate",
                REMAINING_14_MARKETPLACE_COPY_CANDIDATE_RELATIVE,
                REMAINING_14_MARKETPLACE_COPY_CANDIDATE_SHA256,
            ),
        ):
            path = runtime_config.resolve_contained_child(
                repository,
                relative,
                f"remaining_14_marketplace_copy_{key}",
            )
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != expected_sha256:
                raise ValueError("remaining-14 marketplace-copy hash mismatch")
            value = json.loads(
                content.decode("utf-8"),
                object_pairs_hook=data_authority.unique_json_object,
            )
            if type(value) is not dict:
                raise ValueError("remaining-14 marketplace-copy input is not an object")
            result[key] = value
        return result
    except Exception:
        raise runtime_config.ConfigurationError(
            "remaining-14 marketplace copy failed exact validation"
        ) from None


def load_size_slide_seller_article_approval(
    repository: Path,
) -> dict[str, object]:
    """Read only the exact tracked five-size USER_CONFIRMED approval."""

    try:
        approval_path = runtime_config.resolve_contained_child(
            repository,
            SIZE_SLIDE_SELLER_ARTICLE_APPROVAL_RELATIVE,
            "size_slide_seller_article_approval",
        )
        content = approval_path.read_bytes()
        if (
            hashlib.sha256(content).hexdigest()
            != SIZE_SLIDE_SELLER_ARTICLE_APPROVAL_SHA256
        ):
            raise ValueError("size-slide seller-article approval hash mismatch")
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=data_authority.unique_json_object,
        )
        if type(value) is not dict:
            raise ValueError("size-slide seller-article approval is not an object")
        return value
    except Exception:
        raise runtime_config.ConfigurationError(
            "size-slide seller-article approval failed exact validation"
        ) from None


def load_profile_prep_5_seller_article_approval(
    repository: Path,
) -> dict[str, object]:
    """Read only the exact tracked 24-binding USER_CONFIRMED approval."""

    try:
        approval_path = runtime_config.resolve_contained_child(
            repository,
            PROFILE_PREP_5_SELLER_ARTICLE_APPROVAL_RELATIVE,
            "profile_prep_5_seller_article_approval",
        )
        content = approval_path.read_bytes()
        if (
            hashlib.sha256(content).hexdigest()
            != PROFILE_PREP_5_SELLER_ARTICLE_APPROVAL_SHA256
        ):
            raise ValueError("PROFILE_PREP_5 seller-article approval hash mismatch")
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=data_authority.unique_json_object,
        )
        if type(value) is not dict:
            raise ValueError("PROFILE_PREP_5 seller-article approval is not an object")
        return value
    except Exception:
        raise runtime_config.ConfigurationError(
            "PROFILE_PREP_5 seller-article approval failed exact validation"
        ) from None


def load_matrix_prep_15_no_render_activation(
    repository: Path,
) -> dict[str, dict[str, object]]:
    """Load only the exact USER_CONFIRMED no-render Stage-15 activation."""

    expected_json = {
        "approval": (
            MATRIX_PREP_15_ACTIVATION_APPROVAL_RELATIVE,
            MATRIX_PREP_15_ACTIVATION_APPROVAL_SHA256,
        ),
        "seller_request": (
            MATRIX_PREP_15_SELLER_REQUEST_RELATIVE,
            MATRIX_PREP_15_SELLER_REQUEST_SHA256,
        ),
        "claim_request": (
            MATRIX_PREP_15_CLAIM_REQUEST_RELATIVE,
            MATRIX_PREP_15_CLAIM_REQUEST_SHA256,
        ),
    }
    loaded: dict[str, dict[str, object]] = {}
    try:
        for name, (relative, expected_sha256) in expected_json.items():
            path = runtime_config.resolve_contained_child(
                repository,
                relative,
                f"matrix_prep_15_{name}",
            )
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != expected_sha256:
                raise ValueError("MATRIX_PREP_15 authority hash mismatch")
            value = json.loads(
                content.decode("utf-8"),
                object_pairs_hook=data_authority.unique_json_object,
            )
            if type(value) is not dict:
                raise ValueError("MATRIX_PREP_15 authority is not an object")
            loaded[name] = value
        for relative, expected_sha256, label in (
            (
                MATRIX_PREP_15_DECISION_RELATIVE,
                MATRIX_PREP_15_DECISION_SHA256,
                "matrix_prep_15_decision",
            ),
            (
                MATRIX_PREP_15_INACTIVE_RECEIPT_RELATIVE,
                MATRIX_PREP_15_INACTIVE_RECEIPT_SHA256,
                "matrix_prep_15_inactive_receipt",
            ),
            (
                MATRIX_PREP_15_PRODUCT_DATA_RELATIVE,
                MATRIX_PREP_15_PRODUCT_DATA_SHA256,
                "matrix_prep_15_product_data",
            ),
        ):
            path = runtime_config.resolve_contained_child(
                repository,
                relative,
                label,
            )
            if file_sha256(path) != expected_sha256:
                raise ValueError("MATRIX_PREP_15 bound file hash mismatch")
        matrix_prep_15_no_render_activation_authority.validate_approval(
            loaded["approval"],
            loaded["seller_request"],
            loaded["claim_request"],
        )
        return loaded
    except Exception:
        raise runtime_config.ConfigurationError(
            "MATRIX_PREP_15 no-render activation failed exact validation"
        ) from None


def _verified_value(value: object) -> bool:
    normalized = str(value or "").strip().casefold()
    return normalized in {"pass", "проверен", "проверено", "verified", "approved", "активен"}


def _clean_registry_label(value: object) -> str | None:
    text_value = str(value or "").strip()
    if not text_value:
        return None
    for separator in (" — ", " - "):
        if separator in text_value:
            return text_value.split(separator, 1)[1].strip()
    return text_value


def _exact_registry_claims(material: str | None, description: str) -> dict[str, bool]:
    segments: set[str] = set()
    for value in (material, description):
        if type(value) is not str:
            continue
        for segment in re.split(r"[;,|\r\n\u2022]+", value):
            normalized = " ".join(
                segment.casefold().replace("ё", "е").split()
            ).strip(" .:")
            if normalized:
                segments.add(normalized)
    allowed_segments = {
        "холст на подрамнике",
        "галерейная натяжка",
        "цифровая печать",
    }
    closed_claim_set = segments == allowed_segments
    return {
        "canvas_feature_verified": closed_claim_set,
        "stretch_feature_verified": closed_claim_set,
        "print_feature_verified": closed_claim_set,
    }


def _exact_registry_package_contents(value: object) -> str | None:
    """Accept one bounded, printable Registry value without rewriting it."""

    if type(value) is not str:
        return None
    if not value or value != value.strip() or len(value) > 300:
        return None
    if not value.isprintable():
        return None
    normalized = " ".join(value.casefold().split())
    if normalized in {
        "-",
        "—",
        "none",
        "null",
        "не указано",
        "уточняется",
        "нет данных",
    }:
        return None
    if not any(unicodedata.category(character).startswith("L") for character in value):
        return None
    items = [item.strip() for item in re.split(r"[;,|\u2022]", value)]
    if any(not item for item in items) or len(items) > 12:
        return None
    return value


def _exact_registry_verified(value: object) -> bool:
    return bool(
        type(value) is str
        and value
        and value == value.strip()
        and value.isprintable()
        and value.casefold()
        in {
            "pass",
            "проверен",
            "проверено",
            "verified",
            "approved",
            "активен",
            "создан",
        }
    )


def _registry_identity(value: object, kind: str) -> str | None:
    """Return one exact corporate Registry identifier for its object kind."""

    prefixes = {
        "product": "PROD",
        "passport": "PASS",
        "sku": "SKU",
    }
    prefix = prefixes.get(kind)
    if type(value) is not str or prefix is None:
        return None
    if value != value.strip() or not value.isprintable():
        return None
    return value if re.fullmatch(rf"{prefix}-[0-9]{{6}}", value) else None


def _same_registry_identity(left: object, right: object, kind: str) -> bool:
    left_identity = _registry_identity(left, kind)
    right_identity = _registry_identity(right, kind)
    return bool(
        left_identity is not None
        and right_identity is not None
        and type(left_identity) is type(right_identity)
        and left_identity == right_identity
    )


def _variant_code_identity(value: object) -> str | None:
    """Return one exact Product-local Variant Code or no identity."""

    if type(value) is not str:
        return None
    if value != value.strip() or not value.isprintable():
        return None
    return value if re.fullmatch(r"VAR-[0-9]{4}", value) else None


def _bound_variant_sku_bindings(
    product: dict,
) -> tuple[tuple[str, str, str, str], ...]:
    """Return six exact SKU/Variant/Registry-size/seller bindings."""

    if type(product) is not dict:
        return ()
    if _registry_identity(product.get("passport_id"), "passport") is None:
        return ()
    try:
        data_authority.plan_physical_format(
            product,
            artwork_id=product.get("artwork_id"),
        )
    except data_authority.DataAuthorityError:
        return ()
    variants = product.get("size_variants")
    if type(variants) is not list or len(variants) != 6:
        return ()
    bindings: list[tuple[str, str, str, str]] = []
    for variant in variants:
        if (
            type(variant) is not dict
            or variant.get("source") != data_authority.BOUND_VARIANT_SOURCE
            or variant.get("verified") is not True
        ):
            return ()
        identity = _registry_identity(variant.get("sku_id"), "sku")
        variant_code = _variant_code_identity(variant.get("variant_code"))
        if identity is None or any(
            _same_registry_identity(identity, existing_identity, "sku")
            for existing_identity, _, _, _ in bindings
        ):
            return ()
        if variant_code is None or any(
            variant_code == existing_variant_code
            for _, existing_variant_code, _, _ in bindings
        ):
            return ()
        width_cm = variant.get("width_cm")
        height_cm = variant.get("height_cm")
        seller_article = variant.get("seller_article")
        if (
            type(width_cm) is not int
            or type(height_cm) is not int
            or type(seller_article) is not str
        ):
            return ()
        registry_size = f"{width_cm} × {height_cm} см"
        bindings.append(
            (identity, variant_code, registry_size, seller_article)
        )
    return tuple(bindings)


def _exact_shared_package_contents(
    registry: dict[str, list[dict]],
    product: dict,
    product_id: object,
) -> str | None:
    """Resolve one identical exact contents value across all six linked SKUs."""

    skus = registry.get("SKUs")
    passports = registry.get("Product Passports")
    if type(skus) is not list or type(passports) is not list:
        return None
    bindings = _bound_variant_sku_bindings(product)
    if len(bindings) != 6:
        return None
    product_passport_id = _registry_identity(
        product.get("passport_id"), "passport"
    )
    if product_passport_id is None:
        return None
    effective: list[str] = []
    for sku_id, variant_code, registry_size, seller_article in bindings:
        sku_candidates = [
            row
            for row in skus
            if type(row) is dict
            and _same_registry_identity(row.get("SKU ID"), sku_id, "sku")
        ]
        if len(sku_candidates) != 1:
            return None
        sku_row = sku_candidates[0]
        if (
            not _same_registry_identity(
                sku_row.get("Product ID"), product_id, "product"
            )
            or not _same_registry_identity(
                sku_row.get("Passport ID"), product_passport_id, "passport"
            )
            or _variant_code_identity(sku_row.get("Variant Code"))
            != variant_code
            or sku_row.get("Size") != registry_size
            or sku_row.get("Engineering Alias") != seller_article
            or not _exact_registry_verified(sku_row.get("Verification State"))
            or not _exact_registry_verified(sku_row.get("SKU Status"))
        ):
            return None
        passport_candidates = [
            row
            for row in passports
            if type(row) is dict
            and _same_registry_identity(
                row.get("Passport ID"), product_passport_id, "passport"
            )
        ]
        if len(passport_candidates) != 1:
            return None
        passport_row = passport_candidates[0]
        if (
            not _same_registry_identity(
                passport_row.get("Product ID"), product_id, "product"
            )
            or not _exact_registry_verified(
                passport_row.get("Verification Result")
            )
            or not _exact_registry_verified(passport_row.get("Passport Status"))
        ):
            return None
        raw_sku_contents = sku_row.get("Package Contents")
        raw_contents = (
            passport_row.get("Package Contents")
            if raw_sku_contents is None
            else raw_sku_contents
        )
        contents = _exact_registry_package_contents(raw_contents)
        if contents is None:
            return None
        effective.append(contents)
    if len(set(effective)) != 1:
        return None
    return effective[0]


def _exact_artwork_1042_registry_claims(
    registry: dict[str, list[dict]],
    product: dict,
    product_row: dict | None,
    passport_row: dict | None,
    selected_sku: dict | None,
    shared_contents: str | None,
) -> bool:
    """Authorize the four approved KИ1042 labels from byte-pinned facts."""

    source = registry.get("_source")
    variants = product.get("size_variants")
    selected = [
        variant
        for variant in variants
        if type(variant) is dict and variant.get("size") == "28×35"
    ] if type(variants) is list else []
    expected_description = (
        "Интерьерная картина КИ1042 на синтетическом полиэстеровом холсте, "
        "натянутом на деревянный подрамник. Цифровая печать. Выпускается в "
        "шести размерах: 28 × 35, 35 × 44, 44 × 55, 55 × 70, 80 × 100 и "
        "100 × 120 см. Страна производства — Россия."
    )
    return bool(
        type(source) is list
        and len(source) == 1
        and type(source[0]) is dict
        and source[0].get("sha256") == ARTWORK_1042_REGISTRY_SHA256
        and product.get("artwork_id") == "1042"
        and product.get("selected_size") == "28×35"
        and _same_registry_identity(product.get("product_id"), "PROD-000002", "product")
        and _same_registry_identity(product.get("passport_id"), "PASS-000002", "passport")
        and len(selected) == 1
        and selected[0].get("verified") is True
        and selected[0].get("seller_article") == "КИ1042(28х35)"
        and _same_registry_identity(selected[0].get("sku_id"), "SKU-000001", "sku")
        and _variant_code_identity(selected[0].get("variant_code")) == "VAR-0001"
        and type(product_row) is dict
        and _same_registry_identity(product_row.get("Product ID"), "PROD-000002", "product")
        and product_row.get("Internal Name") == "Интерьерная картина КИ1042"
        and _exact_registry_verified(product_row.get("Verification State"))
        and type(passport_row) is dict
        and _same_registry_identity(passport_row.get("Passport ID"), "PASS-000002", "passport")
        and _same_registry_identity(passport_row.get("Product ID"), "PROD-000002", "product")
        and passport_row.get("Material") == "MAT-0001 — Холст синтетический"
        and passport_row.get("Base Description") == expected_description
        and passport_row.get("Package Contents") == ARTWORK_1042_PACKAGE_CONTENTS
        and type(selected_sku) is dict
        and _same_registry_identity(selected_sku.get("SKU ID"), "SKU-000001", "sku")
        and _same_registry_identity(selected_sku.get("Product ID"), "PROD-000002", "product")
        and _same_registry_identity(selected_sku.get("Passport ID"), "PASS-000002", "passport")
        and _variant_code_identity(selected_sku.get("Variant Code")) == "VAR-0001"
        and selected_sku.get("Engineering Alias") == "КИ1042(28х35)"
        and selected_sku.get("Size") == "28 × 35 см"
        and shared_contents == ARTWORK_1042_PACKAGE_CONTENTS
    )


def safe_production_registry_readiness(
    registry: object,
    product: object,
) -> dict[str, object]:
    """Return a path-free, fail-closed Product/SKU/Passport readiness summary."""

    blocked: dict[str, object] = {
        "status": "BLOCKED",
        "registry_tables_present": False,
        "product_identity_present": False,
        "passport_identity_present": False,
        "size_variant_count": 0,
        "declared_sku_identity_count": 0,
        "declared_variant_code_count": 0,
        "validated_sku_binding_count": 0,
        "product_row_verified": False,
        "passport_row_verified": False,
        "verified_sku_row_count": 0,
        "verified_passport_link_count": 0,
        "shared_package_contents_verified": False,
        "required_size_variant_count": 6,
        "required_sku_row_count": 6,
        "required_passport_link_count": 6,
        "blockers": [
            "REGISTRY_TABLES_UNAVAILABLE",
            "PRODUCT_ID_MISSING_OR_INVALID",
            "PASSPORT_ID_MISSING_OR_INVALID",
            "SIX_SKU_IDS_MISSING_OR_INVALID",
            "SIX_VARIANT_CODES_MISSING_OR_INVALID",
            "PRODUCT_ROW_NOT_VERIFIED",
            "PASSPORT_ROW_NOT_VERIFIED",
            "SIX_SKU_ROWS_NOT_VERIFIED",
            "SIX_PASSPORT_LINKS_NOT_VERIFIED",
            "SHARED_PACKAGE_CONTENTS_NOT_VERIFIED",
        ],
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
    try:
        if type(registry) is not dict or type(product) is not dict:
            return blocked
        products = registry.get("Products")
        skus = registry.get("SKUs")
        passports = registry.get("Product Passports")
        tables_present = all(
            type(rows) is list for rows in (products, skus, passports)
        )
        if not tables_present:
            return blocked

        raw_product_identities = [
            product.get(key)
            for key in ("product_id", "registry_product_id")
            if key in product and product.get(key) is not None
        ]
        product_identities = [
            _registry_identity(value, "product")
            for value in raw_product_identities
        ]
        product_identity_present = bool(
            product_identities
            and all(identity is not None for identity in product_identities)
            and len(set(product_identities)) == 1
        )
        product_id = (
            product_identities[0] if product_identity_present else None
        )
        raw_passport_identities = [
            product.get(key)
            for key in ("passport_id", "registry_passport_id")
            if key in product and product.get(key) is not None
        ]
        passport_identities = [
            _registry_identity(value, "passport")
            for value in raw_passport_identities
        ]
        passport_identity_present = bool(
            passport_identities
            and all(identity is not None for identity in passport_identities)
            and len(set(passport_identities)) == 1
        )
        passport_id = (
            passport_identities[0] if passport_identity_present else None
        )

        variants = product.get("size_variants")
        size_variant_count = len(variants) if type(variants) is list else 0
        declared_sku_identities: list[str] = []
        declared_variant_codes: list[str] = []
        if type(variants) is list:
            for variant in variants:
                if type(variant) is not dict:
                    continue
                identity = _registry_identity(variant.get("sku_id"), "sku")
                if identity is not None:
                    declared_sku_identities.append(identity)
                variant_code = _variant_code_identity(
                    variant.get("variant_code")
                )
                if variant_code is not None:
                    declared_variant_codes.append(variant_code)
        declared_sku_identity_count = len(set(declared_sku_identities))
        declared_variant_code_count = len(set(declared_variant_codes))
        bindings = _bound_variant_sku_bindings(product)
        validated_sku_binding_count = len(bindings)

        product_candidates = [
            row
            for row in products
            if type(row) is dict
            and _same_registry_identity(
                row.get("Product ID"), product_id, "product"
            )
        ]
        product_row_verified = bool(
            product_identity_present
            and len(product_candidates) == 1
            and _exact_registry_verified(
                product_candidates[0].get("Verification State")
            )
        )
        passport_candidates = [
            row
            for row in passports
            if type(row) is dict
            and _same_registry_identity(
                row.get("Passport ID"), passport_id, "passport"
            )
        ]
        passport_row_verified = bool(
            passport_identity_present
            and product_identity_present
            and len(passport_candidates) == 1
            and _same_registry_identity(
                passport_candidates[0].get("Product ID"),
                product_id,
                "product",
            )
            and _exact_registry_verified(
                passport_candidates[0].get("Verification Result")
            )
            and _exact_registry_verified(
                passport_candidates[0].get("Passport Status")
            )
        )

        verified_sku_row_count = 0
        verified_passport_link_count = 0
        if (
            product_identity_present
            and passport_identity_present
            and len(bindings) == 6
        ):
            for sku_id, variant_code, registry_size, seller_article in bindings:
                sku_candidates = [
                    row
                    for row in skus
                    if type(row) is dict
                    and _same_registry_identity(
                        row.get("SKU ID"), sku_id, "sku"
                    )
                ]
                if len(sku_candidates) != 1:
                    continue
                sku_row = sku_candidates[0]
                sku_verified = bool(
                    _same_registry_identity(
                        sku_row.get("Product ID"), product_id, "product"
                    )
                    and _same_registry_identity(
                        sku_row.get("Passport ID"), passport_id, "passport"
                    )
                    and _variant_code_identity(sku_row.get("Variant Code"))
                    == variant_code
                    and sku_row.get("Size") == registry_size
                    and sku_row.get("Engineering Alias") == seller_article
                    and _exact_registry_verified(
                        sku_row.get("Verification State")
                    )
                    and _exact_registry_verified(sku_row.get("SKU Status"))
                )
                if not sku_verified:
                    continue
                verified_sku_row_count += 1
                if passport_row_verified:
                    verified_passport_link_count += 1

        shared_package_contents_verified = bool(
            product_row_verified
            and verified_sku_row_count == 6
            and verified_passport_link_count == 6
            and _exact_shared_package_contents(
                registry,
                product,
                product_id,
            )
            is not None
        )
        blockers: list[str] = []
        if not product_identity_present:
            blockers.append("PRODUCT_ID_MISSING_OR_INVALID")
        if not passport_identity_present:
            blockers.append("PASSPORT_ID_MISSING_OR_INVALID")
        if not (
            size_variant_count == 6
            and declared_sku_identity_count == 6
            and validated_sku_binding_count == 6
        ):
            blockers.append("SIX_SKU_IDS_MISSING_OR_INVALID")
        if not (
            size_variant_count == 6
            and declared_variant_code_count == 6
            and validated_sku_binding_count == 6
        ):
            blockers.append("SIX_VARIANT_CODES_MISSING_OR_INVALID")
        if not product_row_verified:
            blockers.append("PRODUCT_ROW_NOT_VERIFIED")
        if not passport_row_verified:
            blockers.append("PASSPORT_ROW_NOT_VERIFIED")
        if verified_sku_row_count != 6:
            blockers.append("SIX_SKU_ROWS_NOT_VERIFIED")
        if verified_passport_link_count != 6:
            blockers.append("SIX_PASSPORT_LINKS_NOT_VERIFIED")
        if not shared_package_contents_verified:
            blockers.append("SHARED_PACKAGE_CONTENTS_NOT_VERIFIED")
        return {
            "status": "READY" if not blockers else "BLOCKED",
            "registry_tables_present": True,
            "product_identity_present": product_identity_present,
            "passport_identity_present": passport_identity_present,
            "size_variant_count": size_variant_count,
            "declared_sku_identity_count": declared_sku_identity_count,
            "declared_variant_code_count": declared_variant_code_count,
            "validated_sku_binding_count": validated_sku_binding_count,
            "product_row_verified": product_row_verified,
            "passport_row_verified": passport_row_verified,
            "verified_sku_row_count": verified_sku_row_count,
            "verified_passport_link_count": verified_passport_link_count,
            "shared_package_contents_verified": shared_package_contents_verified,
            "required_size_variant_count": 6,
            "required_sku_row_count": 6,
            "required_passport_link_count": 6,
            "blockers": blockers,
            "decode_execution_allowed": False,
            "render_execution_allowed": False,
            "preview_execution_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "push_allowed": False,
        }
    except Exception:
        return blocked


def _size_from_registry(value: object) -> str | None:
    text_value = str(value or "")
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*[×xхXХ]\s*(\d+(?:[.,]\d+)?)", text_value)
    if not match:
        return None
    first = match.group(1).replace(".", ",")
    second = match.group(2).replace(".", ",")
    return f"{first}×{second}"


def _first_registry_value(row: dict, names: tuple[str, ...]) -> str | None:
    lookup = {str(key).strip().casefold(): value for key, value in row.items()}
    for name in names:
        value = lookup.get(name.casefold())
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _size_sort_key(value: object) -> tuple[float, float, str]:
    size = _size_from_registry(value) or str(value or "").replace(" ", "")
    match = re.search(r"(\d+(?:[.,]\d+)?)\D+(\d+(?:[.,]\d+)?)", size)
    if not match:
        return (float("inf"), float("inf"), size.casefold())
    first = float(match.group(1).replace(",", "."))
    second = float(match.group(2).replace(",", "."))
    return (first * second, max(first, second), size.casefold())


def _normalize_size_variant(value: object, source: str = "product_data") -> dict | None:
    if isinstance(value, str):
        row = {"size": value}
    elif isinstance(value, dict):
        row = dict(value)
    else:
        return None
    size = _size_from_registry(row.get("size") or row.get("Size"))
    if not size:
        return None
    seller_article = data_authority.first_exact_seller_article(
        row,
        ("seller_article", "article", "Артикул", "Артикул продавца", "Seller Article", "Vendor Code"),
    )
    wb_article = _first_registry_value(row, ("wb_article", "Артикул WB", "WB Article", "nmID"))
    sku_id = _first_registry_value(row, ("sku_id", "SKU ID"))
    variant_code = _first_registry_value(row, ("variant_code", "Variant Code"))
    normalized = {
        "size": size,
        "seller_article": seller_article,
        "wb_article": wb_article,
        "sku_id": sku_id,
        "variant_code": variant_code,
        "verified": bool(row.get("verified") or _verified_value(row.get("Verification State"))),
        "source": str(row.get("source") or source),
    }
    for field in (
        "lifecycle",
        "release_allowed",
        "source_id",
        "source_path",
        "source_sha256",
        "source_sheet",
        "source_row",
        "source_status",
        "barcode",
        "source_records",
        "format",
        "source_size",
        "width_cm",
        "height_cm",
    ):
        if row.get(field) is not None:
            normalized[field] = copy.deepcopy(row[field])
    return normalized


def _merge_size_variants(*groups: object) -> list[dict]:
    merged: dict[str, dict] = {}
    for group in groups:
        values = group if isinstance(group, (list, tuple)) else []
        for value in values:
            variant = _normalize_size_variant(value)
            if not variant:
                continue
            key = variant["size"].replace(" ", "").casefold()
            previous = merged.get(key, {})
            seller_article = data_authority.merge_exact_seller_article(
                previous.get("seller_article"),
                variant.get("seller_article"),
            )
            # Later accepted sources override only populated non-identity facts;
            # seller identity itself is reconciled above and never normalized.
            combined = {
                **previous,
                **{field: item for field, item in variant.items() if item not in (None, "")},
                "verified": bool(previous.get("verified") or variant.get("verified")),
            }
            if seller_article is None:
                combined.pop("seller_article", None)
            else:
                combined["seller_article"] = seller_article
            merged[key] = combined
    return sorted(merged.values(), key=lambda item: _size_sort_key(item.get("size")))


def _size_slug(value: object) -> str:
    normalized = (_size_from_registry(value) or str(value or "size")).replace(",", "p")
    slug = re.sub(r"[^0-9A-Za-zА-Яа-я]+", "x", normalized).strip("x").casefold()
    return slug or "size"


def _slide_output_id(slide: dict) -> str:
    return runtime_config.safe_filename_component(
        str(slide.get("render_id") or slide.get("id", "")).zfill(2),
        "slide output id",
    )


def _slide_name(slide: dict) -> str:
    return runtime_config.safe_filename_component(slide.get("name", ""), "slide name")


def _slide_filename(slide: dict, extension: str) -> str:
    safe_extension = runtime_config.safe_filename_component(extension, "file extension")
    return f"{_slide_output_id(slide)}_{_slide_name(slide)}.{safe_extension}"


def _slide_selected(slide: dict, selected: set[str] | None) -> bool:
    if selected is None:
        return True
    output_id = _slide_output_id(slide)
    base_id = str(slide.get("id", "")).zfill(2)
    return output_id in selected or base_id in selected


def expand_project_for_product(project: dict, product: dict) -> dict:
    """Expand the logical size slide into one stable output per size variant."""
    expanded = copy.deepcopy(project)
    slides: list[dict] = []
    variants = list(product.get("size_variants", []))
    for slide in expanded.get("slides", []):
        if str(slide.get("renderer", "")) != "sizes_hmos" or not variants:
            slides.append(slide)
            continue
        base_id = str(slide.get("id", "")).zfill(2)
        for variant in variants:
            dynamic = copy.deepcopy(slide)
            slug = _size_slug(variant.get("size"))
            dynamic["render_id"] = f"{base_id}-{slug}"
            dynamic["name"] = "Size"
            dynamic["current_size_variant"] = copy.deepcopy(variant)
            status_by_article = product.get("slide06_status_by_seller_article", {})
            if type(status_by_article) is dict:
                seller_article = variant.get("seller_article")
                status = status_by_article.get(seller_article)
                if type(status) is str and status:
                    dynamic["approved_seller_article_status"] = status
            dynamic["adaptive_glass_rects"] = []
            slides.append(dynamic)
    expanded["slides"] = slides
    return expanded


def registry_overlay_for_product(registry: dict[str, list[dict]], product: dict, artwork_stem: str) -> dict:
    """Resolve verified facts directly from the approved Product Registry."""
    product_identities = [
        _registry_identity(product.get(key), "product")
        for key in ("product_id", "registry_product_id")
        if key in product and product.get(key) is not None
    ]
    invalid_product_identity = bool(
        any(identity is None for identity in product_identities)
        or len({identity for identity in product_identities if identity}) > 1
    )
    requested_product_id = (
        product_identities[0]
        if product_identities and not invalid_product_identity
        else None
    )
    package_product_identity_explicit = requested_product_id is not None
    sku_identities = [
        _registry_identity(product.get(key), "sku")
        for key in ("sku_id", "registry_sku_id")
        if key in product and product.get(key) is not None
    ]
    selected_size = product.get("selected_size")
    product_variants = product.get("size_variants")
    selected_product_variants = [
        variant
        for variant in product_variants
        if type(variant) is dict and variant.get("size") == selected_size
    ] if type(product_variants) is list and type(selected_size) is str else []
    if (
        len(selected_product_variants) == 1
        and selected_product_variants[0].get("verified") is True
        and selected_product_variants[0].get("sku_id") is not None
    ):
        sku_identities.append(
            _registry_identity(selected_product_variants[0].get("sku_id"), "sku")
        )
    invalid_sku_identity = bool(
        any(identity is None for identity in sku_identities)
        or len({identity for identity in sku_identities if identity}) > 1
    )
    requested_sku_id = (
        sku_identities[0]
        if sku_identities and not invalid_sku_identity
        else None
    )
    claim_identity_explicit = bool(
        requested_product_id is not None and requested_sku_id is not None
    )
    skus = registry.get("SKUs", [])
    products = registry.get("Products", [])
    passports = registry.get("Product Passports", [])

    selected_sku_rows = [
        row for row in skus
        if type(row) is dict
        and _same_registry_identity(
            row.get("SKU ID"), requested_sku_id, "sku"
        )
    ]
    selected_sku = selected_sku_rows[0] if len(selected_sku_rows) == 1 else None
    if (
        selected_sku
        and requested_product_id is None
        and not invalid_product_identity
    ):
        requested_product_id = _registry_identity(
            selected_sku.get("Product ID"), "product"
        )

    if (
        requested_product_id is None
        and requested_sku_id is None
        and not invalid_product_identity
        and not invalid_sku_identity
    ):
        candidates: list[tuple[str, dict]] = []
        for table_name, rows in (("Products", products), ("SKUs", skus)):
            for row in rows:
                searchable = " | ".join(str(value) for value in row.values() if value is not None)
                if re.search(rf"(?<!\d){re.escape(artwork_stem)}(?!\d)", searchable):
                    candidates.append((table_name, row))
        candidate_product_ids = {
            _registry_identity(row.get("Product ID"), "product")
            for _, row in candidates
            if _registry_identity(row.get("Product ID"), "product") is not None
        }
        if len(candidate_product_ids) == 1:
            requested_product_id = next(iter(candidate_product_ids))
            sku_candidates = [row for table_name, row in candidates if table_name == "SKUs"]
            if len(sku_candidates) == 1:
                selected_sku = sku_candidates[0]
                requested_sku_id = _registry_identity(
                    selected_sku.get("SKU ID"), "sku"
                )

    product_rows = [
        row for row in products
        if type(row) is dict
        and _same_registry_identity(
            row.get("Product ID"), requested_product_id, "product"
        )
    ]
    product_row = product_rows[0] if len(product_rows) == 1 else None
    passport_rows = [
        row for row in passports
        if type(row) is dict
        and _same_registry_identity(
            row.get("Product ID"), requested_product_id, "product"
        )
    ]
    passport_row = (
        passport_rows[0]
        if len(passport_rows) == 1
        and (
            _exact_registry_verified(passport_rows[0].get("Verification Result"))
            and _exact_registry_verified(passport_rows[0].get("Passport Status"))
        )
        else None
    )
    sku_linked = bool(
        not invalid_product_identity
        and not invalid_sku_identity
        and selected_sku
        and requested_sku_id is not None
        and _same_registry_identity(
            selected_sku.get("SKU ID"), requested_sku_id, "sku"
        )
        and _same_registry_identity(
            selected_sku.get("Product ID"), requested_product_id, "product"
        )
    )
    product_verified = bool(
        product_row
        and _exact_registry_verified(product_row.get("Verification State"))
    )
    sku_verified = bool(
        sku_linked
        and _exact_registry_verified(selected_sku.get("Verification State"))
        and _exact_registry_verified(selected_sku.get("SKU Status"))
    )
    overlay: dict[str, object] = {
        "registry_sync": {
            "matched": bool(product_row or selected_sku or passport_row),
            "product_id": requested_product_id,
            "sku_id": requested_sku_id,
            "product_verified": product_verified,
            "sku_verified": sku_verified,
            "passport_verified": bool(passport_row),
        }
    }
    if product_verified:
        overlay["product_id"] = requested_product_id
    if sku_verified:
        overlay["sku_id"] = requested_sku_id

    shared_contents = _exact_shared_package_contents(
        registry,
        product,
        requested_product_id,
    )
    if (
        package_product_identity_explicit
        and not invalid_product_identity
        and not invalid_sku_identity
        and product_verified
        and shared_contents is not None
    ):
        overlay["package_contents"] = shared_contents
        overlay["package_contents_verified"] = True
        overlay["package_contents_authorized"] = True

    if passport_row:
        category = _clean_registry_label(passport_row.get("Category"))
        collection = _clean_registry_label(passport_row.get("Collection"))
        raw_material = passport_row.get("Material")
        raw_description = passport_row.get("Base Description")
        material = _clean_registry_label(raw_material)
        description = raw_description if type(raw_description) is str else ""
        if category:
            overlay["category"] = category
        if collection:
            overlay["collection"] = collection
            overlay["collection_approved"] = True
        if material:
            overlay["material"] = material
            overlay["materials_verified"] = True
        exact_claims = _exact_registry_claims(
            raw_material if type(raw_material) is str else None,
            description,
        )
        artwork_1042_claims = _exact_artwork_1042_registry_claims(
            registry,
            product,
            product_row,
            passport_row,
            selected_sku,
            shared_contents,
        )
        if artwork_1042_claims:
            exact_claims = {
                "canvas_feature_verified": True,
                "stretch_feature_verified": True,
                "print_feature_verified": True,
            }
        if exact_claims["canvas_feature_verified"]:
            overlay.update({"canvas_feature": "Холст на подрамнике", "canvas_feature_verified": True})
        if exact_claims["stretch_feature_verified"]:
            overlay.update({"stretch_feature": "Галерейная натяжка", "stretch_feature_verified": True})
        if exact_claims["print_feature_verified"]:
            overlay.update({"print_feature": "Цифровая печать", "print_feature_verified": True})
        if artwork_1042_claims:
            overlay.update(
                {
                    "mounting_feature": "Крепление в комплекте",
                    "mounting_feature_verified": True,
                }
            )
        if (
            claim_identity_explicit
            and product_verified
            and sku_verified
            and all(exact_claims.values())
        ):
            overlay["material_claims_authorized"] = True
    data_authority.assert_registry_overlay_has_no_variant_authority(overlay)
    return overlay


def apply_marketplace_copy_approval(
    product: dict,
    approval: dict[str, object],
) -> dict:
    """Apply one validated copy plan without granting an execution capability."""

    try:
        plan = marketplace_copy_authority.prepare_marketplace_copy_plan(
            approval,
            product,
        )
        serialized = marketplace_copy_authority.serialize_marketplace_copy_plan(plan)
    except marketplace_copy_authority.MarketplaceCopyAuthorityError:
        raise runtime_config.ConfigurationError(
            "marketplace copy approval does not match verified Product facts"
        ) from None
    result = dict(product)
    result.update(
        {
            "hero_title": plan.hero_title,
            "hero_subtitle": plan.hero_subtitle,
            "marketplace_name": plan.marketplace_name,
            "wb_picture_value": plan.wb_picture_value,
            "gift_title": plan.gift_title,
            "marketplace_copy_authorized": True,
            "marketplace_copy_plan": serialized,
            "slide06_status_by_seller_article": {
                plan.seller_article: plan.slide06_status,
            },
        }
    )
    return result


def apply_remaining_14_marketplace_copy_authority(
    product: dict,
    authority_bundle: dict[str, dict[str, object]],
) -> dict:
    """Attach one exact approved working-copy plan without execution rights."""

    try:
        if type(authority_bundle) is not dict or set(authority_bundle) != {
            "approval",
            "candidate",
        }:
            raise ValueError("invalid remaining-14 marketplace-copy bundle")
        plan = (
            remaining_14_marketplace_copy_authority
            .prepare_remaining_14_marketplace_copy_plan(
                authority_bundle["approval"],
                authority_bundle["candidate"],
                product,
            )
        )
        serialized = (
            remaining_14_marketplace_copy_authority
            .serialize_remaining_14_marketplace_copy_plan(plan)
        )
    except Exception:
        raise runtime_config.ConfigurationError(
            "remaining-14 marketplace copy does not match verified Product facts"
        ) from None
    marketplace_names = dict(plan.marketplace_names)
    result = dict(product)
    result.update(
        {
            "hero_title": plan.hero_title,
            "hero_subtitle": plan.primary_title,
            "marketplace_name": marketplace_names[plan.selected_size],
            "marketplace_names_by_size": marketplace_names,
            "artwork_title": plan.primary_title,
            "alternative_title": plan.alternative_title,
            "main_category": plan.main_category,
            "exact_plot": plan.exact_plot,
            "wb_picture_value": plan.wb_picture_value,
            "seo_rooms": list(plan.rooms),
            "seo_group_a": list(plan.seo_group_a),
            "seo_group_c": list(plan.seo_group_c),
            "seo_group_d": list(plan.seo_group_d),
            "seo_description_template": plan.description_template,
            "seo_description": plan.description,
            "marketplace_copy_authorized": True,
            "marketplace_copy_working_version": "1",
            "remaining_14_marketplace_copy_authorized": True,
            "remaining_14_marketplace_copy_plan": serialized,
        }
    )
    return result


def apply_size_slide_seller_article_approval(
    product: dict,
    approval: dict[str, object],
) -> dict:
    """Attach five exact Registry-backed lines without granting execution."""

    try:
        plan = (
            size_slide_seller_article_authority
            .prepare_size_slide_seller_article_plan(
                approval,
                product,
                product.get("slide06_status_by_seller_article"),
            )
        )
    except (
        size_slide_seller_article_authority
        .SizeSlideSellerArticleAuthorityError
    ):
        raise runtime_config.ConfigurationError(
            "size-slide seller-article approval does not match verified Product facts"
        ) from None
    result = dict(product)
    result.update(
        {
            "slide06_status_by_seller_article": dict(
                plan["status_by_seller_article"]
            ),
            "size_slide_seller_articles_authorized": True,
            "size_slide_seller_article_plan": plan,
        }
    )
    return result


def validate_applied_size_slide_seller_articles(product: object) -> None:
    """Translate the pure five-size authority failure into config failure."""

    try:
        size_slide_seller_article_authority.validate_applied_size_slide_seller_articles(
            product
        )
    except (
        size_slide_seller_article_authority
        .SizeSlideSellerArticleAuthorityError
    ):
        raise runtime_config.ConfigurationError(
            "applied size-slide seller articles failed point-of-use validation"
        ) from None


def apply_profile_prep_5_seller_article_approval(
    product: dict,
    approval: dict[str, object],
) -> dict:
    """Attach one exact six-line profile plan without granting execution."""

    try:
        plan = (
            profile_prep_5_seller_article_authority
            .prepare_profile_prep_5_seller_article_plan(approval, product)
        )
    except (
        profile_prep_5_seller_article_authority
        .ProfilePrep5SellerArticleAuthorityError
    ):
        raise runtime_config.ConfigurationError(
            "PROFILE_PREP_5 seller-article approval does not match verified Product facts"
        ) from None
    result = dict(product)
    result.update(
        {
            "slide06_status_by_seller_article": dict(
                plan["status_by_seller_article"]
            ),
            "profile_prep_5_seller_articles_authorized": True,
            "profile_prep_5_seller_article_plan": plan,
        }
    )
    return result


def validate_applied_profile_prep_5_seller_articles(product: object) -> None:
    """Translate the pure 24-binding authority failure into config failure."""

    try:
        profile_prep_5_seller_article_authority.validate_applied_profile_prep_5_seller_articles(
            product
        )
    except (
        profile_prep_5_seller_article_authority
        .ProfilePrep5SellerArticleAuthorityError
    ):
        raise runtime_config.ConfigurationError(
            "applied PROFILE_PREP_5 seller articles failed point-of-use validation"
        ) from None


def apply_matrix_prep_15_no_render_activation(
    product: dict,
    registry: dict[str, list[dict]],
    activation: dict[str, dict[str, object]],
) -> dict:
    """Apply only the exact approved Stage-15 content configuration."""

    try:
        if type(activation) is not dict or set(activation) != {
            "approval",
            "seller_request",
            "claim_request",
        }:
            raise ValueError("invalid activation bundle")
        approval = activation["approval"]
        seller_request = activation["seller_request"]
        claim_request = activation["claim_request"]
        matrix_prep_15_no_render_activation_authority.validate_approval(
            approval,
            seller_request,
            claim_request,
        )
        artwork_id = product.get("artwork_id")
        result = dict(product)
        if artwork_id in (
            matrix_prep_15_no_render_activation_authority
            .seller_request_authority.EXPECTED_ARTWORK_IDS
        ):
            seller_plan = (
                matrix_prep_15_no_render_activation_authority
                .prepare_seller_article_activation_plan(
                    approval,
                    seller_request,
                    claim_request,
                    result,
                )
            )
            result.update(
                {
                    "slide06_status_by_seller_article": dict(
                        seller_plan["status_by_seller_article"]
                    ),
                    "matrix_prep_15_seller_articles_authorized": True,
                    "matrix_prep_15_seller_article_plan": seller_plan,
                }
            )
        if artwork_id in (
            matrix_prep_15_no_render_activation_authority
            .claim_request_authority.EXPECTED_PRODUCTS
        ):
            claim_plan = (
                matrix_prep_15_no_render_activation_authority
                .prepare_registry_claim_activation_plan(
                    approval,
                    seller_request,
                    claim_request,
                    result,
                    registry,
                )
            )
            result.update(claim_plan["proposed_overlay"])
            result.update(
                {
                    "matrix_prep_15_registry_claims_authorized": True,
                    "matrix_prep_15_registry_claim_plan": claim_plan,
                }
            )
        matrix_prep_15_no_render_activation_authority.validate_applied_product(
            result
        )
        return result
    except Exception:
        raise runtime_config.ConfigurationError(
            "MATRIX_PREP_15 no-render activation does not match verified Product facts"
        ) from None


def validate_applied_matrix_prep_15_no_render_activation(
    product: object,
) -> None:
    """Translate the exact pure Stage-15 activation failure to config failure."""

    try:
        matrix_prep_15_no_render_activation_authority.validate_applied_product(
            product
        )
    except (
        matrix_prep_15_no_render_activation_authority
        .MatrixPrep15NoRenderActivationAuthorityError
    ):
        raise runtime_config.ConfigurationError(
            "applied MATRIX_PREP_15 no-render activation failed point-of-use validation"
        ) from None


def validate_applied_marketplace_copy(product: object) -> None:
    """Revalidate the applied copy and visible fields at point of use."""

    if (
        type(product) is dict
        and product.get("remaining_14_marketplace_copy_authorized") is True
    ):
        try:
            remaining_14_marketplace_copy_authority.validate_applied_remaining_14_marketplace_copy(
                product
            )
            validate_applied_matrix_prep_15_no_render_activation(product)
            return
        except Exception:
            raise runtime_config.ConfigurationError(
                "applied remaining-14 marketplace copy failed point-of-use validation"
            ) from None
    try:
        if type(product) is not dict:
            raise ValueError("product is not an exact mapping")
        plan = marketplace_copy_authority.deserialize_marketplace_copy_plan(
            product.get("marketplace_copy_plan")
        )
        status_by_article = product.get("slide06_status_by_seller_article")
        size_articles_authorized = (
            product.get("size_slide_seller_articles_authorized") is True
        )
        status_valid = (
            type(status_by_article) is dict
            and (
                (
                    not size_articles_authorized
                    and status_by_article == {plan.seller_article: plan.slide06_status}
                )
                or (
                    size_articles_authorized
                    and status_by_article.get(plan.seller_article)
                    == plan.slide06_status
                )
            )
        )
        valid = (
            product.get("artwork_id") == plan.artwork_id
            and product.get("selected_size") == plan.selected_size
            and product.get("hero_title") == plan.hero_title
            and product.get("hero_subtitle") == plan.hero_subtitle
            and product.get("marketplace_name") == plan.marketplace_name
            and product.get("wb_picture_value") == plan.wb_picture_value
            and product.get("gift_title") == plan.gift_title
            and product.get("marketplace_copy_authorized") is True
            and status_valid
            and product.get("material_claims_authorized") is True
            and tuple(
                product.get(field)
                for field, _ in marketplace_copy_authority.REQUIRED_FEATURE_FIELDS
            )
            == plan.feature_labels
            and all(
                product.get(verified_field) is True
                for _, verified_field in marketplace_copy_authority.REQUIRED_FEATURE_FIELDS
            )
        )
    except Exception:
        valid = False
    if not valid:
        raise runtime_config.ConfigurationError(
            "applied marketplace copy failed point-of-use validation"
        )
    if product.get("size_slide_seller_articles_authorized") is True:
        validate_applied_size_slide_seller_articles(product)


def product_for_artwork(
    catalog: dict,
    artwork_stem: str,
    registry: dict[str, list[dict]] | None = None,
    marketplace_approval: dict[str, object] | None = None,
    size_slide_seller_article_approval: dict[str, object] | None = None,
    profile_prep_5_seller_article_approval: dict[str, object] | None = None,
    matrix_prep_15_no_render_activation: dict[
        str, dict[str, object]
    ] | None = None,
    remaining_14_marketplace_copy: dict[
        str, dict[str, object]
    ] | None = None,
) -> dict:
    product = dict(catalog.get("default", {}))
    product.update(catalog.get("artworks", {}).get(artwork_stem, {}))
    for field in data_authority.PROTECTED_REGISTRY_FACT_FIELDS:
        product.pop(field, None)
    product["artwork_id"] = artwork_stem
    manual_variants = _merge_size_variants(
        [{"size": value, "source": "available_sizes"} for value in product.get("available_sizes", []) if value],
        product.get("size_variants", []),
    )
    if registry is not None:
        legacy_adapter = registry.get("_size_adapter", {})
        if not isinstance(legacy_adapter, dict) or any(
            legacy_adapter.get(field)
            for field in ("sources", "artworks", "conflicts", "global_errors")
        ):
            raise data_authority.DataAuthorityError(
                "legacy size adapter data is not authorized by the accepted binding contract"
            )
        overlay = registry_overlay_for_product(registry, product, artwork_stem)
        product.update(overlay)
        product["size_variants"] = manual_variants
        product["size_data_conflicts"] = []
        product["size_data_sync"] = {
            "status": "PASS",
            "variant_count": len(product["size_variants"]),
            "published_count": sum(item.get("lifecycle") == "published" for item in product["size_variants"]),
            "future_count": sum(item.get("lifecycle") == "future" for item in product["size_variants"]),
        }
    else:
        product["size_variants"] = manual_variants
    product["available_sizes"] = [item["size"] for item in product.get("size_variants", [])]
    if (
        marketplace_approval is not None
        and marketplace_approval.get("artwork_id") == artwork_stem
    ):
        product = apply_marketplace_copy_approval(product, marketplace_approval)
    if (
        size_slide_seller_article_approval is not None
        and size_slide_seller_article_approval.get("artwork_id") == artwork_stem
    ):
        product = apply_size_slide_seller_article_approval(
            product,
            size_slide_seller_article_approval,
        )
    if (
        profile_prep_5_seller_article_approval is not None
        and artwork_stem
        in profile_prep_5_seller_article_approval.get("artwork_ids", [])
    ):
        product = apply_profile_prep_5_seller_article_approval(
            product,
            profile_prep_5_seller_article_approval,
        )
    if (
        matrix_prep_15_no_render_activation is not None
        and artwork_stem
        in matrix_prep_15_no_render_activation_authority
        .EXPECTED_SELLER_ACTIVATION["artwork_ids"]
        + matrix_prep_15_no_render_activation_authority
        .EXPECTED_CLAIM_ACTIVATION["artwork_ids"]
    ):
        if registry is None:
            raise runtime_config.ConfigurationError(
                "MATRIX_PREP_15 activation requires the exact Approved Registry"
            )
        product = apply_matrix_prep_15_no_render_activation(
            product,
            registry,
            matrix_prep_15_no_render_activation,
        )
    if (
        remaining_14_marketplace_copy is not None
        and artwork_stem
        in remaining_14_marketplace_copy_authority.EXPECTED_ARTWORK_IDS
    ):
        product = apply_remaining_14_marketplace_copy_authority(
            product,
            remaining_14_marketplace_copy,
        )
    return product


def load_font(size: int, preferred: str = "georgia.ttf") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        preferred,
        str(Path("C:/Windows/Fonts") / preferred),
        "arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _srgb_luminance(color: np.ndarray | tuple[int, int, int]) -> float:
    rgb = np.asarray(color, dtype=np.float32) / 255.0
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return float(np.dot(linear, np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)))


def _contrast_ratio(first: np.ndarray | tuple[int, int, int], second: np.ndarray | tuple[int, int, int]) -> float:
    first_luma = _srgb_luminance(first)
    second_luma = _srgb_luminance(second)
    lighter, darker = max(first_luma, second_luma), min(first_luma, second_luma)
    return (lighter + 0.05) / (darker + 0.05)


def adaptive_text_color(
    base_color: tuple[int, int, int],
    background: np.ndarray,
    min_ratio: float = 4.2,
) -> tuple[int, int, int]:
    """Move a text color only as far as necessary to remain readable."""
    if background.size == 0:
        return base_color
    sample = cv2.resize(background, (32, 32), interpolation=cv2.INTER_AREA)
    background_rgb = np.median(sample.reshape(-1, 3), axis=0)
    current = np.asarray(base_color, dtype=np.float32)
    if _contrast_ratio(current, background_rgb) >= min_ratio:
        return tuple(int(round(value)) for value in current)
    black = np.zeros(3, dtype=np.float32)
    white = np.full(3, 255.0, dtype=np.float32)
    target = black if _contrast_ratio(black, background_rgb) >= _contrast_ratio(white, background_rgb) else white
    for amount in np.linspace(0.08, 0.58, 11):
        candidate = current * (1.0 - amount) + target * amount
        if _contrast_ratio(candidate, background_rgb) >= min_ratio:
            return tuple(int(round(value)) for value in candidate)
    candidate = current * 0.42 + target * 0.58
    return tuple(int(round(value)) for value in candidate)


def adapt_glass_card_contrast(
    image: np.ndarray,
    slide: dict,
    accent_rgb: np.ndarray | None,
) -> np.ndarray:
    """Stabilize glass surfaces and their gold/dark details for every artwork palette."""
    rects = slide.get("adaptive_glass_rects", [])
    if not rects:
        return image
    result = image.astype(np.float32).copy()
    # Source-independent slides use a deterministic neutral midpoint.  Their
    # pixels must never change merely because another channel's Artwork does.
    accent_luma = 0.50 if accent_rgb is None else _srgb_luminance(accent_rgb)
    target_luma = float(np.clip(0.805 + (0.50 - accent_luma) * 0.075, 0.775, 0.835))
    max_adjustment = float(slide.get("adaptive_glass_max_adjustment", 0.045))
    height, width = image.shape[:2]
    for rect in rects:
        x0, y0, x1, y1 = [int(value) for value in rect]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(width, x1), min(height, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        region = result[y0:y1, x0:x1]
        rgb = np.clip(region, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        luma = np.dot(region / 255.0, np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
        shape = Image.new("L", (x1 - x0, y1 - y0), 0)
        shape_draw = ImageDraw.Draw(shape)
        inset = max(5, int(round(min(x1 - x0, y1 - y0) * 0.025)))
        radius = max(18, int(round(min(x1 - x0, y1 - y0) * 0.105)))
        shape_draw.rounded_rectangle(
            (inset, inset, x1 - x0 - inset - 1, y1 - y0 - inset - 1),
            radius=radius,
            fill=255,
        )
        shape_mask = np.asarray(shape, dtype=np.float32) / 255.0
        shape_mask = cv2.GaussianBlur(shape_mask, (0, 0), sigmaX=2.0, sigmaY=2.0)
        surface = ((hsv[..., 1] < 80) & (luma > 0.46)).astype(np.float32)
        smoothing = max(3.0, min(x1 - x0, y1 - y0) * 0.025)
        surface = cv2.GaussianBlur(surface, (0, 0), sigmaX=smoothing, sigmaY=smoothing)
        glass_mask = np.clip(shape_mask * surface, 0.0, 1.0)
        current_luma = float(np.median(luma[glass_mask > 0.25])) if np.any(glass_mask > 0.25) else float(np.median(luma))
        delta = float(np.clip(target_luma - current_luma, -max_adjustment, max_adjustment))
        if delta >= 0:
            amount = min(max_adjustment, delta / max(0.08, 1.0 - current_luma))
            adjusted = region * (1.0 - amount) + 255.0 * amount
        else:
            amount = min(max_adjustment, -delta / max(0.08, current_luma))
            adjusted = region * (1.0 - amount)
        region = region * (1.0 - glass_mask[..., None]) + adjusted * glass_mask[..., None]

        # Keep gold dividers/icons legible on the corrected glass, without recolouring the design.
        rgb = np.clip(region, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        gold_mask = (
            (hsv[..., 0] >= 7)
            & (hsv[..., 0] <= 35)
            & (hsv[..., 1] >= 45)
            & (hsv[..., 2] >= 65)
        ).astype(np.float32)
        gold_mask = cv2.GaussianBlur(gold_mask, (0, 0), sigmaX=0.45, sigmaY=0.45) * shape_mask
        gold_target = np.array([151, 105, 48], dtype=np.float32) if target_luma > 0.80 else np.array([205, 157, 78], dtype=np.float32)
        gold_amount = 0.14
        gold_adjusted = region * (1.0 - gold_amount) + gold_target[None, None, :] * gold_amount
        region = region * (1.0 - gold_mask[..., None]) + gold_adjusted * gold_mask[..., None]
        result[y0:y1, x0:x1] = region
    return np.clip(result, 0, 255).astype(np.uint8)


def _slide_source_dependency_kind(slide: dict) -> str:
    """Use the fixed logical partition; unknown IDs conservatively need Artwork."""

    if type(slide) is not dict or type(slide.get("id")) is not str:
        return "SHARED_ARTWORK_PIXELS"
    logical_id = slide["id"]
    if logical_id == "06":
        return "EXACT_SIZE_GEOMETRY_EVIDENCE"
    if logical_id in NON_ARTWORK_PIXEL_SLIDE_IDS:
        return "SOURCE_INDEPENDENT"
    return "SHARED_ARTWORK_PIXELS"


def _slide_consumes_artwork_pixels(slide: dict) -> bool:
    return _slide_source_dependency_kind(slide) == "SHARED_ARTWORK_PIXELS"


def _slide_artwork_accent(
    slide: dict,
    accent_rgb: np.ndarray | None,
) -> np.ndarray | None:
    """Keep Artwork-derived color strictly inside the fixed pixel channel."""

    return accent_rgb if _slide_consumes_artwork_pixels(slide) else None


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> str:
    lines: list[str] = []
    for paragraph in str(text).splitlines() or [str(text)]:
        words = paragraph.split()
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and draw.textbbox((0, 0), candidate, font=font)[2] > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        lines.append(current)
    return "\n".join(lines)


def balanced_wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    width: int,
    max_lines: int = 4,
    preferred_lines: int | None = None,
) -> str:
    """Choose optical line breaks instead of accepting the first greedy fit."""
    paragraphs = str(text).splitlines() or [str(text)]
    balanced_paragraphs: list[str] = []
    for paragraph in paragraphs:
        words = paragraph.split()
        if len(words) <= 1:
            balanced_paragraphs.append(paragraph)
            continue
        full_width = draw.textbbox((0, 0), paragraph, font=font)[2]
        natural_lines = max(1, int(np.ceil(full_width / max(1, width * 0.86))))
        target_lines = int(np.clip(preferred_lines or natural_lines, 1, min(max_lines, len(words))))
        best_lines: list[str] | None = None
        best_score = float("inf")
        maximum_lines = min(max_lines, len(words))
        for line_count in range(1, maximum_lines + 1):
            for breaks in combinations(range(1, len(words)), line_count - 1):
                indices = (0, *breaks, len(words))
                lines = [" ".join(words[indices[i]:indices[i + 1]]) for i in range(line_count)]
                widths = [draw.textbbox((0, 0), line, font=font)[2] for line in lines]
                if any(value > width for value in widths):
                    continue
                normalized = np.asarray(widths, dtype=np.float32) / max(1.0, float(width))
                raggedness = float(np.mean((1.0 - normalized) ** 2))
                imbalance = float(np.var(normalized))
                orphan = 0.55 if len(words[indices[-2]:indices[-1]]) == 1 and normalized[-1] < 0.34 else 0.0
                line_penalty = abs(line_count - target_lines) * 0.18
                final_line_penalty = max(0.0, 0.42 - float(normalized[-1])) * 0.70
                score = raggedness * 0.62 + imbalance * 0.55 + orphan + line_penalty + final_line_penalty
                if score < best_score:
                    best_score = score
                    best_lines = lines
        balanced_paragraphs.append("\n".join(best_lines) if best_lines else wrap_text(draw, paragraph, font, width))
    return "\n".join(balanced_paragraphs)


def fit_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text_value: str,
    preferred_font: str,
    max_size: int,
    min_size: int,
    max_width: int,
    max_height: int,
    spacing: int,
) -> tuple[ImageFont.ImageFont, str]:
    """Fit text inside a fixed layout box without clipping or edge collisions."""
    for size in range(int(max_size), int(min_size) - 1, -1):
        font = load_font(size, preferred_font)
        wrapped = wrap_text(draw, text_value, font, max_width)
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=spacing)
        if (bbox[2] - bbox[0]) <= max_width and (bbox[3] - bbox[1]) <= max_height:
            return font, wrapped
    font = load_font(int(min_size), preferred_font)
    return font, wrap_text(draw, text_value, font, max_width)


def apply_product_text_overlays(image: np.ndarray, slide: dict, product: dict) -> np.ndarray:
    overlays = slide.get("text_overlays", [])
    if not overlays:
        return image
    result = image.copy()
    for overlay in overlays:
        field = overlay.get("field")
        if not field:
            continue
        if field in product:
            value = str(product[field])
        elif overlay.get("always_draw", False) and overlay.get("default_text"):
            value = str(overlay["default_text"])
        else:
            continue
        if value == str(overlay.get("default_text", value)) and not overlay.get("always_draw", False):
            continue
        x0, y0, x1, y1 = [int(value) for value in overlay["rect"]]
        if not overlay.get("clean_plate", False):
            region = result[y0:y1, x0:x1]
            gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY)
            threshold = int(overlay.get("erase_threshold", 155))
            mask = np.where(gray < threshold, 255, 0).astype(np.uint8)
            mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
            result[y0:y1, x0:x1] = cv2.inpaint(region, mask, 5, cv2.INPAINT_TELEA)
        pil = Image.fromarray(result)
        draw = ImageDraw.Draw(pil)
        spacing = int(overlay.get("line_spacing", 4))
        font, wrapped = fit_wrapped_text(
            draw,
            value,
            overlay.get("font", "georgia.ttf"),
            int(overlay.get("font_size", 48)),
            int(overlay.get("min_font_size", 30)),
            x1 - x0,
            y1 - y0,
            spacing,
        )
        base_color = tuple(int(channel) for channel in overlay.get("color", [78, 73, 68]))
        color = adaptive_text_color(
            base_color,
            result[y0:y1, x0:x1],
            float(overlay.get("min_contrast_ratio", 4.2)),
        )
        draw.multiline_text(
            (x0, y0),
            wrapped,
            font=font,
            fill=color,
            spacing=spacing,
        )
        result = np.asarray(pil, dtype=np.uint8)
    return result


def apply_hero_feature_overlays(image: np.ndarray, slide: dict, product: dict) -> np.ndarray:
    """Draw only verified Hero benefits; Preview uses a neutral disclosure."""
    overlays = slide.get("feature_overlays", [])
    if not overlays:
        return image
    pil = Image.fromarray(image)
    draw = ImageDraw.Draw(pil)
    verified_states = [
        bool(product.get(str(overlay.get("verified_field", "")), False))
        for overlay in overlays
    ]
    if not any(verified_states):
        global_status = str(slide.get("unverified_feature_status", "Характеристики уточняются"))
        font = load_font(22, "georgia.ttf")
        bbox = draw.textbbox((0, 0), global_status, font=font)
        center_x, y = [float(value) for value in slide.get("unverified_feature_status_center", [543, 1136])]
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        pad_x, pad_y = 24, 9
        left = center_x - text_width / 2 - pad_x
        right = center_x + text_width / 2 + pad_x
        bottom = y + text_height + pad_y * 2
        draw.rounded_rectangle(
            (left, y, right, bottom),
            radius=18,
            fill=(241, 235, 224),
            outline=(198, 164, 107),
            width=1,
        )
        draw.text(
            (center_x - text_width / 2, y + pad_y - bbox[1]),
            global_status,
            font=font,
            fill=(99, 91, 84),
        )
        return np.asarray(pil, dtype=np.uint8)
    for overlay in overlays:
        verified = bool(product.get(str(overlay.get("verified_field", "")), False))
        field = str(overlay.get("field", ""))
        label = str(product.get(field, "")).strip() if verified else "Уточняется"
        if not label:
            label = "Уточняется"
            verified = False
        center_x, y = [float(value) for value in overlay.get("center", [0, 0])]
        max_width = int(overlay.get("width", 190))
        preferred = "georgia.ttf" if verified else "arial.ttf"
        base_color = (82, 77, 72) if verified else (116, 106, 96)
        region_x0 = max(0, int(center_x - max_width / 2))
        region_x1 = min(image.shape[1], int(center_x + max_width / 2))
        region_y0 = max(0, int(y))
        region_y1 = min(image.shape[0], int(y + 70))
        color = adaptive_text_color(base_color, image[region_y0:region_y1, region_x0:region_x1], 4.0)
        font, wrapped = fit_wrapped_text(
            draw,
            label,
            preferred,
            28 if verified else 24,
            19,
            max_width,
            64,
            2,
        )
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=2, align="center")
        draw.multiline_text(
            (center_x - (bbox[2] - bbox[0]) / 2, y),
            wrapped,
            font=font,
            fill=color,
            spacing=2,
            align="center",
        )
    return np.asarray(pil, dtype=np.uint8)


def ensure_layer_assets(slide: dict, template: np.ndarray) -> dict:
    """Persist reusable masks/light map for inspection and future layout edits."""
    if slide.get("renderer") not in {"artwork_quads", "artwork_crops"}:
        return {}
    layer_dir = RUNTIME_ROOT / "generated_masks" / "layered_templates" / "masks"
    layer_dir.mkdir(parents=True, exist_ok=True)
    slide_id = runtime_config.safe_filename_component(
        str(slide["id"]).zfill(2), "layer slide id"
    )
    format_key = runtime_config.safe_filename_component(
        slide.get("_format_key", "vertical"), "layer format key"
    )
    if format_key != "vertical":
        slide_id = f"{slide_id}_{format_key}"
    height, width = template.shape[:2]
    manifest: dict[str, object] = {"slide": slide_id, "placements": []}
    for index, placement in enumerate(slide.get("placements", []), start=1):
        front = hero.polygon_mask((width, height), np.asarray(placement["quad"], dtype=np.float32))
        front_path = layer_dir / f"{slide_id}_front_{index}.png"
        hero.save_gray(front_path, front)
        item: dict[str, str] = {"front": front_path.name}
        object_mask = front
        for edge_name, edge_key in (
            ("right_side", "right_side_quad"),
            ("top_side", "top_side_quad"),
            ("bottom_side", "bottom_side_quad"),
        ):
            if edge_key not in placement:
                continue
            side = hero.polygon_mask(
                (width, height),
                np.asarray(placement[edge_key], dtype=np.float32),
            )
            side_path = layer_dir / f"{slide_id}_{edge_name}_{index}.png"
            hero.save_gray(side_path, side)
            item[edge_name] = side_path.name
            object_mask = np.maximum(object_mask, side)
        object_path = layer_dir / f"{slide_id}_object_{index}.png"
        hero.save_gray(object_path, object_mask)
        item["object"] = object_path.name
        manifest["placements"].append(item)
    luma = np.dot(template[..., :3], np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    lightmap = cv2.GaussianBlur(luma, (0, 0), sigmaX=28.0, sigmaY=28.0)
    lightmap = np.clip(lightmap, 0, 255).astype(np.uint8)
    lightmap_path = layer_dir / f"{slide_id}_lightmap.png"
    hero.save_gray(lightmap_path, lightmap)
    manifest["lightmap"] = lightmap_path.name
    manifest_path = layer_dir / f"{slide_id}_layers.json"
    with manifest_path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    return manifest


def robust_luminance(image: np.ndarray) -> float:
    rgb = image.astype(np.float32) / 255.0
    luminance = np.dot(rgb[..., :3], np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    low, high = np.percentile(luminance, [8, 92])
    trimmed = luminance[(luminance >= low) & (luminance <= high)]
    return float(np.mean(trimmed)) if trimmed.size else float(np.mean(luminance))


def extract_quad_reference(
    image: np.ndarray,
    quad: np.ndarray,
    target_size: tuple[int, int] = (240, 320),
) -> np.ndarray:
    width, height = target_size
    destination = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(quad.astype(np.float32), destination)
    return cv2.warpPerspective(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def normalized_feature(feature: np.ndarray) -> np.ndarray:
    low, high = np.percentile(feature, [5, 95])
    return np.clip((feature - low) / max(1e-6, high - low), 0.0, 1.0)


def load_project_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_project(project: dict, runtime_root: Path) -> tuple[Path, Path]:
    repository = runtime_config.resolve_operational_path(
        runtime_root,
        project["repository_root"],
        "repository_root",
    )
    references = runtime_config.resolve_contained_child(
        repository,
        project["approved_reference_directory"],
        "approved_reference_directory",
    )
    registry = runtime_config.resolve_contained_child(
        repository,
        project["product_registry"],
        "product_registry",
    )
    if not repository.is_dir():
        raise FileNotFoundError("Configured HMOS repository was not found")
    if not references.is_dir():
        raise FileNotFoundError("Configured approved reference set was not found")
    if not registry.is_file():
        raise FileNotFoundError("Configured Product Registry was not found")
    return repository, references


def _artwork_key(value: object) -> str | None:
    text_value = str(value or "").strip()
    if re.fullmatch(r"\d+(?:\.0+)?", text_value):
        return str(int(float(text_value)))
    match = re.fullmatch(r"(?:КИ|KI)?\s*(\d+)", text_value, flags=re.IGNORECASE)
    return match.group(1) if match else None


def _comparable_source_value(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    text_value = str(value).strip()
    return text_value or None


def _size_variant_conflict_fields(existing: dict, incoming: dict) -> list[str]:
    differences = []
    try:
        data_authority.merge_exact_seller_article(
            existing.get("seller_article"),
            incoming.get("seller_article"),
        )
    except data_authority.DataAuthorityError:
        differences.append("seller_article")
    differences.extend(
        field
        for field in ("wb_article", "barcode")
        if existing.get(field) not in (None, "")
        and incoming.get(field) not in (None, "")
        and _comparable_source_value(existing.get(field))
        != _comparable_source_value(incoming.get(field))
    )
    return differences


def _xlsx_column_index(reference: str) -> int:
    letters = re.match(r"[A-Za-z]+", reference)
    if not letters:
        return 0
    index = 0
    for character in letters.group(0).upper():
        index = index * 26 + ord(character) - 64
    return max(0, index - 1)


def _native_xlsx_rows(path: Path, sheet_name: str, minimum_row: int = 1):
    """Stream cached XLSX values using only the Python standard library."""
    spreadsheet_ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    document_rel_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package_rel_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    with zipfile.ZipFile(path) as archive:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared_root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in shared_root.findall(f"{{{spreadsheet_ns}}}si"):
                shared_strings.append("".join(node.text or "" for node in item.iter(f"{{{spreadsheet_ns}}}t")))
        workbook_root = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        relationship_id = None
        for sheet in workbook_root.findall(f".//{{{spreadsheet_ns}}}sheet"):
            if sheet.attrib.get("name") == sheet_name:
                relationship_id = sheet.attrib.get(f"{{{document_rel_ns}}}id")
                break
        if not relationship_id:
            raise ValueError(f"sheet_not_found:{sheet_name}")
        relationships_root = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = None
        for relationship in relationships_root.findall(f"{{{package_rel_ns}}}Relationship"):
            if relationship.attrib.get("Id") == relationship_id:
                target = relationship.attrib.get("Target")
                break
        if not target:
            raise ValueError(f"sheet_relationship_missing:{sheet_name}")
        sheet_path = target.lstrip("/")
        if not sheet_path.startswith("xl/"):
            sheet_path = f"xl/{sheet_path}"
        with archive.open(sheet_path) as stream:
            for _, element in ElementTree.iterparse(stream, events=("end",)):
                if element.tag != f"{{{spreadsheet_ns}}}row":
                    continue
                row_number = int(element.attrib.get("r", "0") or 0)
                if row_number >= minimum_row:
                    cells: dict[int, object] = {}
                    for cell in element.findall(f"{{{spreadsheet_ns}}}c"):
                        column = _xlsx_column_index(cell.attrib.get("r", "A1"))
                        cell_type = cell.attrib.get("t", "n")
                        if cell_type == "inlineStr":
                            value: object = "".join(node.text or "" for node in cell.iter(f"{{{spreadsheet_ns}}}t"))
                        else:
                            node = cell.find(f"{{{spreadsheet_ns}}}v")
                            raw = node.text if node is not None else None
                            if raw is None:
                                value = None
                            elif cell_type == "s":
                                value = shared_strings[int(raw)]
                            elif cell_type in {"str", "e"}:
                                value = raw
                            elif cell_type == "b":
                                value = raw == "1"
                            else:
                                try:
                                    number = float(raw)
                                    value = int(number) if number.is_integer() else number
                                except ValueError:
                                    value = raw
                        cells[column] = value
                    maximum_column = max(cells, default=-1)
                    yield row_number, [cells.get(index) for index in range(maximum_column + 1)]
                element.clear()


def load_size_variant_sources(repository: Path, project: dict) -> dict:
    """Read immutable project outputs without changing HMOS_REPOSITORY."""
    source_specs = list(project.get("size_variant_sources", []))
    if not source_specs:
        return {
            "status": "DISABLED_CURRENT_AUTHORITY",
            "sources": [],
            "artworks": {},
            "conflicts": [],
            "global_errors": [],
            "cache_hit": False,
        }
    signature_sources = []
    for spec in source_specs:
        path = (repository / Path(str(spec.get("path", "")))).resolve()
        stat = path.stat() if path.is_file() else None
        signature_sources.append(
            {
                "spec": spec,
                "resolved_path": str(path),
                "size": stat.st_size if stat else None,
                "mtime_ns": stat.st_mtime_ns if stat else None,
            }
        )
    signature = hashlib.sha256(
        json.dumps(signature_sources, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()
    cache_path = RUNTIME_ROOT / "size_variant_source_cache.json"
    if cache_path.is_file():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            if cached.get("version") == SIZE_SOURCE_CACHE_VERSION and cached.get("signature") == signature:
                adapter = dict(cached.get("adapter", {}))
                adapter["cache_hit"] = True
                for source in adapter.get("sources", []):
                    source["cache_hit"] = True
                return adapter
        except (OSError, json.JSONDecodeError):
            pass
    try:
        from openpyxl import load_workbook
    except ImportError:
        load_workbook = None

    adapter: dict = {"status": "PASS", "sources": [], "artworks": {}, "conflicts": [], "global_errors": []}
    repository_root = repository.resolve()
    merged: dict[tuple[str, str], dict] = {}
    for spec in source_specs:
        source_id = str(spec.get("id") or "unnamed_source")
        source_path = (repository / Path(str(spec.get("path", "")))).resolve()
        metadata = {
            "id": source_id,
            "lifecycle": str(spec.get("lifecycle") or "unknown"),
            "configured_path": str(spec.get("path", "")),
            "path": str(source_path),
            "sheet": str(spec.get("sheet", "")),
            "expected_sha256": str(spec.get("expected_sha256") or "").casefold() or None,
            "sha256": None,
            "hash_match": False,
            "data_rows": 0,
            "matched_rows": 0,
            "artwork_count": 0,
            "status": "PASS",
        }
        adapter["sources"].append(metadata)
        if source_path != repository_root and repository_root not in source_path.parents:
            metadata["status"] = "BLOCKED_PATH_OUTSIDE_REPOSITORY"
            adapter["global_errors"].append(f"{source_id}:path_outside_repository")
            continue
        if not source_path.is_file():
            metadata["status"] = "BLOCKED_FILE_MISSING"
            adapter["global_errors"].append(f"{source_id}:file_missing")
            continue
        actual_sha256 = file_sha256(source_path).casefold()
        metadata["sha256"] = actual_sha256
        metadata["hash_match"] = not metadata["expected_sha256"] or actual_sha256 == metadata["expected_sha256"]
        if not metadata["hash_match"]:
            metadata["status"] = "BLOCKED_HASH_MISMATCH"
            adapter["global_errors"].append(f"{source_id}:sha256_mismatch")
            continue
        try:
            sheet_name = metadata["sheet"]
            header_row = int(spec.get("header_row", 1))
            if load_workbook is not None:
                workbook = load_workbook(source_path, read_only=True, data_only=True)
                if sheet_name not in workbook.sheetnames:
                    raise ValueError(f"sheet_not_found:{sheet_name}")
                sheet = workbook[sheet_name]
                headers = [str(cell.value).strip() if cell.value is not None else "" for cell in next(sheet.iter_rows(min_row=header_row, max_row=header_row))]
                row_iterator = (
                    (excel_row, values)
                    for excel_row, values in enumerate(sheet.iter_rows(min_row=header_row + 1, values_only=True), start=header_row + 1)
                )
            else:
                native_rows = _native_xlsx_rows(source_path, sheet_name, minimum_row=header_row)
                _, header_values = next(native_rows)
                headers = [str(value).strip() if value is not None else "" for value in header_values]
                row_iterator = native_rows
            required_fields = [
                str(spec.get("artwork_field", "Artwork")),
                str(spec.get("size_field", "Размер")),
                str(spec.get("seller_article_field", "Артикул продавца")),
            ]
            missing_headers = [field for field in required_fields if field not in headers]
            if missing_headers:
                raise ValueError(f"missing_headers:{','.join(missing_headers)}")
            source_artworks: set[str] = set()
            for excel_row, values in row_iterator:
                if not any(value is not None for value in values):
                    continue
                metadata["data_rows"] += 1
                row = {header: value for header, value in zip(headers, values) if header}
                artwork_id = _artwork_key(row.get(str(spec.get("artwork_field", "Artwork"))))
                size = _size_from_registry(row.get(str(spec.get("size_field", "Размер"))))
                if not artwork_id or not size:
                    continue
                metadata["matched_rows"] += 1
                source_artworks.add(artwork_id)
                lifecycle = str(spec.get("lifecycle") or "unknown")
                release_allowed = lifecycle == "published"
                required_statuses = dict(spec.get("release_required", {}))
                if required_statuses:
                    release_allowed = all(
                        str(row.get(field) or "").strip().casefold()
                        in {str(value).strip().casefold() for value in allowed}
                        for field, allowed in required_statuses.items()
                    )
                status_fields = [str(field) for field in spec.get("status_fields", [])]
                source_status = {field: _comparable_source_value(row.get(field)) for field in status_fields}
                source_record = {
                    "source_id": source_id,
                    "path": str(source_path),
                    "sha256": actual_sha256,
                    "sheet": sheet_name,
                    "row": excel_row,
                    "lifecycle": lifecycle,
                }
                candidate = _normalize_size_variant(
                    {
                        "size": size,
                        "seller_article": row.get(str(spec.get("seller_article_field", "Артикул продавца"))),
                        "wb_article": row.get(str(spec.get("wb_article_field", "Артикул WB"))),
                        "barcode": _comparable_source_value(row.get(str(spec.get("barcode_field", "Баркод")))),
                        "verified": lifecycle == "published",
                        "source": source_id,
                        "source_id": source_id,
                        "source_path": str(source_path),
                        "source_sha256": actual_sha256,
                        "source_sheet": sheet_name,
                        "source_row": excel_row,
                        "source_status": source_status,
                        "source_records": [source_record],
                        "lifecycle": lifecycle,
                        "release_allowed": release_allowed,
                    },
                    source=source_id,
                )
                if not candidate:
                    continue
                key = (artwork_id, candidate["size"].replace(" ", "").casefold())
                existing = merged.get(key)
                if existing:
                    differences = _size_variant_conflict_fields(existing, candidate)
                    if differences:
                        conflict = {
                            "artwork": artwork_id,
                            "size": candidate["size"],
                            "fields": differences,
                            "existing": {field: existing.get(field) for field in differences},
                            "incoming": {field: candidate.get(field) for field in differences},
                            "existing_source": existing.get("source_id"),
                            "incoming_source": source_id,
                        }
                        adapter["conflicts"].append(conflict)
                        artwork_record = adapter["artworks"].setdefault(artwork_id, {"variants": [], "conflicts": []})
                        artwork_record["conflicts"].append(conflict)
                        continue
                    source_records = list(existing.get("source_records", [])) + list(candidate.get("source_records", []))
                    if existing.get("lifecycle") == "published" and candidate.get("lifecycle") != "published":
                        candidate, existing = existing, candidate
                    merged_candidate = {
                        **existing,
                        **{field: value for field, value in candidate.items() if value not in (None, "")},
                        "verified": bool(existing.get("verified") or candidate.get("verified")),
                        "release_allowed": bool(existing.get("release_allowed") or candidate.get("release_allowed")),
                        "source_records": source_records,
                    }
                    merged[key] = merged_candidate
                else:
                    merged[key] = candidate
            metadata["artwork_count"] = len(source_artworks)
            if load_workbook is not None:
                workbook.close()
        except Exception as exc:
            metadata["status"] = "BLOCKED_SCHEMA_OR_READ_ERROR"
            metadata["error"] = f"{type(exc).__name__}:{exc}"
            adapter["global_errors"].append(f"{source_id}:{metadata['error']}")

    for (artwork_id, _), variant in merged.items():
        adapter["artworks"].setdefault(artwork_id, {"variants": [], "conflicts": []})["variants"].append(variant)
    for record in adapter["artworks"].values():
        record["variants"] = sorted(record["variants"], key=lambda item: _size_sort_key(item.get("size")))
    if adapter["global_errors"] or adapter["conflicts"]:
        adapter["status"] = "BLOCKED" if adapter["global_errors"] else "PARTIAL_CONFLICTS"
    adapter["cache_hit"] = False
    for source in adapter.get("sources", []):
        source["cache_hit"] = False
    if not adapter["global_errors"]:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = cache_path.with_name(f".{cache_path.name}.tmp")
        temporary.write_text(
            json.dumps(
                {"version": SIZE_SOURCE_CACHE_VERSION, "signature": signature, "adapter": adapter},
                ensure_ascii=False,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
        temporary.replace(cache_path)
    return adapter


def registry_records(
    repository: Path,
    project: dict,
    *,
    include_size_adapter: bool = True,
) -> dict:
    """Read only the approved HMOS Product Registry used by the active manifest."""
    registry_path = runtime_config.resolve_contained_child(
        repository,
        project["product_registry"],
        "product_registry",
    )
    registry_label = str(project["product_registry"])
    output: dict[str, object] = {"Products": [], "Product Passports": [], "SKUs": []}
    if not registry_path.is_file():
        output["_error"] = [{"message": "Configured Product Registry was not found"}]
        output["_source"] = []
        output["_size_adapter"] = (
            load_size_variant_sources(repository, project)
            if include_size_adapter
            else {
                "status": "NOT_REQUESTED_NO_WRITE",
                "sources": [],
                "artworks": {},
                "conflicts": [],
                "global_errors": [],
                "cache_hit": False,
            }
        )
        return output
    try:
        from openpyxl import load_workbook
    except ImportError:
        load_workbook = None
    if load_workbook is not None:
        workbook = load_workbook(registry_path, read_only=True, data_only=True)
        for sheet_name in ("Products", "Product Passports", "SKUs"):
            sheet = workbook[sheet_name]
            headers = [cell.value for cell in next(sheet.iter_rows(min_row=4, max_row=4))]
            rows: list[dict] = []
            for values in sheet.iter_rows(min_row=5, values_only=True):
                if not any(value is not None for value in values):
                    continue
                rows.append({str(key): value for key, value in zip(headers, values) if key})
            output[sheet_name] = rows
        workbook.close()
    else:
        output["_error"] = [{"message": "openpyxl is not installed; Approved Registry facts unavailable"}]
    output["_source"] = [{"path": registry_label, "sha256": file_sha256(registry_path)}]
    output["_size_adapter"] = (
        load_size_variant_sources(repository, project)
        if include_size_adapter
        else {
            "status": "NOT_REQUESTED_NO_WRITE",
            "sources": [],
            "artworks": {},
            "conflicts": [],
            "global_errors": [],
            "cache_hit": False,
        }
    )
    adapter_errors = output["_size_adapter"].get("global_errors", [])
    if adapter_errors:
        raise ValueError(f"Size variant source blocked: {'; '.join(adapter_errors)}")
    return output


def hmos_preflight(product: dict, registry: dict[str, list[dict]], project: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    product_id = _registry_identity(product.get("product_id"), "product")
    sku_id = _registry_identity(product.get("sku_id"), "sku")
    product_candidates = [
        row
        for row in registry.get("Products", [])
        if type(row) is dict
        and _same_registry_identity(row.get("Product ID"), product_id, "product")
    ]
    product_verified = bool(
        len(product_candidates) == 1
        and _exact_registry_verified(
            product_candidates[0].get("Verification State")
        )
    )
    sku_candidates = [
        row
        for row in registry.get("SKUs", [])
        if type(row) is dict
        and _same_registry_identity(row.get("SKU ID"), sku_id, "sku")
    ]
    sku_verified = bool(
        len(sku_candidates) == 1
        and _same_registry_identity(
            sku_candidates[0].get("Product ID"), product_id, "product"
        )
        and _exact_registry_verified(sku_candidates[0].get("Verification State"))
        and _exact_registry_verified(sku_candidates[0].get("SKU Status"))
    )
    if not product_verified:
        errors.append("product_id_not_verified_in_approved_registry")
    if not sku_verified:
        errors.append("sku_id_not_verified_in_approved_registry")
    if product.get("category") != project.get("category"):
        errors.append("category_not_approved")
    if product.get("orientation") != project.get("orientation"):
        errors.append("orientation_not_approved")
    if not product.get("collection_approved", False):
        errors.append("collection_not_approved")
    if not product.get("available_sizes"):
        errors.append("sizes_not_verified")
    if product.get("size_data_conflicts"):
        errors.append("size_variant_source_conflict")
    missing_articles = [
        str(item.get("size"))
        for item in product.get("size_variants", [])
        if item.get("size") and not item.get("seller_article")
    ]
    if missing_articles:
        warnings.append(f"size_articles_pending:{','.join(missing_articles)}")
    future_sizes = [str(item.get("size")) for item in product.get("size_variants", []) if item.get("lifecycle") == "future"]
    if future_sizes:
        warnings.append(f"future_sizes_preview_only:{','.join(future_sizes)}")
    if not product.get("brand_safe_verified", False):
        errors.append("brand_safety_not_verified")
    if product.get("preview_current_size"):
        warnings.append("preview_size_is_not_a_verified_sku_fact")
    return {
        "status": "PASS" if not errors else "BLOCKED",
        "errors": errors,
        "warnings": warnings,
        "controls": project.get("active_controls", []),
        "registry": registry.get("_source", registry.get("_error", [])),
    }


READINESS_FIELD_LABELS = {
    "registry_sync.product_verified": "Товар подтверждён в Product Registry",
    "registry_sync.sku_verified": "SKU подтверждён в Product Registry",
    "category_approved": "Категория соответствует проекту",
    "orientation_approved": "Ориентация соответствует проекту",
    "collection_approved": "Коллекция подтверждена",
    "brand_safe_verified": "Проверка брендов пройдена",
    "available_sizes": "Размеры подтверждены",
    "selected_size": "Размер текущего SKU подтверждён",
    "size_article": "Артикул текущего размера указан",
    "size_release_allowed": "Размер разрешён для публикации",
    "materials_verified": "Материал подтверждён",
    "material_claims_authorized": "Утверждения о материалах подтверждены связанными Product/SKU/Passport",
    "material": "Материал указан",
    "package_contents_authorized": "Комплектация одинакова для всех шести связанных SKU",
    "package_contents_verified": "Комплектация подтверждена",
    "package_contents": "Комплектация указана",
    "canvas_feature_verified": "Основа на подрамнике подтверждена",
    "stretch_feature_verified": "Галерейная натяжка подтверждена",
    "print_feature_verified": "Тип печати подтверждён",
    "mounting_feature_verified": "Крепление в комплекте подтверждено",
}


def _nested_product_value(product: dict, field: str, project: dict) -> object:
    if field == "category_approved":
        return bool(product.get("category")) and product.get("category") == project.get("category")
    if field == "orientation_approved":
        return bool(product.get("orientation")) and product.get("orientation") == project.get("orientation")
    value: object = product
    for part in str(field).split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def _readiness_fact_present(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (list, tuple, set, dict)):
        return bool(value)
    if value is None:
        return False
    normalized = str(value).strip().casefold()
    return bool(normalized) and normalized not in {
        "—",
        "-",
        "не подтверждено",
        "не подтверждён",
        "уточняется",
        "none",
        "null",
    }


LOCAL_RELEASE_CANDIDATE_COMMON_RELEASE_BLOCKERS = (
    "category_approved",
    "collection_approved",
    "brand_safe_verified",
)
LOCAL_RELEASE_CANDIDATE_SIZE_RELEASE_BLOCKERS = (
    *LOCAL_RELEASE_CANDIDATE_COMMON_RELEASE_BLOCKERS,
    "size_release_allowed",
)


def local_release_candidate_visual_data_readiness(
    data_readiness: dict,
    *,
    output_id: str,
) -> dict:
    """Accept only the owner-approved local-candidate Release blockers."""

    expected = (
        LOCAL_RELEASE_CANDIDATE_SIZE_RELEASE_BLOCKERS
        if output_id.startswith("06-")
        else LOCAL_RELEASE_CANDIDATE_COMMON_RELEASE_BLOCKERS
    )
    missing = data_readiness.get("missing_fields", [])
    actual = tuple(
        item.get("field")
        for item in missing
        if type(item) is dict and item.get("status") == "MISSING"
    )
    passed = (
        type(data_readiness) is dict
        and data_readiness.get("status") == "BLOCKED"
        and type(output_id) is str
        and bool(output_id)
        and type(missing) is list
        and len(actual) == len(missing)
        and actual == expected
    )
    return {
        "status": "PASS" if passed else "BLOCKED",
        "scope": "LOCAL_VISUAL_CANDIDATE_ONLY",
        "output_id": output_id,
        "permitted_missing_fields": list(expected),
        "observed_missing_fields": list(actual),
        "marketplace_release_readiness": data_readiness.get("status"),
        "grants_product_release": False,
        "grants_publication": False,
    }


def slide_data_readiness(slide: dict, product: dict, project: dict) -> dict:
    cfg = dict(project.get("release_readiness", {}))
    slide_id = str(slide.get("id", "")).zfill(2)
    required = list(cfg.get("global_required_fields", []))
    required.extend(dict(cfg.get("slide_requirements", {})).get(slide_id, []))
    readiness_product = product
    if str(slide.get("renderer", "")) == "sizes_hmos":
        readiness_product = dict(product)
        variant = dict(slide.get("current_size_variant", {}))
        if variant:
            readiness_product["selected_size"] = variant.get("size")
            readiness_product["size_article"] = variant.get("seller_article")
            readiness_product["size_release_allowed"] = bool(variant.get("release_allowed"))
            required.append("size_article")
            required.append("size_release_allowed")
    required = list(dict.fromkeys(str(field) for field in required))
    missing = []
    facts = []
    labels = {**READINESS_FIELD_LABELS, **dict(cfg.get("field_labels", {}))}
    for field in required:
        value = _nested_product_value(readiness_product, field, project)
        present = (
            value is True
            if field.endswith("_authorized") or field.endswith("_verified")
            else _readiness_fact_present(value)
        )
        item = {
            "field": field,
            "label": str(labels.get(field, field)),
            "status": "PASS" if present else "MISSING",
        }
        facts.append(item)
        if not present:
            missing.append(item)
    return {
        "status": "PASS" if not missing else "BLOCKED",
        "slide": slide_id,
        "required_fields": required,
        "facts": facts,
        "missing_fields": missing,
        "registry_match": dict(product.get("registry_sync", {})),
    }


def validate_local_release_candidate_15_visual_data_readiness(
    products_by_artwork: dict[str, dict],
    projects_by_artwork: dict[str, dict],
) -> dict:
    """Validate all 240 local-candidate gates before the first clean output."""

    expected_artworks = tuple(runtime_config.LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS)
    expected_outputs = set(runtime_config.LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS)
    if (
        set(products_by_artwork) != set(expected_artworks)
        or set(projects_by_artwork) != set(expected_artworks)
    ):
        raise runtime_config.ConfigurationError(
            "local Release Candidate visual data batch is incomplete"
        )
    checked = 0
    common = 0
    size = 0
    for artwork_id in expected_artworks:
        product = products_by_artwork[artwork_id]
        project = projects_by_artwork[artwork_id]
        slides = {
            _slide_output_id(slide): slide
            for slide in project.get("slides", [])
            if slide.get("enabled", False)
        }
        if set(slides) != expected_outputs:
            raise runtime_config.ConfigurationError(
                "local Release Candidate visual data output set is invalid"
            )
        for output_id in runtime_config.LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS:
            gate = local_release_candidate_visual_data_readiness(
                slide_data_readiness(slides[output_id], product, project),
                output_id=output_id,
            )
            if gate.get("status") != "PASS":
                raise runtime_config.ConfigurationError(
                    "local Release Candidate visual data gate blocked"
                )
            checked += 1
            if output_id.startswith("06-"):
                size += 1
            else:
                common += 1
    if checked != 240 or common != 150 or size != 90:
        raise runtime_config.ConfigurationError(
            "local Release Candidate visual data count is invalid"
        )
    return {
        "status": "PASS",
        "scope": "LOCAL_VISUAL_CANDIDATE_ONLY",
        "checked_output_count": checked,
        "common_output_count": common,
        "size_output_count": size,
        "marketplace_release_readiness": "BLOCKED",
        "grants_product_release": False,
        "grants_publication": False,
    }


def make_artwork_texture(artwork: np.ndarray, visual_cfg: dict) -> np.ndarray:
    width = int(visual_cfg.get("working_front_width_px", 1400))
    height = max(1, int(round(width * artwork.shape[0] / artwork.shape[1])))
    interpolation = cv2.INTER_AREA if width < artwork.shape[1] else cv2.INTER_CUBIC
    return cv2.resize(artwork, (width, height), interpolation=interpolation)


def crop_artwork(artwork: np.ndarray, crop: list[float]) -> np.ndarray:
    if len(crop) != 4:
        raise ValueError(f"source_crop must contain 4 values: {crop}")
    x0, y0, x1, y1 = [float(value) for value in crop]
    if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
        raise ValueError(f"source_crop values must be normalized to 0..1: {crop}")
    height, width = artwork.shape[:2]
    left = int(round(x0 * (width - 1)))
    top = int(round(y0 * (height - 1)))
    right = max(left + 1, int(round(x1 * width)))
    bottom = max(top + 1, int(round(y1 * height)))
    return artwork[top:bottom, left:right]


def build_saliency_map(artwork: np.ndarray) -> np.ndarray:
    height = 320
    width = max(160, int(round(height * artwork.shape[1] / artwork.shape[0])))
    sample = cv2.resize(artwork, (width, height), interpolation=cv2.INTER_AREA)
    rgb = sample.astype(np.float32) / 255.0
    gray = np.dot(rgb[..., :3], np.array([0.299, 0.587, 0.114], dtype=np.float32))
    local = np.abs(gray - cv2.GaussianBlur(gray, (0, 0), sigmaX=10.0, sigmaY=10.0))
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edges = np.sqrt(np.square(grad_x) + np.square(grad_y))
    hsv = cv2.cvtColor(sample, cv2.COLOR_RGB2HSV).astype(np.float32)
    saturation = hsv[..., 1] / 255.0
    value_detail = np.abs(hsv[..., 2] / 255.0 - 0.58)
    value_detail = 1.0 - np.clip(value_detail / 0.58, 0.0, 1.0)
    saliency = (
        0.40 * normalized_feature(local)
        + 0.34 * normalized_feature(edges)
        + 0.18 * normalized_feature(saturation)
        + 0.08 * value_detail
    )
    return cv2.GaussianBlur(saliency.astype(np.float32), (0, 0), sigmaX=2.2, sigmaY=2.2)


def build_semantic_feature_maps(artwork: np.ndarray) -> dict[str, np.ndarray]:
    base = build_saliency_map(artwork)
    map_h, map_w = base.shape
    sample = cv2.resize(artwork, (map_w, map_h), interpolation=cv2.INTER_AREA)
    rgb = sample.astype(np.float32) / 255.0
    gray = np.dot(rgb[..., :3], np.array([0.299, 0.587, 0.114], dtype=np.float32))
    blurred = cv2.GaussianBlur(gray, (0, 0), sigmaX=8.0, sigmaY=8.0)
    local = normalized_feature(np.abs(gray - blurred))
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edges = normalized_feature(np.sqrt(np.square(grad_x) + np.square(grad_y)))
    hsv = cv2.cvtColor(sample, cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, saturation, value = hsv[..., 0], hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    gold = np.exp(-0.5 * np.square(((hue - 18.0 + 90.0) % 180.0 - 90.0) / 12.0))
    gold *= np.clip(saturation * 1.6, 0.0, 1.0) * np.clip(value * 1.2, 0.0, 1.0)
    pale_subject = np.clip((value - 0.55) / 0.45, 0.0, 1.0) * np.clip((0.42 - saturation) / 0.42, 0.0, 1.0)
    color_field = normalized_feature(saturation + 0.35 * local)

    maps = {
        "main_subject": 0.58 * base + 0.24 * pale_subject + 0.18 * local,
        "secondary_subject": 0.48 * base + 0.28 * pale_subject + 0.24 * edges,
        "metallic_texture": 0.54 * gold + 0.28 * edges + 0.18 * local,
        "background_texture": 0.42 * color_field + 0.34 * local + 0.24 * edges,
    }
    return {
        role: cv2.GaussianBlur(normalized_feature(feature).astype(np.float32), (0, 0), 1.5)
        for role, feature in maps.items()
    }


def analyze_artwork_composition(
    artwork: np.ndarray,
    semantic_maps: dict[str, np.ndarray] | None = None,
) -> dict:
    """Find the protected subject, visual focal point, and balance without modifying Artwork."""
    maps = semantic_maps or build_semantic_feature_maps(artwork)
    feature = maps["main_subject"].astype(np.float32)
    map_h, map_w = feature.shape
    threshold = float(max(0.56, np.percentile(feature, 82)))
    mask = (feature >= threshold).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    best_label = 0
    best_score = -1.0
    for label in range(1, count):
        area = int(stats[label, cv2.CC_STAT_AREA])
        if area < max(12, int(map_h * map_w * 0.0025)):
            continue
        component = labels == label
        score = float(np.sum(feature[component])) * float(np.sqrt(area))
        if score > best_score:
            best_score = score
            best_label = label

    weights = np.power(np.clip(feature - np.percentile(feature, 58), 0.0, 1.0), 1.35)
    total_weight = float(np.sum(weights))
    grid_y, grid_x = np.mgrid[0:map_h, 0:map_w]
    focal_x = float(np.sum(grid_x * weights) / max(1e-6, total_weight) / max(1, map_w - 1))
    focal_y = float(np.sum(grid_y * weights) / max(1e-6, total_weight) / max(1, map_h - 1))

    if best_label:
        x, y, width, height, area = [int(value) for value in stats[best_label]]
        margin_x = max(5, int(round(width * 0.14)))
        margin_y = max(5, int(round(height * 0.14)))
        left = max(0, x - margin_x)
        top = max(0, y - margin_y)
        right = min(map_w, x + width + margin_x)
        bottom = min(map_h, y + height + margin_y)
        component_strength = float(np.mean(feature[labels == best_label]))
        component_area = float(area / max(1, map_h * map_w))
    else:
        half_width, half_height = 0.20, 0.20
        left = int(max(0.0, focal_x - half_width) * map_w)
        top = int(max(0.0, focal_y - half_height) * map_h)
        right = int(min(1.0, focal_x + half_width) * map_w)
        bottom = int(min(1.0, focal_y + half_height) * map_h)
        component_strength = float(np.mean(feature))
        component_area = float((right - left) * (bottom - top) / max(1, map_h * map_w))

    subject_box = [left / map_w, top / map_h, right / map_w, bottom / map_h]
    hsv = cv2.cvtColor(cv2.resize(artwork, (160, 240), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV)
    mean_luma = float(np.mean(hsv[..., 2]) / 255.0)
    mean_saturation = float(np.mean(hsv[..., 1]) / 255.0)
    horizontal_balance = "left" if focal_x < 0.43 else "right" if focal_x > 0.57 else "center"
    vertical_balance = "top" if focal_y < 0.42 else "bottom" if focal_y > 0.60 else "center"
    confidence = float(np.clip((component_strength - float(np.mean(feature))) * 1.7 + component_area * 1.6, 0.0, 1.0))
    return {
        "focal_point": [round(focal_x, 4), round(focal_y, 4)],
        "protected_subject_box": [round(value, 4) for value in subject_box],
        "subject_confidence": round(confidence, 4),
        "horizontal_balance": horizontal_balance,
        "vertical_balance": vertical_balance,
        "mean_luminance": round(mean_luma, 4),
        "mean_saturation": round(mean_saturation, 4),
    }


def classify_artwork_format_ratio(
    aspect_ratio: float,
    detection_cfg: dict | None = None,
) -> dict:
    """Classify source art without resizing or decoding it a second time."""
    cfg = detection_cfg or {}
    square_min = float(cfg.get("square_min_ratio", 0.90))
    square_max = float(cfg.get("square_max_ratio", 1.10))
    ratio = max(0.001, float(aspect_ratio))
    if square_min <= ratio <= square_max:
        key = "square"
    elif ratio < square_min:
        key = "vertical"
    else:
        key = "horizontal"
    return {
        "key": key,
        "aspect_ratio": round(ratio, 5),
        "square_range": [round(square_min, 4), round(square_max, 4)],
        "source": "automatic_aspect_ratio",
    }


def bound_format_profile(
    plan: data_authority.PhysicalFormatPlan,
    *,
    source_aspect_ratio: float,
    detection_cfg: dict | None = None,
) -> dict:
    """Keep source shape as telemetry while routing only accepted bound format."""

    source_profile = classify_artwork_format_ratio(
        source_aspect_ratio,
        detection_cfg,
    )
    return {
        "key": plan.scene_key,
        "format_code": plan.format_code,
        "orientation": plan.orientation,
        "source": "accepted_matrix_binding",
        "binding_status": plan.status,
        "source_artwork_format": source_profile,
        "source_format_matches_binding": source_profile["key"] == plan.scene_key,
    }


def classify_artwork_format(
    artwork: np.ndarray,
    project: dict,
    artwork_id: str,
) -> dict:
    height, width = artwork.shape[:2]
    profile = classify_artwork_format_ratio(
        width / max(1, height),
        project.get("artwork_format_detection", {}),
    )
    overrides = project.get("artwork_format_overrides", {})
    override = str(overrides.get(str(artwork_id), "")).strip().casefold()
    if override in {"vertical", "square", "horizontal"}:
        profile["key"] = override
        profile["source"] = "project_override"
    return profile


def apply_format_variant(slide: dict, format_profile: dict) -> tuple[dict, dict]:
    """Merge a registered physical scene pack for the detected artwork format."""
    format_key = str(format_profile.get("key", "vertical"))
    if format_key not in {"vertical", "square", "horizontal"}:
        raise runtime_config.ConfigurationError(
            "physical-format plan contains an unsupported scene key"
        )
    variants = slide.get("format_variants", {})
    variant = variants.get(format_key)
    if not variant:
        if format_key != "vertical":
            raise runtime_config.ConfigurationError(
                "approved format-specific scene is unavailable"
            )
        effective = dict(slide)
        effective["_format_key"] = format_key
        return effective, {
            "status": "BASE_VERTICAL_SCENE",
            "format": format_key,
            "selected_template": slide.get("template"),
        }

    effective = dict(slide)
    effective.update({key: value for key, value in variant.items() if key != "placement_overrides"})
    if "placement_overrides" in variant:
        placements = [copy.deepcopy(item) for item in slide.get("placements", [])]
        overrides = list(variant.get("placement_overrides", []))
        if len(overrides) != len(placements):
            raise ValueError(
                f"Slide {slide.get('id')} format {format_key}: placement override count "
                f"{len(overrides)} != {len(placements)}"
            )
        for placement, placement_override in zip(placements, overrides):
            placement.update(placement_override)
        effective["placements"] = placements
    effective["id"] = slide["id"]
    effective["name"] = slide["name"]
    effective["_format_key"] = format_key
    return effective, {
        "status": "SELECTED_PHYSICAL_FORMAT_SCENE",
        "format": format_key,
        "selected_template": effective.get("template"),
        "source": format_profile.get("source", "automatic_aspect_ratio"),
    }


def resolve_format_edge_profile(visual_cfg: dict, format_key: str) -> dict:
    """Return the constant-time physical-edge calibration for one artwork format."""
    profiles = visual_cfg.get("format_edge_profiles", {})
    profile = profiles.get(str(format_key).strip().casefold(), {})
    return dict(profile) if isinstance(profile, dict) else {}


def calibrate_physical_edge_lighting(placement: dict, profile: dict) -> dict:
    """Balance return-plane light without changing UV allocation or scene geometry."""
    if not profile:
        return placement
    calibrated = dict(placement)
    luminance_scale = float(profile.get("side_luminance_scale", 1.0))
    edge_shadow_scale = float(profile.get("edge_shadow_scale", 1.0))
    outer_highlight_scale = float(profile.get("outer_highlight_scale", 1.0))
    ambient_mix_scale = float(profile.get("ambient_mix_scale", 1.0))

    for key in (
        "side_shading_outer",
        "side_shading_seam",
        "top_side_shading_outer",
        "top_side_shading_seam",
        "bottom_side_shading_outer",
        "bottom_side_shading_seam",
        "wrap_side_seam_luminance",
        "wrap_horizontal_seam_luminance",
    ):
        if key in calibrated:
            calibrated[key] = float(np.clip(float(calibrated[key]) * luminance_scale, 0.34, 0.96))

    calibrated["side_edge_shadow"] = float(
        np.clip(float(calibrated.get("side_edge_shadow", 0.16)) * edge_shadow_scale, 0.06, 0.32)
    )
    calibrated["side_outer_highlight"] = float(
        np.clip(float(calibrated.get("side_outer_highlight", 0.10)) * outer_highlight_scale, 0.0, 0.14)
    )
    for key in ("side_ambient_mix", "top_side_ambient_mix", "bottom_side_ambient_mix"):
        if key in calibrated:
            calibrated[key] = float(
                np.clip(float(calibrated[key]) * ambient_mix_scale, 0.0, 0.24)
            )
    return calibrated


def calibrate_hero_edge_lighting(visual_cfg: dict, profile: dict) -> dict:
    """Apply the same format balance to Hero's shared four-side UV material."""
    if not profile:
        return visual_cfg
    calibrated = dict(visual_cfg)
    luminance_scale = float(profile.get("side_luminance_scale", 1.0))
    edge_shadow_scale = float(profile.get("edge_shadow_scale", 1.0))
    outer_highlight_scale = float(profile.get("outer_highlight_scale", 1.0))
    for key in (
        "left_shading_outer",
        "left_shading_seam",
        "horizontal_shading_outer",
        "wrap_side_seam_luminance",
        "wrap_horizontal_seam_luminance",
    ):
        if key in calibrated:
            calibrated[key] = float(np.clip(float(calibrated[key]) * luminance_scale, 0.34, 0.96))
    calibrated["edge_shadow_strength"] = float(
        np.clip(float(calibrated.get("edge_shadow_strength", 0.18)) * edge_shadow_scale, 0.06, 0.32)
    )
    calibrated["bevel_highlight_strength"] = float(
        np.clip(float(calibrated.get("bevel_highlight_strength", 0.075)) * outer_highlight_scale, 0.0, 0.12)
    )
    return calibrated


def choose_scene_variant(slide: dict, composition: dict) -> tuple[dict, dict]:
    """Select among explicitly approved variants; never mirror or invent a scene."""
    variants = slide.get("template_variants", [])
    if not variants:
        return dict(slide), {
            "status": "LOCKED_SINGLE_APPROVED",
            "candidate_count": 1,
            "selected_template": slide.get("template"),
            "reason": "only one approved scene is registered",
        }
    candidates = []
    focal = np.asarray(composition.get("focal_point", [0.5, 0.5]), dtype=np.float32)
    for index, variant in enumerate(variants):
        desired = np.asarray(variant.get("desired_focal_point", [0.5, 0.5]), dtype=np.float32)
        distance = float(np.linalg.norm(focal - desired))
        desired_luma = float(variant.get("desired_artwork_luminance", 0.5))
        luma_distance = abs(float(composition.get("mean_luminance", 0.5)) - desired_luma)
        score = 1.0 - min(1.0, distance / 0.72) - luma_distance * 0.18
        candidates.append((score, index, variant))
    score, index, selected = max(candidates, key=lambda item: (item[0], -item[1]))
    effective = dict(slide)
    effective.update(selected)
    effective["id"] = slide["id"]
    effective["name"] = slide["name"]
    return effective, {
        "status": "SELECTED_APPROVED_VARIANT",
        "candidate_count": len(variants),
        "selected_index": index,
        "selected_template": effective.get("template"),
        "score": round(float(score), 4),
    }


def box_iou(first: list[float], second: list[float]) -> float:
    x0 = max(first[0], second[0])
    y0 = max(first[1], second[1])
    x1 = min(first[2], second[2])
    y1 = min(first[3], second[3])
    intersection = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    area_first = max(1e-6, (first[2] - first[0]) * (first[3] - first[1]))
    area_second = max(1e-6, (second[2] - second[0]) * (second[3] - second[1]))
    return intersection / max(1e-6, area_first + area_second - intersection)


def box_coverage(subject: list[float], crop: list[float]) -> float:
    intersection_width = max(0.0, min(subject[2], crop[2]) - max(subject[0], crop[0]))
    intersection_height = max(0.0, min(subject[3], crop[3]) - max(subject[1], crop[1]))
    subject_area = max(1e-6, (subject[2] - subject[0]) * (subject[3] - subject[1]))
    return intersection_width * intersection_height / subject_area


def crop_descriptor(sample: np.ndarray, box: list[float]) -> np.ndarray:
    height, width = sample.shape[:2]
    left = max(0, int(round(box[0] * width)))
    top = max(0, int(round(box[1] * height)))
    right = min(width, max(left + 1, int(round(box[2] * width))))
    bottom = min(height, max(top + 1, int(round(box[3] * height))))
    patch = sample[top:bottom, left:right]
    thumb = cv2.resize(patch, (16, 16), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(thumb, cv2.COLOR_RGB2LAB).astype(np.float32) / 255.0
    gray = cv2.cvtColor(thumb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    edges = normalized_feature(np.abs(cv2.Laplacian(gray, cv2.CV_32F)))
    descriptor = np.concatenate(
        [
            cv2.resize(lab, (4, 4), interpolation=cv2.INTER_AREA).reshape(-1),
            cv2.resize(edges, (4, 4), interpolation=cv2.INTER_AREA).reshape(-1),
        ]
    )
    return descriptor.astype(np.float32)


def descriptor_similarity(first: np.ndarray, second: np.ndarray) -> float:
    distance = float(np.sqrt(np.mean(np.square(first.astype(np.float32) - second.astype(np.float32)))))
    return float(np.clip(np.exp(-3.4 * distance), 0.0, 1.0))


def choose_smart_crop(
    artwork: np.ndarray,
    target_aspect: float,
    scale: float,
    saliency: np.ndarray,
    previous: list[dict],
    overlap_penalty: float,
    role: str,
    composition: dict,
    diversity_penalty: float,
) -> dict:
    art_aspect = artwork.shape[1] / artwork.shape[0]
    best_box = [0.0, 0.0, 1.0, 1.0]
    best_score = -1e9
    best_metrics: dict[str, float | bool | np.ndarray] = {}
    map_h, map_w = saliency.shape
    sample = cv2.resize(artwork, (max(160, int(round(240 * art_aspect))), 240), interpolation=cv2.INTER_AREA)
    subject_box = [float(value) for value in composition.get("protected_subject_box", [0.3, 0.25, 0.7, 0.75])]
    focal_x, focal_y = [float(value) for value in composition.get("focal_point", [0.5, 0.5])]

    for scale_factor in (0.86, 1.0, 1.14):
        crop_h = np.clip(scale * scale_factor, 0.24, 0.96)
        crop_w = crop_h * target_aspect / max(1e-6, art_aspect)
        if crop_w > 0.96:
            crop_h *= 0.96 / crop_w
            crop_w = 0.96

        centers_x = np.linspace(crop_w / 2, 1.0 - crop_w / 2, 11)
        centers_y = np.linspace(crop_h / 2, 1.0 - crop_h / 2, 13)
        for center_y in centers_y:
            for center_x in centers_x:
                box = [
                    float(center_x - crop_w / 2),
                    float(center_y - crop_h / 2),
                    float(center_x + crop_w / 2),
                    float(center_y + crop_h / 2),
                ]
                left = max(0, int(round(box[0] * map_w)))
                top = max(0, int(round(box[1] * map_h)))
                right = min(map_w, max(left + 1, int(round(box[2] * map_w))))
                bottom = min(map_h, max(top + 1, int(round(box[3] * map_h))))
                patch = saliency[top:bottom, left:right]
                score = 0.68 * float(np.mean(patch))
                score += 0.20 * float(np.percentile(patch, 88))
                score += 0.12 * float(np.std(patch))
                subject_coverage = box_coverage(subject_box, box)
                focal_inside = box[0] <= focal_x <= box[2] and box[1] <= focal_y <= box[3]
                if role == "main_subject":
                    score += 0.24 * subject_coverage + (0.11 if focal_inside else -0.20)
                    score -= max(0.0, 0.72 - subject_coverage) * 0.42
                elif role == "secondary_subject":
                    score += 0.08 * min(1.0, subject_coverage / 0.22)
                    score -= max(0.0, subject_coverage - 0.34) * 0.85
                elif role == "metallic_texture":
                    score -= max(0.0, subject_coverage - 0.20) * 0.78
                elif role == "background_texture":
                    score -= max(0.0, subject_coverage - 0.38) * 0.22
                descriptor = crop_descriptor(sample, box)
                max_iou = 0.0
                max_similarity = 0.0
                if previous:
                    max_iou = max(box_iou(box, old["box"]) for old in previous)
                    max_similarity = max(descriptor_similarity(descriptor, old["descriptor"]) for old in previous)
                    score -= overlap_penalty * max_iou
                    score -= diversity_penalty * max(0.0, max_similarity - 0.82) / 0.18
                if score > best_score:
                    best_score = score
                    best_box = box
                    best_metrics = {
                        "subject_coverage": subject_coverage,
                        "focal_inside": focal_inside,
                        "max_iou": max_iou,
                        "max_visual_similarity": max_similarity,
                        "descriptor": descriptor,
                        "role_saliency": float(np.mean(patch)),
                    }
    clipped_box = [float(np.clip(value, 0.0, 1.0)) for value in best_box]
    protection = float(best_metrics.get("subject_coverage", 1.0)) if role == "main_subject" else 1.0
    diversity = 1.0 - max(
        float(best_metrics.get("max_iou", 0.0)),
        max(0.0, float(best_metrics.get("max_visual_similarity", 0.0)) - 0.72) / 0.28,
    )
    role_quality = float(np.clip((float(best_metrics.get("role_saliency", 0.0)) - 0.18) / 0.55, 0.0, 1.0))
    quality = float(np.clip(0.42 * role_quality + 0.36 * diversity + 0.22 * protection, 0.0, 1.0))
    return {
        "box": clipped_box,
        "descriptor": best_metrics.get("descriptor", crop_descriptor(sample, clipped_box)),
        "score": round(float(best_score), 5),
        "quality_score": round(quality * 100.0, 1),
        "subject_coverage": round(float(best_metrics.get("subject_coverage", 0.0)), 4),
        "focal_inside": bool(best_metrics.get("focal_inside", False)),
        "max_iou": round(float(best_metrics.get("max_iou", 0.0)), 4),
        "max_visual_similarity": round(float(best_metrics.get("max_visual_similarity", 0.0)), 4),
    }


def make_cropped_texture(
    artwork: np.ndarray,
    placement: dict,
    visual_cfg: dict,
    crop_override: list[float] | None = None,
) -> np.ndarray:
    crop = crop_override or placement.get("source_crop", [0, 0, 1, 1])
    cropped = crop_artwork(artwork, crop)
    quad = np.asarray(placement["quad"], dtype=np.float32)
    top_width = float(np.linalg.norm(quad[1] - quad[0]))
    bottom_width = float(np.linalg.norm(quad[2] - quad[3]))
    left_height = float(np.linalg.norm(quad[3] - quad[0]))
    right_height = float(np.linalg.norm(quad[2] - quad[1]))
    aspect = max(0.15, ((top_width + bottom_width) * 0.5) / max(1.0, (left_height + right_height) * 0.5))
    target_width = 1200
    target_height = max(240, int(round(target_width / aspect)))
    # Detail cards may show an exact fragment, but never recolour or texture it.
    interpolation = cv2.INTER_AREA if target_width < cropped.shape[1] else cv2.INTER_CUBIC
    return cv2.resize(cropped, (target_width, target_height), interpolation=interpolation)


def tone_for_placement(
    texture: np.ndarray,
    placement: dict,
    reference_luminance: float | None = None,
) -> np.ndarray:
    # HMOS PR-20-015: the visible front Artwork is invariant. Room light is
    # expressed by the background, cast shadow and shaded physical side only.
    return texture.copy()


def apply_spatial_scene_illumination(
    texture: np.ndarray,
    lighting_template: np.ndarray,
    quad: np.ndarray,
    placement: dict,
) -> tuple[np.ndarray, dict]:
    """Integrate the front face into the room while keeping the Artwork invariant."""
    strength = float(np.clip(placement.get("scene_luminance_strength", 0.0), 0.0, 0.08))
    mount_mode = str(placement.get("mount_mode", "none"))
    if strength <= 0.0 or mount_mode == "none":
        return texture.copy(), {"status": "NOT_APPLICABLE"}
    height, width = texture.shape[:2]
    reference = extract_quad_reference(lighting_template, quad, (width, height))
    reference_rgb = reference.astype(np.float32) / 255.0
    luminance_weights = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    reference_luma = np.dot(reference_rgb, luminance_weights)
    sigma = max(10.0, min(width, height) * 0.085)
    low_frequency = cv2.GaussianBlur(reference_luma, (0, 0), sigmaX=sigma, sigmaY=sigma)
    center = float(np.median(low_frequency))
    relative = low_frequency / max(1e-4, center)
    relative = cv2.GaussianBlur(relative, (0, 0), sigmaX=sigma * 0.5, sigmaY=sigma * 0.5)
    gain = np.clip(1.0 + (relative - 1.0) * 0.36, 1.0 - strength, 1.0 + strength)

    original = texture.astype(np.float32)
    artwork_luma = np.dot(original / 255.0, luminance_weights)
    gain_delta = gain - 1.0
    highlight_room = np.clip((0.985 - artwork_luma) / 0.18, 0.0, 1.0)
    shadow_room = np.clip(artwork_luma / 0.12, 0.0, 1.0)
    protected_delta = np.where(gain_delta >= 0.0, gain_delta * highlight_room, gain_delta * shadow_room)
    protected_gain = 1.0 + protected_delta
    result = original * protected_gain[..., None]

    # A very small ambient chroma contribution makes warm and cool rooms feel coherent.
    # It is deliberately lower than the luminance effect and cannot recolour the Artwork.
    spill_mix = float(
        np.clip(
            placement.get("scene_color_spill_strength", strength * 0.42),
            0.0,
            0.025,
        )
    )
    if spill_mix > 0.0:
        reference_lab = cv2.cvtColor(reference, cv2.COLOR_RGB2LAB).astype(np.float32)
        scene_chroma = cv2.GaussianBlur(
            reference_lab[..., 1:3] - 128.0,
            (0, 0),
            sigmaX=sigma,
            sigmaY=sigma,
        )
        chroma_length = np.linalg.norm(scene_chroma, axis=2, keepdims=True)
        scene_chroma *= np.minimum(1.0, 18.0 / np.maximum(1e-4, chroma_length))
        result_lab = cv2.cvtColor(np.clip(result, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
        artwork_chroma = result_lab[..., 1:3] - 128.0
        result_lab[..., 1:3] = 128.0 + artwork_chroma * (1.0 - spill_mix) + scene_chroma * spill_mix
        result = cv2.cvtColor(np.clip(result_lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)

    # Perspective resampling already supplies most optical integration. Add only a
    # fractional focus match for especially soft approved scenes.
    local_detail = reference_luma - cv2.GaussianBlur(reference_luma, (0, 0), sigmaX=1.2, sigmaY=1.2)
    reference_detail = float(np.std(local_detail))
    focus_sigma = float(
        np.clip(
            placement.get("scene_focus_sigma", (0.045 - reference_detail) * 5.0),
            0.0,
            0.24,
        )
    )
    if focus_sigma >= 0.08:
        result = cv2.GaussianBlur(result, (0, 0), sigmaX=focus_sigma, sigmaY=focus_sigma)

    # Final fidelity limiter: all scene effects together may move an average channel
    # by at most 2.4% of its range.
    requested = np.clip(result, 0, 255)
    requested_mae = float(np.mean(np.abs(requested - original)) / 255.0)
    fidelity_limit = float(np.clip(placement.get("scene_fidelity_mae_limit", 0.024), 0.012, 0.030))
    limiter = 1.0
    if requested_mae > fidelity_limit:
        limiter = fidelity_limit / max(1e-6, requested_mae)
        requested = original + (requested - original) * limiter
    final = np.clip(requested, 0, 255).astype(np.uint8)
    final_mae = float(np.mean(np.abs(final.astype(np.float32) - original)) / 255.0)
    clipped_before = float(np.mean(original >= 252.0))
    clipped_after = float(np.mean(final >= 252))
    status = "PASS" if final_mae <= fidelity_limit + 0.0005 and clipped_after <= clipped_before + 0.002 else "WARN"
    return final, {
        "status": status,
        "luminance_strength": round(strength, 4),
        "gain_min": round(float(np.min(protected_gain)), 4),
        "gain_max": round(float(np.max(protected_gain)), 4),
        "color_spill_mix": round(spill_mix, 4),
        "reference_detail": round(reference_detail, 5),
        "focus_sigma": round(focus_sigma, 4),
        "requested_mae": round(requested_mae, 5),
        "final_mae": round(final_mae, 5),
        "fidelity_limiter": round(limiter, 4),
        "highlight_clip_delta": round(clipped_after - clipped_before, 6),
    }


def warp_artwork(
    texture: np.ndarray,
    quad: np.ndarray,
    canvas_size: tuple[int, int],
    source_quad: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    height, width = texture.shape[:2]
    source = (
        np.asarray(source_quad, dtype=np.float32)
        if source_quad is not None
        else np.array(
            [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
            dtype=np.float32,
        )
    )
    return hero.warp_from_shared_texture(texture, source, quad, canvas_size)


def resolve_gallery_wrap_uv(texture: np.ndarray, placement: dict) -> dict[str, np.ndarray | tuple[int, int, int, int]]:
    """Partition one source image into a fixed four-sided gallery-wrap UV atlas.

    All four returns are reserved even when a scene exposes only one of them.
    Consequently every physical scene uses exactly the same front crop and the
    artwork cannot jump, zoom or recenter between slides. Every return contains
    adjacent source pixels: no mirror, repeated edge or generated continuation.
    """
    height, width = texture.shape[:2]
    max_x = float(width - 1)
    max_y = float(height - 1)
    full_front = np.array(
        [[0.0, 0.0], [max_x, 0.0], [max_x, max_y], [0.0, max_y]],
        dtype=np.float32,
    )
    result: dict[str, np.ndarray | tuple[int, int, int, int]] = {
        "front_source": full_front,
        "front_bounds": (0, 0, width - 1, height - 1),
    }
    wrap_mode = str(placement.get("wrap_mode", "true_gallery_wrap")).strip().casefold()
    if wrap_mode not in {"true_gallery_wrap", "source_bleed_gallery_wrap"}:
        return result

    fraction = float(placement.get("wrap_bleed_fraction", 0.028))
    fraction = float(np.clip(fraction, 0.002, 0.12))

    # The same normalized fraction on both axes preserves the source aspect
    # ratio on the front. Bounds are derived from normalized coordinates rather
    # than whichever return happens to be visible in the current scene.
    x0_i = max(2, min(width // 4, int(round(max_x * fraction))))
    x1_i = min(width - 3, max(x0_i + 2, int(round(max_x * (1.0 - fraction)))))
    y0_i = max(2, min(height // 4, int(round(max_y * fraction))))
    y1_i = min(height - 3, max(y0_i + 2, int(round(max_y * (1.0 - fraction)))))
    result["front_bounds"] = (x0_i, y0_i, x1_i, y1_i)
    result["front_source"] = np.array(
        [[x0_i, y0_i], [x1_i, y0_i], [x1_i, y1_i], [x0_i, y1_i]],
        dtype=np.float32,
    )
    result["left_source"] = np.array(
        [[0, y0_i], [x0_i, y0_i], [x0_i, y1_i], [0, y1_i]],
        dtype=np.float32,
    )
    if "right_side_quad" in placement:
        result["right_source"] = np.array(
            [[x1_i, y0_i], [width - 1, y0_i], [width - 1, y1_i], [x1_i, y1_i]],
            dtype=np.float32,
        )
    if "top_side_quad" in placement:
        result["top_source"] = np.array(
            [[x0_i, 0], [x1_i, 0], [x1_i, y0_i], [x0_i, y0_i]],
            dtype=np.float32,
        )
    if "bottom_side_quad" in placement:
        result["bottom_source"] = np.array(
            [[x0_i, y1_i], [x1_i, y1_i], [x1_i, height - 1], [x0_i, height - 1]],
            dtype=np.float32,
        )
    return result


def prepare_gallery_wrap_texture(
    texture: np.ndarray,
    placement: dict,
) -> tuple[np.ndarray, dict[str, np.ndarray | tuple[int, int, int, int]]]:
    """Build a shared face/return atlas for the selected physical wrap mode."""
    wrap_mode = str(placement.get("wrap_mode", "extrapolated_gallery_wrap")).strip().casefold()
    if wrap_mode not in {"extrapolated_gallery_wrap", "full_face_source_wrap"}:
        return texture, resolve_gallery_wrap_uv(texture, placement)

    height, width = texture.shape[:2]
    has_right = "right_side_quad" in placement
    has_top = "top_side_quad" in placement
    has_bottom = "bottom_side_quad" in placement
    right_pad = (
        max(3, int(round(width * float(placement.get("side_source_fraction", 0.025)))))
        if has_right
        else 0
    )
    top_pad = (
        max(3, int(round(height * float(placement.get("top_source_fraction", 0.028)))))
        if has_top
        else 0
    )
    bottom_pad = (
        max(3, int(round(height * float(placement.get("bottom_source_fraction", 0.028)))))
        if has_bottom
        else 0
    )
    if wrap_mode == "extrapolated_gallery_wrap":
        extended = hero.extend_artwork_bleed(
            texture,
            right=right_pad,
            top=top_pad,
            bottom=bottom_pad,
        )
    else:
        # Preserve every source pixel on the face. Visible returns are made
        # from the source's own narrow boundary zones, kept in source order.
        # They live in separate atlas regions so lighting never contaminates
        # the face and no mirror or runtime synthesis is needed.
        extended = np.empty(
            (height + top_pad + bottom_pad, width + right_pad, 3),
            dtype=np.uint8,
        )
        extended[top_pad : top_pad + height, :width, :] = texture
        if right_pad:
            right_band = texture[:, max(0, width - right_pad) :, :]
            if right_band.shape[1] != right_pad:
                right_band = cv2.resize(right_band, (right_pad, height), interpolation=cv2.INTER_AREA)
            right_band = hero.sharpen_source_return(right_band, placement)
            right_band[:, 0, :] = texture[:, -1, :]
            extended[top_pad : top_pad + height, width:, :] = right_band
        if top_pad:
            top_band = texture[:top_pad, :, :]
            if top_band.shape[0] != top_pad:
                top_band = cv2.resize(top_band, (width, top_pad), interpolation=cv2.INTER_AREA)
            top_band = hero.sharpen_source_return(top_band, placement)
            top_band[-1, :, :] = texture[0, :, :]
            extended[:top_pad, :width, :] = top_band
        if bottom_pad:
            bottom_band = texture[max(0, height - bottom_pad) :, :, :]
            if bottom_band.shape[0] != bottom_pad:
                bottom_band = cv2.resize(bottom_band, (width, bottom_pad), interpolation=cv2.INTER_AREA)
            bottom_band = hero.sharpen_source_return(bottom_band, placement)
            bottom_band[0, :, :] = texture[-1, :, :]
            extended[top_pad + height :, :width, :] = bottom_band
        # Corner blocks are outside every intended UV polygon. Fill them with
        # adjacent return colour to keep perspective interpolation defined.
        if top_pad and right_pad:
            extended[:top_pad, width:, :] = extended[:top_pad, width - 1 : width, :]
        if bottom_pad and right_pad:
            extended[top_pad + height :, width:, :] = extended[
                top_pad + height :, width - 1 : width, :
            ]
    x0 = 0
    x1 = width - 1
    y0 = top_pad
    y1 = top_pad + height - 1
    result: dict[str, np.ndarray | tuple[int, int, int, int]] = {
        "front_bounds": (x0, y0, x1, y1),
        "front_source": np.array(
            [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
            dtype=np.float32,
        ),
    }
    if has_right:
        result["right_source"] = np.array(
            [[x1, y0], [extended.shape[1] - 1, y0], [extended.shape[1] - 1, y1], [x1, y1]],
            dtype=np.float32,
        )
    if has_top:
        result["top_source"] = np.array(
            [[x0, 0], [x1, 0], [x1, y0], [x0, y0]],
            dtype=np.float32,
        )
    if has_bottom:
        result["bottom_source"] = np.array(
            [[x0, y1], [x1, y1], [x1, extended.shape[0] - 1], [x0, extended.shape[0] - 1]],
            dtype=np.float32,
        )
    return extended, result


def warp_right_side(
    texture: np.ndarray,
    placement: dict,
    canvas_size: tuple[int, int],
    template: np.ndarray,
    front_reference_luminance: float,
    wrap_uv: dict[str, np.ndarray | tuple[int, int, int, int]] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Wrap the artwork continuously around a visible right canvas edge."""
    side_quad = np.asarray(placement["right_side_quad"], dtype=np.float32)
    if side_quad.shape != (4, 2):
        raise ValueError(f"Invalid right_side_quad: {side_quad.tolist()}")

    height, width = texture.shape[:2]
    wrap_mode = str(placement.get("wrap_mode", "extrapolated_gallery_wrap")).strip().casefold()
    continuous_image_wrap = wrap_mode in {
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "full_face_source_wrap",
        "extrapolated_gallery_wrap",
    }
    if continuous_image_wrap:
        if wrap_uv is None or "right_source" not in wrap_uv:
            raise ValueError(f"{wrap_mode} requires a right-side source allocation")
        source = np.asarray(wrap_uv["right_source"], dtype=np.float32)
        strip_start = int(round(source[0, 0]))
        strip_width = width - strip_start
    else:
        fraction = float(placement.get("side_source_fraction", 0.025))
        strip_width = max(4, min(width - 1, int(round(width * fraction))))
        strip_start = width - strip_width
        source = np.array(
            [
                [width - 1, 0],
                [strip_start, 0],
                [strip_start, height - 1],
                [width - 1, height - 1],
            ],
            dtype=np.float32,
        )

    shaded = texture.astype(np.float32).copy()
    if wrap_mode == "edge_extend":
        shaded[:, strip_start:, :] = np.repeat(texture[:, -1:, :], strip_width, axis=1)
    elif wrap_mode not in {
        "mirror",
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "full_face_source_wrap",
        "extrapolated_gallery_wrap",
    }:
        raise ValueError(f"Unsupported wrap_mode: {wrap_mode}")
    side_reference = extract_quad_reference(template, side_quad, (80, 320))
    if bool(placement.get("auto_side_shading", True)):
        side_luminance = robust_luminance(side_reference)
        edge_luminance = robust_luminance(texture[:, strip_start:, :])
        scene_ratio = side_luminance / max(1e-4, front_reference_luminance)
        content_gain = side_luminance / max(1e-4, edge_luminance)
        auto_max = float(np.clip(placement.get("side_auto_shading_max", 0.84), 0.48, 0.90))
        base = float(np.clip(0.55 * content_gain + 0.45 * scene_ratio, 0.38, auto_max))
        outer = base * float(placement.get("side_outer_relative", 0.90))
        seam = base * float(placement.get("side_seam_relative", 1.10))
    else:
        outer = float(placement.get("side_shading_outer", 0.56))
        seam = float(placement.get("side_shading_seam", 0.72))
    continuous_seam = bool(placement.get("continuous_wrap_seam", True))
    if continuous_seam:
        position = np.linspace(0.0, 1.0, strip_width, dtype=np.float32)
        gamma = max(1.0, float(placement.get("wrap_side_falloff_gamma", 1.45)))
        if continuous_image_wrap:
            # A gallery-wrap return must read as a separate physical plane.
            # Darken immediately after the exact fold instead of keeping most
            # of the narrow return almost as bright as the front face.
            seam_luminance = float(placement.get("wrap_side_seam_luminance", 0.86))
            factors = outer + (seam_luminance - outer) * np.power(1.0 - position, gamma)
            factors[0] = seam_luminance
        else:
            factors = outer + (1.0 - outer) * np.power(position, gamma)
            factors[-1] = 1.0
    else:
        factors = np.linspace(outer, seam, strip_width, dtype=np.float32)
    side_strip = shaded[:, strip_start:, :]
    side_strip *= factors[None, :, None]
    ambient_rgb = np.asarray(
        placement.get("side_ambient_rgb", np.percentile(side_reference.reshape(-1, 3), 58, axis=0)),
        dtype=np.float32,
    )
    ambient_mix = float(placement.get("side_ambient_mix", 0.18))
    if continuous_seam:
        position = np.linspace(0.0, 1.0, strip_width, dtype=np.float32)
        if continuous_image_wrap:
            ambient_profile = ambient_mix * np.power(position, 1.35)
            ambient_profile[0] = 0.0
        else:
            ambient_profile = ambient_mix * np.power(1.0 - position, 1.35)
            ambient_profile[-1] = 0.0
    else:
        ambient_profile = np.full(strip_width, ambient_mix, dtype=np.float32)
    side_strip[:] = (
        side_strip * (1.0 - ambient_profile[None, :, None])
        + ambient_rgb[None, None, :] * ambient_profile[None, :, None]
    )
    if continuous_image_wrap:
        seam_column = side_strip[:, :1, :].copy()
        sharpen_sigma = max(0.35, float(placement.get("wrap_return_sharpen_sigma", 0.58)))
        sharpen_strength = max(0.0, float(placement.get("wrap_return_sharpen_strength", 1.05)))
        blurred_side = cv2.GaussianBlur(
            side_strip,
            (0, 0),
            sigmaX=sharpen_sigma,
            sigmaY=sharpen_sigma,
        )
        side_strip[:] = np.clip(
            side_strip + sharpen_strength * (side_strip - blurred_side),
            0,
            255,
        )
        side_strip[:, :1, :] = seam_column
    shaded = np.clip(shaded, 0, 255).astype(np.uint8)

    warped, mask = hero.warp_from_shared_texture(shaded, source, side_quad, canvas_size)
    edge_cfg = {
        "edge_shadow_strength": float(placement.get("side_edge_shadow", 0.16))
        * (float(placement.get("wrap_seam_shadow_scale", 0.58)) if continuous_seam else 1.0),
        "edge_shadow_sigma_px": float(placement.get("side_edge_sigma", 0.65)),
    }
    warped = hero.apply_fold_edge_shadow(
        warped,
        mask,
        side_quad[0],
        side_quad[3],
        edge_cfg,
    )
    outer_edge = np.zeros(mask.shape, dtype=np.uint8)
    points = np.rint(side_quad).astype(np.int32)
    cv2.line(
        outer_edge,
        tuple(points[1]),
        tuple(points[2]),
        255,
        max(1, int(placement.get("side_outer_edge_width", 2))),
        lineType=cv2.LINE_AA,
    )
    edge_alpha = (outer_edge.astype(np.float32) / 255.0) * float(
        placement.get("side_outer_highlight", 0.10)
    )
    edge_color = np.asarray(placement.get("side_outer_highlight_rgb", [232, 210, 177]), dtype=np.float32)
    warped = np.clip(
        warped.astype(np.float32) * (1.0 - edge_alpha[..., None])
        + edge_color[None, None, :] * edge_alpha[..., None],
        0,
        255,
    ).astype(np.uint8)
    return warped, mask


def warp_horizontal_side(
    texture: np.ndarray,
    placement: dict,
    canvas_size: tuple[int, int],
    template: np.ndarray,
    edge: str,
    wrap_uv: dict[str, np.ndarray | tuple[int, int, int, int]] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Wrap the artwork onto a visible top or bottom physical canvas edge."""
    if edge not in {"top", "bottom"}:
        raise ValueError(f"Unsupported horizontal edge: {edge}")
    quad_key = f"{edge}_side_quad"
    side_quad = np.asarray(placement[quad_key], dtype=np.float32)
    if side_quad.shape != (4, 2):
        raise ValueError(f"Invalid {quad_key}: {side_quad.tolist()}")

    height, width = texture.shape[:2]
    wrap_mode = str(placement.get("wrap_mode", "extrapolated_gallery_wrap")).strip().casefold()
    continuous_image_wrap = wrap_mode in {
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "full_face_source_wrap",
        "extrapolated_gallery_wrap",
    }
    if continuous_image_wrap:
        source_key = f"{edge}_source"
        if wrap_uv is None or source_key not in wrap_uv:
            raise ValueError(f"{wrap_mode} requires a {edge}-side source allocation")
        source = np.asarray(wrap_uv[source_key], dtype=np.float32)
        if edge == "top":
            strip_start = 0
            strip_stop = int(round(source[2, 1])) + 1
        else:
            strip_start = int(round(source[0, 1]))
            strip_stop = height
        strip_height = max(2, strip_stop - strip_start)
    else:
        fraction = float(placement.get(f"{edge}_source_fraction", 0.028))
        strip_height = max(4, min(height - 1, int(round(height * fraction))))
        strip_start = 0 if edge == "top" else height - strip_height
        strip_stop = strip_start + strip_height
    shaded = texture.astype(np.float32).copy()

    side_reference = extract_quad_reference(template, side_quad, (240, 50))
    ambient_rgb = np.asarray(
        placement.get(
            f"{edge}_side_ambient_rgb",
            np.percentile(side_reference.reshape(-1, 3), 58, axis=0),
        ),
        dtype=np.float32,
    )
    ambient_mix = float(placement.get(f"{edge}_side_ambient_mix", 0.16))

    continuous_seam = bool(placement.get("continuous_wrap_seam", True))
    seam_luminance = float(
        placement.get(
            "wrap_horizontal_seam_luminance",
            placement.get("wrap_side_seam_luminance", 0.86),
        )
    )
    if edge == "top":
        outer = float(placement.get("top_side_shading_outer", 0.72))
        seam = float(placement.get("top_side_shading_seam", 0.88))
        if continuous_seam:
            position = np.linspace(0.0, 1.0, strip_height, dtype=np.float32)
            gamma = max(1.0, float(placement.get("wrap_shading_gamma", 2.15)))
            factors = outer + (seam_luminance - outer) * np.power(position, gamma)
            ambient_profile = ambient_mix * np.power(1.0 - position, 1.35)
            factors[-1] = seam_luminance
            ambient_profile[-1] = 0.0
        else:
            factors = np.linspace(outer, seam, strip_height, dtype=np.float32)
            ambient_profile = np.full(strip_height, ambient_mix, dtype=np.float32)
        side_slice = slice(strip_start, strip_stop)
        if not continuous_image_wrap:
            source = np.array(
                [[0, 0], [width - 1, 0], [width - 1, strip_height - 1], [0, strip_height - 1]],
                dtype=np.float32,
            )
    else:
        seam = float(placement.get("bottom_side_shading_seam", 0.66))
        outer = float(placement.get("bottom_side_shading_outer", 0.52))
        if continuous_seam:
            position = np.linspace(0.0, 1.0, strip_height, dtype=np.float32)
            gamma = max(1.0, float(placement.get("wrap_shading_gamma", 2.15)))
            factors = seam_luminance - (seam_luminance - outer) * np.power(position, gamma)
            ambient_profile = ambient_mix * np.power(position, 1.35)
            factors[0] = seam_luminance
            ambient_profile[0] = 0.0
        else:
            factors = np.linspace(seam, outer, strip_height, dtype=np.float32)
            ambient_profile = np.full(strip_height, ambient_mix, dtype=np.float32)
        side_slice = slice(strip_start, strip_stop)
        if not continuous_image_wrap:
            source = np.array(
                [
                    [0, height - strip_height],
                    [width - 1, height - strip_height],
                    [width - 1, height - 1],
                    [0, height - 1],
                ],
                dtype=np.float32,
            )

    if wrap_mode == "edge_extend":
        edge_row = texture[:1, :, :] if edge == "top" else texture[-1:, :, :]
        shaded[side_slice, :, :] = np.repeat(edge_row, strip_height, axis=0)
    elif wrap_mode not in {
        "mirror",
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "full_face_source_wrap",
        "extrapolated_gallery_wrap",
    }:
        raise ValueError(f"Unsupported wrap_mode: {wrap_mode}")
    strip = shaded[side_slice, :, :]
    strip *= factors[:, None, None]
    strip[:] = (
        strip * (1.0 - ambient_profile[:, None, None])
        + ambient_rgb[None, None, :] * ambient_profile[:, None, None]
    )
    if continuous_image_wrap:
        seam_row = strip[-1:, :, :].copy() if edge == "top" else strip[:1, :, :].copy()
        sharpen_sigma = max(0.35, float(placement.get("wrap_return_sharpen_sigma", 0.58)))
        sharpen_strength = max(0.0, float(placement.get("wrap_return_sharpen_strength", 1.05)))
        blurred_strip = cv2.GaussianBlur(
            strip,
            (0, 0),
            sigmaX=sharpen_sigma,
            sigmaY=sharpen_sigma,
        )
        strip[:] = np.clip(strip + sharpen_strength * (strip - blurred_strip), 0, 255)
        if edge == "top":
            strip[-1:, :, :] = seam_row
        else:
            strip[:1, :, :] = seam_row
    shaded[side_slice, :, :] = strip
    shaded = np.clip(shaded, 0, 255).astype(np.uint8)
    warped, mask = hero.warp_from_shared_texture(shaded, source, side_quad, canvas_size)

    # The print remains continuous, but the change of physical plane must be
    # visible. Apply a narrow fold shadow on the return, never on the face.
    fold_start, fold_end = (
        (side_quad[3], side_quad[2]) if edge == "top" else (side_quad[0], side_quad[1])
    )
    edge_cfg = {
        "edge_shadow_strength": float(placement.get("side_edge_shadow", 0.22))
        * (float(placement.get("wrap_seam_shadow_scale", 1.0)) if continuous_seam else 1.0),
        "edge_shadow_sigma_px": float(placement.get("side_edge_sigma", 0.55)),
    }
    warped = hero.apply_fold_edge_shadow(warped, mask, fold_start, fold_end, edge_cfg)

    edge_mask = np.zeros(mask.shape, dtype=np.uint8)
    points = np.rint(side_quad).astype(np.int32)
    outer_start, outer_end = (points[0], points[1]) if edge == "top" else (points[3], points[2])
    cv2.line(edge_mask, tuple(outer_start), tuple(outer_end), 255, 1, lineType=cv2.LINE_AA)
    edge_alpha = (edge_mask.astype(np.float32) / 255.0) * 0.15
    edge_color = np.asarray([236, 217, 188], dtype=np.float32)
    warped = np.clip(
        warped.astype(np.float32) * (1.0 - edge_alpha[..., None])
        + edge_color[None, None, :] * edge_alpha[..., None],
        0,
        255,
    ).astype(np.uint8)
    return warped, mask


def rounded_rect_mask(
    shape: tuple[int, int],
    rect: list[int],
    radius: int,
) -> np.ndarray:
    height, width = shape
    x0, y0, x1, y1 = [int(value) for value in rect]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(width - 1, x1), min(height - 1, y1)
    radius = max(0, min(int(radius), (x1 - x0) // 2, (y1 - y0) // 2))
    mask = np.zeros((height, width), dtype=np.uint8)
    if radius == 0:
        cv2.rectangle(mask, (x0, y0), (x1, y1), 255, thickness=-1)
        return mask
    cv2.rectangle(mask, (x0 + radius, y0), (x1 - radius, y1), 255, thickness=-1)
    cv2.rectangle(mask, (x0, y0 + radius), (x1, y1 - radius), 255, thickness=-1)
    for center in (
        (x0 + radius, y0 + radius),
        (x1 - radius, y0 + radius),
        (x1 - radius, y1 - radius),
        (x0 + radius, y1 - radius),
    ):
        cv2.circle(mask, center, radius, 255, thickness=-1, lineType=cv2.LINE_AA)
    return mask


def extract_material_palette(artwork: np.ndarray, count: int = 5) -> list[np.ndarray]:
    sample = cv2.resize(artwork, (80, 100), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(sample, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    cv2.setRNGSeed(1406)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.25)
    _, labels, centers = cv2.kmeans(lab, 8, None, criteria, 8, cv2.KMEANS_PP_CENTERS)
    populations = np.bincount(labels.reshape(-1), minlength=len(centers)).astype(np.float32)

    selected: list[int] = [int(np.argmax(populations))]
    while len(selected) < min(count, len(centers)):
        best_index = -1
        best_score = -1.0
        for index, center in enumerate(centers):
            if index in selected:
                continue
            distance = min(float(np.linalg.norm(center - centers[chosen])) for chosen in selected)
            population_score = float(populations[index] / max(1.0, populations.max()))
            score = 0.68 * min(1.0, distance / 75.0) + 0.32 * population_score
            if score > best_score:
                best_score = score
                best_index = index
        selected.append(best_index)

    colors = []
    for index in selected:
        rgb = cv2.cvtColor(
            np.clip(centers[index], 0, 255).astype(np.uint8).reshape(1, 1, 3),
            cv2.COLOR_LAB2RGB,
        )[0, 0]
        colors.append(rgb)

    luminance = [float(np.dot(color, [0.2126, 0.7152, 0.0722])) for color in colors]
    chroma = [
        float(np.linalg.norm(cv2.cvtColor(color.reshape(1, 1, 3), cv2.COLOR_RGB2LAB)[0, 0, 1:].astype(np.float32) - 128.0))
        for color in colors
    ]
    lightest = int(np.argmax(luminance))
    darkest = int(np.argmin(luminance))
    strongest = int(np.argmax(chroma))
    middle = [i for i in range(len(colors)) if i not in {lightest, darkest, strongest}]
    middle.sort(key=lambda i: luminance[i], reverse=True)
    order = [lightest]
    order.extend(middle[:1])
    order.append(strongest)
    order.extend(middle[1:2])
    order.append(darkest)
    while len(order) < count:
        order.append(next(i for i in range(len(colors)) if i not in order))
    return [colors[index] for index in order[:count]]


def adapt_material_swatches(
    template: np.ndarray,
    artwork: np.ndarray,
    swatches: list[dict],
) -> tuple[np.ndarray, list[np.ndarray]]:
    result = template.copy()
    palette = extract_material_palette(artwork, len(swatches))
    for swatch, color in zip(swatches, palette):
        x0, y0, x1, y1 = [int(value) for value in swatch["rect"]]
        region = result[y0:y1, x0:x1]
        lab = cv2.cvtColor(region, cv2.COLOR_RGB2LAB).astype(np.float32)
        target = cv2.cvtColor(color.reshape(1, 1, 3), cv2.COLOR_RGB2LAB)[0, 0].astype(np.float32)
        strength = float(swatch.get("strength", 0.34))
        target_chroma = target[1:3] - 128.0
        max_chroma = float(swatch.get("max_chroma", 32.0))
        length = float(np.linalg.norm(target_chroma))
        if length > max_chroma:
            target_chroma *= max_chroma / length
        current = lab[..., 1:3] - 128.0
        lab[..., 1:3] = 128.0 + current * (1.0 - strength) + target_chroma[None, None, :] * strength
        result[y0:y1, x0:x1] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return result, palette


def _unit_vector(value: np.ndarray, fallback: np.ndarray) -> np.ndarray:
    length = float(np.linalg.norm(value))
    if length < 1e-6:
        value = fallback.astype(np.float32)
        length = float(np.linalg.norm(value))
    return value.astype(np.float32) / max(1e-6, length)


def analyze_scene_lighting(
    lighting_template: np.ndarray,
    placement: dict,
) -> tuple[dict, dict]:
    """Measure the local light field and safely blend it with approved art direction."""
    effective = dict(placement)
    quad = np.asarray(placement.get("quad", []), dtype=np.float32)
    mount_mode = str(placement.get("mount_mode", "none"))
    if quad.shape != (4, 2) or mount_mode == "none":
        return effective, {"status": "NOT_APPLICABLE"}
    height, width = lighting_template.shape[:2]
    object_mask = hero.polygon_mask((width, height), quad)
    object_span = max(
        1.0,
        0.5 * (np.linalg.norm(quad[1] - quad[0]) + np.linalg.norm(quad[2] - quad[3])),
    )
    distance = cv2.distanceTransform(255 - object_mask, cv2.DIST_L2, 5)
    ring_width = max(18.0, object_span * 0.18)
    ring = (distance >= 3.0) & (distance <= ring_width)
    if int(np.count_nonzero(ring)) < 120:
        return effective, {"status": "NOT_TESTABLE", "reason": "insufficient_background_ring"}

    rgb = lighting_template.astype(np.float32) / 255.0
    luma = np.dot(rgb, np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    sigma = max(9.0, object_span * 0.045)
    low_frequency = cv2.GaussianBlur(luma, (0, 0), sigmaX=sigma, sigmaY=sigma)
    ring_values = low_frequency[ring]
    background_luma = float(np.median(ring_values))
    p10, p90 = [float(value) for value in np.percentile(ring_values, [10, 90])]
    contrast_span = max(1e-5, p90 - p10)
    positive = np.clip(low_frequency - background_luma, 0.0, None) * ring.astype(np.float32)
    center = np.mean(quad, axis=0)
    grid_y, grid_x = np.mgrid[0:height, 0:width]
    positive_total = float(np.sum(positive))
    configured = _unit_vector(
        np.asarray(placement.get("light_from", [-1.0, -0.30]), dtype=np.float32),
        np.array([-1.0, -0.30], dtype=np.float32),
    )
    if positive_total > 1e-6:
        bright_x = float(np.sum(grid_x * positive) / positive_total)
        bright_y = float(np.sum(grid_y * positive) / positive_total)
        measured = _unit_vector(
            np.array([bright_x - center[0], bright_y - center[1]], dtype=np.float32),
            configured,
        )
        spatial_evidence = min(1.0, float(np.linalg.norm([bright_x - center[0], bright_y - center[1]])) / max(1.0, ring_width))
    else:
        measured = configured.copy()
        spatial_evidence = 0.0
    confidence = float(np.clip((contrast_span / 0.32) * spatial_evidence, 0.0, 1.0))
    maximum_blend = float(placement.get("auto_light_max_blend", 0.22))
    blend = maximum_blend * confidence
    resolved = _unit_vector(configured * (1.0 - blend) + measured * blend, configured)
    effective["light_from"] = [float(resolved[0]), float(resolved[1])]

    high_frequency = luma - cv2.GaussianBlur(luma, (0, 0), sigmaX=max(2.0, sigma * 0.18))
    detail = float(np.std(high_frequency[ring]))
    softness = float(np.clip(1.18 - detail * 5.0, 0.84, 1.18))
    ambient_rgb = np.median(lighting_template[ring], axis=0).astype(np.float32)
    base_shadow = np.asarray(placement.get("shadow_rgb", [48, 40, 34]), dtype=np.float32)
    shadow_rgb = np.clip(base_shadow * 0.88 + ambient_rgb * 0.12, 24.0, 78.0)
    effective["shadow_rgb"] = [int(round(value)) for value in shadow_rgb]

    if mount_mode == "embedded":
        base_contact = min(float(placement.get("contact_shadow_opacity", 0.13)), 0.13)
        effective["adaptive_contact_shadow_only"] = True
        effective["contact_shadow_opacity"] = float(
            np.clip(base_contact * (0.84 + background_luma * 0.30), 0.075, 0.145)
        )
        effective["contact_shadow_sigma"] = float(
            np.clip(object_span * 0.0036 * softness, 1.20, 2.80)
        )
        effective["cast_shadow_opacity"] = 0.0
    elif mount_mode == "surface":
        effective["contact_shadow_opacity"] = float(
            np.clip(float(placement.get("contact_shadow_opacity", 0.32)) * (0.88 + background_luma * 0.20), 0.22, 0.36)
        )
        effective["cast_shadow_opacity"] = float(
            np.clip(float(placement.get("cast_shadow_opacity", 0.17)) * (0.90 + background_luma * 0.18), 0.11, 0.22)
        )
        effective["cast_shadow_sigma"] = float(np.clip(object_span * 0.030 * softness, 5.0, 22.0))

    base_highlight = float(placement.get("edge_highlight_opacity", 0.07 if mount_mode == "embedded" else 0.16))
    base_shade = float(placement.get("edge_shade_opacity", 0.08 if mount_mode == "embedded" else 0.18))
    effective["edge_highlight_opacity"] = float(np.clip(base_highlight * (0.92 + 0.18 * confidence), 0.045, 0.18))
    effective["edge_shade_opacity"] = float(np.clip(base_shade * (0.94 + 0.16 * (1.0 - background_luma)), 0.055, 0.20))
    return effective, {
        "status": "PASS",
        "configured_light_from": [round(float(value), 4) for value in configured],
        "measured_light_from": [round(float(value), 4) for value in measured],
        "resolved_light_from": [round(float(value), 4) for value in resolved],
        "measurement_confidence": round(confidence, 4),
        "background_luminance": round(background_luma, 4),
        "local_contrast_span": round(contrast_span, 4),
        "shadow_softness_factor": round(softness, 4),
        "contact_shadow_opacity": round(float(effective.get("contact_shadow_opacity", 0.0)), 4),
        "contact_shadow_sigma": round(float(effective.get("contact_shadow_sigma", 0.0)), 4),
        "shadow_rgb": effective["shadow_rgb"],
    }


def _line_angle(start: np.ndarray, end: np.ndarray) -> float:
    angle = float(np.degrees(np.arctan2(end[1] - start[1], end[0] - start[0])))
    while angle <= -90.0:
        angle += 180.0
    while angle > 90.0:
        angle -= 180.0
    return angle


def _angle_distance(first: float, second: float) -> float:
    delta = abs(first - second) % 180.0
    return min(delta, 180.0 - delta)


def analyze_scene_perspective(lighting_template: np.ndarray, placement: dict) -> dict:
    """Check canvas edge directions against structural lines in the approved scene."""
    quad = np.asarray(placement.get("quad", []), dtype=np.float32)
    mount_mode = str(placement.get("mount_mode", "none"))
    if quad.shape != (4, 2) or mount_mode in {"none", "held"}:
        return {"status": "NOT_APPLICABLE"}
    height, width = lighting_template.shape[:2]
    object_mask = hero.polygon_mask((width, height), quad)
    gray = cv2.cvtColor(lighting_template, cv2.COLOR_RGB2GRAY)
    gray = cv2.GaussianBlur(gray, (0, 0), sigmaX=1.1, sigmaY=1.1)
    edges = cv2.Canny(gray, 55, 145)
    expanded = cv2.dilate(object_mask, np.ones((13, 13), np.uint8), iterations=1)
    edges[expanded > 0] = 0
    x0 = max(0, int(np.floor(np.min(quad[:, 0]) - width * 0.20)))
    y0 = max(0, int(np.floor(np.min(quad[:, 1]) - height * 0.16)))
    x1 = min(width, int(np.ceil(np.max(quad[:, 0]) + width * 0.20)))
    y1 = min(height, int(np.ceil(np.max(quad[:, 1]) + height * 0.16)))
    search = np.zeros_like(edges)
    search[y0:y1, x0:x1] = edges[y0:y1, x0:x1]
    object_span = max(40.0, float(np.linalg.norm(quad[1] - quad[0])))
    lines = cv2.HoughLinesP(
        search,
        1,
        np.pi / 180.0,
        threshold=max(24, int(round(object_span * 0.10))),
        minLineLength=max(22, int(round(object_span * 0.10))),
        maxLineGap=max(8, int(round(object_span * 0.035))),
    )
    if lines is None:
        return {"status": "NOT_TESTABLE", "reason": "scene_lines_not_found"}
    angles = []
    for line in np.asarray(lines).reshape(-1, 4):
        start = np.asarray(line[:2], dtype=np.float32)
        end = np.asarray(line[2:], dtype=np.float32)
        length = float(np.linalg.norm(end - start))
        angles.append((_line_angle(start, end), length))
    horizontal = [angle for angle, length in angles if abs(angle) <= 35.0 and length >= object_span * 0.10]
    vertical = [angle for angle, length in angles if abs(angle) >= 55.0 and length >= object_span * 0.10]
    expected_horizontal = _line_angle(quad[0], quad[1])
    expected_vertical = _line_angle(quad[0], quad[3])
    horizontal_error = min((_angle_distance(expected_horizontal, angle) for angle in horizontal), default=None)
    vertical_error = min((_angle_distance(expected_vertical, angle) for angle in vertical), default=None)
    tested = [value for value in (horizontal_error, vertical_error) if value is not None]
    if not tested:
        status = "NOT_TESTABLE"
    else:
        status = "PASS" if max(tested) <= 13.0 else "WARN"
    return {
        "status": status,
        "canvas_horizontal_angle": round(expected_horizontal, 3),
        "canvas_vertical_angle": round(expected_vertical, 3),
        "nearest_horizontal_error": None if horizontal_error is None else round(horizontal_error, 3),
        "nearest_vertical_error": None if vertical_error is None else round(vertical_error, 3),
        "scene_line_count": len(angles),
    }


def analyze_support_contact(
    scene_template: np.ndarray,
    placement: dict,
) -> tuple[dict, dict]:
    """Classify a canvas as wall-mounted, surface-supported or held."""
    effective = dict(placement)
    quad = np.asarray(placement.get("quad", []), dtype=np.float32)
    mount_mode = str(placement.get("mount_mode", "none"))
    if quad.shape != (4, 2) or mount_mode == "none":
        return effective, {"status": "NOT_APPLICABLE"}
    if mount_mode == "held":
        effective["support_mode"] = "held"
        return effective, {
            "status": "PASS",
            "classification": "held",
            "reason": "configured_hand_support",
            "support_contact_enabled": False,
        }

    height, width = scene_template.shape[:2]
    gray = cv2.cvtColor(scene_template, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), sigmaX=0.8, sigmaY=0.8), 45, 130)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
    left, right = quad[3], quad[2]
    bottom_vector = right - left
    bottom_length = max(1.0, float(np.linalg.norm(bottom_vector)))
    tangent = bottom_vector / bottom_length
    normal = np.array([-tangent[1], tangent[0]], dtype=np.float32)
    if normal[1] < 0.0:
        normal *= -1.0
    extension = max(24.0, bottom_length * 0.16)

    side_results: list[dict] = []
    for side in (-1, 1):
        best_score = 0.0
        best_offset = None
        for offset in range(2, 31, 2):
            shift = normal * float(offset)
            if side < 0:
                start = left - tangent * extension + shift
                end = left - tangent * 4.0 + shift
            else:
                start = right + tangent * 4.0 + shift
                end = right + tangent * extension + shift
            corridor = np.zeros_like(edges)
            cv2.line(
                corridor,
                tuple(np.rint(start).astype(np.int32)),
                tuple(np.rint(end).astype(np.int32)),
                255,
                3,
                lineType=cv2.LINE_AA,
            )
            corridor_pixels = int(np.count_nonzero(corridor))
            score = float(np.count_nonzero((edges > 0) & (corridor > 0))) / max(1, corridor_pixels)
            if score > best_score:
                best_score = score
                best_offset = offset
        side_results.append(
            {
                "score": round(best_score, 4),
                "gap_px": best_offset,
            }
        )

    bottom_ratio = float(np.mean(quad[[2, 3], 1]) / max(1, height))
    best_side = max(side_results, key=lambda item: float(item["score"]))
    explicit_mode = str(placement.get("support_mode", "auto"))
    if explicit_mode in {"wall", "surface"}:
        classification = explicit_mode
        reason = "configured_override"
    elif mount_mode == "surface":
        classification = "surface"
        reason = "configured_surface_mount"
    elif bottom_ratio >= float(placement.get("support_minimum_vertical_ratio", 0.80)) and float(best_side["score"]) >= float(placement.get("support_minimum_line_score", 0.20)):
        classification = "surface"
        reason = "bottom_edge_continues_into_support_plane"
    else:
        classification = "wall"
        reason = "no_nearby_support_plane"

    effective["support_mode"] = classification
    if classification == "surface":
        scene_luma = robust_luminance(scene_template)
        effective["support_contact_enabled"] = True
        effective["support_contact_opacity"] = float(
            np.clip(0.115 + (1.0 - scene_luma) * 0.055, 0.115, 0.155)
        )
        effective["support_contact_sigma_x"] = float(np.clip(bottom_length * 0.0055, 1.5, 3.2))
        effective["support_contact_sigma_y"] = float(np.clip(bottom_length * 0.0018, 0.72, 1.15))
        effective["support_contact_offset"] = float(np.clip(bottom_length * 0.0022, 0.8, 1.6))
        effective["support_corner_opacity"] = float(
            np.clip(effective["support_contact_opacity"] * 0.52, 0.055, 0.080)
        )
    else:
        effective["support_contact_enabled"] = False

    vertical_evidence = float(np.clip((bottom_ratio - 0.72) / 0.18, 0.0, 1.0))
    line_evidence = float(np.clip((float(best_side["score"]) - 0.10) / 0.30, 0.0, 1.0))
    surface_evidence = vertical_evidence * line_evidence
    if reason == "configured_override":
        confidence = 1.0
    elif classification == "surface":
        confidence = surface_evidence
    else:
        confidence = 1.0 - surface_evidence
    floating_risk = bool(
        classification == "surface"
        and reason != "configured_override"
        and (
            best_side["gap_px"] is None
            or int(best_side["gap_px"]) > int(placement.get("support_maximum_contact_gap", 12))
        )
    )
    status = "WARN" if floating_risk else "PASS"
    return effective, {
        "status": status,
        "classification": classification,
        "reason": reason,
        "confidence": round(float(np.clip(confidence, 0.0, 1.0)), 4),
        "bottom_vertical_ratio": round(bottom_ratio, 4),
        "left_extension": side_results[0],
        "right_extension": side_results[1],
        "floating_risk": floating_risk,
        "support_contact_enabled": bool(effective["support_contact_enabled"]),
        "support_contact_opacity": round(float(effective.get("support_contact_opacity", 0.0)), 4),
    }


def apply_dynamic_shadow(
    image: np.ndarray,
    placement: dict,
    canvas_size: tuple[int, int],
) -> np.ndarray:
    """Build physical contact and cast shadows without altering the Artwork."""
    mount_mode = placement.get("mount_mode", "none")
    if mount_mode in {"none", "held"}:
        return image
    contact_only = mount_mode == "embedded" and bool(
        placement.get("adaptive_contact_shadow_only", False)
    )
    width, height = canvas_size
    quad = np.asarray(placement["quad"], dtype=np.float32)
    object_mask = hero.polygon_mask(canvas_size, np.asarray(placement["quad"], dtype=np.float32))
    for edge_key in ("right_side_quad", "top_side_quad", "bottom_side_quad"):
        if edge_key not in placement:
            continue
        side_mask = hero.polygon_mask(
            canvas_size,
            np.asarray(placement[edge_key], dtype=np.float32),
        )
        object_mask = np.maximum(object_mask, side_mask)

    object_binary = object_mask.astype(np.float32) / 255.0
    object_span = max(
        1.0,
        0.5 * (np.linalg.norm(quad[1] - quad[0]) + np.linalg.norm(quad[2] - quad[3])),
    )
    light_from = np.asarray(placement.get("light_from", [-1.0, -0.35]), dtype=np.float32)
    light_length = max(1e-6, float(np.linalg.norm(light_from)))
    light_from /= light_length

    contact_sigma = float(placement.get("contact_shadow_sigma", max(1.4, object_span * 0.0058)))
    contact_opacity = float(placement.get("contact_shadow_opacity", 0.34))
    contact = cv2.GaussianBlur(object_mask, (0, 0), sigmaX=contact_sigma).astype(np.float32) / 255.0
    contact = np.clip(contact - object_binary, 0.0, 1.0)

    alpha = contact * contact_opacity
    if not contact_only:
        cast_distance = float(placement.get("cast_shadow_distance", max(6.0, object_span * 0.034)))
        offset_x = -float(light_from[0]) * cast_distance
        offset_y = -float(light_from[1]) * cast_distance
        matrix = np.array([[1.0, 0.0, offset_x], [0.0, 1.0, offset_y]], dtype=np.float32)
        shifted = cv2.warpAffine(object_mask, matrix, (width, height), flags=cv2.INTER_LINEAR)
        cast_sigma = float(placement.get("cast_shadow_sigma", max(4.5, object_span * 0.030)))
        cast = cv2.GaussianBlur(shifted, (0, 0), sigmaX=cast_sigma).astype(np.float32) / 255.0
        cast *= 1.0 - object_binary
        cast_opacity = float(placement.get("cast_shadow_opacity", 0.19))
        alpha += cast * cast_opacity

    if bool(placement.get("support_contact_enabled", False)):
        bottom = np.rint(quad[[3, 2]]).astype(np.int32)
        bottom_vector = quad[2] - quad[3]
        bottom_length = max(1e-6, float(np.linalg.norm(bottom_vector)))
        tangent = bottom_vector / bottom_length
        normal = np.array([-tangent[1], tangent[0]], dtype=np.float32)
        if normal[1] < 0.0:
            normal *= -1.0
        offset = normal * float(placement.get("support_contact_offset", 1.0))
        contact_line = np.zeros((height, width), dtype=np.uint8)
        line_width = max(1, int(round(object_span * 0.0035)))
        cv2.line(
            contact_line,
            tuple(np.rint(bottom[0] + offset).astype(np.int32)),
            tuple(np.rint(bottom[1] + offset).astype(np.int32)),
            255,
            line_width,
            lineType=cv2.LINE_AA,
        )
        support = cv2.GaussianBlur(
            contact_line,
            (0, 0),
            sigmaX=float(placement.get("support_contact_sigma_x", 2.2)),
            sigmaY=float(placement.get("support_contact_sigma_y", 0.9)),
        ).astype(np.float32) / 255.0
        support *= 1.0 - object_binary
        alpha += support * float(placement.get("support_contact_opacity", 0.13))

        corners = np.zeros((height, width), dtype=np.uint8)
        corner_radius = max(1, int(round(object_span * 0.0045)))
        for point in bottom:
            center = tuple(np.rint(point + offset).astype(np.int32))
            cv2.circle(corners, center, corner_radius, 255, -1, lineType=cv2.LINE_AA)
        corners = cv2.GaussianBlur(corners, (0, 0), sigmaX=1.1, sigmaY=0.8).astype(np.float32) / 255.0
        corners *= 1.0 - object_binary
        alpha += corners * float(placement.get("support_corner_opacity", 0.065))

    if mount_mode == "surface":
        # A grounded canvas needs a short dense shadow directly below its base.
        bottom = np.rint(quad[[3, 2]]).astype(np.int32)
        ground_mask = np.zeros((height, width), dtype=np.uint8)
        ground_width = max(2, int(round(object_span * 0.012)))
        cv2.line(ground_mask, tuple(bottom[0]), tuple(bottom[1]), 255, ground_width, lineType=cv2.LINE_AA)
        ground_offset = float(placement.get("ground_shadow_distance", max(4.0, object_span * 0.016)))
        ground_matrix = np.array([[1.0, 0.0, -light_from[0] * ground_offset], [0.0, 1.0, max(2.0, ground_offset * 0.55)]], dtype=np.float32)
        ground = cv2.warpAffine(ground_mask, ground_matrix, (width, height), flags=cv2.INTER_LINEAR)
        ground_sigma = float(placement.get("ground_shadow_sigma", max(3.0, object_span * 0.016)))
        ground = cv2.GaussianBlur(ground, (0, 0), sigmaX=ground_sigma, sigmaY=max(1.2, ground_sigma * 0.45)).astype(np.float32) / 255.0
        alpha += ground * float(placement.get("ground_shadow_opacity", 0.34))

    alpha = np.clip(alpha, 0.0, 0.38)
    color = np.asarray(placement.get("shadow_rgb", [48, 40, 34]), dtype=np.float32)
    result = image.astype(np.float32) * (1.0 - alpha[..., None]) + color[None, None, :] * alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_physical_edges(
    image: np.ndarray,
    quad: np.ndarray,
    placement: dict,
) -> np.ndarray:
    """Model a restrained canvas lip using only one or two boundary pixels."""
    if placement.get("mount_mode", "none") == "none":
        return image
    height, width = image.shape[:2]
    light_from = np.asarray(placement.get("light_from", [-1.0, -0.35]), dtype=np.float32)
    light_from /= max(1e-6, float(np.linalg.norm(light_from)))
    center = np.mean(quad, axis=0)
    line_width = max(1, int(placement.get("edge_width", 2)))
    highlight = np.zeros((height, width), dtype=np.uint8)
    shade = np.zeros((height, width), dtype=np.uint8)
    points = np.rint(quad).astype(np.int32)
    for index in range(4):
        start = points[index]
        end = points[(index + 1) % 4]
        midpoint = (start.astype(np.float32) + end.astype(np.float32)) * 0.5
        outward = midpoint - center
        outward /= max(1e-6, float(np.linalg.norm(outward)))
        target = highlight if float(np.dot(outward, light_from)) >= 0 else shade
        cv2.line(target, tuple(start), tuple(end), 255, line_width, lineType=cv2.LINE_AA)
    if bool(placement.get("support_contact_enabled", False)):
        cv2.line(shade, tuple(points[2]), tuple(points[3]), 255, line_width, lineType=cv2.LINE_AA)

    embedded = placement.get("mount_mode") == "embedded"
    default_highlight = 0.07 if embedded else 0.16
    default_shade = 0.08 if embedded else 0.18
    highlight_alpha = (highlight.astype(np.float32) / 255.0) * float(placement.get("edge_highlight_opacity", default_highlight))
    shade_alpha = (shade.astype(np.float32) / 255.0) * float(placement.get("edge_shade_opacity", default_shade))
    result = image.astype(np.float32)
    highlight_color = np.asarray(placement.get("edge_highlight_rgb", [255, 242, 216]), dtype=np.float32)
    shade_color = np.asarray(placement.get("edge_shade_rgb", [38, 33, 30]), dtype=np.float32)
    result = result * (1.0 - highlight_alpha[..., None]) + highlight_color[None, None, :] * highlight_alpha[..., None]
    result = result * (1.0 - shade_alpha[..., None]) + shade_color[None, None, :] * shade_alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def composite_antialiased(base: np.ndarray, overlay: np.ndarray, mask: np.ndarray) -> np.ndarray:
    alpha = cv2.GaussianBlur(mask, (0, 0), sigmaX=0.42, sigmaY=0.42).astype(np.float32) / 255.0
    result = base.astype(np.float32) * (1.0 - alpha[..., None]) + overlay.astype(np.float32) * alpha[..., None]
    return np.clip(result, 0, 255).astype(np.uint8)


def restore_foreground_depth_layer(
    image: np.ndarray,
    source_template: np.ndarray,
    quad: np.ndarray,
    placement: dict,
) -> tuple[np.ndarray, dict]:
    """Restore real foreground objects that cross from the scene onto the canvas plane."""
    cfg = dict(placement.get("foreground_depth", {}))
    if not bool(cfg.get("enabled", False)):
        return image, {"status": "NOT_APPLICABLE"}
    height, width = image.shape[:2]
    canvas_mask = hero.polygon_mask((width, height), quad)
    canvas_area = max(1, int(np.count_nonzero(canvas_mask)))
    inside_distance = cv2.distanceTransform(canvas_mask, cv2.DIST_L2, 5)
    object_span = max(
        20.0,
        0.5 * (np.linalg.norm(quad[1] - quad[0]) + np.linalg.norm(quad[2] - quad[3])),
    )

    rects = cfg.get("regions") or placement.get("occlusion_restore_rects", [])
    region_guard = np.zeros((height, width), dtype=np.uint8)
    for rect in rects:
        x0, y0, x1, y1 = [int(value) for value in rect]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(width, x1), min(height, y1)
        if x1 > x0 and y1 > y0:
            region_guard[y0:y1, x0:x1] = 255
    if not np.any(region_guard):
        band_width = max(18.0, object_span * float(cfg.get("search_band_ratio", 0.12)))
        region_guard[(inside_distance > 0.0) & (inside_distance <= band_width)] = 255
    region_guard = cv2.bitwise_and(region_guard, canvas_mask)

    lab = cv2.cvtColor(source_template, cv2.COLOR_RGB2LAB).astype(np.float32)
    core_depth = max(10.0, object_span * 0.16)
    core = inside_distance >= core_depth
    if int(np.count_nonzero(core)) < 120:
        core = inside_distance >= max(5.0, object_span * 0.08)
    if int(np.count_nonzero(core)) < 80:
        return image, {"status": "WARN", "reason": "canvas_plane_not_measurable"}
    plane_lab = np.median(lab[core], axis=0)
    color_delta = np.linalg.norm(lab - plane_lab[None, None, :], axis=2)
    core_delta = color_delta[core]
    threshold = float(
        cfg.get(
            "color_delta_threshold",
            max(15.0, float(np.percentile(core_delta, 90)) * 1.8),
        )
    )
    candidate = ((color_delta >= threshold) & (region_guard > 0)).astype(np.uint8) * 255

    if bool(cfg.get("include_skin_seed", True)):
        hsv = cv2.cvtColor(source_template, cv2.COLOR_RGB2HSV)
        skin = (
            (hsv[..., 0] <= int(cfg.get("skin_hue_max", 24)))
            & (hsv[..., 1] >= int(cfg.get("skin_saturation_min", 42)))
            & (hsv[..., 1] <= int(cfg.get("skin_saturation_max", 205)))
            & (hsv[..., 2] >= int(cfg.get("skin_value_min", 78)))
            & (region_guard > 0)
        ).astype(np.uint8) * 255
        if bool(cfg.get("skin_only", False)):
            candidate = skin
        else:
            candidate = np.maximum(candidate, skin)

    open_size = int(cfg.get("skin_open_size", 5 if bool(cfg.get("skin_only", False)) else 3))
    open_size = max(3, open_size | 1)
    close_size = 3 if bool(cfg.get("skin_only", False)) else 5
    candidate = cv2.morphologyEx(
        candidate,
        cv2.MORPH_OPEN,
        np.ones((open_size, open_size), np.uint8),
    )
    candidate = cv2.morphologyEx(candidate, cv2.MORPH_CLOSE, np.ones((close_size, close_size), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(candidate, 8)
    foreground_mask = np.zeros_like(candidate)
    components: list[dict] = []
    minimum_area = max(16, int(round(object_span * float(cfg.get("minimum_area_ratio", 0.035)))))
    maximum_area = int(round(canvas_area * float(cfg.get("maximum_area_ratio", 0.025))))
    maximum_aspect = float(cfg.get("maximum_component_aspect", 7.0))
    for label in range(1, count):
        component = labels == label
        area = int(stats[label, cv2.CC_STAT_AREA])
        x, y, box_width, box_height = [int(value) for value in stats[label, :4]]
        min_depth = float(np.min(inside_distance[component]))
        max_depth = float(np.max(inside_distance[component]))
        aspect = max(box_width, box_height) / max(1.0, min(box_width, box_height))
        if area < minimum_area or area > maximum_area:
            continue
        if min_depth > float(cfg.get("boundary_contact_depth", 3.5)):
            continue
        if max_depth < float(cfg.get("minimum_interior_depth", 4.5)):
            continue
        if aspect > maximum_aspect:
            continue
        foreground_mask[component] = 255
        components.append(
            {
                "area": area,
                "bbox": [x, y, box_width, box_height],
                "interior_depth": round(max_depth, 2),
            }
        )

    if bool(cfg.get("dilate", True)) and components:
        foreground_mask = cv2.dilate(foreground_mask, np.ones((3, 3), np.uint8), iterations=1)
        foreground_mask = cv2.bitwise_and(foreground_mask, canvas_mask)
    foreground_pixels = int(np.count_nonzero(foreground_mask))
    coverage = foreground_pixels / canvas_area
    if foreground_pixels == 0:
        return image, {
            "status": "WARN",
            "reason": "enabled_foreground_not_found",
            "color_delta_threshold": round(threshold, 3),
        }
    feather_sigma = float(np.clip(cfg.get("feather_sigma", 0.58), 0.25, 1.2))
    alpha = cv2.GaussianBlur(foreground_mask, (0, 0), sigmaX=feather_sigma, sigmaY=feather_sigma).astype(np.float32) / 255.0
    if bool(cfg.get("skin_only", False)):
        # Never let the feather sample the old white carrier next to a hand.
        # The matte may soften inward, but it must not expand outside skin.
        alpha *= (foreground_mask > 0).astype(np.float32)
    result = image.astype(np.float32) * (1.0 - alpha[..., None]) + source_template.astype(np.float32) * alpha[..., None]
    status = "PASS" if coverage <= float(cfg.get("maximum_area_ratio", 0.025)) else "WARN"
    return np.clip(result, 0, 255).astype(np.uint8), {
        "status": status,
        "layer_order": ["background", "canvas", "foreground"],
        "component_count": len(components),
        "foreground_pixels": foreground_pixels,
        "canvas_coverage_ratio": round(coverage, 5),
        "color_delta_threshold": round(threshold, 3),
        "feather_sigma": round(feather_sigma, 3),
        "components": components,
    }


def render_flat_slide(
    template: np.ndarray,
    lighting_template: np.ndarray,
    artwork: np.ndarray,
    accent_rgb: np.ndarray,
    slide: dict,
    visual_cfg: dict,
    composition: dict,
) -> tuple[np.ndarray, dict]:
    slide_visual_cfg = dict(visual_cfg)
    slide_visual_cfg["palette_adaptation_strength"] = float(
        slide.get("palette_strength", visual_cfg.get("palette_adaptation_strength", 0.30))
    )
    composed = hero.adapt_template_palette(template, accent_rgb, slide_visual_cfg)
    if slide.get("palette_swatches"):
        composed, _ = adapt_material_swatches(
            composed,
            artwork,
            slide["palette_swatches"],
        )
    base_texture = make_artwork_texture(artwork, visual_cfg)
    canvas_h, canvas_w = template.shape[:2]

    resolved_placements: list[dict] = []
    physical_diagnostics: list[dict] = []
    for index, original_placement in enumerate(slide["placements"]):
        effective_placement, lighting_qa = analyze_scene_lighting(
            lighting_template,
            original_placement,
        )
        effective_placement, support_qa = analyze_support_contact(
            template,
            effective_placement,
        )
        perspective_qa = analyze_scene_perspective(
            lighting_template,
            effective_placement,
        )
        resolved_placements.append(effective_placement)
        physical_diagnostics.append(
            {
                "placement": index + 1,
                "mount_mode": str(effective_placement.get("mount_mode", "none")),
                "lighting": lighting_qa,
                "support": support_qa,
                "perspective": perspective_qa,
            }
        )

    smart_boxes: dict[int, list[float]] = {}
    previous_boxes: list[dict] = []
    crop_diagnostics: list[dict] = []
    if any(placement.get("smart_crop", False) for placement in resolved_placements):
        semantic_maps = build_semantic_feature_maps(artwork)
        for index, placement in enumerate(resolved_placements):
            if not placement.get("smart_crop", False):
                continue
            quad = np.asarray(placement["quad"], dtype=np.float32)
            target_width = 0.5 * (np.linalg.norm(quad[1] - quad[0]) + np.linalg.norm(quad[2] - quad[3]))
            target_height = 0.5 * (np.linalg.norm(quad[3] - quad[0]) + np.linalg.norm(quad[2] - quad[1]))
            role = str(placement.get("crop_role", "main_subject"))
            decision = choose_smart_crop(
                artwork,
                float(target_width / max(1.0, target_height)),
                float(placement.get("crop_scale", 0.55)),
                semantic_maps.get(
                    role,
                    semantic_maps["main_subject"],
                ),
                previous_boxes,
                float(placement.get("overlap_penalty", 0.42)),
                role,
                composition,
                float(placement.get("diversity_penalty", 0.24)),
            )
            smart_boxes[index] = decision["box"]
            previous_boxes.append({"box": decision["box"], "descriptor": decision["descriptor"]})
            crop_diagnostics.append(
                {
                    "placement": index + 1,
                    "role": role,
                    **{key: value for key, value in decision.items() if key != "descriptor"},
                }
            )

    nonvertical_format = str(slide.get("_format_key", "vertical")) in {"square", "horizontal"}
    format_edge_profile = resolve_format_edge_profile(
        visual_cfg,
        str(slide.get("_format_key", "vertical")),
    )
    format_side_luminance = float(
        visual_cfg.get("wrap_nonvertical_side_seam_luminance", 0.80)
        if nonvertical_format
        else visual_cfg.get("wrap_side_seam_luminance", 0.86)
    )
    format_edge_shadow = float(
        visual_cfg.get("wrap_nonvertical_edge_shadow_strength", 0.26)
        if nonvertical_format
        else visual_cfg.get("edge_shadow_strength", 0.22)
    )

    for index, placement in enumerate(resolved_placements):
        # Keep the wrap strategy identical across Hero and every physical scene.
        # Individual legacy projects may still override it per placement.
        placement.setdefault(
            "wrap_mode",
            str(visual_cfg.get("wrap_mode", "extrapolated_gallery_wrap")),
        )
        placement.setdefault(
            "wrap_bleed_fraction",
            float(visual_cfg.get("wrap_bleed_fraction", 0.028)),
        )
        placement.setdefault(
            "wrap_seam_shadow_scale",
            float(visual_cfg.get("wrap_seam_shadow_scale", 1.0)),
        )
        placement.setdefault(
            "wrap_side_seam_luminance",
            format_side_luminance,
        )
        placement.setdefault(
            "side_edge_shadow",
            format_edge_shadow,
        )
        placement.setdefault(
            "side_edge_sigma",
            float(visual_cfg.get("edge_shadow_sigma_px", 0.55)),
        )
        if nonvertical_format:
            placement.setdefault(
                "side_auto_shading_max",
                float(visual_cfg.get("wrap_nonvertical_side_auto_shading_max", 0.64)),
            )
            ambient_mix = float(
                visual_cfg.get("wrap_nonvertical_side_ambient_mix", 0.06)
            )
            placement.setdefault("side_ambient_mix", ambient_mix)
            placement.setdefault("top_side_ambient_mix", ambient_mix)
            placement.setdefault("bottom_side_ambient_mix", ambient_mix)
            placement.setdefault(
                "wrap_horizontal_seam_luminance",
                float(
                    visual_cfg.get(
                        "wrap_nonvertical_horizontal_seam_luminance",
                        0.74,
                    )
                ),
            )
            placement.setdefault(
                "top_side_shading_outer",
                float(visual_cfg.get("wrap_nonvertical_top_shading_outer", 0.58)),
            )
            placement.setdefault(
                "bottom_side_shading_outer",
                float(visual_cfg.get("wrap_nonvertical_bottom_shading_outer", 0.48)),
            )
        placement = calibrate_physical_edge_lighting(placement, format_edge_profile)
        resolved_placements[index] = placement
        physical_diagnostics[index]["format_edge_calibration"] = {
            "format": str(slide.get("_format_key", "vertical")),
            **format_edge_profile,
        }
        quad = np.asarray(placement["quad"], dtype=np.float32)
        if quad.shape != (4, 2):
            raise ValueError(f"Invalid quad in slide {slide['id']}: {quad.tolist()}")
        reference_surface = extract_quad_reference(lighting_template, quad)
        reference_luminance = robust_luminance(reference_surface)
        composed = apply_dynamic_shadow(composed, placement, (canvas_w, canvas_h))
        if slide["renderer"] == "artwork_crops":
            raw_texture = make_cropped_texture(
                artwork,
                placement,
                visual_cfg,
                smart_boxes.get(index),
            )
        else:
            raw_texture = base_texture
        texture = tone_for_placement(raw_texture, placement, reference_luminance)
        texture, illumination_qa = apply_spatial_scene_illumination(
            texture,
            lighting_template,
            quad,
            placement,
        )
        physical_diagnostics[index]["surface_illumination"] = illumination_qa
        texture, wrap_uv = prepare_gallery_wrap_texture(texture, placement)

        if "right_side_quad" in placement:
            side_warp, side_mask = warp_right_side(
                texture,
                placement,
                (canvas_w, canvas_h),
                lighting_template,
                reference_luminance,
                wrap_uv,
            )
            if placement.get("mount_mode", "none") != "none":
                composed = composite_antialiased(composed, side_warp, side_mask)
            else:
                composed = hero.composite_hard(composed, side_warp, side_mask)

        for horizontal_edge in ("top", "bottom"):
            if f"{horizontal_edge}_side_quad" not in placement:
                continue
            edge_warp, edge_mask = warp_horizontal_side(
                texture,
                placement,
                (canvas_w, canvas_h),
                lighting_template,
                horizontal_edge,
                wrap_uv,
            )
            if placement.get("mount_mode", "none") != "none":
                composed = composite_antialiased(composed, edge_warp, edge_mask)
            else:
                composed = hero.composite_hard(composed, edge_warp, edge_mask)

        warped, mask = warp_artwork(
            texture,
            quad,
            (canvas_w, canvas_h),
            np.asarray(wrap_uv["front_source"], dtype=np.float32),
        )
        if placement.get("mask") == "rounded_rect":
            mask = rounded_rect_mask(
                (canvas_h, canvas_w),
                placement["rect"],
                int(placement.get("corner_radius", 10)),
            )

        if placement.get("mount_mode", "none") == "none":
            bevel_cfg = dict(visual_cfg)
            bevel_cfg["bevel_highlight_strength"] = float(
                placement.get("bevel_strength", 0.045)
            )
            bevel_cfg["bevel_highlight_width_px"] = int(placement.get("bevel_width", 1))
            warped = hero.apply_bevel_highlight(warped, mask, quad, bevel_cfg)
            composed = hero.composite_hard(composed, warped, mask)
        else:
            composed = composite_antialiased(composed, warped, mask)
            composed = apply_physical_edges(composed, quad, placement)
        composed, depth_qa = restore_foreground_depth_layer(
            composed,
            lighting_template,
            quad,
            placement,
        )
        physical_diagnostics[index]["foreground_depth"] = depth_qa
    if crop_diagnostics:
        average_quality = float(np.mean([item["quality_score"] for item in crop_diagnostics]))
        max_iou = float(max(item["max_iou"] for item in crop_diagnostics))
        max_similarity = float(max(item["max_visual_similarity"] for item in crop_diagnostics))
        main_items = [item for item in crop_diagnostics if item["role"] == "main_subject"]
        minimum_main_coverage = min((item["subject_coverage"] for item in main_items), default=1.0)
        status = (
            "PASS"
            if average_quality >= 54.0
            and max_iou <= 0.58
            and max_similarity <= 0.82
            and minimum_main_coverage >= 0.60
            else "WARN"
        )
    else:
        average_quality = 100.0
        max_iou = 0.0
        max_similarity = 0.0
        minimum_main_coverage = 1.0
        status = "NOT_APPLICABLE"
    physical_states = []
    for diagnostic in physical_diagnostics:
        if diagnostic.get("mount_mode") == "none":
            continue
        physical_states.append(diagnostic["perspective"].get("status", "NOT_TESTABLE"))
        physical_states.append(diagnostic.get("support", {}).get("status", "NOT_TESTABLE"))
        physical_states.append(
            diagnostic.get("surface_illumination", {}).get("status", "NOT_TESTABLE")
        )
        physical_states.append(
            diagnostic.get("foreground_depth", {}).get("status", "NOT_TESTABLE")
        )
    if "WARN" in physical_states:
        physical_status = "WARN"
    elif any(state == "PASS" for state in physical_states):
        physical_status = "PASS"
    else:
        physical_status = "NOT_APPLICABLE"
    return composed, {
        "status": status,
        "average_quality_score": round(average_quality, 1),
        "maximum_crop_iou": round(max_iou, 4),
        "maximum_visual_similarity": round(max_similarity, 4),
        "minimum_main_subject_coverage": round(minimum_main_coverage, 4),
        "crops": crop_diagnostics,
        "physical_analysis": {
            "status": physical_status,
            "placements": physical_diagnostics,
        },
    }


def _erase_printed_elements(
    image: np.ndarray,
    rect: list[int],
    include_gold: bool = False,
    erase_all: bool = False,
    threshold: int = 180,
    dilate_iterations: int = 1,
    inpaint_radius: int = 7,
) -> np.ndarray:
    x0, y0, x1, y1 = rect
    result = image.copy()
    region = result[y0:y1, x0:x1]
    gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY)
    mask = np.full(gray.shape, 255, dtype=np.uint8) if erase_all else (gray < int(threshold)).astype(np.uint8) * 255
    if include_gold:
        hsv = cv2.cvtColor(region, cv2.COLOR_RGB2HSV)
        gold = ((hsv[..., 0] >= 8) & (hsv[..., 0] <= 35) & (hsv[..., 1] > 45)).astype(np.uint8) * 255
        mask = np.maximum(mask, gold)
    mask = cv2.dilate(
        mask,
        np.ones((5, 5), np.uint8),
        iterations=max(1, int(dilate_iterations)),
    )
    result[y0:y1, x0:x1] = cv2.inpaint(
        region,
        mask,
        max(1, int(inpaint_radius)),
        cv2.INPAINT_TELEA,
    )
    return result


def render_support_hmos(template: np.ndarray) -> np.ndarray:
    """Rebuild the support slide without the obsolete installation claim."""
    result = template.copy()
    text_rects = [
        [150, 595, 500, 760], [575, 595, 935, 760],
        [150, 1080, 500, 1270], [575, 1080, 935, 1270],
    ]
    for rect in text_rects:
        result = _erase_printed_elements(result, rect)
    result = _erase_printed_elements(
        result,
        [180, 915, 460, 1110],
        include_gold=True,
        threshold=212,
        dilate_iterations=4,
        inpaint_radius=11,
    )

    pil = Image.fromarray(result)
    draw = ImageDraw.Draw(pil)
    heading_font = load_font(34, "georgia.ttf")
    body_font = load_font(21, "arial.ttf")
    heading_color = (77, 72, 67)
    body_color = (104, 97, 90)
    cards = [
        (150, 610, 500, "Защитная упаковка", "Используем защитную\nтранспортную упаковку"),
        (575, 610, 935, "Контроль качества", "Внимательно относимся\nк каждой картине"),
        (150, 1100, 500, "Мы ценим доверие", "Стремимся, чтобы\nпокупка радовала"),
        (575, 1100, 935, "Возник вопрос?", "Поможем подобрать размер\nи комплектацию"),
    ]
    for x0, y0, x1, heading, body in cards:
        heading_wrapped = wrap_text(draw, heading, heading_font, x1 - x0)
        bbox = draw.multiline_textbbox((0, 0), heading_wrapped, font=heading_font, spacing=1, align="center")
        width = bbox[2] - bbox[0]
        draw.multiline_text(((x0 + x1 - width) / 2, y0), heading_wrapped, fill=heading_color, font=heading_font, spacing=1, align="center")
        body_bbox = draw.multiline_textbbox((0, 0), body, font=body_font, spacing=3, align="center")
        body_width = body_bbox[2] - body_bbox[0]
        draw.multiline_text(((x0 + x1 - body_width) / 2, y0 + 82), body, fill=body_color, font=body_font, spacing=3, align="center")

    # Embossed metallic trust icon, matching the dimensional language of the set.
    icon = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    icon_draw = ImageDraw.Draw(icon)
    shadow = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    heart_parts = [
        ("arc", (245, 952, 310, 1015), 135, 360),
        ("arc", (305, 952, 370, 1015), 180, 405),
        ("line", [(250, 987), (307, 1045), (366, 987)]),
        ("line", [(287, 1002), (302, 1017), (330, 983)]),
    ]
    for part in heart_parts:
        if part[0] == "arc":
            _, box, start, end = part
            shadow_draw.arc(box, start, end, fill=(78, 55, 32, 102), width=10)
        else:
            shadow_draw.line(part[1], fill=(78, 55, 32, 102), width=10, joint="curve")
    shadow = shadow.filter(ImageFilter.GaussianBlur(4.5))
    pil = Image.alpha_composite(pil.convert("RGBA"), shadow)

    for part in heart_parts:
        if part[0] == "arc":
            _, box, start, end = part
            icon_draw.arc(box, start, end, fill=(112, 77, 38, 255), width=8)
            inset = (box[0] + 1, box[1] - 1, box[2] + 1, box[3] - 1)
            icon_draw.arc(inset, start, end, fill=(220, 173, 91, 255), width=4)
        else:
            icon_draw.line(part[1], fill=(112, 77, 38, 255), width=8, joint="curve")
            shifted = [(x, y - 1) for x, y in part[1]]
            icon_draw.line(shifted, fill=(220, 173, 91, 255), width=4, joint="curve")
    pil = Image.alpha_composite(pil, icon)
    return np.asarray(pil.convert("RGB"), dtype=np.uint8)


def _centered_text(
    draw: ImageDraw.ImageDraw,
    text_value: str,
    center_x: float,
    y: float,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
) -> None:
    bbox = draw.textbbox((0, 0), text_value, font=font)
    draw.text((center_x - (bbox[2] - bbox[0]) / 2, y), text_value, font=font, fill=fill)


def render_sizes_hmos(
    template: np.ndarray,
    product: dict,
    slide: dict,
    size_geometry_binding: size_slide_geometry.ExpandedSizeSlideBinding,
    size_geometry_set: size_slide_geometry.SizeSlideGeometrySet,
) -> np.ndarray:
    """Render only the exact six sizes and highlight the bound current variant."""
    try:
        validated_set = size_slide_geometry.validate_size_slide_geometry_set(
            size_geometry_set,
        )
        validated_binding = (
            size_slide_geometry.validate_expanded_size_slide_binding(
                size_geometry_binding,
                validated_set,
            )
        )
    except size_slide_geometry.SizeSlideGeometryError:
        raise runtime_config.ConfigurationError(
            "size slide point-of-use geometry failed validation"
        ) from None
    selected_size = (
        f"{validated_binding.size_cm[0]}\u00d7{validated_binding.size_cm[1]}"
    )
    if (
        type(product) is not dict
        or type(slide) is not dict
        or tuple(entry.size_identity for entry in validated_set.entries)
        != size_slide_followup_candidate.CANONICAL_SIZES
        or slide.get("renderer") != "sizes_hmos"
        or slide.get("geometry_class") != "EXACT_SKU_GEOMETRY"
        or slide.get("template")
        != size_slide_followup_candidate.EXPECTED_TEMPLATE_PATH
        or slide.get(slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY)
        != size_slide_followup_candidate.EXPECTED_TEMPLATE_SHA256
        or type(template) is not np.ndarray
        or template.shape[:2]
        != (
            size_slide_followup_candidate.CANVAS_PX[1],
            size_slide_followup_candidate.CANVAS_PX[0],
        )
    ):
        raise runtime_config.ConfigurationError(
            "size slide active text-free contract failed validation"
        )
    try:
        layout = size_slide_followup_candidate.plan_size_slide_followup(
            selected_size,
        )
    except size_slide_followup_candidate.SizeSlideCandidateError:
        raise runtime_config.ConfigurationError(
            "size slide active text-free contract failed validation"
        ) from None

    result = Image.fromarray(template).convert("RGBA")
    draw = ImageDraw.Draw(result, "RGBA")
    card_width = layout.cards[0].rect[2] - layout.cards[0].rect[0]
    card_height = layout.cards[0].rect[3] - layout.cards[0].rect[1]
    size_font = load_font(max(25, min(46, int(card_height * 0.14))), "georgia.ttf")
    badge_font = load_font(max(13, min(18, int(card_height * 0.055))), "arial.ttf")
    for card in layout.cards:
        x0, y0, x1, y1 = card.rect
        selected = card.selected
        shadow = Image.new("RGBA", result.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow, "RGBA")
        shadow_draw.rounded_rectangle(
            (x0 + 5, y0 + 7, x1 + 6, y1 + 9),
            radius=24,
            fill=(70, 52, 35, 52 if selected else 34),
        )
        result = Image.alpha_composite(
            result,
            shadow.filter(ImageFilter.GaussianBlur(8)),
        )
        draw = ImageDraw.Draw(result, "RGBA")
        fill = (249, 242, 229, 242) if selected else (247, 241, 231, 214)
        outline = (190, 139, 57, 255) if selected else (172, 153, 126, 150)
        draw.rounded_rectangle(
            (x0, y0, x1, y1),
            radius=24,
            fill=fill,
            outline=outline,
            width=5 if selected else 2,
        )
        if selected:
            badge = size_slide_followup_candidate.SELECTED_BADGE
            bbox = draw.textbbox((0, 0), badge, font=badge_font)
            badge_width = bbox[2] - bbox[0] + 24
            draw.rounded_rectangle(
                (x0 + 12, y0 + 11, x0 + 12 + badge_width, y0 + 42),
                radius=12,
                fill=(188, 137, 55, 238),
            )
            draw.text(
                (x0 + 24, y0 + 16),
                badge,
                font=badge_font,
                fill=(255, 250, 241, 255),
            )

        _centered_text(
            draw,
            card.size,
            (x0 + x1) / 2,
            y0 + card_height * 0.20,
            size_font,
            (72, 66, 60),
        )
        first, second = (int(value) for value in card.size.split("\u00d7", 1))
        icon_top = y0 + card_height * 0.42
        icon_bottom = y0 + card_height * 0.82
        icon_scale = min(
            (card_width * 0.48) / first,
            (icon_bottom - icon_top) / second,
        )
        icon_w = max(24, int(round(first * icon_scale)))
        icon_h = max(34, int(round(second * icon_scale)))
        icon_x0 = int(round((x0 + x1 - icon_w) / 2))
        icon_y1 = int(round(icon_bottom))
        icon_box = (
            icon_x0,
            icon_y1 - icon_h,
            icon_x0 + icon_w,
            icon_y1,
        )
        draw.rectangle(
            icon_box,
            fill=(224, 210, 188, 225),
            outline=(165, 132, 88, 220),
            width=2,
        )
        draw.line(
            (
                icon_box[0] + 2,
                icon_box[1] + 2,
                icon_box[2] - 2,
                icon_box[1] + 2,
            ),
            fill=(255, 248, 235, 225),
            width=2,
        )
    return np.asarray(result.convert("RGB"), dtype=np.uint8)


def verified_fact_guard_passes(slide: dict, product: dict) -> bool:
    """Return true only for an exact, nonempty closed verification contract."""

    if type(slide) is not dict or type(product) is not dict:
        return False
    raw_fields = slide.get("verification_fields")
    if type(raw_fields) is list:
        if (
            not raw_fields
            or any(type(field) is not str or not field for field in raw_fields)
            or len(set(raw_fields)) != len(raw_fields)
        ):
            return False
        verification_fields = tuple(raw_fields)
    else:
        verification_field = slide.get("verification_field")
        verification_fields = (
            (verification_field,)
            if type(verification_field) is str and verification_field
            else ()
        )
    if not verification_fields or not all(
        product.get(field) is True for field in verification_fields
    ):
        return False
    raw_value_fields = slide.get("verified_value_fields", [])
    if type(raw_value_fields) is not list or any(
        type(field) is not str or not field for field in raw_value_fields
    ) or len(set(raw_value_fields)) != len(raw_value_fields):
        return False
    for field in raw_value_fields:
        value = product.get(field)
        if field == "package_contents":
            validated_value = _exact_registry_package_contents(value)
            if validated_value is None or validated_value != value:
                return False
        elif type(value) is not str or not value:
            return False
    return True


def render_verified_fact_guard(template: np.ndarray, slide: dict, product: dict) -> np.ndarray:
    """Hide unverified claims and draw dynamic facts only after exact authority."""

    if verified_fact_guard_passes(slide, product):
        return apply_product_text_overlays(template.copy(), slide, product)
    height, width = template.shape[:2]
    # Build a clean warm plate from a text-free edge sample. This retains the
    # reference's vertical light gradient without leaving blurred baked claims.
    strip = template[:, max(0, width - 90):max(1, width - 24)].astype(np.float32)
    row_color = np.median(strip, axis=1)
    row_color = cv2.GaussianBlur(
        row_color.reshape(height, 1, 3),
        (1, 0),
        sigmaX=0.0,
        sigmaY=32.0,
    )
    result = np.repeat(row_color, width, axis=1)
    horizontal = np.linspace(1.018, 0.982, width, dtype=np.float32)[None, :, None]
    result *= horizontal
    rng = np.random.default_rng(20260801 + int(str(slide.get("id", "0"))))
    noise = rng.normal(0.0, 1.0, (height, width)).astype(np.float32)
    noise = cv2.GaussianBlur(noise, (0, 0), sigmaX=1.4, sigmaY=1.4)
    result += noise[..., None] * 1.35
    result = np.clip(result, 0, 255).astype(np.uint8)
    pil = Image.fromarray(result)
    draw = ImageDraw.Draw(pil, "RGBA")
    width, height = pil.size
    draw.rounded_rectangle(
        (64, 310, width - 64, height - 150),
        radius=34,
        fill=(255, 251, 245, 190),
        outline=(213, 195, 169, 205),
        width=2,
    )
    heading = str(slide.get("placeholder_title", "Характеристики уточняются"))
    heading_font = load_font(58, "georgia.ttf")
    body_font = load_font(27, "arial.ttf")
    heading_wrapped = wrap_text(draw, heading, heading_font, width - 210)
    bbox = draw.multiline_textbbox((0, 0), heading_wrapped, font=heading_font, spacing=7, align="center")
    draw.multiline_text(
        ((width - (bbox[2] - bbox[0])) / 2, 505),
        heading_wrapped,
        font=heading_font,
        fill=(77, 72, 67, 255),
        spacing=7,
        align="center",
    )
    divider_y = 690
    draw.line((width / 2 - 135, divider_y, width / 2 + 135, divider_y), fill=(188, 143, 71, 175), width=2)
    draw.polygon(
        [(width / 2, divider_y - 7), (width / 2 + 7, divider_y), (width / 2, divider_y + 7), (width / 2 - 7, divider_y)],
        fill=(188, 143, 71, 205),
    )
    body = "Данные появятся после регистрации\nи проверки карточки товара"
    body_bbox = draw.multiline_textbbox((0, 0), body, font=body_font, spacing=7, align="center")
    draw.multiline_text(
        ((width - (body_bbox[2] - body_bbox[0])) / 2, 740),
        body,
        font=body_font,
        fill=(104, 97, 90, 255),
        spacing=7,
        align="center",
    )
    return np.asarray(pil.convert("RGB"), dtype=np.uint8)


def resize_production(image: np.ndarray, project: dict) -> np.ndarray:
    width, height = [int(value) for value in project.get("production_canvas", [1200, 1600])]
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)


def srgb_profile_bytes() -> bytes | None:
    global _SRGB_PROFILE_BYTES
    if _SRGB_PROFILE_BYTES is None:
        try:
            profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
            profile_bytes = bytearray(profile.tobytes())
            # LittleCMS stamps a fresh creation time into bytes 24..35 of the
            # ICC header. The colour transform is unchanged, but that timestamp
            # makes byte-identical renders receive different SHA-256 values on
            # every process run. Pin only the ICC header date so Fast Bulk,
            # approval snapshots and external archives remain reproducible.
            if len(profile_bytes) >= 36:
                fixed_date = (2000, 1, 1, 0, 0, 0)
                profile_bytes[24:36] = b"".join(
                    int(value).to_bytes(2, byteorder="big", signed=False)
                    for value in fixed_date
                )
            _SRGB_PROFILE_BYTES = bytes(profile_bytes)
        except Exception:
            return None
    return _SRGB_PROFILE_BYTES


def save_srgb_rgb(path: Path, image: np.ndarray, quality: int = 95) -> None:
    """Save a production or mobile asset with an explicit sRGB profile."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pil = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8), mode="RGB")
    profile = srgb_profile_bytes()
    options = {"icc_profile": profile} if profile is not None else {}
    if path.suffix.lower() in {".jpg", ".jpeg"}:
        pil.save(
            path,
            quality=int(quality),
            subsampling=0,
            optimize=True,
            **options,
        )
    else:
        pil.save(path, **options)


def adaptive_mobile_resize(image: np.ndarray, width: int, cfg: dict) -> np.ndarray:
    """Downsample and restore restrained luminance acuity without colour halos."""
    height = max(1, int(round(image.shape[0] * width / max(1, image.shape[1]))))
    resized = cv2.resize(image, (int(width), height), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(resized, cv2.COLOR_RGB2LAB).astype(np.float32)
    luminance = lab[..., 0]
    blur = cv2.GaussianBlur(luminance, (0, 0), sigmaX=0.68, sigmaY=0.68)
    detail = luminance - blur
    threshold = float(cfg.get("sharpen_noise_threshold", 1.6))
    detail *= np.clip((np.abs(detail) - threshold) / max(1.0, threshold * 2.0), 0.0, 1.0)
    base_amount = float(cfg.get("sharpen_amount", 0.18))
    amount = base_amount * float(np.clip(375.0 / max(320.0, width), 0.82, 1.12))
    lab[..., 0] = np.clip(luminance + np.clip(detail, -9.0, 9.0) * amount, 0.0, 255.0)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)


def _mobile_reflow_profile(project: dict, slide: dict, width: int | None = None) -> dict:
    profiles = project.get("mobile_reflow_profiles", {})
    profile = copy.deepcopy(profiles.get(str(slide.get("id", "")).zfill(2), {}))
    overrides = dict(profile.pop("width_overrides", {}))
    if width is None or not overrides:
        return profile
    override = copy.deepcopy(overrides.get(str(int(width)), {}))
    if not override:
        return profile
    if override.get("zones") is not None:
        profile["zones"] = list(override.pop("zones"))
    zone_rects = list(override.pop("zone_rects", []))
    role_scales = {
        str(role): float(value)
        for role, value in dict(override.pop("role_font_scales", {})).items()
    }
    for zone_index, zone in enumerate(profile.get("zones", [])):
        if zone_index < len(zone_rects) and zone_rects[zone_index]:
            zone["rect"] = list(zone_rects[zone_index])
        for block in zone.get("blocks", []):
            scale = role_scales.get(str(block.get("role", "body")), 1.0)
            if abs(scale - 1.0) > 1e-6:
                block["font_size"] = float(block.get("font_size", 11)) * scale
                block["min_font_size"] = float(block.get("min_font_size", 9)) * scale
    profile.update(override)
    return profile


def _desktop_semantic_profile(project: dict, slide: dict) -> dict:
    profiles = project.get("desktop_semantic_profiles", {})
    return dict(profiles.get(str(slide.get("id", "")).zfill(2), {}))


def _semantic_zone_blocks(project: dict, slide: dict, zone: dict) -> list[dict]:
    source_zone: dict = zone
    if zone.get("blocks"):
        blocks = [dict(block) for block in zone.get("blocks", [])]
    else:
        if zone.get("source_mobile_zone") is None:
            return []
        mobile_zones = _mobile_reflow_profile(project, slide).get("zones", [])
        source_index = int(zone.get("source_mobile_zone", 0))
        if not 0 <= source_index < len(mobile_zones):
            return []
        source_zone = mobile_zones[source_index]
        blocks = [dict(block) for block in source_zone.get("blocks", [])]
    if zone.get("block_indices") is not None:
        indices = {int(value) for value in zone.get("block_indices", [])}
        blocks = [block for index, block in enumerate(blocks) if index in indices]
    if bool(zone.get("suppress_dividers", False)):
        for block in blocks:
            block.pop("divider_after", None)
    label_scale = float(zone.get("label_font_scale", source_zone.get("label_font_scale", 1.0)))
    if abs(label_scale - 1.0) > 1e-6:
        for block in blocks:
            if str(block.get("role", "")) == "label":
                block["font_size"] = float(block.get("font_size", 11)) * label_scale
                block["min_font_size"] = float(block.get("min_font_size", 9)) * label_scale
    return blocks


def _erase_semantic_text_region(image: np.ndarray, region_cfg: dict) -> np.ndarray:
    """Inpaint letter strokes from local contrast without flattening the whole surface."""
    rect = [int(value) for value in region_cfg.get("rect", [])]
    if len(rect) != 4:
        return image.copy()
    x0, y0, x1, y1 = rect
    result = image.copy()
    crop = result[y0:y1, x0:x1]
    if crop.size == 0:
        return result
    gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY).astype(np.float32)
    sigma = max(2.5, min(crop.shape[:2]) * float(region_cfg.get("background_sigma_ratio", 0.045)))
    background = cv2.GaussianBlur(gray, (0, 0), sigmaX=sigma, sigmaY=sigma)
    polarity = str(region_cfg.get("polarity", "dark"))
    if polarity == "light":
        detail = gray - background
    elif polarity == "both":
        detail = np.abs(gray - background)
    else:
        detail = background - gray
    threshold = float(region_cfg.get("detail_threshold", 8.5))
    mask = (detail >= threshold).astype(np.uint8) * 255
    if bool(region_cfg.get("include_gold", False)):
        hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV)
        gold = (
            (hsv[..., 0] >= 7)
            & (hsv[..., 0] <= 35)
            & (hsv[..., 1] >= 48)
            & (hsv[..., 2] >= 70)
        ).astype(np.uint8) * 255
        mask = np.maximum(mask, gold)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    filtered = np.zeros_like(mask)
    maximum_area = max(40, int(mask.size * 0.085))
    maximum_height = max(12, int(mask.shape[0] * 0.30))
    for label in range(1, count):
        area = int(stats[label, cv2.CC_STAT_AREA])
        component_height = int(stats[label, cv2.CC_STAT_HEIGHT])
        if 2 <= area <= maximum_area and component_height <= maximum_height:
            filtered[labels == label] = 255
    kernel = np.ones((3, 3), np.uint8)
    filtered = cv2.dilate(filtered, kernel, iterations=max(1, int(region_cfg.get("dilate", 1))))
    result[y0:y1, x0:x1] = cv2.inpaint(
        crop,
        filtered,
        max(2, int(region_cfg.get("radius", 4))),
        cv2.INPAINT_TELEA,
    )
    return result


def _erase_tone_text_region(image: np.ndarray, region_cfg: dict) -> np.ndarray:
    """Remove dark neutral typography with an explicit tone mask and preserve colored graphics."""
    rect = [int(value) for value in region_cfg.get("rect", [])]
    if len(rect) != 4:
        return image.copy()
    x0, y0, x1, y1 = rect
    result = image.copy()
    crop = result[y0:y1, x0:x1]
    if crop.size == 0:
        return result
    gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV)
    dark_threshold = int(region_cfg.get("dark_threshold", 170))
    saturation_maximum = int(region_cfg.get("saturation_maximum", 82))
    mask = ((gray <= dark_threshold) & (hsv[..., 1] <= saturation_maximum)).astype(np.uint8) * 255
    if bool(region_cfg.get("include_gold", False)):
        gold = (
            (hsv[..., 0] >= 7)
            & (hsv[..., 0] <= 35)
            & (hsv[..., 1] >= 42)
            & (hsv[..., 2] >= 70)
        ).astype(np.uint8) * 255
        mask = np.maximum(mask, gold)
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    mask = cv2.dilate(mask, kernel, iterations=max(1, int(region_cfg.get("dilate", 2))))
    result[y0:y1, x0:x1] = cv2.inpaint(
        crop,
        mask,
        max(2, int(region_cfg.get("radius", 6))),
        cv2.INPAINT_TELEA,
    )
    return result


def _reconstruct_semantic_surface(image: np.ndarray, region_cfg: dict) -> np.ndarray:
    """Build a feathered text-free surface from the region boundary and local microtexture."""
    rect = [int(value) for value in region_cfg.get("rect", [])]
    if len(rect) != 4:
        return image.copy()
    x0, y0, x1, y1 = rect
    result = image.copy()
    crop = result[y0:y1, x0:x1].astype(np.float32)
    if crop.size == 0:
        return result
    height, width = crop.shape[:2]
    patch = max(3, int(round(min(width, height) * 0.11)))
    corners = [
        np.median(crop[:patch, :patch].reshape(-1, 3), axis=0),
        np.median(crop[:patch, -patch:].reshape(-1, 3), axis=0),
        np.median(crop[-patch:, :patch].reshape(-1, 3), axis=0),
        np.median(crop[-patch:, -patch:].reshape(-1, 3), axis=0),
    ]
    horizontal = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :, None]
    vertical = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    top = corners[0][None, None, :] * (1.0 - horizontal) + corners[1][None, None, :] * horizontal
    bottom = corners[2][None, None, :] * (1.0 - horizontal) + corners[3][None, None, :] * horizontal
    surface = top * (1.0 - vertical) + bottom * vertical
    low_sigma = max(
        4.0,
        min(width, height) * float(region_cfg.get("low_frequency_blur_sigma_ratio", 0.16)),
    )
    low_frequency = cv2.GaussianBlur(crop, (0, 0), sigmaX=low_sigma, sigmaY=low_sigma)
    residual = crop - cv2.GaussianBlur(crop, (0, 0), sigmaX=2.2, sigmaY=2.2)
    texture_scale = np.clip(np.percentile(np.abs(residual), 70, axis=(0, 1)), 0.35, 3.0)
    seed = 20260802 + x0 * 13 + y0 * 17 + x1 * 19 + y1 * 23
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, (height, width)).astype(np.float32)
    noise = cv2.GaussianBlur(noise, (0, 0), sigmaX=0.75, sigmaY=0.75)
    low_weight = float(np.clip(region_cfg.get("low_frequency_weight", 0.08), 0.0, 0.35))
    surface = surface * (1.0 - low_weight) + low_frequency * low_weight + noise[..., None] * texture_scale[None, None, :] * 0.28
    feather = max(4, int(round(float(region_cfg.get("feather", 22)))))
    xs = np.minimum(np.arange(width), np.arange(width)[::-1]).astype(np.float32)
    ys = np.minimum(np.arange(height), np.arange(height)[::-1]).astype(np.float32)
    edge_distance = np.minimum(ys[:, None], xs[None, :])
    alpha = np.clip(edge_distance / max(1.0, feather), 0.0, 1.0)
    alpha = cv2.GaussianBlur(alpha, (0, 0), sigmaX=max(0.8, feather * 0.10), sigmaY=max(0.8, feather * 0.10))[..., None]
    result[y0:y1, x0:x1] = np.clip(crop * (1.0 - alpha) + surface * alpha, 0.0, 255.0).astype(np.uint8)
    return result


def build_semantic_clean_plate(image: np.ndarray, slide: dict, project: dict) -> tuple[np.ndarray, dict]:
    """Remove rendered or baked copy while preserving the scene and non-text graphics."""
    profile = _desktop_semantic_profile(project, slide)
    if bool(profile.get("template_clean_plate", False)):
        return image.copy(), {"status": "PASS", "mode": "template_clean_plate", "regions": [], "issues": []}
    if bool(profile.get("preserve_rendered", False)):
        return image.copy(), {"status": "PASS", "mode": "preserve_rendered", "regions": [], "issues": []}
    clean_regions = list(profile.get("clean_regions", []))
    if not clean_regions:
        return image.copy(), {"status": "NOT_APPLICABLE", "regions": [], "issues": []}
    result = image.copy()
    diagnostics = []
    issues = []
    for index, region_cfg in enumerate(clean_regions, start=1):
        rect = [int(value) for value in region_cfg.get("rect", [])]
        if len(rect) != 4:
            issues.append("semantic_clean_region_missing")
            continue
        before = result.copy()
        method = str(region_cfg.get("method", "tone"))
        if method == "surface":
            result = _reconstruct_semantic_surface(result, region_cfg)
        elif method == "detail":
            result = _erase_semantic_text_region(result, region_cfg)
        else:
            result = _erase_tone_text_region(result, region_cfg)
        x0, y0, x1, y1 = rect
        difference = np.mean(np.abs(result[y0:y1, x0:x1].astype(np.float32) - before[y0:y1, x0:x1].astype(np.float32)), axis=2)
        changed_ratio = float(np.mean(difference > 1.5)) if difference.size else 0.0
        if changed_ratio < float(region_cfg.get("minimum_changed_ratio", 0.0003)):
            issues.append("semantic_clean_region_unchanged")
        diagnostics.append(
            {
                "region": index,
                "rect": rect,
                "changed_pixel_ratio": round(changed_ratio, 6),
            }
        )
    issues = list(dict.fromkeys(issues))
    return result, {
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "regions": diagnostics,
    }


def apply_desktop_semantic_text_layers(
    image: np.ndarray,
    slide: dict,
    product: dict,
    project: dict,
    accent_rgb: np.ndarray | None = None,
) -> tuple[np.ndarray, dict]:
    """Render desktop and mobile copy from the same semantic block definitions."""
    profile = _desktop_semantic_profile(project, slide)
    if bool(profile.get("preserve_rendered", False)):
        return image.copy(), {
            "status": "PASS",
            "mode": "preserve_rendered",
            "zones": [],
            "issues": [],
            "optical_balance": {"status": "PASS", "mode": "preserve_rendered", "score": 1.0, "issues": []},
        }
    if not profile.get("zones"):
        return image.copy(), {"status": "NOT_APPLICABLE", "zones": [], "issues": []}
    expanded_zones = []
    mobile_zones = _mobile_reflow_profile(project, slide).get("zones", [])
    for zone in profile.get("zones", []):
        expanded = dict(zone)
        expanded["blocks"] = _semantic_zone_blocks(project, slide, zone)
        # The selected source blocks are already materialized above. Keeping
        # block_indices would filter the shortened list a second time.
        expanded.pop("block_indices", None)
        expanded.pop("source_mobile_zone", None)
        expanded["panel_opacity"] = 0.0
        source_index = zone.get("source_mobile_zone")
        if source_index is not None and 0 <= int(source_index) < len(mobile_zones):
            source_zone = mobile_zones[int(source_index)]
            for key in ("text_shadow_opacity", "inset"):
                if key in source_zone and key not in expanded:
                    expanded[key] = source_zone[key]
        expanded_zones.append(expanded)
    slide_id = str(slide.get("id", "")).zfill(2)
    desktop_project = dict(project)
    desktop_cfg = dict(project.get("mobile_export", {}))
    desktop_cfg["reflow_reference_width"] = int(project.get("mobile_export", {}).get("reflow_reference_width", 375))
    desktop_cfg["minimum_critical_text_px"] = 28
    desktop_project["mobile_export"] = desktop_cfg
    desktop_project["mobile_reflow_profiles"] = {slide_id: {"zones": expanded_zones}}
    rendered, qa = apply_mobile_semantic_reflow(
        image,
        slide,
        product,
        desktop_project,
        render=True,
        clean_base=True,
        accent_rgb=accent_rgb,
    )
    qa["variant"] = "desktop"
    return rendered, qa


def _resolve_mobile_block_text(block: dict, slide: dict, product: dict) -> str:
    if block.get("field"):
        return str(product.get(block["field"], block.get("default_text", ""))).strip()
    if block.get("slide_field"):
        return str(slide.get(block["slide_field"], block.get("default_text", ""))).strip()
    if block.get("expected_index") is not None:
        expected = list(slide.get("qa_expected_texts", []))
        index = int(block["expected_index"])
        return str(expected[index]).strip() if 0 <= index < len(expected) else ""
    return str(block.get("text", "")).strip()


def _rounded_mobile_mask(width: int, height: int, radius: int) -> np.ndarray:
    mask = Image.new("L", (max(1, width), max(1, height)), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, max(0, width - 1), max(0, height - 1)),
        radius=max(1, min(radius, width // 2, height // 2)),
        fill=255,
    )
    return np.asarray(mask, dtype=np.float32) / 255.0


def _apply_mobile_reflow_panel(
    image: np.ndarray,
    rect: tuple[int, int, int, int],
    opacity: float,
    radius: int,
) -> np.ndarray:
    x0, y0, x1, y1 = rect
    if x1 <= x0 or y1 <= y0:
        return image
    result = image.copy()
    crop = result[y0:y1, x0:x1].astype(np.float32)
    height, width = crop.shape[:2]
    patch = max(2, int(round(min(width, height) * 0.14)))
    corner_tl = np.median(crop[:patch, :patch].reshape(-1, 3), axis=0)
    corner_tr = np.median(crop[:patch, -patch:].reshape(-1, 3), axis=0)
    corner_bl = np.median(crop[-patch:, :patch].reshape(-1, 3), axis=0)
    corner_br = np.median(crop[-patch:, -patch:].reshape(-1, 3), axis=0)
    horizontal = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :, None]
    vertical = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    top = corner_tl[None, None, :] * (1.0 - horizontal) + corner_tr[None, None, :] * horizontal
    bottom = corner_bl[None, None, :] * (1.0 - horizontal) + corner_br[None, None, :] * horizontal
    surface = top * (1.0 - vertical) + bottom * vertical
    surface = cv2.GaussianBlur(surface.astype(np.float32), (0, 0), sigmaX=1.1, sigmaY=1.1)
    mask = _rounded_mobile_mask(width, height, radius)
    mask = cv2.GaussianBlur(mask, (0, 0), sigmaX=0.65, sigmaY=0.65)
    requested_opacity = float(np.clip(opacity, 0.0, 1.0))
    effective_opacity = 0.996 + max(0.0, requested_opacity - 0.80) * 0.015
    alpha = np.clip(mask * min(0.999, effective_opacity), 0.0, 1.0)[..., None]
    result[y0:y1, x0:x1] = np.clip(crop * (1.0 - alpha) + surface * alpha, 0.0, 255.0).astype(np.uint8)
    return result


def _mobile_text_layout(
    draw: ImageDraw.ImageDraw,
    blocks: list[dict],
    slide: dict,
    product: dict,
    max_width: int,
    max_height: int,
    scale: float,
) -> tuple[list[dict], bool]:
    resolved = []
    for block in blocks:
        text_value = _resolve_mobile_block_text(block, slide, product)
        if text_value:
            resolved.append((block, text_value))
    if not resolved:
        return [], True
    chosen: list[dict] = []
    fits = False
    for reduction in np.linspace(1.0, 0.70, 13):
        candidate: list[dict] = []
        total_height = 0
        valid = True
        for block, text_value in resolved:
            preferred = max(6, int(round(float(block.get("font_size", 12)) * scale * reduction)))
            minimum = max(6, int(round(float(block.get("min_font_size", 8)) * scale)))
            font_size = max(minimum, preferred)
            role = str(block.get("role", "body"))
            default_font = "georgia.ttf" if role in {"heading", "subheading", "label", "status"} else "arial.ttf"
            font = load_font(font_size, str(block.get("font", default_font)))
            default_spacing = 2.4 if role == "heading" else 2.0 if role in {"subheading", "label", "status"} else 3.0
            spacing = max(1, int(round(float(block.get("line_spacing", default_spacing)) * scale)))
            max_lines = int(block.get("max_lines", 4 if role == "heading" else 20))
            if bool(block.get("balanced_wrap", role == "heading")):
                wrapped = balanced_wrap_text(
                    draw,
                    text_value,
                    font,
                    max_width,
                    max_lines=max_lines,
                    preferred_lines=int(block["preferred_lines"]) if block.get("preferred_lines") is not None else None,
                )
            else:
                wrapped = wrap_text(draw, text_value, font, max_width)
            bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=spacing, align="left")
            text_width = int(bbox[2] - bbox[0])
            text_height = int(bbox[3] - bbox[1])
            if len(wrapped.splitlines()) > max_lines or text_width > max_width:
                valid = False
            default_gap = 12.0 if role == "heading" else 7.0 if role in {"subheading", "body"} else 4.0
            gap = max(2, int(round(float(block.get("gap_after", default_gap)) * scale)))
            candidate.append(
                {
                    "block": block,
                    "text": text_value,
                    "wrapped": wrapped,
                    "font": font,
                    "font_size": font_size,
                    "spacing": spacing,
                    "bbox": bbox,
                    "width": text_width,
                    "height": text_height,
                    "gap": gap,
                    "line_count": len(wrapped.splitlines()),
                }
            )
            total_height += text_height + gap
        if candidate:
            total_height -= candidate[-1]["gap"]
        if valid and total_height <= max_height:
            chosen = candidate
            fits = True
            break
        chosen = candidate
    return chosen, fits


def _adaptive_semantic_gold(accent_rgb: np.ndarray | None, dark_background: bool) -> tuple[int, int, int]:
    base = np.array((213, 170, 91) if dark_background else (169, 126, 58), dtype=np.float32)
    if accent_rgb is None:
        return tuple(int(round(value)) for value in base)
    accent = np.asarray(accent_rgb, dtype=np.uint8).reshape(1, 1, 3)
    hsv = cv2.cvtColor(accent, cv2.COLOR_RGB2HSV)[0, 0]
    hue = int(hsv[0])
    saturation = float(hsv[1]) / 255.0
    cool = 38 <= hue <= 132
    target = np.array((205, 174, 116) if cool else (183, 126, 48), dtype=np.float32)
    strength = float(np.clip(0.16 + saturation * 0.16, 0.16, 0.30))
    adapted = base * (1.0 - strength) + target * strength
    return tuple(int(round(value)) for value in np.clip(adapted, 0.0, 255.0))


def _draw_semantic_text(
    pil: Image.Image,
    position: tuple[float, float],
    value: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    spacing: int,
    align: str,
    shadow_opacity: int,
    scale: float,
) -> Image.Image:
    if shadow_opacity <= 0:
        ImageDraw.Draw(pil).multiline_text(position, value, font=font, fill=fill, spacing=spacing, align=align)
        return pil
    rgba = pil.convert("RGBA")
    shadow = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_rgb = (250, 246, 238) if _srgb_luminance(fill) < 0.40 else (24, 22, 20)
    offset = max(1, int(round(0.65 * scale)))
    shadow_draw.multiline_text(
        (position[0], position[1] + offset),
        value,
        font=font,
        fill=(*shadow_rgb, int(np.clip(shadow_opacity, 0, 110))),
        spacing=spacing,
        align=align,
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(0.45, 0.48 * scale)))
    rgba = Image.alpha_composite(rgba, shadow)
    ImageDraw.Draw(rgba).multiline_text(position, value, font=font, fill=(*fill, 255), spacing=spacing, align=align)
    return rgba.convert("RGB")


def evaluate_semantic_optical_balance(reflow_qa: dict) -> dict:
    if reflow_qa.get("mode") == "preserve_rendered":
        return {"status": "PASS", "mode": "preserve_rendered", "score": 1.0, "issues": []}
    zones = list(reflow_qa.get("zones", []))
    if not zones:
        return {"status": "NOT_APPLICABLE", "score": None, "issues": []}
    issues: list[str] = []
    scores: list[float] = []
    for zone in zones:
        x0, y0, x1, y1 = [float(value) for value in zone.get("rect", [0, 0, 0, 0])]
        boxes = list(zone.get("text_boxes", []))
        zone_width = max(1.0, x1 - x0)
        zone_height = max(1.0, y1 - y0)
        if not boxes:
            issues.append("optical_text_missing")
            continue
        occupied_height = sum(max(0.0, float(box[3] - box[1])) for box in boxes) / zone_height
        maximum_width = max(max(0.0, float(box[2] - box[0])) for box in boxes) / zone_width
        minimum_margin = min(
            min(float(box[0]) - x0, x1 - float(box[2]), float(box[1]) - y0, y1 - float(box[3]))
            for box in boxes
        )
        margin_ratio = minimum_margin / max(1.0, min(zone_width, zone_height))
        if occupied_height > 0.82:
            issues.append("optical_vertical_overfill")
        if maximum_width > 0.97:
            issues.append("optical_horizontal_overfill")
        if margin_ratio < -0.005:
            issues.append("optical_edge_collision")
        if str(zone.get("vertical_align", "start")) == "center":
            group_center = (min(float(box[1]) for box in boxes) + max(float(box[3]) for box in boxes)) / 2.0
            if abs(group_center - (y0 + y1) / 2.0) / zone_height > 0.08:
                issues.append("optical_center_misalignment")
        score = 1.0
        score -= max(0.0, occupied_height - 0.66) * 0.8
        score -= max(0.0, maximum_width - 0.90) * 1.2
        score -= max(0.0, 0.02 - margin_ratio) * 1.5
        scores.append(float(np.clip(score, 0.0, 1.0)))
    issues = list(dict.fromkeys(issues))
    return {
        "status": "PASS" if not issues else "WARN",
        "score": round(min(scores) if scores else 0.0, 4),
        "issues": issues,
    }


def apply_mobile_semantic_reflow(
    image: np.ndarray,
    slide: dict,
    product: dict,
    project: dict,
    render: bool = True,
    clean_base: bool = False,
    accent_rgb: np.ndarray | None = None,
) -> tuple[np.ndarray, dict]:
    cfg = dict(project.get("mobile_export", {}))
    height, width = image.shape[:2]
    profile = _mobile_reflow_profile(project, slide, width=width)
    if bool(profile.get("preserve_rendered", False)):
        return image.copy(), {
            "status": "PASS",
            "mode": "preserve_rendered",
            "zones": [],
            "issues": [],
            "optical_balance": {"status": "PASS", "mode": "preserve_rendered", "score": 1.0, "issues": []},
            "minimum_critical_font_size_px": None,
            "minimum_required_critical_font_size_px": None,
        }
    if not bool(cfg.get("reflow_enabled", False)) or not profile.get("zones"):
        return image, {"status": "NOT_APPLICABLE", "zones": [], "issues": []}
    production_canvas = tuple(int(value) for value in project.get("production_canvas", [1200, 1600]))
    reference_width = max(1, int(cfg.get("reflow_reference_width", 375)))
    scale = width / float(reference_width)
    result = image.copy()
    zone_results = []
    issues: list[str] = []
    minimum_critical_size: float | None = None
    semantic_zones: list[dict] = []
    for configured_zone in profile.get("zones", []):
        block_rects = list(configured_zone.get("block_rects", []))
        configured_blocks = list(configured_zone.get("blocks", []))
        if block_rects and len(block_rects) == len(configured_blocks):
            block_aligns = list(configured_zone.get("block_aligns", []))
            for block_index, (block_rect, configured_block) in enumerate(zip(block_rects, configured_blocks)):
                split_zone = dict(configured_zone)
                split_block = dict(configured_block)
                if block_index > 0:
                    split_block.pop("divider_after", None)
                split_zone.pop("block_rects", None)
                split_zone.pop("block_aligns", None)
                split_zone["rect"] = block_rect
                split_zone["blocks"] = [split_block]
                split_zone["vertical_align"] = "center"
                if block_index < len(block_aligns):
                    split_zone["align"] = block_aligns[block_index]
                semantic_zones.append(split_zone)
        else:
            semantic_zones.append(dict(configured_zone))
    for zone_index, zone in enumerate(semantic_zones, start=1):
        rect = _scale_mobile_rect(zone["rect"], (height, width), production_canvas)
        x0, y0, x1, y1 = rect
        if x1 <= x0 or y1 <= y0:
            issues.append("mobile_reflow_missing")
            continue
        inset = max(5, int(round(float(zone.get("inset", 9)) * scale)))
        available_width = max(1, x1 - x0 - inset * 2)
        available_height = max(1, y1 - y0 - inset * 2)
        scratch = ImageDraw.Draw(Image.fromarray(result))
        layout, fits = _mobile_text_layout(
            scratch,
            _semantic_zone_blocks(project, slide, zone),
            slide,
            product,
            available_width,
            available_height,
            scale,
        )
        if not fits:
            issues.append("mobile_reflow_overflow")
        if not layout:
            issues.append("mobile_reflow_missing")
            continue
        if render and not clean_base and float(zone.get("panel_opacity", 0.0)) > 0.0:
            radius = max(5, int(round(float(zone.get("radius", 16)) * scale)))
            result = _apply_mobile_reflow_panel(
                result,
                rect,
                float(zone.get("panel_opacity", 0.90)),
                radius,
            )
        panel_crop = result[y0:y1, x0:x1]
        panel_luminance = robust_luminance(panel_crop)
        if panel_luminance >= 0.48:
            heading_color = adaptive_text_color((61, 58, 54), panel_crop, min_ratio=4.35)
            body_color = adaptive_text_color((82, 77, 71), panel_crop, min_ratio=4.15)
        else:
            heading_color = adaptive_text_color((247, 241, 231), panel_crop, min_ratio=4.35)
            body_color = adaptive_text_color((230, 223, 212), panel_crop, min_ratio=4.15)
        gold_color = _adaptive_semantic_gold(accent_rgb, dark_background=panel_luminance < 0.48)
        gray_crop = cv2.cvtColor(panel_crop, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
        luminance_span = float(np.percentile(gray_crop, 88) - np.percentile(gray_crop, 12)) if gray_crop.size else 0.0
        automatic_shadow = 46 if luminance_span >= 0.24 else 32 if luminance_span >= 0.15 else 0
        shadow_opacity = int(zone.get("text_shadow_opacity", automatic_shadow))
        total_height = sum(item["height"] + item["gap"] for item in layout) - layout[-1]["gap"]
        vertical_align = str(zone.get("vertical_align", "start"))
        cursor_y = y0 + inset
        if vertical_align == "center":
            cursor_y = y0 + max(inset, int(round((y1 - y0 - total_height) / 2)))
        elif vertical_align == "space_between" and len(layout) > 1:
            free_height = max(0, available_height - sum(item["height"] for item in layout))
            distributed_gap = max(2, int(round(free_height / (len(layout) - 1))))
            for item in layout[:-1]:
                item["gap"] = distributed_gap
            layout[-1]["gap"] = 0
            total_height = sum(item["height"] + item["gap"] for item in layout)
        align = str(zone.get("align", "left"))
        text_boxes = []
        pil = Image.fromarray(result)
        draw = ImageDraw.Draw(pil)
        for item in layout:
            block = item["block"]
            text_width = item["width"]
            if align == "center":
                text_x = x0 + (x1 - x0 - text_width) / 2
            elif align == "right":
                text_x = x1 - inset - text_width
            else:
                text_x = x0 + inset
            role = str(block.get("role", "body"))
            color = heading_color if role in {"heading", "subheading", "label", "status"} else body_color
            bbox = item["bbox"]
            draw_y = cursor_y - bbox[1]
            if render:
                pil = _draw_semantic_text(
                    pil,
                    (text_x, draw_y),
                    item["wrapped"],
                    item["font"],
                    color,
                    item["spacing"],
                    align,
                    shadow_opacity,
                    scale,
                )
                draw = ImageDraw.Draw(pil)
            box = [
                int(round(text_x)),
                int(round(cursor_y)),
                int(round(text_x + text_width)),
                int(round(cursor_y + item["height"])),
            ]
            text_boxes.append(box)
            if str(block.get("priority", "secondary")) == "critical":
                size_value = float(item["font_size"])
                minimum_critical_size = size_value if minimum_critical_size is None else min(minimum_critical_size, size_value)
            cursor_y += item["height"]
            if block.get("divider_after"):
                divider_y = cursor_y + max(1, item["gap"] // 2)
                divider_width = min(available_width, max(18, int(round(available_width * 0.42))))
                if align == "center":
                    divider_x0 = x0 + (x1 - x0 - divider_width) / 2
                elif align == "right":
                    divider_x0 = x1 - inset - divider_width
                else:
                    divider_x0 = x0 + inset
                if render:
                    draw.line(
                        (divider_x0, divider_y, divider_x0 + divider_width, divider_y),
                        fill=gold_color,
                        width=max(1, int(round(scale))),
                    )
                    diamond = max(1, int(round(2.2 * scale)))
                    center_x = divider_x0 + divider_width / 2
                    draw.polygon(
                        [
                            (center_x, divider_y - diamond),
                            (center_x + diamond, divider_y),
                            (center_x, divider_y + diamond),
                            (center_x - diamond, divider_y),
                        ],
                        fill=gold_color,
                    )
            cursor_y += item["gap"]
        if render:
            result = np.asarray(pil.convert("RGB"), dtype=np.uint8)
        zone_results.append(
            {
                "zone": zone_index,
                "rect": list(rect),
                "status": "PASS" if fits else "WARN",
                "minimum_font_size_px": min(float(item["font_size"]) for item in layout),
                "critical_font_sizes_px": [
                    float(item["font_size"])
                    for item in layout
                    if str(item["block"].get("priority", "secondary")) == "critical"
                ],
                "text_boxes": text_boxes,
                "roles": [str(item["block"].get("role", "body")) for item in layout],
                "line_counts": [int(item.get("line_count", 1)) for item in layout],
                "align": align,
                "vertical_align": vertical_align,
                "background_luminance": round(float(panel_luminance), 4),
                "background_luminance_span": round(luminance_span, 4),
                "text_shadow_opacity": shadow_opacity,
                "heading_color": list(heading_color),
                "body_color": list(body_color),
                "gold_color": list(gold_color),
            }
        )
    minimum_required = float(cfg.get("minimum_critical_text_px", 12)) * min(1.0, width / 320.0)
    if minimum_critical_size is not None and minimum_critical_size < minimum_required:
        issues.append("mobile_reflow_critical_text_too_small")
    issues = list(dict.fromkeys(issues))
    qa = {
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "zones": zone_results,
        "minimum_critical_font_size_px": minimum_critical_size,
        "minimum_required_critical_font_size_px": round(minimum_required, 2),
    }
    qa["optical_balance"] = evaluate_semantic_optical_balance(qa)
    if qa["optical_balance"].get("status") == "WARN":
        qa["status"] = "WARN"
        qa["issues"] = list(dict.fromkeys([*qa["issues"], *qa["optical_balance"].get("issues", [])]))
    return result, qa


def _mobile_native_profile(project: dict, slide: dict) -> dict:
    cfg = dict(project.get("mobile_native_composition", {}))
    profiles = dict(cfg.get("profiles", {}))
    slide_key = str(slide.get("id", "")).zfill(2)
    profile = copy.deepcopy(profiles.get(slide_key, {}))
    profile.setdefault("enabled", bool(cfg.get("enabled", False)) and slide_key in profiles)
    profile.setdefault(
        "minimum_protected_visibility",
        float(cfg.get("minimum_protected_visibility", 0.995)),
    )
    profile.setdefault("protection_margin", float(cfg.get("protection_margin", 10.0)))
    return profile


def _mobile_protected_rects(
    slide: dict,
    project: dict,
    image_shape: tuple[int, int],
    profile: dict,
) -> list[list[float]]:
    height, width = image_shape
    layout_width, layout_height = [
        float(value) for value in project.get("layout_canvas", [width, height])
    ]
    rects: list[list[float]] = []
    if bool(profile.get("protect_artwork", True)):
        for placement in slide.get("placements", []):
            quad = np.asarray(placement.get("quad", []), dtype=np.float32)
            if quad.shape != (4, 2):
                continue
            rects.append(
                [
                    float(np.min(quad[:, 0]) * width / max(1.0, layout_width)),
                    float(np.min(quad[:, 1]) * height / max(1.0, layout_height)),
                    float(np.max(quad[:, 0]) * width / max(1.0, layout_width)),
                    float(np.max(quad[:, 1]) * height / max(1.0, layout_height)),
                ]
            )
    rects.extend([list(map(float, rect)) for rect in profile.get("protected_rects", [])])
    return rects


def apply_native_mobile_composition(
    image: np.ndarray,
    slide: dict,
    project: dict,
    width: int,
) -> tuple[np.ndarray, dict]:
    """Reframe the clean scene before downsampling while retaining complete Artwork."""
    profile = _mobile_native_profile(project, slide)
    if not bool(profile.get("enabled", False)):
        return image.copy(), {
            "status": "NOT_APPLICABLE",
            "mode": "proportional_resize",
            "requested_zoom": 1.0,
            "effective_zoom": 1.0,
            "minimum_protected_visibility": None,
            "protected_regions": [],
        }
    height, source_width = image.shape[:2]
    zoom_map = dict(profile.get("zoom_by_width", {}))
    requested_zoom = max(1.0, float(zoom_map.get(str(int(width)), profile.get("zoom", 1.0))))
    anchor = profile.get("anchor", [0.5, 0.5])
    anchor_x = float(np.clip(float(anchor[0]), 0.0, 1.0))
    anchor_y = float(np.clip(float(anchor[1]), 0.0, 1.0))
    aspect = source_width / max(1.0, height)
    crop_width = source_width / requested_zoom
    crop_height = crop_width / aspect
    protected = _mobile_protected_rects(slide, project, (height, source_width), profile)
    margin = max(0.0, float(profile.get("protection_margin", 10.0)))
    if protected:
        union_x0 = min(rect[0] for rect in protected)
        union_y0 = min(rect[1] for rect in protected)
        union_x1 = max(rect[2] for rect in protected)
        union_y1 = max(rect[3] for rect in protected)
        required_width = max(1.0, union_x1 - union_x0 + margin * 2.0)
        required_height = max(1.0, union_y1 - union_y0 + margin * 2.0)
        crop_width = max(crop_width, required_width, required_height * aspect)
        crop_height = crop_width / aspect
    crop_width = min(float(source_width), crop_width)
    crop_height = min(float(height), crop_height)
    if crop_height >= height - 0.5:
        crop_height = float(height)
        crop_width = float(source_width)
    target_x0 = anchor_x * source_width - crop_width / 2.0
    target_y0 = anchor_y * height - crop_height / 2.0
    target_x0 = float(np.clip(target_x0, 0.0, source_width - crop_width))
    target_y0 = float(np.clip(target_y0, 0.0, height - crop_height))
    if protected:
        minimum_x0 = max(0.0, union_x1 + margin - crop_width)
        maximum_x0 = min(source_width - crop_width, union_x0 - margin)
        minimum_y0 = max(0.0, union_y1 + margin - crop_height)
        maximum_y0 = min(height - crop_height, union_y0 - margin)
        if minimum_x0 <= maximum_x0:
            target_x0 = float(np.clip(target_x0, minimum_x0, maximum_x0))
        if minimum_y0 <= maximum_y0:
            target_y0 = float(np.clip(target_y0, minimum_y0, maximum_y0))
    x0 = int(round(target_x0))
    y0 = int(round(target_y0))
    x1 = min(source_width, max(x0 + 1, int(round(target_x0 + crop_width))))
    y1 = min(height, max(y0 + 1, int(round(target_y0 + crop_height))))
    x0 = max(0, x1 - int(round(crop_width)))
    y0 = max(0, y1 - int(round(crop_height)))
    crop = image[y0:y1, x0:x1]
    reframed = cv2.resize(crop, (source_width, height), interpolation=cv2.INTER_LANCZOS4)
    protected_results = []
    visibility_values = []
    for index, rect in enumerate(protected, start=1):
        rx0, ry0, rx1, ry1 = rect
        total_area = max(1.0, (rx1 - rx0) * (ry1 - ry0))
        intersection = max(0.0, min(rx1, x1) - max(rx0, x0)) * max(
            0.0, min(ry1, y1) - max(ry0, y0)
        )
        visibility = float(np.clip(intersection / total_area, 0.0, 1.0))
        visibility_values.append(visibility)
        protected_results.append(
            {
                "region": index,
                "source_rect": [round(value, 2) for value in rect],
                "visible_ratio": round(visibility, 4),
            }
        )
    minimum_visibility = min(visibility_values, default=1.0)
    required_visibility = float(profile.get("minimum_protected_visibility", 0.995))
    issues = []
    if minimum_visibility + 1e-6 < required_visibility:
        issues.append("mobile_protected_subject_clipped")
    effective_zoom = source_width / max(1.0, x1 - x0)
    return reframed, {
        "status": "PASS" if not issues else "WARN",
        "mode": "native_scene_reframe" if effective_zoom > 1.005 else "native_safe_fit",
        "issues": issues,
        "breakpoint_width": int(width),
        "requested_zoom": round(requested_zoom, 4),
        "effective_zoom": round(float(effective_zoom), 4),
        "anchor": [round(anchor_x, 4), round(anchor_y, 4)],
        "crop_rect": [x0, y0, x1, y1],
        "minimum_protected_visibility": round(minimum_visibility, 4),
        "required_protected_visibility": round(required_visibility, 4),
        "protected_regions": protected_results,
    }


def apply_mobile_hero_feature_overlays(
    image: np.ndarray,
    slide: dict,
    product: dict,
    project: dict,
    *,
    preview_watermark: bool,
) -> tuple[np.ndarray, dict]:
    """Reflow verified Hero features above the mobile Preview watermark."""
    height, width = image.shape[:2]
    profile = _mobile_reflow_profile(project, slide, width=width)
    layout = profile.get("feature_layout", {})
    if type(layout) is not dict or layout.get("enabled") is not True:
        return image.copy(), {
            "status": "NOT_APPLICABLE",
            "rects": [],
            "text_boxes": [],
            "watermark_band_top": None,
            "minimum_watermark_clearance_px": None,
        }
    overlays = slide.get("feature_overlays", [])
    reference_rects = layout.get("reference_rects", [])
    if (
        str(slide.get("id", "")).zfill(2) != "01"
        or type(overlays) is not list
        or len(overlays) != 4
        or type(reference_rects) is not list
        or len(reference_rects) != len(overlays)
    ):
        raise runtime_config.ConfigurationError(
            "mobile Hero feature layout is invalid"
        )
    reference_width = int(layout.get("reference_width", 320))
    if reference_width < 240:
        raise runtime_config.ConfigurationError(
            "mobile Hero feature layout is invalid"
        )
    scale = width / float(reference_width)
    rects: list[list[int]] = []
    for reference_rect in reference_rects:
        if type(reference_rect) is not list or len(reference_rect) != 4:
            raise runtime_config.ConfigurationError(
                "mobile Hero feature layout is invalid"
            )
        rect = [int(round(float(value) * scale)) for value in reference_rect]
        if (
            rect[0] < 0
            or rect[1] < 0
            or rect[2] > width
            or rect[3] > height
            or rect[0] >= rect[2]
            or rect[1] >= rect[3]
        ):
            raise runtime_config.ConfigurationError(
                "mobile Hero feature layout is invalid"
            )
        rects.append(rect)
    for index, first in enumerate(rects):
        for second in rects[index + 1 :]:
            overlap_width = max(0, min(first[2], second[2]) - max(first[0], second[0]))
            overlap_height = max(0, min(first[3], second[3]) - max(first[1], second[1]))
            if overlap_width * overlap_height:
                raise runtime_config.ConfigurationError(
                    "mobile Hero feature layout is invalid"
                )
    watermark_band_top: int | None = None
    clearance = max(0, int(round(float(layout.get("watermark_clearance_px", 6)) * scale)))
    if preview_watermark:
        watermark_band_top = int(_preview_watermark_layout(width, height)["band_top"])
        maximum_bottom = max(rect[3] for rect in rects)
        allowed_bottom = watermark_band_top - clearance
        shift = max(0, maximum_bottom - allowed_bottom)
        if shift:
            rects = [
                [rect[0], rect[1] - shift, rect[2], rect[3] - shift]
                for rect in rects
            ]
        if min(rect[1] for rect in rects) < 0:
            raise runtime_config.ConfigurationError(
                "mobile Hero feature layout cannot clear Preview watermark"
            )
    panel_fill = tuple(
        int(value) for value in layout.get("panel_fill_rgba", [247, 241, 232, 232])
    )
    panel_outline = tuple(
        int(value) for value in layout.get("panel_outline_rgba", [190, 162, 119, 210])
    )
    text_fill = tuple(
        int(value) for value in layout.get("text_fill_rgba", [72, 67, 62, 255])
    )
    if not all(
        len(color) == 4 and all(0 <= channel <= 255 for channel in color)
        for color in (panel_fill, panel_outline, text_fill)
    ):
        raise runtime_config.ConfigurationError(
            "mobile Hero feature layout colour is invalid"
        )
    padding = max(1, int(round(float(layout.get("padding_px", 3)) * scale)))
    radius = max(1, int(round(float(layout.get("corner_radius_px", 7)) * scale)))
    line_spacing = max(0, int(round(float(layout.get("line_spacing_px", 1)) * scale)))
    preferred_size = max(8, int(round(float(layout.get("font_size_px", 10)) * scale)))
    minimum_size = max(7, int(round(float(layout.get("min_font_size_px", 8)) * scale)))
    font_name = str(layout.get("font", "georgia.ttf"))
    rgba = Image.fromarray(image).convert("RGBA")
    draw = ImageDraw.Draw(rgba)
    text_boxes: list[list[int]] = []
    for overlay, rect in zip(overlays, rects):
        verified = product.get(str(overlay.get("verified_field", ""))) is True
        label = (
            str(product.get(str(overlay.get("field", "")), "")).strip()
            if verified
            else "Уточняется"
        )
        if not label:
            label = "Уточняется"
        x0, y0, x1, y1 = rect
        inner_width = max(1, x1 - x0 - 2 * padding)
        inner_height = max(1, y1 - y0 - 2 * padding)
        font, wrapped = fit_wrapped_text(
            draw,
            label,
            font_name if verified else "arial.ttf",
            preferred_size,
            minimum_size,
            inner_width,
            inner_height,
            line_spacing,
        )
        bbox = draw.multiline_textbbox(
            (0, 0),
            wrapped,
            font=font,
            spacing=line_spacing,
            align="center",
        )
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        if text_width > inner_width or text_height > inner_height:
            raise runtime_config.ConfigurationError(
                "mobile Hero feature text does not fit"
            )
        draw.rounded_rectangle(
            (x0, y0, x1, y1),
            radius=radius,
            fill=panel_fill,
            outline=panel_outline,
            width=max(1, int(round(scale))),
        )
        text_x = x0 + (x1 - x0 - text_width) / 2 - bbox[0]
        text_y = y0 + (y1 - y0 - text_height) / 2 - bbox[1]
        draw.multiline_text(
            (text_x, text_y),
            wrapped,
            font=font,
            fill=text_fill,
            spacing=line_spacing,
            align="center",
        )
        text_boxes.append(
            [
                int(round(text_x + bbox[0])),
                int(round(text_y + bbox[1])),
                int(round(text_x + bbox[2])),
                int(round(text_y + bbox[3])),
            ]
        )
    minimum_clearance = (
        None
        if watermark_band_top is None
        else watermark_band_top - max(rect[3] for rect in rects)
    )
    if preview_watermark and (
        minimum_clearance is None or minimum_clearance < clearance
    ):
        raise runtime_config.ConfigurationError(
            "mobile Hero feature layout overlaps Preview watermark"
        )
    return np.asarray(rgba.convert("RGB"), dtype=np.uint8), {
        "status": "PASS",
        "rects": rects,
        "text_boxes": text_boxes,
        "watermark_band_top": watermark_band_top,
        "minimum_watermark_clearance_px": minimum_clearance,
    }


def create_mobile_exports(
    image: np.ndarray,
    art_output: Path,
    filename: str,
    project: dict,
    slide: dict,
    product: dict,
    preview_watermark: bool = False,
    accent_rgb: np.ndarray | None = None,
) -> list[dict]:
    cfg = dict(project.get("mobile_export", {}))
    if not bool(cfg.get("enabled", False)):
        return []
    exports: list[dict] = []
    quality = int(cfg.get("jpeg_quality", 92))
    for width_value in cfg.get("widths", [320, 375, 430]):
        width = int(width_value)
        if width < 240:
            continue
        mobile_scene, native_composition = apply_native_mobile_composition(
            image,
            slide,
            project,
            width,
        )
        mobile = adaptive_mobile_resize(mobile_scene, width, cfg)
        mobile, reflow = apply_mobile_semantic_reflow(
            mobile,
            slide,
            product,
            project,
            clean_base=bool(cfg.get("semantic_clean_plate", False)),
            accent_rgb=accent_rgb,
        )
        mobile, feature_layout = apply_mobile_hero_feature_overlays(
            mobile,
            slide,
            product,
            project,
            preview_watermark=preview_watermark,
        )
        reflow = dict(reflow)
        reflow["feature_layout"] = feature_layout
        if preview_watermark:
            mobile = apply_preview_watermark(mobile)
        path = art_output / "mobile" / f"{width}px" / filename
        save_srgb_rgb(path, mobile, quality=quality)
        exports.append(
            {
                "width": width,
                "height": int(mobile.shape[0]),
                "path": str(path),
                "reflow": reflow,
                "native_composition": native_composition,
            }
        )
    return exports


def _scale_mobile_rect(
    rect: list[int],
    mobile_shape: tuple[int, int],
    production_canvas: tuple[int, int],
) -> tuple[int, int, int, int]:
    mobile_height, mobile_width = mobile_shape
    production_width, production_height = production_canvas
    x0, y0, x1, y1 = [int(value) for value in rect]
    return (
        max(0, min(mobile_width, int(round(x0 * mobile_width / max(1, production_width))))),
        max(0, min(mobile_height, int(round(y0 * mobile_height / max(1, production_height))))),
        max(0, min(mobile_width, int(round(x1 * mobile_width / max(1, production_width))))),
        max(0, min(mobile_height, int(round(y1 * mobile_height / max(1, production_height))))),
    )


def mobile_text_metrics(
    image: np.ndarray,
    slide: dict,
    production_canvas: tuple[int, int],
    cfg: dict,
    mobile_rects: list[list[int]] | None = None,
    declared_min_font_size: float | None = None,
) -> dict:
    regions = mobile_rects if mobile_rects else slide.get("qa_text_regions", [])
    if not regions:
        return {"status": "NOT_APPLICABLE", "issues": []}
    gray_full = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    contrasts: list[float] = []
    feature_heights: list[float] = []
    positive_margins: list[float] = []
    mobile_height, mobile_width = image.shape[:2]
    production_width, production_height = production_canvas
    for rect in regions:
        if mobile_rects:
            x0, y0, x1, y1 = [int(value) for value in rect]
        else:
            x0, y0, x1, y1 = _scale_mobile_rect(rect, (mobile_height, mobile_width), production_canvas)
        if x1 <= x0 or y1 <= y0:
            continue
        crop = gray_full[y0:y1, x0:x1]
        sigma = max(1.2, min(crop.shape) * 0.045)
        local_background = cv2.GaussianBlur(crop, (0, 0), sigmaX=sigma, sigmaY=sigma)
        detail = np.abs(crop - local_background)
        contrasts.append(float(np.percentile(detail, 95)))
        threshold = max(0.028, float(np.percentile(detail, 82)))
        candidate = (detail >= threshold).astype(np.uint8) * 255
        candidate = cv2.morphologyEx(candidate, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
        count, _, stats, _ = cv2.connectedComponentsWithStats(candidate, 8)
        heights = []
        for label in range(1, count):
            area = int(stats[label, cv2.CC_STAT_AREA])
            box_width = int(stats[label, cv2.CC_STAT_WIDTH])
            box_height = int(stats[label, cv2.CC_STAT_HEIGHT])
            aspect = max(box_width, box_height) / max(1.0, min(box_width, box_height))
            if area >= 4 and box_height >= 2 and box_height <= max(3, int(crop.shape[0] * 0.34)) and aspect <= 12.0:
                heights.append(float(box_height))
        if heights:
            feature_heights.append(float(np.percentile(heights, 25)))
        margins = [x0, y0, mobile_width - x1, mobile_height - y1]
        positive_margins.extend(float(value) for value in margins if value > 0)
    if not contrasts:
        return {"status": "WARN", "issues": ["text_regions_not_measurable"]}
    minimum_contrast = min(contrasts)
    minimum_feature_height = min(feature_heights) if feature_heights else 0.0
    safe_margin = min(positive_margins) if positive_margins else 0.0
    issues = []
    if minimum_contrast < float(cfg.get("minimum_text_contrast", 0.052)):
        issues.append("low_mobile_contrast")
    if mobile_rects and declared_min_font_size is not None:
        if declared_min_font_size < float(cfg.get("minimum_secondary_text_px", 8.0)):
            issues.append("text_too_small")
    elif minimum_feature_height < float(cfg.get("minimum_text_feature_height", 2.5)):
        issues.append("text_too_small")
    if safe_margin < float(cfg.get("minimum_safe_margin_px", 4.0)):
        issues.append("unsafe_margin")
    return {
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "minimum_local_contrast": round(minimum_contrast, 5),
        "minimum_feature_height_px": round(minimum_feature_height, 3),
        "declared_minimum_font_size_px": declared_min_font_size,
        "measurement_mode": "semantic_layout" if mobile_rects else "image_features",
        "configured_safe_margin_px": round(safe_margin, 3),
    }


def mobile_artwork_attention(
    image: np.ndarray,
    slide: dict,
    project: dict,
    visual_cfg: dict,
    native_composition: dict | None = None,
) -> dict:
    if slide.get("renderer") not in {"hero_uv", "artwork_quads", "artwork_crops"}:
        return {"status": "NOT_APPLICABLE", "issues": []}
    height, width = image.shape[:2]
    mask = np.zeros((height, width), dtype=np.uint8)
    layout_width, layout_height = [int(value) for value in project.get("layout_canvas", [1086, 1448])]
    production_width, production_height = [int(value) for value in project.get("production_canvas", [1200, 1600])]
    crop_rect = list((native_composition or {}).get("crop_rect", [0, 0, production_width, production_height]))
    crop_x0, crop_y0, crop_x1, crop_y1 = [float(value) for value in crop_rect]
    quads = [placement.get("quad") for placement in slide.get("placements", []) if placement.get("quad")]
    if slide.get("renderer") == "hero_uv" and not quads:
        quads = [visual_cfg.get("front_quad")]
    for quad_value in quads:
        if not quad_value:
            continue
        quad = np.asarray(quad_value, dtype=np.float32)
        if quad.shape != (4, 2):
            continue
        quad[:, 0] *= production_width / max(1, layout_width)
        quad[:, 1] *= production_height / max(1, layout_height)
        quad[:, 0] = (quad[:, 0] - crop_x0) * width / max(1.0, crop_x1 - crop_x0)
        quad[:, 1] = (quad[:, 1] - crop_y0) * height / max(1.0, crop_y1 - crop_y0)
        mask = np.maximum(mask, hero.polygon_mask((width, height), quad))
    inside = mask > 0
    if int(np.count_nonzero(inside)) < 40:
        return {"status": "NOT_TESTABLE", "issues": []}
    rgb = image.astype(np.float32) / 255.0
    gray = np.dot(rgb, np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    gradient_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gradient_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    gradient = np.sqrt(gradient_x * gradient_x + gradient_y * gradient_y)
    gradient /= max(1e-5, float(np.percentile(gradient, 96)))
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
    saturation = hsv[..., 1] / 255.0
    saliency = np.clip(gradient, 0.0, 1.0) * 0.68 + saturation * 0.32
    total = float(np.sum(saliency))
    attention_share = float(np.sum(saliency[inside]) / max(1e-6, total))
    area_ratio = float(np.mean(inside))
    density_ratio = float(np.mean(saliency[inside]) / max(1e-6, np.mean(saliency)))
    minimum_density = float(project.get("mobile_export", {}).get("minimum_artwork_density_ratio", 0.82))
    minimum_share = max(0.065, area_ratio * 0.72)
    issues = []
    if density_ratio < minimum_density or attention_share < minimum_share:
        issues.append("artwork_not_dominant")
    return {
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "artwork_area_ratio": round(area_ratio, 5),
        "attention_share": round(attention_share, 5),
        "saliency_density_ratio": round(density_ratio, 4),
        "minimum_attention_share": round(minimum_share, 5),
    }


def mobile_reflow_artwork_overlap(
    image: np.ndarray,
    slide: dict,
    project: dict,
    visual_cfg: dict,
    native_composition: dict | None = None,
) -> dict:
    height, width = image.shape[:2]
    profile = _mobile_reflow_profile(project, slide, width=width)
    if profile.get("preserve_rendered") is True:
        return {
            "status": "NOT_APPLICABLE",
            "issues": [],
            "maximum_overlap_ratio": 0.0,
            "reason": "semantic_reflow_not_drawn",
        }
    if not profile.get("zones") or slide.get("renderer") not in {"hero_uv", "artwork_quads", "artwork_crops"}:
        return {"status": "NOT_APPLICABLE", "issues": [], "maximum_overlap_ratio": 0.0}
    layout_width, layout_height = [int(value) for value in project.get("layout_canvas", [1086, 1448])]
    production_canvas = tuple(int(value) for value in project.get("production_canvas", [1200, 1600]))
    production_width, production_height = production_canvas
    crop_rect = list((native_composition or {}).get("crop_rect", [0, 0, production_width, production_height]))
    crop_x0, crop_y0, crop_x1, crop_y1 = [float(value) for value in crop_rect]
    artwork_mask = np.zeros((height, width), dtype=np.uint8)
    quads = [placement.get("quad") for placement in slide.get("placements", []) if placement.get("quad")]
    if slide.get("renderer") == "hero_uv" and not quads:
        quads = [visual_cfg.get("front_quad")]
    for quad_value in quads:
        if not quad_value:
            continue
        quad = np.asarray(quad_value, dtype=np.float32)
        if quad.shape != (4, 2):
            continue
        quad[:, 0] *= production_width / max(1, layout_width)
        quad[:, 1] *= production_height / max(1, layout_height)
        quad[:, 0] = (quad[:, 0] - crop_x0) * width / max(1.0, crop_x1 - crop_x0)
        quad[:, 1] = (quad[:, 1] - crop_y0) * height / max(1.0, crop_y1 - crop_y0)
        artwork_mask = np.maximum(artwork_mask, hero.polygon_mask((width, height), quad))
    if not np.any(artwork_mask):
        return {"status": "NOT_TESTABLE", "issues": [], "maximum_overlap_ratio": 0.0}
    overlaps = []
    for zone in profile.get("zones", []):
        x0, y0, x1, y1 = _scale_mobile_rect(zone["rect"], (height, width), production_canvas)
        if x1 <= x0 or y1 <= y0:
            continue
        region = artwork_mask[y0:y1, x0:x1] > 0
        overlaps.append(float(np.mean(region)))
    maximum_overlap = max(overlaps, default=0.0)
    maximum_allowed = float(project.get("mobile_export", {}).get("maximum_reflow_artwork_overlap", 0.12))
    issues = ["mobile_reflow_artwork_overlap"] if maximum_overlap > maximum_allowed else []
    return {
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "maximum_overlap_ratio": round(maximum_overlap, 5),
        "maximum_allowed_overlap_ratio": round(maximum_allowed, 5),
        "zone_overlap_ratios": [round(value, 5) for value in overlaps],
    }


def analyze_mobile_readiness(
    art_output: Path,
    filename: str,
    slide: dict,
    product: dict,
    project: dict,
    visual_cfg: dict,
    native_composition_results: dict[str, dict] | None = None,
) -> dict:
    cfg = dict(project.get("mobile_export", {}))
    if not bool(cfg.get("enabled", False)):
        return {"status": "NOT_APPLICABLE", "widths": []}
    production_canvas = tuple(int(value) for value in project.get("production_canvas", [1200, 1600]))
    width_results = []
    aggregate_issues: set[str] = set()
    for width_value in cfg.get("widths", [320, 375, 430]):
        width = int(width_value)
        native_qa = dict((native_composition_results or {}).get(str(width), {}))
        path = art_output / "mobile" / f"{width}px" / filename
        if not path.is_file():
            width_results.append({"width": width, "status": "WARN", "issues": ["mobile_export_missing"]})
            aggregate_issues.add("mobile_export_missing")
            continue
        image = hero.load_rgb(path)
        _, reflow_qa = apply_mobile_semantic_reflow(image, slide, product, project, render=False)
        reflow_text_boxes = [
            box
            for zone in reflow_qa.get("zones", [])
            for box in zone.get("text_boxes", [])
        ]
        reflow_font_sizes = [
            float(zone.get("minimum_font_size_px"))
            for zone in reflow_qa.get("zones", [])
            if zone.get("minimum_font_size_px") is not None
        ]
        text_qa = mobile_text_metrics(
            image,
            slide,
            production_canvas,
            cfg,
            mobile_rects=reflow_text_boxes or None,
            declared_min_font_size=min(reflow_font_sizes) if reflow_font_sizes else None,
        )
        artwork_qa = mobile_artwork_attention(image, slide, project, visual_cfg, native_qa)
        overlap_qa = mobile_reflow_artwork_overlap(image, slide, project, visual_cfg, native_qa)
        issues = list(
            dict.fromkeys(
                text_qa.get("issues", [])
                + artwork_qa.get("issues", [])
                + reflow_qa.get("issues", [])
                + overlap_qa.get("issues", [])
                + (native_qa.get("issues", []) if native_qa.get("status") == "WARN" else [])
            )
        )
        aggregate_issues.update(issues)
        with Image.open(path) as source:
            has_srgb_profile = bool(source.info.get("icc_profile"))
            file_size = path.stat().st_size
        if not has_srgb_profile:
            issues.append("srgb_profile_missing")
            aggregate_issues.add("srgb_profile_missing")
        if file_size > int(cfg.get("maximum_file_size_bytes", 250000)):
            issues.append("mobile_file_too_large")
            aggregate_issues.add("mobile_file_too_large")
        width_results.append(
            {
                "width": width,
                "height": int(image.shape[0]),
                "status": "PASS" if not issues else "WARN",
                "issues": issues,
                "text": text_qa,
                "artwork": artwork_qa,
                "scene_luminance": round(float(robust_luminance(image)), 4),
                "semantic_reflow": reflow_qa,
                "native_composition": native_qa or {"status": "NOT_RECORDED"},
                "reflow_artwork_overlap": overlap_qa,
                "adaptive_sharpening": True,
                "srgb_profile": has_srgb_profile,
                "file_size_bytes": file_size,
                "path": str(path),
            }
        )
    return {
        "status": "PASS" if not aggregate_issues else "WARN",
        "issues": sorted(aggregate_issues),
        "widths": width_results,
    }


def evaluate_mobile_set_rhythm(slide_reports: list[dict]) -> dict:
    """Check scale and tonal variety across the mobile customer journey."""
    narrative_ids = {"01", "02", "03", "04", "05", "09", "10"}
    widths = sorted(
        {
            int(width_qa.get("width", 0))
            for slide_report in slide_reports
            for width_qa in slide_report.get("mobile_readiness", {}).get("widths", [])
            if str(slide_report.get("file", ""))[:2] in narrative_ids
        }
    )
    results = []
    aggregate_issues: set[str] = set()
    for width in widths:
        entries = []
        for slide_report in slide_reports:
            slide_id = str(slide_report.get("file", ""))[:2]
            if slide_id not in narrative_ids:
                continue
            width_qa = next(
                (
                    item
                    for item in slide_report.get("mobile_readiness", {}).get("widths", [])
                    if int(item.get("width", 0)) == width
                ),
                None,
            )
            if not width_qa or width_qa.get("artwork", {}).get("attention_share") is None:
                continue
            area_ratio = float(width_qa.get("artwork", {}).get("artwork_area_ratio", 0.0))
            entries.append(
                {
                    "slide": slide_id,
                    "attention_share": float(width_qa["artwork"]["attention_share"]),
                    "artwork_area_ratio": area_ratio,
                    "scene_luminance": float(width_qa.get("scene_luminance", 0.0)),
                    "shot": "close" if area_ratio >= 0.43 else "medium" if area_ratio >= 0.22 else "wide",
                }
            )
        if len(entries) < 3:
            results.append({"width": width, "status": "NOT_APPLICABLE", "slides": entries, "issues": []})
            continue
        attention = np.asarray([entry["attention_share"] for entry in entries], dtype=np.float32)
        luminance = np.asarray([entry["scene_luminance"] for entry in entries], dtype=np.float32)
        near_duplicate_pairs = []
        for previous, current in zip(entries, entries[1:]):
            if (
                abs(previous["attention_share"] - current["attention_share"]) < 0.014
                and abs(previous["scene_luminance"] - current["scene_luminance"]) < 0.018
                and previous["shot"] == current["shot"]
            ):
                near_duplicate_pairs.append([previous["slide"], current["slide"]])
        issues = []
        if float(np.ptp(attention)) < 0.075:
            issues.append("mobile_scale_rhythm_flat")
        if float(np.ptp(luminance)) < 0.070:
            issues.append("mobile_tonal_rhythm_flat")
        if len(near_duplicate_pairs) > 2:
            issues.append("mobile_adjacent_compositions_repetitive")
        aggregate_issues.update(issues)
        results.append(
            {
                "width": width,
                "status": "PASS" if not issues else "WARN",
                "issues": issues,
                "attention_range": round(float(np.ptp(attention)), 4),
                "attention_standard_deviation": round(float(np.std(attention)), 4),
                "luminance_range": round(float(np.ptp(luminance)), 4),
                "near_duplicate_pairs": near_duplicate_pairs,
                "slides": entries,
            }
        )
    return {
        "status": "PASS" if not aggregate_issues else "WARN",
        "issues": sorted(aggregate_issues),
        "widths": results,
    }


def _preview_watermark_layout(width: int, height: int) -> dict:
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    label = "PREVIEW • ДАННЫЕ НЕ ПОДТВЕРЖДЕНЫ • НЕ ДЛЯ ПУБЛИКАЦИИ"
    wrapped_label = (
        "PREVIEW • ДАННЫЕ НЕ ПОДТВЕРЖДЕНЫ",
        "НЕ ДЛЯ ПУБЛИКАЦИИ",
    )
    margin = max(8, int(round(width * 0.025)))
    available_width = max(1, width - 2 * margin)
    font_size = max(12, int(round(height * 0.011)))
    font = load_font(font_size, "arial.ttf")
    lines = (label,)

    def line_boxes() -> list[tuple[int, int, int, int]]:
        return [draw.textbbox((0, 0), line, font=font) for line in lines]

    boxes = line_boxes()
    if max(box[2] - box[0] for box in boxes) > available_width:
        lines = wrapped_label
        boxes = line_boxes()
    while (
        max(box[2] - box[0] for box in boxes) > available_width
        and font_size > 8
    ):
        font_size -= 1
        font = load_font(font_size, "arial.ttf")
        boxes = line_boxes()

    line_gap = max(1, int(round(font_size * 0.15))) if len(lines) > 1 else 0
    text_height = sum(box[3] - box[1] for box in boxes) + line_gap * (
        len(lines) - 1
    )
    vertical_pad = max(3, int(round(height * 0.004)))
    band_h = max(
        24,
        int(round(height * 0.021)),
        text_height + 2 * vertical_pad,
    )
    return {
        "lines": lines,
        "boxes": boxes,
        "font": font,
        "line_gap": line_gap,
        "text_height": text_height,
        "band_height": band_h,
        "band_top": height - band_h,
    }


def apply_preview_watermark(image: np.ndarray) -> np.ndarray:
    pil = Image.fromarray(image).convert("RGBA")
    overlay = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    layout = _preview_watermark_layout(pil.width, pil.height)
    lines = layout["lines"]
    boxes = layout["boxes"]
    font = layout["font"]
    line_gap = int(layout["line_gap"])
    text_height = int(layout["text_height"])
    band_h = int(layout["band_height"])
    band_top = int(layout["band_top"])
    draw.rectangle((0, band_top, pil.width, pil.height), fill=(64, 56, 50, 138))
    cursor_y = band_top + (band_h - text_height) / 2
    for line, box in zip(lines, boxes):
        text_width = box[2] - box[0]
        text_x = (pil.width - text_width) / 2 - box[0]
        text_y = cursor_y - box[1]
        draw.text(
            (text_x, text_y),
            line,
            fill=(255, 249, 238, 238),
            font=font,
        )
        cursor_y += box[3] - box[1] + line_gap
    return np.asarray(Image.alpha_composite(pil, overlay).convert("RGB"), dtype=np.uint8)


BRAND_KEYWORDS = ["kinfolk", "vogue", "chanel", "dior", "gucci", "ikea", "zara", "nike", "adidas"]


def windows_ocr_text(image_path: Path) -> tuple[str | None, str | None]:
    script = ROOT / "windows_ocr.ps1"
    if not script.is_file():
        return None, "windows_ocr_script_missing"
    command = [
        "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script),
        "-ImagePath",
        str(image_path),
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, type(exc).__name__
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "windows_ocr_failed").strip()
        return None, detail[-500:]
    return completed.stdout.strip(), None


def windows_ocr_region_text(image: np.ndarray, slide: dict) -> tuple[str | None, str | None]:
    """Retry OCR on configured copy regions using a temporary high-contrast local image."""
    regions = slide.get("qa_text_regions", [])
    if not regions:
        return None, "qa_text_regions_missing"
    height, width = image.shape[:2]
    prepared: list[np.ndarray] = []
    for rect in regions:
        x0, y0, x1, y1 = [int(value) for value in rect]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(width, x1), min(height, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        crop = image[y0:y1, x0:x1]
        gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
        clahe = cv2.createCLAHE(clipLimit=1.7, tileGridSize=(8, 8)).apply(gray)
        enhanced = cv2.addWeighted(gray, 0.35, clahe, 0.65, 0)
        scale = max(1.5, min(2.2, 900.0 / max(1, crop.shape[1])))
        enhanced = cv2.resize(
            enhanced,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC,
        )
        prepared.append(cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB))
    if not prepared:
        return None, "qa_text_regions_empty"
    padding = 28
    canvas_width = max(item.shape[1] for item in prepared) + padding * 2
    canvas_height = sum(item.shape[0] for item in prepared) + padding * (len(prepared) + 1)
    canvas = np.full((canvas_height, canvas_width, 3), 248, dtype=np.uint8)
    cursor_y = padding
    for item in prepared:
        canvas[cursor_y:cursor_y + item.shape[0], padding:padding + item.shape[1]] = item
        cursor_y += item.shape[0] + padding
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix="holstory_text_qa_", suffix=".png", delete=False) as handle:
            temporary_path = Path(handle.name)
        hero.save_rgb(temporary_path, canvas)
        return windows_ocr_text(temporary_path)
    except OSError as exc:
        return None, type(exc).__name__
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass


def brand_safety_scan(
    image: np.ndarray,
    image_path: Path | None = None,
    enable_windows_ocr: bool = False,
) -> dict:
    try:
        import pytesseract
        text = pytesseract.image_to_string(Image.fromarray(image), lang="eng+rus")
        lowered = text.casefold()
        hits = sorted({word for word in BRAND_KEYWORDS if word in lowered})
        return {
            "status": "PASS" if not hits else "BLOCKED",
            "method": "tesseract_ocr",
            "hits": hits,
            "_recognized_text": text,
        }
    except Exception as tesseract_exc:
        if enable_windows_ocr and image_path is not None:
            text, error = windows_ocr_text(image_path)
            if text is not None:
                lowered = text.casefold()
                hits = sorted({word for word in BRAND_KEYWORDS if word in lowered})
                return {
                    "status": "PASS" if not hits else "BLOCKED",
                    "method": "windows_media_ocr",
                    "hits": hits,
                    "recognized_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "_recognized_text": text,
                }
            return {"status": "NOT_TESTABLE", "method": "windows_media_ocr", "detail": error}
        return {"status": "NOT_TESTABLE", "method": "manual_review_required", "detail": type(tesseract_exc).__name__}


def expected_slide_texts(slide: dict, product: dict) -> list[str]:
    """Collect large, publication-relevant phrases that must survive rendering."""
    expected = [str(value).strip() for value in slide.get("qa_expected_texts", []) if str(value).strip()]
    renderer = str(slide.get("renderer", ""))
    guard_passed = (
        renderer != "verified_fact_guard"
        or verified_fact_guard_passes(slide, product)
    )
    if guard_passed:
        for overlay in slide.get("text_overlays", []):
            field = str(overlay.get("field", ""))
            if field and product.get(field):
                expected.append(str(product[field]).strip())

    if renderer == "hero_uv" and slide.get("feature_overlays"):
        verified = [
            bool(product.get(str(item.get("verified_field", "")), False))
            for item in slide["feature_overlays"]
        ]
        if not any(verified):
            expected.append(str(slide.get("unverified_feature_status", "Характеристики уточняются")))
        else:
            for item, is_verified in zip(slide["feature_overlays"], verified):
                if is_verified:
                    expected.append(str(product.get(str(item.get("field", "")), "")))
    elif renderer == "sizes_hmos":
        sizes = [str(value) for value in product.get("available_sizes", []) if value]
        expected.extend(sizes[:8] if sizes else ["Размеры уточняются после регистрации SKU"])
    elif renderer == "verified_fact_guard":
        if not guard_passed:
            expected.extend(
                [
                    str(slide.get("placeholder_title", "Характеристики уточняются")),
                    "Данные появятся после регистрации и проверки карточки товара",
                ]
            )

    unique: list[str] = []
    for phrase in expected:
        if phrase and phrase not in unique:
            unique.append(phrase)
    return unique


def _ocr_tokens(value: str) -> list[str]:
    return [
        token.replace("ё", "е")
        for token in re.findall(r"[0-9a-zа-яё]+", str(value).casefold())
        if len(token) >= 3
    ]


def text_integrity_scan(expected: list[str], recognized_text: str | None) -> dict:
    """Fuzzy OCR comparison catches missing, clipped, or unexpectedly replaced copy."""
    if not expected:
        return {"status": "NOT_APPLICABLE", "phrases": []}
    if not recognized_text:
        return {"status": "NOT_TESTABLE", "phrases": [], "reason": "ocr_text_unavailable"}
    recognized_tokens = _ocr_tokens(recognized_text)
    phrase_results = []
    for phrase in expected:
        expected_tokens = _ocr_tokens(phrase)
        missing: list[str] = []
        matched = 0
        for token in expected_tokens:
            best = max(
                (SequenceMatcher(None, token, candidate).ratio() for candidate in recognized_tokens),
                default=0.0,
            )
            if best >= 0.72:
                matched += 1
            else:
                missing.append(token)
        coverage = matched / max(1, len(expected_tokens))
        phrase_results.append(
            {
                "expected": phrase,
                "coverage": round(coverage, 3),
                "missing_tokens": missing,
                "status": "PASS" if coverage >= 0.65 else "WARN",
            }
        )
    status = "WARN" if any(item["status"] == "WARN" for item in phrase_results) else "PASS"
    return {"status": status, "phrases": phrase_results}


def brand_preflight_scan(paths: list[Path]) -> dict:
    results: dict[str, dict] = {}
    for path in paths:
        if not path.is_file():
            results[str(path)] = {"status": "NOT_TESTABLE", "detail": "file_missing"}
            continue
        image = hero.load_rgb(path)
        scan = brand_safety_scan(image, path, enable_windows_ocr=True)
        scan.pop("_recognized_text", None)
        results[str(path)] = scan
    states = {item.get("status", "NOT_TESTABLE") for item in results.values()}
    status = "BLOCKED" if "BLOCKED" in states else "PASS" if states == {"PASS"} else "NOT_TESTABLE"
    return {"status": status, "files": results}


def semantic_clean_plate_preflight_scan(project: dict, references: Path) -> dict:
    """OCR only the declared copy zones and reject residual legacy publication text."""
    production_width, production_height = [int(value) for value in project.get("production_canvas", [1200, 1600])]
    results: dict[str, dict] = {}
    for slide in project.get("slides", []):
        slide_id = str(slide.get("id", "")).zfill(2)
        profile = dict(project.get("desktop_semantic_profiles", {}).get(slide_id, {}))
        if not bool(profile.get("template_clean_plate", False)):
            continue
        if slide.get("template_scope") == "local":
            template_path = runtime_config.resolve_contained_child(
                ROOT, slide["template"], "slide.template"
            )
        else:
            template_path = runtime_config.resolve_contained_child(
                references, slide["template"], "slide.approved_template"
            )
        if not template_path.is_file():
            results[slide_id] = {"status": "NOT_TESTABLE", "detail": "template_missing"}
            continue
        image = hero.load_rgb(template_path)
        height, width = image.shape[:2]
        prepared: list[np.ndarray] = []
        for region in profile.get("clean_regions", []):
            rect = list(region.get("rect", []))
            if len(rect) != 4:
                continue
            x0, y0, x1, y1 = [int(value) for value in rect]
            x0 = max(0, min(width, int(round(x0 * width / max(1, production_width)))))
            x1 = max(0, min(width, int(round(x1 * width / max(1, production_width)))))
            y0 = max(0, min(height, int(round(y0 * height / max(1, production_height)))))
            y1 = max(0, min(height, int(round(y1 * height / max(1, production_height)))))
            if x1 <= x0 or y1 <= y0:
                continue
            crop = image[y0:y1, x0:x1]
            gray = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
            prepared.append(cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB))
        if not prepared:
            results[slide_id] = {"status": "NOT_TESTABLE", "detail": "clean_regions_missing"}
            continue
        padding = 24
        canvas_width = max(item.shape[1] for item in prepared) + padding * 2
        canvas_height = sum(item.shape[0] for item in prepared) + padding * (len(prepared) + 1)
        canvas = np.full((canvas_height, canvas_width, 3), 248, dtype=np.uint8)
        cursor = padding
        for item in prepared:
            canvas[cursor:cursor + item.shape[0], padding:padding + item.shape[1]] = item
            cursor += item.shape[0] + padding
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(prefix=f"holstory_clean_{slide_id}_", suffix=".png", delete=False) as handle:
                temporary_path = Path(handle.name)
            hero.save_rgb(temporary_path, canvas)
            recognized, error = windows_ocr_text(temporary_path)
            if recognized is None:
                results[slide_id] = {"status": "NOT_TESTABLE", "detail": error}
            else:
                tokens = _ocr_tokens(recognized)
                results[slide_id] = {
                    "status": "PASS" if not tokens else "WARN",
                    "residual_tokens": tokens[:20],
                    "recognized_text_sha256": hashlib.sha256(recognized.encode("utf-8")).hexdigest(),
                }
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
    states = {item.get("status", "NOT_TESTABLE") for item in results.values()}
    status = "WARN" if "WARN" in states else "PASS" if states == {"PASS"} else "NOT_TESTABLE"
    return {"status": status, "slides": results}


def inspect_canvas_sides(image: np.ndarray, slide: dict) -> list[dict]:
    """Detect blank white wraps and implausibly crushed physical canvas sides."""
    if not slide.get("placements"):
        return []
    image_h, image_w = image.shape[:2]
    scale_x = image_w / 1086.0
    scale_y = image_h / 1448.0
    diagnostics: list[dict] = []
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
    for placement_index, placement in enumerate(slide.get("placements", []), start=1):
        front_quad = np.asarray(placement.get("quad", []), dtype=np.float32)
        if front_quad.shape != (4, 2):
            continue
        scaled_front = front_quad * np.asarray([scale_x, scale_y], dtype=np.float32)
        front_mask = hero.polygon_mask((image_w, image_h), scaled_front)
        front_pixels = image[front_mask > 32]
        front_hsv = hsv[front_mask > 32]
        if front_pixels.size == 0:
            continue
        front_luma = robust_luminance(front_pixels.reshape(-1, 1, 3))
        front_sat = float(np.median(front_hsv[:, 1]) / 255.0)
        for edge_name, edge_key in (
            ("right", "right_side_quad"),
            ("top", "top_side_quad"),
            ("bottom", "bottom_side_quad"),
        ):
            if edge_key not in placement:
                continue
            side_quad = np.asarray(placement[edge_key], dtype=np.float32)
            scaled_side = side_quad * np.asarray([scale_x, scale_y], dtype=np.float32)
            side_mask = hero.polygon_mask((image_w, image_h), scaled_side)
            side_pixels = image[side_mask > 32]
            side_hsv = hsv[side_mask > 32]
            if side_pixels.size == 0:
                diagnostics.append(
                    {"placement": placement_index, "edge": edge_name, "status": "BLOCKED", "warning": "empty_side_mask"}
                )
                continue
            side_luma = robust_luminance(side_pixels.reshape(-1, 1, 3))
            side_sat = float(np.median(side_hsv[:, 1]) / 255.0)
            ratio = side_luma / max(1e-4, front_luma)
            warning = None
            if side_luma > 0.74 and side_sat < 0.10 and front_sat > side_sat + 0.10:
                warning = "blank_white_side_suspected"
            elif side_luma < 0.16 and ratio < 0.18:
                warning = "side_too_dark"
            diagnostics.append(
                {
                    "placement": placement_index,
                    "edge": edge_name,
                    "status": "WARN" if warning else "PASS",
                    "side_luminance": round(side_luma, 4),
                    "front_luminance": round(front_luma, 4),
                    "luminance_ratio": round(ratio, 4),
                    "side_saturation": round(side_sat, 4),
                    "front_saturation": round(front_sat, 4),
                    "warning": warning,
                }
            )
    return diagnostics


def difference_hash(image: np.ndarray, size: int = 16) -> str:
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    sample = cv2.resize(gray, (size + 1, size), interpolation=cv2.INTER_AREA)
    bits = (sample[:, 1:] > sample[:, :-1]).reshape(-1)
    value = 0
    for bit in bits:
        value = (value << 1) | int(bool(bit))
    return f"{value:0{size * size // 4}x}"


def hash_distance(first: str, second: str) -> int:
    try:
        return (int(first, 16) ^ int(second, 16)).bit_count()
    except (TypeError, ValueError):
        return 10_000


def visual_fingerprint(image: np.ndarray, slide: dict) -> dict:
    height, width = image.shape[:2]
    regions: dict[str, str] = {}
    for region in slide.get("regression_regions", []):
        name = str(region.get("name", "region"))
        x0, y0, x1, y1 = [int(value) for value in region.get("rect", [0, 0, width, height])]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(width, x1), min(height, y1)
        if x1 > x0 and y1 > y0:
            regions[name] = difference_hash(image[y0:y1, x0:x1])
    return {"whole": difference_hash(image), "regions": regions}


def compare_visual_fingerprint(current: dict, baseline: dict, slide: dict) -> dict:
    whole_distance = hash_distance(current.get("whole"), baseline.get("whole"))
    region_distances: dict[str, int] = {}
    for name, current_hash in current.get("regions", {}).items():
        if name in baseline.get("regions", {}):
            region_distances[name] = hash_distance(current_hash, baseline["regions"][name])
    whole_threshold = int(slide.get("regression_whole_threshold", 18))
    region_threshold = int(slide.get("regression_region_threshold", 12))
    changed_regions = [name for name, distance in region_distances.items() if distance > region_threshold]
    changed = whole_distance > whole_threshold or bool(changed_regions)
    return {
        "status": "WARN" if changed else "PASS",
        "whole_distance": whole_distance,
        "whole_threshold": whole_threshold,
        "region_distances": region_distances,
        "region_threshold": region_threshold,
        "changed_regions": changed_regions,
    }


def _upload_asset_metadata(path: Path) -> dict:
    if not path.is_file():
        return {"path": str(path), "status": "MISSING"}
    with Image.open(path) as source:
        dimensions = list(source.size)
        srgb = bool(source.info.get("icc_profile"))
        image_format = str(source.format or path.suffix.lstrip(".")).upper()
    return {
        "path": str(path),
        "status": "PASS",
        "format": image_format,
        "dimensions": dimensions,
        "file_size_bytes": path.stat().st_size,
        "srgb_profile": srgb,
    }


def _write_readiness_html(center: dict, destination: Path) -> None:
    status = str(center.get("status", "BLOCKED"))
    summary = center.get("summary", {})
    cards = []
    for slide in center.get("slides", []):
        missing = slide.get("missing_data", [])
        technical = slide.get("technical_issues", [])
        details = [str(item.get("label", item.get("field", ""))) for item in missing]
        details.extend(str(item) for item in technical)
        detail_html = "".join(f"<li>{escape(value)}</li>" for value in details)
        if not detail_html:
            detail_html = "<li>Все обязательные данные и технические проверки пройдены</li>"
        slide_status = str(slide.get("status", "BLOCKED"))
        cards.append(
            "<article class='card'>"
            f"<div><strong>{escape(str(slide.get('slide', '')))} · {escape(str(slide.get('file', '')))}</strong>"
            f"<span class='badge {escape(slide_status.casefold())}'>{escape(slide_status)}</span></div>"
            f"<ul>{detail_html}</ul></article>"
        )
    product = center.get("product", {})
    html = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HOLSTORY · Центр готовности {escape(str(center.get('artwork_id', '')))}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f3efe8;color:#3d3935}}main{{max-width:980px;margin:auto;padding:28px}}
h1{{font-family:Georgia,serif;font-weight:500;margin:0 0 8px}}.meta{{color:#756c63;margin-bottom:22px}}
.summary{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:18px 0}}.metric,.card{{background:#fffdfa;border:1px solid #ded2c2;border-radius:16px;padding:16px}}
.metric b{{display:block;font-size:26px;color:#a77a36}}.badge{{float:right;padding:5px 10px;border-radius:999px;font-size:12px;font-weight:700}}
.ready{{background:#dcebdd;color:#2d6334}}.blocked{{background:#f2d9d4;color:#8a3b30}}.partial{{background:#f3e8c9;color:#785d1c}}
ul{{margin:10px 0 0;padding-left:20px;color:#6c625a}}.overall{{display:inline-block;padding:7px 12px;border-radius:999px;background:#e8dcc8}}
@media(max-width:640px){{main{{padding:16px}}.summary{{grid-template-columns:1fr}}}}
</style></head><body><main>
<h1>Центр готовности товара</h1><div class="meta">Картина {escape(str(center.get('artwork_id', '')))} · Product ID {escape(str(product.get('product_id') or 'не указан'))} · SKU {escape(str(product.get('sku_id') or 'не указан'))}</div>
<div class="overall {escape(status.casefold())}">Статус: {escape(status)}</div>
<section class="summary"><div class="metric"><b>{int(summary.get('ready_slides', 0))}</b>готовых слайдов</div><div class="metric"><b>{int(summary.get('blocked_slides', 0))}</b>заблокированных</div><div class="metric"><b>{int(summary.get('missing_action_count', 0))}</b>недостающих действий</div></section>
{''.join(cards)}
</main></body></html>"""
    destination.write_text(html, encoding="utf-8")


def finalize_product_readiness_center(
    report: dict,
    brand_results: dict[str, dict],
    product: dict,
    project: dict,
    art_output: Path,
    mode: str,
) -> dict:
    cfg = dict(project.get("release_readiness", {}))
    required_dimensions = [int(value) for value in cfg.get("required_desktop_dimensions", [1200, 1600])]
    required_widths = [int(value) for value in cfg.get("required_mobile_widths", [320, 375, 430])]
    maximum_desktop_bytes = int(cfg.get("maximum_desktop_file_size_bytes", 2_000_000))
    readiness_slides = []
    missing_actions: dict[str, dict] = {}
    ready_files: list[str] = []
    expected_order = [str(slide.get("file", "")).split("_", 1)[0] for slide in report.get("slides", [])]
    base_order = [value[:2] for value in expected_order]
    order_pass = base_order == sorted(base_order) and len(expected_order) == len(set(expected_order))
    ready_root = runtime_config.resolve_contained_child(
        art_output.parent,
        cfg.get("ready_directory", "READY_FOR_UPLOAD"),
        "release_readiness.ready_directory",
    )
    ready_art_output = ready_root / art_output.name
    if mode == "release":
        if ready_art_output.is_dir():
            shutil.rmtree(ready_art_output)
        ready_art_output.mkdir(parents=True, exist_ok=True)
    for slide_report in report.get("slides", []):
        filename = str(slide_report.get("file", ""))
        slide_id = filename.split("_", 1)[0]
        data_gate = dict(slide_report.get("composition", {}).get("data_readiness", {}))
        technical_issues = list(slide_report.get("warnings", []))
        desktop_path = art_output / filename
        desktop_asset = _upload_asset_metadata(desktop_path)
        if desktop_asset.get("status") != "PASS":
            technical_issues.append("desktop_file_missing")
        else:
            if desktop_asset.get("dimensions") != required_dimensions:
                technical_issues.append("desktop_dimensions_invalid")
            if not desktop_asset.get("srgb_profile"):
                technical_issues.append("desktop_srgb_missing")
            if int(desktop_asset.get("file_size_bytes", 0)) > maximum_desktop_bytes:
                technical_issues.append("desktop_file_too_large")
            if desktop_asset.get("format") != "JPEG":
                technical_issues.append("desktop_format_not_jpeg")
        mobile_widths = {
            int(item.get("width", 0)): item
            for item in slide_report.get("mobile_readiness", {}).get("widths", [])
        }
        for width in required_widths:
            width_qa = mobile_widths.get(width)
            if not width_qa:
                technical_issues.append(f"mobile_{width}_missing")
            elif width_qa.get("status") != "PASS":
                technical_issues.append(f"mobile_{width}_qa_failed")
        brand_status = str(brand_results.get(filename, {}).get("status", "NOT_TESTABLE"))
        if brand_status != "PASS":
            technical_issues.append("brand_safety_not_passed")
        if not order_pass:
            technical_issues.append("slide_order_invalid")
        technical_issues = list(dict.fromkeys(technical_issues))
        missing_data = list(data_gate.get("missing_fields", []))
        for item in missing_data:
            field = str(item.get("field", "unknown"))
            action = missing_actions.setdefault(
                field,
                {"field": field, "label": str(item.get("label", field)), "slides": []},
            )
            action["slides"].append(slide_id)
        slide_status = "READY" if data_gate.get("status") == "PASS" and not technical_issues else "BLOCKED"
        assets = {"desktop": desktop_asset, "mobile": []}
        for width in required_widths:
            mobile_path = art_output / "mobile" / f"{width}px" / filename
            assets["mobile"].append(_upload_asset_metadata(mobile_path))
        if mode == "release" and slide_status == "READY":
            desktop_destination = ready_art_output / filename
            shutil.copy2(desktop_path, desktop_destination)
            ready_files.append(str(desktop_destination))
            for width in required_widths:
                mobile_source = art_output / "mobile" / f"{width}px" / filename
                mobile_destination = ready_art_output / "mobile" / f"{width}px" / filename
                mobile_destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(mobile_source, mobile_destination)
                ready_files.append(str(mobile_destination))
        readiness = {
            "slide": slide_id,
            "file": filename,
            "status": slide_status,
            "data_status": data_gate.get("status", "BLOCKED"),
            "missing_data": missing_data,
            "technical_status": "PASS" if not technical_issues else "BLOCKED",
            "technical_issues": technical_issues,
            "brand_status": brand_status,
            "assets": assets,
            "exported_to_ready": bool(mode == "release" and slide_status == "READY"),
        }
        slide_report["release_readiness"] = readiness
        readiness_slides.append(readiness)
    ready_count = sum(item["status"] == "READY" for item in readiness_slides)
    blocked_count = len(readiness_slides) - ready_count
    overall_status = "READY" if readiness_slides and blocked_count == 0 else "PARTIAL" if ready_count else "BLOCKED"
    for action in missing_actions.values():
        action["slides"] = sorted(set(action["slides"]))
    center = {
        "generator_version": GENERATOR_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mode": mode,
        "artwork_id": art_output.name,
        "status": overall_status,
        "product": {
            "product_id": product.get("product_id"),
            "sku_id": product.get("sku_id"),
            "registry_sync": product.get("registry_sync", {}),
        },
        "summary": {
            "total_slides": len(readiness_slides),
            "ready_slides": ready_count,
            "blocked_slides": blocked_count,
            "missing_action_count": len(missing_actions),
        },
        "order_qa": {"status": "PASS" if order_pass else "BLOCKED", "slide_order": expected_order},
        "missing_actions": sorted(missing_actions.values(), key=lambda item: item["field"]),
        "slides": readiness_slides,
        "ready_for_upload": {
            "status": "WRITTEN" if mode == "release" and ready_files else "EMPTY" if mode == "release" else "PREVIEW_ONLY",
            "directory": str(ready_art_output) if mode == "release" else None,
            "file_count": len(ready_files),
            "files": ready_files,
        },
    }
    (art_output / "PRODUCT_READINESS_CENTER.json").write_text(
        json.dumps(center, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    _write_readiness_html(center, art_output / "PRODUCT_READINESS_CENTER.html")
    if mode == "release":
        (ready_art_output / "UPLOAD_MANIFEST.json").write_text(
            json.dumps(center, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return center


def write_readiness_run_summary(output_root: Path, artwork_names: list[str], mode: str) -> dict:
    artworks = []
    for artwork_name in artwork_names:
        artwork_id = Path(artwork_name).stem
        center_path = output_root / artwork_id / "PRODUCT_READINESS_CENTER.json"
        if not center_path.is_file():
            continue
        center = json.loads(center_path.read_text(encoding="utf-8"))
        artworks.append(
            {
                "artwork_id": artwork_id,
                "status": center.get("status", "BLOCKED"),
                "summary": center.get("summary", {}),
                "missing_actions": center.get("missing_actions", []),
                "center_json": str(center_path),
                "center_html": str(output_root / artwork_id / "PRODUCT_READINESS_CENTER.html"),
                "ready_for_upload": center.get("ready_for_upload", {}),
            }
        )
    total_ready = sum(int(item.get("summary", {}).get("ready_slides", 0)) for item in artworks)
    total_blocked = sum(int(item.get("summary", {}).get("blocked_slides", 0)) for item in artworks)
    status = "READY" if artworks and total_blocked == 0 else "PARTIAL" if total_ready else "BLOCKED"
    summary = {
        "generator_version": GENERATOR_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mode": mode,
        "status": status,
        "artwork_count": len(artworks),
        "ready_slide_count": total_ready,
        "blocked_slide_count": total_blocked,
        "artworks": artworks,
    }
    json_path = output_root / "PRODUCT_READINESS_CENTER.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = []
    for item in artworks:
        counts = item.get("summary", {})
        rows.append(
            "<tr>"
            f"<td><a href='{escape(item['artwork_id'])}/PRODUCT_READINESS_CENTER.html'>{escape(item['artwork_id'])}</a></td>"
            f"<td>{escape(str(item['status']))}</td>"
            f"<td>{int(counts.get('ready_slides', 0))}</td>"
            f"<td>{int(counts.get('blocked_slides', 0))}</td>"
            "</tr>"
        )
    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HOLSTORY · Центр готовности</title><style>body{{font-family:Segoe UI,Arial,sans-serif;background:#f3efe8;color:#3d3935;margin:0}}main{{max-width:980px;margin:auto;padding:28px}}h1{{font-family:Georgia,serif;font-weight:500}}table{{width:100%;border-collapse:collapse;background:#fffdfa;border-radius:16px;overflow:hidden}}th,td{{padding:14px;border-bottom:1px solid #e5dbce;text-align:left}}a{{color:#9b6f2f}}.metric{{display:inline-block;margin:0 12px 18px 0;padding:12px 16px;background:#fffdfa;border:1px solid #ded2c2;border-radius:14px}}</style></head><body><main>
<h1>Центр готовности товаров</h1><div class="metric">Статус: {escape(status)}</div><div class="metric">Готово: {total_ready}</div><div class="metric">Заблокировано: {total_blocked}</div>
<table><thead><tr><th>Картина</th><th>Статус</th><th>Готово</th><th>Заблокировано</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</main></body></html>"""
    (output_root / "PRODUCT_READINESS_CENTER.html").write_text(html, encoding="utf-8")
    return summary


def _candidate_slide_definition(project: dict, slide_id: str) -> dict | None:
    return next(
        (
            slide
            for slide in project.get("slides", [])
            if str(slide.get("id", "")).zfill(2) == str(slide_id).zfill(2)
        ),
        None,
    )


def _catalog_scene_signature(image: np.ndarray, slide: dict, project: dict) -> np.ndarray:
    """Describe the scene while suppressing the replaceable Artwork surface."""
    height, width = image.shape[:2]
    mask = np.ones((height, width), dtype=np.uint8) * 255
    layout_width, layout_height = [float(value) for value in project.get("layout_canvas", [1086, 1448])]
    quads = [placement.get("quad") for placement in slide.get("placements", []) if placement.get("quad")]
    for quad_value in quads:
        quad = np.asarray(quad_value, dtype=np.float32)
        if quad.shape != (4, 2):
            continue
        quad[:, 0] *= width / max(1.0, layout_width)
        quad[:, 1] *= height / max(1.0, layout_height)
        artwork_mask = hero.polygon_mask((width, height), quad)
        artwork_mask = cv2.dilate(artwork_mask, np.ones((13, 13), np.uint8), iterations=1)
        mask[artwork_mask > 0] = 0
    small = cv2.resize(image, (48, 64), interpolation=cv2.INTER_AREA)
    small_mask = cv2.resize(mask, (48, 64), interpolation=cv2.INTER_NEAREST) > 0
    hsv = cv2.cvtColor(small, cv2.COLOR_RGB2HSV).astype(np.float32)
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    valid = small_mask
    if int(np.count_nonzero(valid)) < 100:
        valid = np.ones_like(valid, dtype=bool)
    features: list[float] = []
    for channel, maximum in ((0, 180.0), (1, 256.0), (2, 256.0)):
        histogram, _ = np.histogram(hsv[..., channel][valid], bins=8, range=(0.0, maximum))
        histogram = histogram.astype(np.float32)
        histogram /= max(1.0, float(np.sum(histogram)))
        features.extend(float(value) for value in histogram)
    for row in range(8):
        for column in range(6):
            y0, y1 = row * 8, (row + 1) * 8
            x0, x1 = column * 8, (column + 1) * 8
            cell_mask = valid[y0:y1, x0:x1]
            cell = gray[y0:y1, x0:x1]
            features.append(float(np.mean(cell[cell_mask])) if np.any(cell_mask) else 0.5)
    edges = cv2.Canny((gray * 255.0).astype(np.uint8), 55, 135).astype(np.float32) / 255.0
    features.extend(
        [
            float(np.mean(gray[valid])),
            float(np.std(gray[valid])),
            float(np.mean(edges[valid])),
        ]
    )
    return np.asarray(features, dtype=np.float32)


def _scene_signature_distance(first: np.ndarray, second: np.ndarray) -> float:
    if first.size == 0 or second.size == 0 or first.shape != second.shape:
        return 1.0
    return float(np.clip(np.linalg.norm(first - second) / max(1.0, np.sqrt(first.size)) * 3.5, 0.0, 1.0))


def _hero_candidate_quality(slide_report: dict, priority_bonus: float) -> dict:
    widths = list(slide_report.get("mobile_readiness", {}).get("widths", []))
    attention_values = [
        float(item.get("artwork", {}).get("attention_share", 0.0))
        for item in widths
        if item.get("artwork", {}).get("attention_share") is not None
    ]
    attention = float(np.mean(attention_values)) if attention_values else 0.0
    mobile_pass = bool(widths) and all(item.get("status") == "PASS" for item in widths)
    text_pass = slide_report.get("text_integrity", {}).get("status") == "PASS"
    visual_pass = not slide_report.get("warnings")
    composition_pass = slide_report.get("composition", {}).get("status") in {"PASS", "NOT_APPLICABLE"}
    score = 52.0 + attention * 34.0 + float(priority_bonus)
    score += 5.0 if mobile_pass else -12.0
    score += 4.0 if text_pass else -10.0
    score += 4.0 if visual_pass else -14.0
    score += 3.0 if composition_pass else -8.0
    return {
        "status": "PASS" if mobile_pass and text_pass and visual_pass and composition_pass else "WARN",
        "score": round(float(np.clip(score, 0.0, 100.0)), 2),
        "artwork_attention_share": round(attention, 5),
        "mobile_pass": mobile_pass,
        "text_pass": text_pass,
        "visual_pass": visual_pass,
        "composition_pass": composition_pass,
    }


def _write_hero_variant_contact_sheet(center: dict, output_root: Path, destination: Path) -> None:
    artworks = list(center.get("artworks", []))
    if not artworks:
        return
    columns = max(1, max(len(item.get("candidates", [])) for item in artworks))
    thumb_width, thumb_height = 210, 280
    label_height, header_height = 58, 58
    sheet = Image.new(
        "RGB",
        (columns * (thumb_width + 18) + 18, header_height + len(artworks) * (thumb_height + label_height + 18)),
        (240, 236, 228),
    )
    draw = ImageDraw.Draw(sheet)
    title_font = load_font(24, "georgia.ttf")
    label_font = load_font(15, "arial.ttf")
    draw.text((18, 15), "HOLSTORY · варианты первой карточки", font=title_font, fill=(60, 55, 50))
    for row, artwork in enumerate(artworks):
        y = header_height + row * (thumb_height + label_height + 18)
        recommended = str(artwork.get("recommended_candidate", ""))
        for column, candidate in enumerate(artwork.get("candidates", [])):
            x = 18 + column * (thumb_width + 18)
            candidate_path = Path(str(candidate.get("output_path") or candidate.get("source_path") or ""))
            if candidate_path.is_file():
                with Image.open(candidate_path) as source:
                    thumbnail = ImageOps.fit(source.convert("RGB"), (thumb_width, thumb_height), method=Image.Resampling.LANCZOS)
                sheet.paste(thumbnail, (x, y))
            else:
                draw.rectangle((x, y, x + thumb_width, y + thumb_height), fill=(210, 202, 190))
            if str(candidate.get("code")) == recommended:
                draw.rounded_rectangle(
                    (x - 3, y - 3, x + thumb_width + 3, y + thumb_height + 3),
                    radius=8,
                    outline=(181, 135, 62),
                    width=4,
                )
            label = f"{artwork.get('artwork_id')} · {candidate.get('code')} · {candidate.get('quality', {}).get('score', 0):.1f}"
            draw.text((x, y + thumb_height + 8), label, font=label_font, fill=(69, 63, 58))
            if str(candidate.get("code")) == recommended:
                draw.text((x, y + thumb_height + 29), "РЕКОМЕНДОВАН", font=label_font, fill=(151, 105, 37))
    destination.parent.mkdir(parents=True, exist_ok=True)
    save_srgb_rgb(destination, np.asarray(sheet, dtype=np.uint8), quality=92)


def _write_catalog_diversity_html(center: dict, output_root: Path, destination: Path) -> None:
    sections = []
    for artwork in center.get("artworks", []):
        cards = []
        recommended = str(artwork.get("recommended_candidate", ""))
        for candidate in artwork.get("candidates", []):
            path_value = str(candidate.get("output_path") or candidate.get("source_path") or "")
            try:
                relative = Path(path_value).relative_to(output_root).as_posix()
            except (ValueError, OSError):
                relative = path_value.replace("\\", "/")
            recommended_class = " recommended" if str(candidate.get("code")) == recommended else ""
            badge = "<span class='choice'>РЕКОМЕНДОВАН</span>" if recommended_class else ""
            cards.append(
                f"<article class='candidate{recommended_class}'><img src='{escape(relative)}' alt='{escape(str(candidate.get('title', '')))}'>"
                f"<h3>{escape(str(candidate.get('code', '')))}</h3><p>{escape(str(candidate.get('title', '')))}</p>"
                f"<b>Оценка {float(candidate.get('quality', {}).get('score', 0.0)):.1f}</b>{badge}</article>"
            )
        sections.append(
            f"<section><h2>Картина {escape(str(artwork.get('artwork_id', '')))}</h2><div class='grid'>{''.join(cards)}</div></section>"
        )
    summary = center.get("summary", {})
    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HOLSTORY · Разнообразие обложек</title><style>body{{margin:0;background:#f2eee7;color:#3e3934;font-family:Segoe UI,Arial,sans-serif}}main{{max-width:1100px;margin:auto;padding:28px}}h1,h2{{font-family:Georgia,serif;font-weight:500}}.meta{{display:flex;gap:12px;flex-wrap:wrap}}.metric{{background:#fffdfa;border:1px solid #dfd3c3;border-radius:14px;padding:12px 16px}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.candidate{{position:relative;background:#fffdfa;border:1px solid #dfd3c3;border-radius:18px;padding:12px}}.candidate.recommended{{border:3px solid #b58a47;padding:10px}}img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:11px}}h3{{margin:10px 0 2px}}p{{margin:0 0 8px;color:#776d64}}.choice{{float:right;background:#e8d5ae;color:#6d4b1b;padding:5px 8px;border-radius:999px;font-size:11px}}@media(max-width:700px){{main{{padding:14px}}.grid{{grid-template-columns:1fr}}}}</style></head><body><main>
<h1>Контроль разнообразия каталога</h1><div class="meta"><div class="metric">Статус: {escape(str(center.get('status', '')))}</div><div class="metric">Картин: {int(summary.get('artwork_count', 0))}</div><div class="metric">Соседних повторов: {int(summary.get('adjacent_repeat_count', 0))}</div></div>
{''.join(sections)}
</main></body></html>"""
    destination.write_text(html, encoding="utf-8")


def build_catalog_diversity_center(output_root: Path, project: dict, artwork_names: list[str], mode: str) -> dict:
    cfg = dict(project.get("catalog_diversity", {}))
    if not bool(cfg.get("enabled", False)):
        return {"status": "NOT_APPLICABLE", "artworks": [], "summary": {}}
    candidate_specs = list(cfg.get("candidates", []))
    variant_root = runtime_config.resolve_contained_child(
        output_root,
        cfg.get("variant_directory", "HERO_VARIANTS"),
        "catalog_diversity.variant_directory",
    )
    if variant_root.is_dir():
        shutil.rmtree(variant_root)
    variant_root.mkdir(parents=True, exist_ok=True)
    artwork_results = []
    internal_signatures: dict[tuple[str, str], np.ndarray] = {}
    for artwork_name in artwork_names:
        artwork_id = runtime_config.safe_filename_component(
            Path(artwork_name).stem, "artwork id"
        )
        art_output = output_root / artwork_id
        report_path = art_output / "RASTER_QA_REPORT.json"
        readiness_path = art_output / "PRODUCT_READINESS_CENTER.json"
        if not report_path.is_file():
            continue
        report = json.loads(report_path.read_text(encoding="utf-8"))
        readiness = json.loads(readiness_path.read_text(encoding="utf-8")) if readiness_path.is_file() else {"slides": []}
        slide_reports = {str(item.get("file", ""))[:2]: item for item in report.get("slides", [])}
        ready_by_slide = {str(item.get("slide", "")): item for item in readiness.get("slides", [])}
        candidates = []
        for spec in candidate_specs:
            slide_id = str(spec.get("source_slide", "")).zfill(2)
            slide = _candidate_slide_definition(project, slide_id)
            slide_report = slide_reports.get(slide_id)
            if not slide or not slide_report:
                continue
            filename = _slide_filename(slide, "jpg")
            source_path = art_output / filename
            if not source_path.is_file():
                continue
            image = hero.load_rgb(source_path)
            signature = _catalog_scene_signature(image, slide, project)
            code = runtime_config.safe_filename_component(
                spec.get("code", slide_id), "catalog candidate code"
            )
            internal_signatures[(artwork_id, code)] = signature
            quality = _hero_candidate_quality(slide_report, float(spec.get("priority_bonus", 0.0)))
            source_readiness = str(ready_by_slide.get(slide_id, {}).get("status", "BLOCKED"))
            can_copy = mode == "preview" or source_readiness == "READY"
            candidate_filename = f"{code}_HERO.jpg"
            candidate_output = variant_root / artwork_id / candidate_filename
            copied_mobile = []
            if can_copy:
                candidate_output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source_path, candidate_output)
                for width in project.get("mobile_export", {}).get("widths", [320, 375, 430]):
                    mobile_source = art_output / "mobile" / f"{int(width)}px" / filename
                    if not mobile_source.is_file():
                        continue
                    mobile_output = variant_root / artwork_id / "mobile" / f"{int(width)}px" / candidate_filename
                    mobile_output.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(mobile_source, mobile_output)
                    copied_mobile.append(str(mobile_output))
            candidates.append(
                {
                    "code": code,
                    "title": str(spec.get("title", code)),
                    "source_slide": slide_id,
                    "source_path": str(source_path),
                    "output_path": str(candidate_output) if can_copy else None,
                    "mobile_outputs": copied_mobile,
                    "quality": quality,
                    "source_readiness": source_readiness,
                    "export_status": "PREVIEW_WATERMARKED" if mode == "preview" else "READY_COPY" if can_copy else "BLOCKED",
                    "scene_signature_sha256": hashlib.sha256(np.round(signature * 255.0).astype(np.int16).tobytes()).hexdigest(),
                }
            )
        artwork_results.append({"artwork_id": artwork_id, "candidates": candidates})
    usage: dict[str, int] = {}
    previous_code: str | None = None
    previous_signature: np.ndarray | None = None
    adjacent_bonus = float(cfg.get("adjacent_variant_bonus", 8.0))
    distance_bonus = float(cfg.get("scene_distance_bonus", 10.0))
    usage_penalty = float(cfg.get("usage_penalty", 4.5))
    for artwork in artwork_results:
        ranked = []
        artwork_id = str(artwork.get("artwork_id"))
        for candidate in artwork.get("candidates", []):
            code = str(candidate.get("code"))
            signature = internal_signatures.get((artwork_id, code), np.asarray([], dtype=np.float32))
            scene_distance = _scene_signature_distance(signature, previous_signature) if previous_signature is not None else 0.0
            selection_score = float(candidate.get("quality", {}).get("score", 0.0))
            if previous_code is not None and code != previous_code:
                selection_score += adjacent_bonus
            selection_score += scene_distance * distance_bonus
            selection_score -= usage.get(code, 0) * usage_penalty
            ranked.append((selection_score, candidate, signature, scene_distance))
        if not ranked:
            artwork["recommended_candidate"] = None
            continue
        ranked.sort(key=lambda item: item[0], reverse=True)
        selected_score, selected_candidate, selected_signature, selected_distance = ranked[0]
        selected_code = str(selected_candidate.get("code"))
        artwork["recommended_candidate"] = selected_code
        artwork["selection_score"] = round(float(selected_score), 2)
        artwork["distance_from_previous"] = round(float(selected_distance), 4)
        for score, candidate, _, distance in ranked:
            candidate["selection_score"] = round(float(score), 2)
            candidate["distance_from_previous"] = round(float(distance), 4)
            candidate["recommended"] = str(candidate.get("code")) == selected_code
        selected_output_value = selected_candidate.get("output_path")
        recommended_mobile = []
        if selected_output_value and Path(str(selected_output_value)).is_file():
            recommended_output = variant_root / "RECOMMENDED" / f"{artwork_id}_HERO.jpg"
            recommended_output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(str(selected_output_value)), recommended_output)
            artwork["recommended_output"] = str(recommended_output)
            for mobile_value in selected_candidate.get("mobile_outputs", []):
                mobile_source = Path(str(mobile_value))
                if not mobile_source.is_file():
                    continue
                width_name = mobile_source.parent.name
                mobile_output = variant_root / "RECOMMENDED" / "mobile" / width_name / f"{artwork_id}_HERO.jpg"
                mobile_output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(mobile_source, mobile_output)
                recommended_mobile.append(str(mobile_output))
        else:
            artwork["recommended_output"] = None
        artwork["recommended_mobile_outputs"] = recommended_mobile
        usage[selected_code] = usage.get(selected_code, 0) + 1
        previous_code = selected_code
        previous_signature = selected_signature
    minimum_distance = float(cfg.get("minimum_scene_distance", 0.045))
    raw_repeat_pairs = []
    for spec in candidate_specs:
        code = str(spec.get("code", ""))
        members = [item for item in artwork_results if (str(item.get("artwork_id")), code) in internal_signatures]
        for first, second in combinations(members, 2):
            first_id, second_id = str(first.get("artwork_id")), str(second.get("artwork_id"))
            distance = _scene_signature_distance(internal_signatures[(first_id, code)], internal_signatures[(second_id, code)])
            if distance < minimum_distance:
                raw_repeat_pairs.append({"candidate": code, "artworks": [first_id, second_id], "scene_distance": round(distance, 4)})
    adjacent_repeats = []
    for previous, current in zip(artwork_results, artwork_results[1:]):
        if previous.get("recommended_candidate") == current.get("recommended_candidate"):
            adjacent_repeats.append([previous.get("artwork_id"), current.get("artwork_id")])
    unique_recommendations = sorted({str(item.get("recommended_candidate")) for item in artwork_results if item.get("recommended_candidate")})
    issues = []
    if len(artwork_results) >= 2 and len(unique_recommendations) < 2:
        issues.append("catalog_hero_variants_not_diverse")
    if adjacent_repeats:
        issues.append("catalog_adjacent_hero_repeat")
    center = {
        "generator_version": GENERATOR_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mode": mode,
        "status": "PASS" if not issues else "WARN",
        "issues": issues,
        "summary": {
            "artwork_count": len(artwork_results),
            "candidate_count": sum(len(item.get("candidates", [])) for item in artwork_results),
            "unique_recommended_variants": len(unique_recommendations),
            "adjacent_repeat_count": len(adjacent_repeats),
            "raw_scene_repeat_pair_count": len(raw_repeat_pairs),
        },
        "recommended_variant_usage": usage,
        "adjacent_repeats": adjacent_repeats,
        "raw_scene_repeat_pairs": raw_repeat_pairs,
        "artworks": artwork_results,
        "variant_directory": str(variant_root),
    }
    json_path = output_root / "CATALOG_DIVERSITY_CENTER.json"
    json_path.write_text(json.dumps(center, ensure_ascii=False, indent=2), encoding="utf-8")
    _write_catalog_diversity_html(center, output_root, output_root / "CATALOG_DIVERSITY_CENTER.html")
    contact_sheet = variant_root / "00_HERO_VARIANTS_CONTACT_SHEET.jpg"
    _write_hero_variant_contact_sheet(center, output_root, contact_sheet)
    center["contact_sheet"] = str(contact_sheet)
    json_path.write_text(json.dumps(center, ensure_ascii=False, indent=2), encoding="utf-8")
    return center


def create_contact_sheet_and_report(
    art_output: Path,
    slides: list[dict],
    artwork_name: str,
    product: dict,
    run_meta: dict,
    hmos_check: dict,
    mode: str,
    approve_baseline: bool,
    run_ocr: bool,
    composition_profile: dict,
    composition_results: dict[str, dict],
    project: dict,
    visual_cfg: dict,
) -> dict:
    expected = [slide for slide in slides if slide.get("enabled", False)]
    columns = 3
    thumb_width, thumb_height = 260, 347
    card_width, card_height = 292, 395
    rows = int(np.ceil(len(expected) / columns))
    sheet = Image.new("RGB", (columns * card_width, rows * card_height + 54), (238, 234, 226))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
        title_font = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        font = ImageFont.load_default()
        title_font = ImageFont.load_default()
    draw.text((18, 14), f"HOLSTORY | {artwork_name}", fill=(55, 51, 46), font=title_font)

    report = {
        "artwork": artwork_name,
        "product": product,
        "generator_version": GENERATOR_VERSION,
        "configuration": run_meta,
        "mode": mode,
        "hmos_release_status": hmos_check["status"],
        "composition_profile": composition_profile,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "expected_slides": len(expected),
        "missing": [],
        "warnings": [],
        "slides": [],
    }
    brand_results: dict[str, dict] = {}
    baseline_dir = RUNTIME_ROOT / "qa_baselines"
    baseline_path = baseline_dir / f"{Path(artwork_name).stem}.json"
    baseline_data: dict = {}
    if baseline_path.is_file():
        try:
            baseline_data = json.loads(baseline_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            baseline_data = {}
    current_baseline = {
        "artwork": artwork_name,
        "generator_version": GENERATOR_VERSION,
        "approved_at": datetime.now().isoformat(timespec="seconds"),
        "slides": {},
    }
    for index, slide in enumerate(expected):
        slide_id = _slide_output_id(slide)
        qa_slide, _ = apply_format_variant(
            slide,
            composition_profile.get("artwork_format", {"key": "vertical"}),
        )
        filename = _slide_filename(slide, "jpg")
        path = art_output / filename
        row, column = divmod(index, columns)
        x = column * card_width + 16
        y = row * card_height + 54
        if not path.is_file():
            report["missing"].append(filename)
            draw.rectangle((x, y, x + thumb_width, y + thumb_height), fill=(212, 202, 190))
            draw.text((x + 12, y + 12), "MISSING", fill=(130, 40, 40), font=font)
            continue

        with Image.open(path) as source:
            rgb = source.convert("RGB")
            dimensions = list(rgb.size)
            production_has_srgb_profile = bool(source.info.get("icc_profile"))
            thumbnail = ImageOps.fit(rgb, (thumb_width, thumb_height), method=Image.Resampling.LANCZOS)
            sheet.paste(thumbnail, (x, y))
        image_rgb = hero.load_rgb(path)
        brand_result = brand_safety_scan(
            image_rgb,
            path,
            enable_windows_ocr=run_ocr,
        )
        recognized_text = brand_result.pop("_recognized_text", None)
        brand_results[filename] = brand_result
        text_integrity = text_integrity_scan(
            expected_slide_texts(qa_slide, product),
            recognized_text,
        )
        text_integrity["method"] = brand_result.get("method", "unknown")
        if run_ocr and text_integrity.get("status") != "PASS" and qa_slide.get("qa_text_regions"):
            retry_text, retry_error = windows_ocr_region_text(image_rgb, qa_slide)
            if retry_text:
                combined_text = " ".join(value for value in (recognized_text, retry_text) if value)
                text_integrity = text_integrity_scan(
                    expected_slide_texts(qa_slide, product),
                    combined_text,
                )
                text_integrity["method"] = "windows_media_ocr_targeted_retry"
                retry_hits = sorted({word for word in BRAND_KEYWORDS if word in retry_text.casefold()})
                if retry_hits:
                    brand_result["status"] = "BLOCKED"
                    brand_result["hits"] = sorted(set(brand_result.get("hits", [])) | set(retry_hits))
            else:
                text_integrity["targeted_retry_error"] = retry_error
        luminance = robust_luminance(image_rgb)
        normalized = image_rgb.astype(np.float32) / 255.0
        pixel_luminance = np.dot(
            normalized[..., :3],
            np.array([0.2126, 0.7152, 0.0722], dtype=np.float32),
        )
        clipped_highlights = float(np.mean(pixel_luminance >= 0.985))
        crushed_shadows = float(np.mean(pixel_luminance <= 0.025))
        master_path = art_output / "masters" / _slide_filename(slide, "png")
        slide_warnings = []
        expected_dimensions = [
            int(value) for value in project.get("production_canvas", [1200, 1600])
        ]
        if dimensions != expected_dimensions:
            slide_warnings.append(f"unexpected_dimensions:{dimensions}")
        if qa_slide.get("renderer") != "static" and not qa_slide.get("qa_tone_exempt", False):
            if luminance < 0.20:
                slide_warnings.append("very_dark")
            elif luminance > 0.88:
                slide_warnings.append("very_bright")
            if clipped_highlights > 0.055:
                slide_warnings.append("highlight_clipping")
            if crushed_shadows > 0.120:
                slide_warnings.append("shadow_crushing")
        if not master_path.is_file():
            slide_warnings.append("missing_png_master")
        if not production_has_srgb_profile:
            slide_warnings.append("srgb_profile_missing")
        if run_ocr and text_integrity.get("status") == "WARN":
            slide_warnings.append("text_integrity_low")
        composition_qa = composition_results.get(
            filename,
            {"status": "NOT_APPLICABLE", "scene_selection": {"status": "NOT_RECORDED"}},
        )
        if composition_qa.get("status") == "WARN":
            slide_warnings.append("composition_quality_low")
        semantic_text_qa = composition_qa.get("semantic_text", {})
        if semantic_text_qa.get("clean_plate", {}).get("status") == "WARN":
            slide_warnings.append("semantic_clean_plate_quality_low")
        if semantic_text_qa.get("desktop", {}).get("status") == "WARN":
            slide_warnings.append("semantic_desktop_text_layout_low")
        if semantic_text_qa.get("optical_balance", {}).get("status") == "WARN":
            slide_warnings.append("semantic_optical_balance_low")
        physical_qa = composition_qa.get("crop_analysis", {}).get("physical_analysis", {})
        if physical_qa.get("status") == "WARN":
            slide_warnings.append("scene_physics_quality_low")
        side_qa = inspect_canvas_sides(image_rgb, qa_slide)
        for diagnostic in side_qa:
            if diagnostic.get("warning"):
                slide_warnings.append(
                    f"canvas_side:{diagnostic['placement']}:{diagnostic['edge']}:{diagnostic['warning']}"
                )
        mobile_qa = analyze_mobile_readiness(
            art_output,
            filename,
            qa_slide,
            product,
            project,
            visual_cfg,
            composition_qa.get("mobile_composition", {}),
        )
        if mobile_qa.get("status") == "WARN":
            for issue in mobile_qa.get("issues", []):
                slide_warnings.append(f"mobile:{issue}")
        fingerprint = visual_fingerprint(image_rgb, qa_slide)
        current_baseline["slides"][filename] = fingerprint
        if approve_baseline:
            regression = {"status": "APPROVED", "baseline": str(baseline_path)}
        elif filename in baseline_data.get("slides", {}):
            regression = compare_visual_fingerprint(
                fingerprint,
                baseline_data["slides"][filename],
                qa_slide,
            )
            regression["baseline"] = str(baseline_path)
            if regression["status"] == "WARN":
                slide_warnings.append("visual_regression_change")
        else:
            regression = {"status": "NO_BASELINE", "baseline": str(baseline_path)}
        report["warnings"].extend(f"{filename}:{warning}" for warning in slide_warnings)
        report["slides"].append(
            {
                "file": filename,
                "dimensions": dimensions,
                "luminance": round(luminance, 4),
                "clipped_highlight_ratio": round(clipped_highlights, 5),
                "crushed_shadow_ratio": round(crushed_shadows, 5),
                "png_master": str(master_path),
                "srgb_profile": production_has_srgb_profile,
                "layered_template": bool(qa_slide.get("lighting_template")),
                "physical_canvas_template": "PHYSICAL_CLEAN" in str(qa_slide.get("template", ""))
                or slide_id == "01",
                "mount_modes": [
                    placement.get("mount_mode", "none")
                    for placement in qa_slide.get("placements", [])
                ],
                "artwork_format": composition_profile.get("artwork_format", {}),
                "canvas_side_qa": side_qa,
                "mobile_readiness": mobile_qa,
                "text_integrity": text_integrity,
                "composition": composition_qa,
                "semantic_text": semantic_text_qa,
                "visual_regression": regression,
                "warnings": slide_warnings,
            }
        )
        draw.text(
            (x, y + thumb_height + 8),
            f"{slide_id}  {_slide_name(slide)}",
            fill=(55, 51, 46),
            font=font,
        )

    report["mobile_set_rhythm"] = evaluate_mobile_set_rhythm(report["slides"])
    if report["mobile_set_rhythm"].get("status") == "WARN":
        report["warnings"].extend(
            f"mobile_set:{issue}" for issue in report["mobile_set_rhythm"].get("issues", [])
        )
    sheet.save(art_output / "00_CONTACT_SHEET.jpg", quality=92, subsampling=0)
    if approve_baseline:
        baseline_dir.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(current_baseline, ensure_ascii=False, indent=2), encoding="utf-8")
    brand_states = {item.get("status", "NOT_TESTABLE") for item in brand_results.values()}
    aggregate_brand_status = (
        "BLOCKED" if "BLOCKED" in brand_states
        else "PASS" if brand_states == {"PASS"}
        else "NOT_TESTABLE"
    )
    if run_meta.get("brand_verified_manual") and aggregate_brand_status != "BLOCKED":
        aggregate_brand_status = "PASS"
    final_release_status = (
        "BLOCKED"
        if hmos_check["status"] != "PASS" or aggregate_brand_status != "PASS"
        else "PASS"
    )
    report["hmos_release_status"] = final_release_status
    readiness_center = finalize_product_readiness_center(
        report,
        brand_results,
        product,
        project,
        art_output,
        mode,
    )
    final_release_status = str(readiness_center.get("status", "BLOCKED"))
    report["hmos_release_status"] = final_release_status
    report["product_readiness"] = {
        "status": readiness_center.get("status"),
        "summary": readiness_center.get("summary", {}),
        "center_json": str(art_output / "PRODUCT_READINESS_CENTER.json"),
        "center_html": str(art_output / "PRODUCT_READINESS_CENTER.html"),
        "ready_for_upload": readiness_center.get("ready_for_upload", {}),
    }
    hmos_report = {
        "artwork": artwork_name,
        "mode": mode,
        "release_status": final_release_status,
        "preflight": hmos_check,
        "artwork_fidelity": "LOCKED",
        "front_face_transform": "proportional resize + perspective only",
        "production_canvas": [
            int(value) for value in project.get("production_canvas", [1200, 1600])
        ],
        "color_profile": "sRGB",
        "preview_watermark": mode == "preview" or int(readiness_center.get("summary", {}).get("blocked_slides", 0)) > 0,
        "watermark_policy": "all_preview_slides; only blocked_release_slides",
        "product_readiness": report["product_readiness"],
        "brand_safety": {
            "status": aggregate_brand_status,
            "slides": brand_results,
            "manual_verification": bool(run_meta.get("brand_verified_manual")),
            "release_rule": "PASS from OCR or explicit manual verification is required",
        },
    }
    with (art_output / "RASTER_QA_REPORT.json").open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    with (art_output / "HMOS_RELEASE_QA.json").open("w", encoding="utf-8") as handle:
        json.dump(hmos_report, handle, ensure_ascii=False, indent=2)
    with (art_output / "QA_REPORT.json").open("w", encoding="utf-8") as handle:
        json.dump({"raster": report, "hmos_release": hmos_report}, handle, ensure_ascii=False, indent=2)
    return report


def _effective_slide_with_verified_asset_hashes(
    slide: dict,
    *,
    format_key: str,
    references: Path,
) -> dict[str, object]:
    """Resolve and hash the exact effective visual assets without writing."""

    try:
        effective = slide_geometry_policy.effective_slide_for_format(
            slide,
            format_key,
        )
    except slide_geometry_policy.SlideGeometryPolicyError:
        raise runtime_config.ConfigurationError(
            "effective slide configuration failed geometry validation"
        ) from None
    if effective.get("template_variants"):
        raise runtime_config.ConfigurationError(
            "artwork-selected template variants are blocked by asset preflight"
        )

    def bind_asset(
        *,
        value_key: str,
        scope_key: str,
        digest_key: str,
        role: str,
        required: bool,
    ) -> None:
        value = effective.get(value_key)
        if value is None and not required:
            return
        if type(value) is not str or not value:
            raise runtime_config.ConfigurationError(
                "slide geometry asset dependency is invalid"
            )
        scope = effective.get(scope_key)
        if scope is not None and (
            type(scope) is not str or scope not in {"approved", "local"}
        ):
            raise runtime_config.ConfigurationError(
                "slide geometry asset scope is invalid"
            )
        base = ROOT if scope == "local" else references
        try:
            handle = slide_asset_runtime.pin_slide_asset(
                base=base,
                relative_path=value,
                role=role,
            )
        except slide_asset_runtime.SlideAssetError:
            raise runtime_config.ConfigurationError(
                "slide geometry asset dependency could not be verified"
            ) from None
        effective[digest_key] = handle.sha256

    bind_asset(
        value_key="template",
        scope_key="template_scope",
        digest_key=slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY,
        role="template",
        required=True,
    )
    bind_asset(
        value_key="lighting_template",
        scope_key="lighting_template_scope",
        digest_key=(
            slide_geometry_policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY
        ),
        role="lighting_template",
        required=False,
    )
    return effective


def _prevalidate_slide_geometry_contract(
    project: dict,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    exact_geometry_plan: geometry_authority.ExactGeometryPlan,
    references: Path,
) -> tuple[dict[str, str], dict]:
    """Prove the accepted 10+1 slide policy without rendering or writing."""

    slides = project.get("slides") if type(project) is dict else None
    if type(slides) is not list:
        raise runtime_config.ConfigurationError(
            "accepted 10+1 slide geometry policy failed validation"
        )
    ids = [slide.get("id") if type(slide) is dict else None for slide in slides]
    if (
        len(ids) != len(slide_geometry_policy.ACCEPTED_SLIDE_IDS)
        or any(type(slide_id) is not str for slide_id in ids)
        or tuple(sorted(ids)) != slide_geometry_policy.ACCEPTED_SLIDE_IDS
        or any(
            type(slide) is not dict or slide.get("enabled") is not True
            for slide in slides
        )
    ):
        raise runtime_config.ConfigurationError(
            "accepted 10+1 slide geometry policy failed validation"
        )

    by_id = {slide["id"]: slide for slide in slides}
    audits: list[slide_geometry_policy.SlideGeometryAudit] = []
    prepared_slides: list[dict[str, object]] = []
    for slide_id in slide_geometry_policy.ACCEPTED_SLIDE_IDS:
        effective = _effective_slide_with_verified_asset_hashes(
            by_id[slide_id],
            format_key=physical_format_plan.scene_key,
            references=references,
        )
        prepared_slides.append(effective)
        audits.append(
            slide_geometry_policy.audit_effective_slide(
                effective,
                physical_format_plan=(
                    physical_format_plan
                    if slide_id == slide_geometry_policy.EXACT_SIZE_SLIDE_ID
                    else None
                ),
                exact_geometry_plan=(
                    exact_geometry_plan
                    if slide_id == slide_geometry_policy.EXACT_SIZE_SLIDE_ID
                    else None
                ),
            )
        )
    audits_tuple = tuple(audits)

    expected_ids = set(slide_geometry_policy.ACCEPTED_SLIDE_IDS)
    if (
        len(audits_tuple) != len(expected_ids)
        or any(
            type(audit) is not slide_geometry_policy.SlideGeometryAudit
            for audit in audits_tuple
        )
        or {audit.slide_id for audit in audits_tuple} != expected_ids
        or any(
            audit.status != "PASS_NO_RENDER"
            or audit.blocker_code is not None
            or type(audit.policy_fingerprint) is not str
            or len(audit.policy_fingerprint) != 64
            or audit.policy_fingerprint != audit.policy_fingerprint.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in audit.policy_fingerprint
            )
            for audit in audits_tuple
        )
    ):
        raise runtime_config.ConfigurationError(
            "accepted 10+1 slide geometry policy remains blocked"
        )
    fingerprints = {
        audit.slide_id: audit.policy_fingerprint
        for audit in audits_tuple
        if audit.policy_fingerprint is not None
    }
    prepared_project = copy.deepcopy(project)
    prepared_project["slides"] = prepared_slides
    return fingerprints, prepared_project


def _prevalidate_expanded_size_slide_geometry(
    expanded_project: dict,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expected_size_variants: object,
) -> tuple[
    dict[str, str],
    tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
]:
    """Prove all six expanded slide-06 plans without rendering or I/O."""

    try:
        bindings = size_slide_geometry.bind_expanded_size_slides(
            expanded_project,
            geometry_set,
            expected_variants=expected_size_variants,
        )
    except size_slide_geometry.SizeSlideGeometryError:
        raise runtime_config.ConfigurationError(
            "six-size slide geometry handoff failed validation"
        ) from None
    binding_by_output = {binding.output_id: binding for binding in bindings}
    fingerprints: dict[str, str] = {}
    size_slide_count = 0
    for slide in expanded_project.get("slides", []):
        if type(slide) is not dict or slide.get("id") != "06":
            continue
        size_slide_count += 1
        output_id = _slide_output_id(slide)
        binding = binding_by_output.get(output_id)
        if binding is None:
            raise runtime_config.ConfigurationError(
                "six-size slide geometry handoff failed validation"
            )
        audit = slide_geometry_policy.audit_effective_slide(
            slide,
            physical_format_plan=binding.physical_format_plan,
            exact_geometry_plan=binding.exact_geometry_plan,
        )
        fingerprint = audit.policy_fingerprint
        if (
            audit.status != "PASS_NO_RENDER"
            or audit.blocker_code is not None
            or type(fingerprint) is not str
            or len(fingerprint) != 64
            or fingerprint != fingerprint.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in fingerprint
            )
        ):
            raise runtime_config.ConfigurationError(
                "six-size slide geometry policy remains blocked"
            )
        fingerprints[output_id] = fingerprint
    if size_slide_count != 6 or set(fingerprints) != set(binding_by_output):
        raise runtime_config.ConfigurationError(
            "six-size slide geometry handoff failed validation"
        )
    return fingerprints, bindings


def _validate_runtime_size_slide_handoff(
    expanded_project: dict,
    runtime_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expected_policy_fingerprints: object,
    expected_size_variants: object,
) -> tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...]:
    """Rebuild and compare the six-size authority before any execution."""

    try:
        transported = size_slide_geometry.validate_size_slide_geometry_set(
            geometry_set
        )
        rebuilt = size_slide_geometry.plan_size_slide_geometry_set(
            runtime_format_plan,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
    except size_slide_geometry.SizeSlideGeometryError:
        raise runtime_config.ConfigurationError(
            "runtime six-size geometry failed strict validation"
        ) from None
    if (
        transported.source_physical_format_plan != runtime_format_plan
        or transported != rebuilt
    ):
        raise runtime_config.ConfigurationError(
            "runtime product facts diverge from the six-size geometry plan"
        )
    actual_fingerprints, bindings = _prevalidate_expanded_size_slide_geometry(
        expanded_project,
        transported,
        expected_size_variants,
    )
    expected_keyset = set(slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS) | set(
        actual_fingerprints
    )
    if (
        type(expected_policy_fingerprints) is not dict
        or set(expected_policy_fingerprints) != expected_keyset
        or any(
            type(key) is not str
            or type(value) is not str
            or len(value) != 64
            or value != value.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in value
            )
            for key, value in expected_policy_fingerprints.items()
        )
        or any(
            expected_policy_fingerprints.get(output_id) != fingerprint
            for output_id, fingerprint in actual_fingerprints.items()
        )
    ):
        raise runtime_config.ConfigurationError(
            "runtime six-size slide policy diverges from prevalidation"
        )
    return bindings


def _validate_runtime_shared_slide_handoff(
    point_of_use_slides: dict[str, tuple],
    expected_policy_fingerprints: object,
) -> None:
    """Re-audit every shared effective slide after exact asset-byte binding."""

    expected_ids = set(slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS)
    if (
        type(point_of_use_slides) is not dict
        or type(expected_policy_fingerprints) is not dict
        or set(point_of_use_slides) != expected_ids
        or set(expected_policy_fingerprints).intersection(expected_ids)
        != expected_ids
    ):
        raise runtime_config.ConfigurationError(
            "runtime shared slide policy diverges from prevalidation"
        )
    for slide_id in slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS:
        item = point_of_use_slides.get(slide_id)
        if type(item) is not tuple or len(item) != 5:
            raise runtime_config.ConfigurationError(
                "runtime shared slide policy diverges from prevalidation"
            )
        effective, _, _, _, size_binding = item
        if type(effective) is not dict or size_binding is not None:
            raise runtime_config.ConfigurationError(
                "runtime shared slide policy diverges from prevalidation"
            )
        audit = slide_geometry_policy.audit_effective_slide(effective)
        fingerprint = audit.policy_fingerprint
        if (
            audit.slide_id != slide_id
            or audit.status != "PASS_NO_RENDER"
            or audit.blocker_code is not None
            or type(fingerprint) is not str
            or expected_policy_fingerprints.get(slide_id) != fingerprint
        ):
            raise runtime_config.ConfigurationError(
                "runtime shared slide policy diverges from prevalidation"
            )


def _validate_runtime_generator_source_integration(
    value: object,
    *,
    logical_project: dict,
    runtime_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[
        size_slide_geometry.ExpandedSizeSlideBinding, ...
    ],
    expected_policy_fingerprints: object,
) -> generator_source_integration.GeneratorSourceIntegrationPlan:
    """Validate the prepared source map at the process boundary without I/O."""

    try:
        if type(expected_policy_fingerprints) is not dict:
            raise TypeError("policy fingerprints must be an exact mapping")
        validated = (
            generator_source_integration.validate_generator_source_integration(
                value,
                project=logical_project,
                physical_format_plan=runtime_format_plan,
                geometry_set=geometry_set,
                expanded_bindings=expanded_bindings,
                geometry_policy_fingerprints=expected_policy_fingerprints,
            )
        )
        expected_ids = set(expected_policy_fingerprints)
        actual_ids = {entry.output_id for entry in validated.entries}
        valid = (
            len(expected_ids) == 16
            and actual_ids == expected_ids
            and validated.source_mapping_complete is True
            and validated.geometry_policy_fingerprints_transport_bound is True
            and validated.geometry_policy_validation_required is True
            and validated.point_of_use_reader_prepared is True
            and validated.process_artwork_boundary_connected is False
            and validated.ordinary_entry_source_selection_connected is False
            and validated.point_of_use_reverification_required is True
            and validated.decode_execution_allowed is False
            and validated.render_execution_allowed is False
            and validated.preview_execution_allowed is False
            and validated.wb_action_allowed is False
            and validated.release_execution_allowed is False
            and validated.push_allowed is False
        )
    except Exception:
        raise runtime_config.ConfigurationError(
            "generator source integration failed process boundary validation"
        ) from None
    if not valid:
        raise runtime_config.ConfigurationError(
            "generator source integration failed process boundary validation"
        )
    return validated


def _bind_effective_slide_assets_for_point_of_use(
    slide: dict,
    *,
    format_profile: dict,
    references: Path,
) -> tuple[
    dict,
    dict,
    slide_asset_runtime.VerifiedSlideAssetHandle,
    slide_asset_runtime.VerifiedSlideAssetHandle | None,
]:
    """Bind preflight hashes to exact bytes before image or output I/O."""

    format_key = format_profile.get("key")
    if type(format_key) is not str or format_key not in {
        "vertical",
        "square",
        "horizontal",
    }:
        raise runtime_config.ConfigurationError(
            "physical-format plan contains an unsupported scene key"
        )
    if slide.get("template_variants"):
        raise runtime_config.ConfigurationError(
            "artwork-selected template variants are blocked by asset preflight"
        )
    if (
        slide.get("_format_key") == format_key
        and not slide.get("format_variants")
    ):
        effective = copy.deepcopy(slide)
        format_selection = {
            "status": "PREVALIDATED_EFFECTIVE_SCENE",
            "format": format_key,
            "selected_template": effective.get("template"),
            "source": "accepted_matrix_binding",
        }
    else:
        effective, format_selection = apply_format_variant(slide, format_profile)

    def bind(
        *,
        value_key: str,
        scope_key: str,
        digest_key: str,
        role: str,
        required: bool,
    ) -> slide_asset_runtime.VerifiedSlideAssetHandle | None:
        value = effective.get(value_key)
        if value is None and not required:
            return None
        if type(value) is not str or not value:
            raise runtime_config.ConfigurationError(
                "slide asset point-of-use dependency is invalid"
            )
        scope = effective.get(scope_key)
        if scope is not None and (
            type(scope) is not str or scope not in {"approved", "local"}
        ):
            raise runtime_config.ConfigurationError(
                "slide asset point-of-use scope is invalid"
            )
        base = ROOT if scope == "local" else references
        try:
            return slide_asset_runtime.bind_expected_slide_asset(
                base=base,
                relative_path=value,
                role=role,
                expected_sha256=effective.get(digest_key),
            )
        except slide_asset_runtime.SlideAssetError:
            raise runtime_config.ConfigurationError(
                "slide asset failed point-of-use byte verification"
            ) from None

    template_handle = bind(
        value_key="template",
        scope_key="template_scope",
        digest_key=slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY,
        role="template",
        required=True,
    )
    if template_handle is None:
        raise runtime_config.ConfigurationError(
            "slide asset point-of-use dependency is invalid"
        )
    lighting_handle = bind(
        value_key="lighting_template",
        scope_key="lighting_template_scope",
        digest_key=slide_geometry_policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY,
        role="lighting_template",
        required=False,
    )
    return effective, format_selection, template_handle, lighting_handle


def process_artwork(
    art_path: Path,
    output_root: Path,
    references: Path,
    project: dict,
    visual_cfg: dict,
    selected_ids: set[str] | None,
    debug: bool,
    product: dict,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    exact_geometry_plan: geometry_authority.ExactGeometryPlan,
    size_geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    slide_geometry_policy_fingerprints: dict[str, str],
    run_meta: dict,
    hmos_check: dict,
    mode: str,
    approve_baseline: bool,
    run_ocr: bool,
    source_integration_plan: object = None,
    source_integration_logical_project: object = None,
    source_integration_validation_only: bool = False,
    finalize_reports: bool = True,
    media_master_only: bool = False,
) -> int:
    if (
        type(source_integration_validation_only) is not bool
        or type(media_master_only) is not bool
    ):
        raise runtime_config.ConfigurationError(
            "process source integration validation request is invalid"
        )
    product = copy.deepcopy(product)
    if art_path.stem == "1042" and product.get("selected_size") == "28×35":
        validate_applied_marketplace_copy(product)
    try:
        runtime_format_plan = data_authority.plan_physical_format(
            product,
            artwork_id=art_path.stem,
        )
    except data_authority.DataAuthorityError:
        raise runtime_config.ConfigurationError(
            "product physical-format binding failed the accepted authority contract"
        ) from None
    try:
        validated_expected_format_plan = (
            data_authority.validate_physical_format_plan(physical_format_plan)
        )
    except data_authority.DataAuthorityError:
        raise runtime_config.ConfigurationError(
            "prevalidated physical-format plan failed strict validation"
        ) from None
    if runtime_format_plan != validated_expected_format_plan:
        raise runtime_config.ConfigurationError(
            "runtime product facts diverge from the prevalidated physical-format plan"
        )
    try:
        runtime_geometry_plan = geometry_authority.plan_exact_geometry(
            runtime_format_plan,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
    except geometry_authority.GeometryAuthorityError:
        raise runtime_config.ConfigurationError(
            "runtime product exact geometry failed the accepted authority contract"
        ) from None
    try:
        validated_expected_geometry_plan = (
            geometry_authority.validate_exact_geometry_plan(exact_geometry_plan)
        )
    except geometry_authority.GeometryAuthorityError:
        raise runtime_config.ConfigurationError(
            "prevalidated exact geometry plan failed strict validation"
        ) from None
    if runtime_geometry_plan != validated_expected_geometry_plan:
        raise runtime_config.ConfigurationError(
            "runtime product facts diverge from the prevalidated exact geometry plan"
        )
    runtime_size_bindings = _validate_runtime_size_slide_handoff(
        project,
        runtime_format_plan,
        size_geometry_set,
        slide_geometry_policy_fingerprints,
        product.get("size_variants"),
    )
    _validate_runtime_generator_source_integration(
        source_integration_plan,
        logical_project=source_integration_logical_project,
        runtime_format_plan=runtime_format_plan,
        geometry_set=size_geometry_set,
        expanded_bindings=runtime_size_bindings,
        expected_policy_fingerprints=slide_geometry_policy_fingerprints,
    )
    if source_integration_validation_only:
        try:
            logical_art_path = Path(
                f"{SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID}.png"
            )
            valid_no_render_request = (
                type(art_path) is type(logical_art_path)
                and art_path == logical_art_path
                and type(output_root) is type(RUNTIME_ROOT)
                and output_root == RUNTIME_ROOT
                and type(source_integration_logical_project) is dict
                and expand_project_for_product(
                    source_integration_logical_project,
                    product,
                )
                == project
                and type(selected_ids) is set
                and selected_ids == set(slide_geometry_policy_fingerprints)
                and debug is False
                and type(run_meta) is dict
                and not run_meta
                and type(hmos_check) is dict
                and not hmos_check
                and mode == "preview"
                and approve_baseline is False
                and run_ocr is False
                and finalize_reports is True
            )
        except Exception:
            valid_no_render_request = False
        if not valid_no_render_request:
            raise runtime_config.ConfigurationError(
                "process source integration validation request is invalid"
            )
        runtime_config.enforce_stabilization_execution_lock(
            validate_config_only=True
        )
        return 0
    runtime_config.enforce_stabilization_execution_lock(
        validate_config_only=False
    )
    source_stage_preview_active = (
        source_integration_plan is not None
        and runtime_config.one_local_preview_source_stage_active()
    )
    controlled_stage_1_active = (
        source_integration_plan is not None
        and runtime_config.controlled_stage_1_source_stage_active()
    )
    controlled_stage_5_active = (
        source_integration_plan is not None
        and runtime_config.controlled_stage_5_source_stage_active()
    )
    controlled_stage_15_active = (
        source_integration_plan is not None
        and runtime_config.controlled_stage_15_source_stage_active()
    )
    local_release_candidate_15_active = (
        source_integration_plan is not None
        and runtime_config.local_release_candidate_15_source_stage_active()
    )
    if sum(
        (
            source_stage_preview_active,
            controlled_stage_1_active,
            controlled_stage_5_active,
            controlled_stage_15_active,
            local_release_candidate_15_active,
        )
    ) > 1:
        raise runtime_config.ConfigurationError(
            "multiple source-stage execution capabilities are active"
        )
    source_stage_execution_active = (
        source_stage_preview_active
        or controlled_stage_1_active
        or controlled_stage_5_active
        or controlled_stage_15_active
        or local_release_candidate_15_active
    )
    if source_integration_plan is not None and not source_stage_execution_active:
        raise runtime_config.ConfigurationError(
            "source-stage payload decoding is outside an exact one-shot capability"
        )
    expected_source_stage_ids = (
        set(runtime_config.LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS)
        if local_release_candidate_15_active
        else (
            set(runtime_config.CONTROLLED_STAGE_15_OUTPUT_IDS)
            if controlled_stage_15_active
            else (
                set(runtime_config.CONTROLLED_STAGE_5_OUTPUT_IDS)
                if controlled_stage_5_active
                else (
                    set(runtime_config.CONTROLLED_STAGE_1_OUTPUT_IDS)
                    if controlled_stage_1_active
                    else set(runtime_config.ONE_LOCAL_PREVIEW_OUTPUT_IDS)
                )
            )
        )
    )
    if source_stage_execution_active and (
        type(selected_ids) is not set
        or selected_ids != expected_source_stage_ids
        or source_integration_logical_project is None
    ):
        raise runtime_config.ConfigurationError(
            "one-shot source-stage selection is invalid"
        )
    if media_master_only is not (
        controlled_stage_1_active
        or controlled_stage_5_active
        or controlled_stage_15_active
        or local_release_candidate_15_active
    ):
        raise runtime_config.ConfigurationError(
            "controlled Media Master scope is invalid"
        )
    point_of_use_slides: dict[
        str,
        tuple[
            dict,
            dict,
            slide_asset_runtime.VerifiedSlideAssetHandle,
            slide_asset_runtime.VerifiedSlideAssetHandle | None,
            size_slide_geometry.ExpandedSizeSlideBinding | None,
        ],
    ] = {}
    for slide in project["slides"]:
        output_id = _slide_output_id(slide)
        if not slide.get("enabled", False):
            continue
        size_binding = None
        if slide.get("id") == size_slide_geometry.SIZE_SLIDE_ID:
            try:
                size_binding = size_slide_geometry.binding_for_output(
                    runtime_size_bindings,
                    output_id=output_id,
                    geometry_set=size_geometry_set,
                )
            except size_slide_geometry.SizeSlideGeometryError:
                raise runtime_config.ConfigurationError(
                    "point-of-use size geometry binding failed validation"
                ) from None
        point_of_use_slides[output_id] = (
            *_bind_effective_slide_assets_for_point_of_use(
                slide,
                format_profile={
                    "key": runtime_format_plan.scene_key,
                    "source": "accepted_matrix_binding",
                },
                references=references,
            ),
            size_binding,
        )
    shared_point_of_use = {
        slide_id: point_of_use_slides[slide_id]
        for slide_id in slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS
        if slide_id in point_of_use_slides
    }
    _validate_runtime_shared_slide_handoff(
        shared_point_of_use,
        slide_geometry_policy_fingerprints,
    )
    selected_point_of_use = [
        effective_slide
        for output_id, (effective_slide, *_rest) in point_of_use_slides.items()
        if selected_ids is None or output_id in selected_ids
    ]
    consumes_artwork_pixels = any(
        _slide_consumes_artwork_pixels(slide)
        for slide in selected_point_of_use
    )
    artwork: np.ndarray | None = None
    accent_rgb: np.ndarray | None = None
    if consumes_artwork_pixels:
        if source_stage_execution_active:
            shared_output_ids = sorted(
                set(selected_ids)
                & set(slide_source_routing.SHARED_ARTWORK_CONSUMER_IDS)
            )
            if not shared_output_ids:
                raise runtime_config.ConfigurationError(
                    "one-shot shared source selection is missing"
                )
            try:
                verified_payload = (
                    generator_source_integration.read_verified_shared_artwork_payload(
                        source_integration_plan,
                        output_id=shared_output_ids[0],
                        project=source_integration_logical_project,
                        physical_format_plan=runtime_format_plan,
                        geometry_set=size_geometry_set,
                        expanded_bindings=runtime_size_bindings,
                        geometry_policy_fingerprints=(
                            slide_geometry_policy_fingerprints
                        ),
                    )
                )
                artwork = hero.load_rgb_bytes(verified_payload.content)
            except Exception:
                raise runtime_config.ConfigurationError(
                    "one-shot point-of-use source decode failed"
                ) from None
        else:
            artwork = hero.load_rgb(art_path)
        composition_profile = analyze_artwork_composition(artwork)
        height, width = artwork.shape[:2]
        try:
            raster_geometry.plan_raster_partition(
                runtime_geometry_plan,
                physical_format_plan=runtime_format_plan,
                source_extent_px=(width, height),
            )
        except raster_geometry.RasterGeometryError:
            raise runtime_config.ConfigurationError(
                "source raster cannot represent the accepted exact geometry"
            ) from None
        format_profile = bound_format_profile(
            runtime_format_plan,
            source_aspect_ratio=width / max(1, height),
            detection_cfg=project.get("artwork_format_detection", {}),
        )
        composition_profile["artwork_format"] = format_profile
        composition_profile["source_artwork_format"] = format_profile[
            "source_artwork_format"
        ]
        accent_rgb = hero.extract_artwork_accent(artwork, visual_cfg)
    else:
        format_profile = {
            "key": runtime_format_plan.scene_key,
            "format_code": runtime_format_plan.format_code,
            "orientation": runtime_format_plan.orientation,
            "source": "accepted_matrix_binding",
            "binding_status": runtime_format_plan.status,
            "source_artwork_format": None,
            "source_format_matches_binding": None,
        }
        composition_profile = {
            "status": "SOURCE_PIXELS_NOT_CONSUMED",
            "artwork_format": format_profile,
            "source_artwork_format": None,
        }
    if run_meta.get("brand_verified_manual") or run_meta.get("brand_preflight", {}).get("status") == "PASS":
        product["brand_safe_verified"] = True
    safe_artwork_id = runtime_config.safe_filename_component(
        art_path.stem, "artwork id"
    )
    art_output = output_root / safe_artwork_id
    art_output.mkdir(parents=True, exist_ok=True)
    masters_dir = art_output / "masters"
    masters_dir.mkdir(parents=True, exist_ok=True)
    rendered = 0
    composition_results: dict[str, dict] = {}

    for slide in project["slides"]:
        slide_id = _slide_output_id(slide)
        if not slide.get("enabled", False):
            continue
        if selected_ids is not None and slide_id not in selected_ids:
            continue

        (
            effective_slide,
            format_selection,
            template_handle,
            lighting_handle,
            size_geometry_binding,
        ) = point_of_use_slides[slide_id]
        slide_accent_rgb = _slide_artwork_accent(effective_slide, accent_rgb)
        scene_effective, scene_selection = choose_scene_variant(
            effective_slide,
            composition_profile,
        )
        if scene_effective != effective_slide:
            raise runtime_config.ConfigurationError(
                "artwork-selected template variants are blocked by asset preflight"
            )
        scene_selection["format_selection"] = format_selection
        data_readiness = slide_data_readiness(effective_slide, product, project)
        local_visual_candidate_readiness = None
        if local_release_candidate_15_active:
            local_visual_candidate_readiness = (
                local_release_candidate_visual_data_readiness(
                    data_readiness,
                    output_id=slide_id,
                )
            )
            if local_visual_candidate_readiness.get("status") != "PASS":
                raise runtime_config.ConfigurationError(
                    "local Release Candidate visual data gate blocked"
                )
        template = load_rgb_cached(template_handle)
        lighting_template = (
            template.copy()
            if lighting_handle is None
            else load_rgb_cached(lighting_handle)
        )
        output_path = art_output / _slide_filename(slide, "jpg")
        master_path = masters_dir / _slide_filename(slide, "png")
        crop_analysis = {"status": "NOT_APPLICABLE", "crops": []}
        mobile_feature_source: np.ndarray | None = None

        if effective_slide["renderer"] == "hero_uv":
            if source_stage_execution_active:
                raise runtime_config.ConfigurationError(
                    "one-shot source-stage path reopen is forbidden"
                )
            if artwork is None or accent_rgb is None:
                raise runtime_config.ConfigurationError(
                    "shared Artwork pixels are unavailable for selected slide"
                )
            hero_visual_cfg = dict(visual_cfg)
            hero_visual_cfg.update(effective_slide.get("visual_config", {}))
            hero_visual_cfg = calibrate_hero_edge_lighting(
                hero_visual_cfg,
                resolve_format_edge_profile(visual_cfg, format_profile.get("key", "vertical")),
            )
            hero.process_one(
                template,
                art_path,
                master_path,
                hero_visual_cfg,
                debug,
                RUNTIME_ROOT / "debug",
            )
            result = hero.load_rgb(master_path)
            result = apply_product_text_overlays(result, effective_slide, product)
            if (
                effective_slide.get("feature_overlays")
                and _mobile_reflow_profile(project, effective_slide)
                .get("feature_layout", {})
                .get("enabled")
                is True
            ):
                mobile_feature_source = result.copy()
            result = apply_hero_feature_overlays(result, effective_slide, product)
        elif effective_slide["renderer"] in {"artwork_quads", "artwork_crops"}:
            if artwork is None or accent_rgb is None:
                raise runtime_config.ConfigurationError(
                    "shared Artwork pixels are unavailable for selected slide"
                )
            ensure_layer_assets(effective_slide, template)
            result, crop_analysis = render_flat_slide(
                template,
                lighting_template,
                artwork,
                accent_rgb,
                effective_slide,
                visual_cfg,
                composition_profile,
            )
            result = apply_product_text_overlays(result, effective_slide, product)
            if effective_slide.get("feature_overlays"):
                if (
                    _mobile_reflow_profile(project, effective_slide)
                    .get("feature_layout", {})
                    .get("enabled")
                    is True
                ):
                    mobile_feature_source = result.copy()
                result = apply_hero_feature_overlays(
                    result,
                    effective_slide,
                    product,
                )
        elif effective_slide["renderer"] == "support_hmos":
            result = render_support_hmos(template)
        elif effective_slide["renderer"] == "sizes_hmos":
            if size_geometry_binding is None:
                raise runtime_config.ConfigurationError(
                    "size slide point-of-use geometry binding is missing"
                )
            result = render_sizes_hmos(
                template,
                product,
                effective_slide,
                size_geometry_binding,
                size_geometry_set,
            )
        elif effective_slide["renderer"] == "verified_fact_guard":
            result = render_verified_fact_guard(template, effective_slide, product)
        elif effective_slide["renderer"] == "static":
            result = apply_product_text_overlays(template, effective_slide, product)
        else:
            raise ValueError(f"Unknown renderer: {effective_slide['renderer']}")
        result = adapt_glass_card_contrast(
            result,
            effective_slide,
            slide_accent_rgb,
        )
        if mobile_feature_source is not None:
            mobile_feature_source = adapt_glass_card_contrast(
                mobile_feature_source,
                effective_slide,
                slide_accent_rgb,
            )
        result = resize_production(result, project)
        if mobile_feature_source is not None:
            mobile_feature_source = resize_production(
                mobile_feature_source,
                project,
            )
        semantic_base, clean_plate_qa = build_semantic_clean_plate(result, effective_slide, project)
        mobile_semantic_base = semantic_base
        if mobile_feature_source is not None:
            mobile_semantic_base, _mobile_clean_plate_qa = build_semantic_clean_plate(
                mobile_feature_source,
                effective_slide,
                project,
            )
        result, desktop_semantic_qa = apply_desktop_semantic_text_layers(
            semantic_base,
            effective_slide,
            product,
            project,
            accent_rgb=slide_accent_rgb,
        )
        if local_release_candidate_15_active:
            requires_watermark = False
        else:
            requires_watermark = (
                mode == "preview" or data_readiness.get("status") != "PASS"
            )
        if requires_watermark:
            result = apply_preview_watermark(result)
        save_srgb_rgb(master_path, result)
        mobile_exports: list[dict] = []
        if not media_master_only:
            save_srgb_rgb(
                output_path,
                result,
                quality=int(visual_cfg.get("jpeg_quality", 96)),
            )
            mobile_exports = create_mobile_exports(
                mobile_semantic_base,
                art_output,
                output_path.name,
                project,
                effective_slide,
                product,
                preview_watermark=requires_watermark,
                accent_rgb=slide_accent_rgb,
            )
        composition_status = "WARN" if crop_analysis.get("status") == "WARN" else "PASS"
        composition_results[output_path.name] = {
            "status": composition_status,
            "scene_selection": scene_selection,
            "crop_analysis": crop_analysis,
            "mobile_composition": {
                str(item["width"]): item.get("native_composition", {})
                for item in mobile_exports
            },
            "data_readiness": data_readiness,
            "local_visual_candidate_readiness": local_visual_candidate_readiness,
            "semantic_text": {
                "clean_plate": clean_plate_qa,
                "desktop": desktop_semantic_qa,
                "optical_balance": desktop_semantic_qa.get("optical_balance", {}),
            },
        }
        printed_output = master_path.name if media_master_only else output_path.name
        print(f"Ready: {art_path.name} -> {printed_output}")
        rendered += 1

    if debug and accent_rgb is not None:
        swatch = np.full((120, 360, 3), accent_rgb, dtype=np.uint8)
        hero.save_rgb(art_output / "_palette_swatch.png", swatch)
    if finalize_reports and not media_master_only:
        report_slides = [
            slide
            for slide in project["slides"]
            if slide.get("enabled", False)
            and (selected_ids is None or _slide_output_id(slide) in selected_ids)
        ]
        create_contact_sheet_and_report(
            art_output,
            report_slides,
            art_path.name,
            product,
            run_meta,
            hmos_check,
            mode,
            approve_baseline,
            run_ocr,
            composition_profile,
            composition_results,
            project,
            visual_cfg,
        )
    return rendered


FAST_CACHE_NAME = "fast_bulk_cache.json"
FAST_REPORT_NAME = "FAST_BULK_REPORT.json"
FAST_PENDING_NAME = "FAST_BULK_PENDING_FULL_QA.json"
BATCH_PREFLIGHT_JSON = "BATCH_PREFLIGHT_REPORT.json"
BATCH_PREFLIGHT_HTML = "BATCH_PREFLIGHT_REPORT.html"
SIZE_SOURCE_REPORT_NAME = "SIZE_VARIANT_SOURCE_REPORT.json"


def _add_input_issue(entry: dict, severity: str, code: str, message: str) -> None:
    issues = entry.setdefault("issues", [])
    if not any(item.get("code") == code and item.get("message") == message for item in issues):
        issues.append({"severity": severity, "code": code, "message": message})


def _finalize_input_status(entry: dict) -> None:
    severities = {str(item.get("severity", "INFO")) for item in entry.get("issues", [])}
    if "BLOCK" in severities:
        entry["status"] = "BLOCKED"
    elif "WARN" in severities:
        entry["status"] = "WARNING"
    else:
        entry["status"] = "READY"


def _perceptual_input_hash(image: Image.Image) -> str:
    sample = ImageOps.exif_transpose(image).convert("L").resize((17, 16), Image.Resampling.LANCZOS)
    pixels = np.asarray(sample, dtype=np.int16)
    bits = (pixels[:, 1:] >= pixels[:, :-1]).reshape(-1)
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return f"{value:064x}"


def _inspect_artwork_input(
    path: Path,
    expected_ratio: float,
    ratio_tolerance: float,
    minimum_width: int,
    minimum_height: int,
) -> dict:
    entry = {
        "name": path.name,
        "path": str(path),
        "artwork_id": path.stem,
        "extension": path.suffix.lower(),
        "supported": True,
        "file_size_bytes": path.stat().st_size if path.is_file() else 0,
        "issues": [],
    }
    if entry["file_size_bytes"] <= 0:
        _add_input_issue(entry, "BLOCK", "empty_file", "Файл пустой.")
        _finalize_input_status(entry)
        return entry
    try:
        entry["sha256"] = file_sha256(path)
        with Image.open(path) as source:
            source.verify()
        with Image.open(path) as source:
            source.load()
            width, height = source.size
            entry.update(
                {
                    "format": str(source.format or "UNKNOWN"),
                    "mode": source.mode,
                    "width": int(width),
                    "height": int(height),
                    "aspect_ratio": round(width / max(1, height), 5),
                    "icc_profile": bool(source.info.get("icc_profile")),
                    "color_interpretation": "embedded_profile" if source.info.get("icc_profile") else "assumed_srgb",
                    "exif_orientation": source.getexif().get(274),
                    "perceptual_hash": _perceptual_input_hash(source),
                }
            )
            entry["source_artwork_format"] = classify_artwork_format_ratio(
                width / max(1, height)
            )["key"]
            has_transparency = False
            if "A" in source.getbands():
                alpha = source.getchannel("A")
                has_transparency = alpha.getextrema()[0] < 255
            elif source.mode == "P" and "transparency" in source.info:
                has_transparency = True
            entry["has_transparency"] = has_transparency
    except Exception as exc:
        entry["read_error"] = f"{type(exc).__name__}: {exc}"
        _add_input_issue(entry, "BLOCK", "unreadable_image", "Изображение повреждено или не читается.")
        _finalize_input_status(entry)
        return entry

    width = int(entry.get("width", 0))
    height = int(entry.get("height", 0))
    if width <= 0 or height <= 0:
        _add_input_issue(entry, "BLOCK", "invalid_dimensions", "Некорректные размеры изображения.")
    if width < minimum_width or height < minimum_height:
        _add_input_issue(
            entry,
            "WARN",
            "low_resolution",
            f"Разрешение ниже рекомендуемого {minimum_width}×{minimum_height} px.",
        )
    aspect_ratio = float(entry.get("aspect_ratio", 0.0))
    if aspect_ratio < 0.45 or aspect_ratio > 2.20:
        _add_input_issue(
            entry,
            "WARN",
            "extreme_aspect_ratio",
            "Пропорция выходит за проверенный диапазон 0.45–2.20; проверьте композицию вручную.",
        )
    if entry.get("exif_orientation") not in (None, 1):
        _add_input_issue(
            entry,
            "BLOCK",
            "exif_orientation",
            "Файл использует EXIF-поворот; сохраните изображение в фактической ориентации.",
        )
    if entry.get("has_transparency"):
        _add_input_issue(
            entry,
            "BLOCK",
            "transparent_pixels",
            "В изображении есть прозрачные пиксели; перед генерацией нужен непрозрачный фон.",
        )
    if str(entry.get("mode", "")).upper() not in {"RGB", "RGBA", "L", "LA", "P"}:
        _add_input_issue(
            entry,
            "WARN",
            "unusual_color_mode",
            f"Цветовой режим {entry.get('mode')} будет преобразован в RGB.",
        )
    if not re.fullmatch(r"\d+", path.stem):
        _add_input_issue(entry, "WARN", "non_numeric_id", "Имя файла не является числовым ID картины.")

    expected_formats = {
        ".jpg": {"JPEG"},
        ".jpeg": {"JPEG"},
        ".png": {"PNG"},
        ".webp": {"WEBP"},
    }
    if str(entry.get("format", "")).upper() not in expected_formats.get(path.suffix.lower(), set()):
        _add_input_issue(
            entry,
            "WARN",
            "extension_format_mismatch",
            "Расширение файла не соответствует фактическому формату изображения.",
        )
    _finalize_input_status(entry)
    return entry


def _existing_output_size_estimate(output_root: Path) -> int:
    samples = []
    if output_root.is_dir():
        for directory in output_root.iterdir():
            if not directory.is_dir() or not (directory / "masters").is_dir():
                continue
            size = sum(
                path.stat().st_size
                for path in directory.rglob("*")
                if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png"}
            )
            if size > 0:
                samples.append(size)
            if len(samples) >= 50:
                break
    return int(statistics.median(samples)) if samples else 24 * 1024 * 1024


def _historical_seconds_per_artwork(output_root: Path, slides_per_artwork: int) -> tuple[float, str]:
    path = output_root / FAST_REPORT_NAME
    if path.is_file():
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            rendered_slides = int(report.get("slides_rendered", 0))
            duration = float(report.get("duration_seconds", 0.0))
            if rendered_slides > 0 and duration > 0:
                normalized = duration / rendered_slides * max(1, slides_per_artwork)
                return max(1.0, normalized), "latest_fast_bulk_normalized_to_full_set"
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass
    return 40.0, "safe_default"


def _human_duration(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours} ч {minutes} мин"
    if minutes:
        return f"{minutes} мин {secs} сек"
    return f"{secs} сек"


def _write_batch_preflight_html(path: Path, report: dict) -> None:
    status_labels = {"READY": "Готово", "WARNING": "Предупреждение", "BLOCKED": "Заблокировано"}
    rows = []
    for item in report.get("files", []):
        messages = "<br>".join(escape(str(issue.get("message", ""))) for issue in item.get("issues", [])) or "—"
        dimensions = (
            f"{int(item.get('width', 0))}×{int(item.get('height', 0))}"
            if item.get("width") and item.get("height")
            else "—"
        )
        status = str(item.get("status", "BLOCKED"))
        rows.append(
            f"<tr><td><b>{escape(str(item.get('name', '')))}</b></td>"
            f"<td>{dimensions}</td><td>{escape(str(item.get('artwork_format', '—')))}</td>"
            f"<td>{escape(str(item.get('mode', '—')))}</td>"
            f"<td><span class='badge {status.lower()}'>{status_labels.get(status, status)}</span></td>"
            f"<td>{messages}</td></tr>"
        )
    summary = report.get("summary", {})
    estimate = report.get("estimate", {})
    html = f"""<!doctype html><html lang='ru'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>HOLSTORY · Проверка партии</title><style>
body{{margin:0;background:#f3efe9;color:#3e3934;font-family:Segoe UI,Arial,sans-serif}}main{{max-width:1180px;margin:auto;padding:28px}}
h1{{font-family:Georgia,serif;font-weight:500;margin:0 0 8px}}.meta{{color:#786f66;margin-bottom:20px}}.cards{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:18px 0}}
.card{{min-width:0;background:#fffdfa;border:1px solid #dfd5c7;border-radius:14px;padding:14px;overflow-wrap:anywhere}}.number{{font-size:27px;font-family:Georgia,serif}}table{{width:100%;table-layout:fixed;border-collapse:collapse;background:#fffdfa;border-radius:14px;overflow:hidden}}
th,td{{padding:11px;border-bottom:1px solid #eee5da;text-align:left;vertical-align:top;overflow-wrap:anywhere}}th{{background:#e9dfd1}}th:nth-child(1){{width:18%}}th:nth-child(2){{width:12%}}th:nth-child(3){{width:10%}}th:nth-child(4){{width:14%}}.badge{{display:inline-block;border-radius:999px;padding:4px 9px;font-size:12px}}
.ready{{background:#dcebdd;color:#315d37}}.warning{{background:#f6e7bd;color:#72530c}}.blocked{{background:#f2d4d0;color:#7c2921}}
@media(max-width:760px){{main{{padding:14px}}.cards{{grid-template-columns:1fr 1fr}}table{{font-size:12px}}th,td{{padding:7px}}}}
</style></head><body><main><h1>Проверка партии HOLSTORY</h1><div class='meta'>Версия {escape(str(report.get('generator_version', '')))} · {escape(str(report.get('generated_at', '')))}</div>
<div class='cards'><div class='card'><div class='number'>{int(summary.get('ready', 0))}</div>готово</div><div class='card'><div class='number'>{int(summary.get('warnings', 0))}</div>с предупреждениями</div>
<div class='card'><div class='number'>{int(summary.get('blocked', 0))}</div>заблокировано</div><div class='card'><div class='number'>{escape(str(estimate.get('cold_render_time_human', '—')))}</div>оценка времени</div></div>
<p><b>Оценка места:</b> {float(estimate.get('required_gb', 0.0)):.2f} ГБ · <b>Свободно:</b> {float(estimate.get('free_disk_gb', 0.0)):.2f} ГБ. Заблокированные файлы пропускаются; готовые продолжают обработку.</p>
<table><thead><tr><th>Файл</th><th>Размер</th><th>Формат</th><th>Цвет</th><th>Статус</th><th>Проверка</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</main></body></html>"""
    path.write_text(html, encoding="utf-8")


def run_batch_preflight(
    input_dir: Path,
    candidate_files: list[Path],
    output_root: Path,
    project: dict,
    visual_cfg: dict,
    physical_format_plans: dict[str, data_authority.PhysicalFormatPlan],
    *,
    write_reports: bool = True,
) -> dict:
    expected_ratio = float(visual_cfg.get("expected_input_ratio", 0.8))
    ratio_tolerance = float(visual_cfg.get("ratio_warning_tolerance", 0.02))
    minimum_source = project.get("recommended_minimum_source_dimensions", [900, 900])
    minimum_width, minimum_height = [int(value) for value in minimum_source]
    entries = [
        _inspect_artwork_input(path, expected_ratio, ratio_tolerance, minimum_width, minimum_height)
        for path in candidate_files
    ]
    for entry in entries:
        if not entry.get("supported") or not entry.get("aspect_ratio"):
            continue
        plan = physical_format_plans.get(str(entry.get("artwork_id", "")))
        if plan is None:
            _add_input_issue(
                entry,
                "BLOCK",
                "physical_format_binding_missing",
                "No accepted physical-format binding is available for this artwork.",
            )
            _finalize_input_status(entry)
            continue
        format_profile = bound_format_profile(
            plan,
            source_aspect_ratio=float(entry["aspect_ratio"]),
            detection_cfg=project.get("artwork_format_detection", {}),
        )
        source_profile = format_profile["source_artwork_format"]
        entry["source_artwork_format"] = source_profile["key"]
        entry["source_artwork_format_source"] = source_profile["source"]
        entry["source_format_matches_binding"] = format_profile[
            "source_format_matches_binding"
        ]
        entry["artwork_format"] = format_profile["key"]
        entry["artwork_format_source"] = format_profile["source"]

    known_unsupported = {".bmp", ".tif", ".tiff", ".gif", ".heic", ".heif", ".avif"}
    selected_names = {path.name.casefold() for path in candidate_files}
    for path in sorted(input_dir.iterdir()):
        if not path.is_file() or path.name.casefold() in selected_names or path.suffix.lower() not in known_unsupported:
            continue
        entry = {
            "name": path.name,
            "path": str(path),
            "artwork_id": path.stem,
            "extension": path.suffix.lower(),
            "supported": False,
            "file_size_bytes": path.stat().st_size,
            "issues": [],
        }
        _add_input_issue(entry, "BLOCK", "unsupported_extension", "Формат файла не поддерживается генератором.")
        _finalize_input_status(entry)
        entries.append(entry)

    stems: dict[str, list[dict]] = {}
    for entry in entries:
        if entry.get("supported"):
            stems.setdefault(str(entry.get("artwork_id", "")).casefold(), []).append(entry)
    for artwork_id, group in stems.items():
        if artwork_id and len(group) > 1:
            names = ", ".join(sorted(str(item.get("name", "")) for item in group))
            for entry in group:
                _add_input_issue(entry, "BLOCK", "duplicate_artwork_id", f"Одинаковый ID у файлов: {names}.")

    hashes: dict[str, list[dict]] = {}
    for entry in entries:
        if entry.get("sha256"):
            hashes.setdefault(str(entry["sha256"]), []).append(entry)
    for group in hashes.values():
        if len(group) > 1:
            names = ", ".join(sorted(str(item.get("name", "")) for item in group))
            for entry in group:
                _add_input_issue(entry, "WARN", "exact_content_duplicate", f"Идентичное изображение: {names}.")

    comparable = [entry for entry in entries if entry.get("perceptual_hash") and entry.get("sha256")]
    for index, first in enumerate(comparable):
        for second in comparable[index + 1 :]:
            if first.get("sha256") == second.get("sha256"):
                continue
            if abs(float(first.get("aspect_ratio", 0.0)) - float(second.get("aspect_ratio", 0.0))) > 0.01:
                continue
            distance = (int(str(first["perceptual_hash"]), 16) ^ int(str(second["perceptual_hash"]), 16)).bit_count()
            if distance <= 4:
                _add_input_issue(
                    first,
                    "WARN",
                    "visual_duplicate",
                    f"Визуально совпадает с {second.get('name')} (расстояние {distance}).",
                )
                _add_input_issue(
                    second,
                    "WARN",
                    "visual_duplicate",
                    f"Визуально совпадает с {first.get('name')} (расстояние {distance}).",
                )

    for entry in entries:
        _finalize_input_status(entry)
    ready_entries = [entry for entry in entries if entry.get("supported") and entry.get("status") != "BLOCKED"]
    blocked_entries = [entry for entry in entries if entry.get("status") == "BLOCKED"]
    warning_entries = [entry for entry in entries if entry.get("status") == "WARNING"]
    bytes_per_artwork = _existing_output_size_estimate(output_root)
    required_bytes = bytes_per_artwork * len(ready_entries)
    disk = shutil.disk_usage(output_root)
    disk_ok = disk.free >= required_bytes + 512 * 1024 * 1024
    slides_per_artwork = len(_fast_slide_ids(project, None))
    seconds_per_artwork, time_basis = _historical_seconds_per_artwork(output_root, slides_per_artwork)
    estimated_seconds = seconds_per_artwork * len(ready_entries)
    status = "READY"
    if not ready_entries or not disk_ok:
        status = "BLOCKED"
    elif blocked_entries or warning_entries:
        status = "PARTIAL"
    report = {
        "project": project.get("project_name", "HOLSTORY"),
        "generator_version": GENERATOR_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "status": status,
        "can_render": bool(ready_entries) and disk_ok,
        "requirements": {
            "supported_extensions": list(visual_cfg.get("extensions", [])),
            "expected_aspect_ratio": expected_ratio,
            "aspect_ratio_warning_tolerance": ratio_tolerance,
            "recommended_minimum_dimensions": [minimum_width, minimum_height],
            "transparent_pixels_allowed": False,
            "exif_orientation_allowed": [None, 1],
        },
        "summary": {
            "scanned": len(entries),
            "ready": sum(1 for entry in entries if entry.get("status") == "READY"),
            "warnings": len(warning_entries),
            "blocked": len(blocked_entries),
            "renderable": len(ready_entries),
        },
        "estimate": {
            "basis": "cold_render_all_renderable_artworks",
            "time_basis": time_basis,
            "seconds_per_artwork": round(seconds_per_artwork, 2),
            "cold_render_seconds": round(estimated_seconds, 1),
            "cold_render_time_human": _human_duration(estimated_seconds),
            "bytes_per_artwork": bytes_per_artwork,
            "required_bytes": required_bytes,
            "required_gb": round(required_bytes / (1024**3), 3),
            "free_disk_bytes": disk.free,
            "free_disk_gb": round(disk.free / (1024**3), 3),
            "disk_space_ok": disk_ok,
        },
        "ready_files": [entry["name"] for entry in ready_entries],
        "blocked_files": [entry["name"] for entry in blocked_entries],
        "files": entries,
        "json_path": str(output_root / BATCH_PREFLIGHT_JSON),
        "html_path": str(output_root / BATCH_PREFLIGHT_HTML),
    }
    if write_reports:
        _write_json_atomic(output_root / BATCH_PREFLIGHT_JSON, report)
        _write_batch_preflight_html(output_root / BATCH_PREFLIGHT_HTML, report)
    return report


def _windows_memory_snapshot_gb() -> dict[str, float | None]:
    """Return a conservative Windows memory snapshot without extra dependencies."""
    if os.name != "nt":
        return {"total_gb": None, "available_gb": None}

    class MemoryStatusEx(ctypes.Structure):
        _fields_ = [
            ("length", ctypes.c_ulong),
            ("memory_load", ctypes.c_ulong),
            ("total_physical", ctypes.c_ulonglong),
            ("available_physical", ctypes.c_ulonglong),
            ("total_page_file", ctypes.c_ulonglong),
            ("available_page_file", ctypes.c_ulonglong),
            ("total_virtual", ctypes.c_ulonglong),
            ("available_virtual", ctypes.c_ulonglong),
            ("available_extended_virtual", ctypes.c_ulonglong),
        ]

    status = MemoryStatusEx()
    status.length = ctypes.sizeof(MemoryStatusEx)
    try:
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return {"total_gb": None, "available_gb": None}
    except (AttributeError, OSError):
        return {"total_gb": None, "available_gb": None}
    gibibyte = 1024**3
    return {
        "total_gb": round(status.total_physical / gibibyte, 2),
        "available_gb": round(status.available_physical / gibibyte, 2),
    }


def _smart_parallel_workers(job_count: int, requested: int = 0) -> tuple[int, dict]:
    cpu_count = max(1, os.cpu_count() or 1)
    memory = _windows_memory_snapshot_gb()
    total_gb = memory.get("total_gb")
    available_gb = memory.get("available_gb")
    maximum = min(2, max(1, job_count), cpu_count)
    reason = "two_worker_safe_default"

    if requested > 0:
        workers = min(maximum, requested)
        reason = "explicit_limit"
    elif maximum < 2:
        workers = 1
        reason = "single_job_or_cpu"
    elif (total_gb is not None and total_gb < 7.0) or (available_gb is not None and available_gb < 1.5):
        workers = 1
        reason = "memory_safety_throttle"
    else:
        workers = 2

    return workers, {
        "mode": "SMART_PARALLEL" if workers > 1 else "SAFE_SEQUENTIAL",
        "workers": workers,
        "requested_workers": requested or "auto",
        "worker_cap": 2,
        "logical_processors": cpu_count,
        "memory": memory,
        "selection_reason": reason,
    }


def _init_fast_worker(context: dict) -> None:
    global _FAST_WORKER_CONTEXT, RUNTIME_ROOT
    _FAST_WORKER_CONTEXT = context
    RUNTIME_ROOT = Path(context["runtime_root"]).resolve()
    _IMAGE_CACHE.clear()


def _fast_render_worker(job: dict) -> dict:
    """Render one artwork in isolation; the parent remains the only cache writer."""
    started = time.perf_counter()
    artwork_name = str(job["artwork_name"])
    render_ids = {str(slide_id).zfill(2) for slide_id in job["render_ids"]}
    context = _FAST_WORKER_CONTEXT
    try:
        rendered = process_artwork(
            Path(job["art_path"]),
            Path(context["output_root"]),
            Path(context["references"]),
            job.get("project", context["project"]),
            context["visual_cfg"],
            render_ids,
            bool(context["debug"]),
            job["product"],
            job["physical_format_plan"],
            job["exact_geometry_plan"],
            job["size_geometry_set"],
            job["slide_geometry_policy_fingerprints"],
            context["run_meta"],
            job["hmos_check"],
            str(context["mode"]),
            False,
            False,
            finalize_reports=False,
        )
        if rendered != len(render_ids):
            raise RuntimeError(f"Rendered {rendered} of {len(render_ids)} requested slides")
        return {
            "ok": True,
            "artwork": artwork_name,
            "artwork_id": str(job["artwork_id"]),
            "rendered": rendered,
            "render_ids": sorted(render_ids),
            "duration_seconds": round(time.perf_counter() - started, 3),
            "worker_pid": os.getpid(),
        }
    except Exception as exc:  # Keep the remaining artwork jobs alive.
        return {
            "ok": False,
            "artwork": artwork_name,
            "artwork_id": str(job["artwork_id"]),
            "rendered": 0,
            "render_ids": sorted(render_ids),
            "duration_seconds": round(time.perf_counter() - started, 3),
            "worker_pid": os.getpid(),
            "error": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc(limit=12),
        }


def _load_fast_cache() -> dict:
    path = RUNTIME_ROOT / FAST_CACHE_NAME
    if not path.is_file():
        return {"version": 1, "dependencies": {}, "artworks": {}}
    try:
        cache = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": 1, "dependencies": {}, "artworks": {}}
    cache.setdefault("version", 1)
    cache.setdefault("dependencies", {})
    cache.setdefault("artworks", {})
    return cache


def _write_json_atomic(path: Path, payload: dict) -> None:
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def write_size_variant_source_report(
    output_root: Path,
    adapter: dict,
    products_by_artwork: dict[str, dict],
    artwork_files: list[Path],
    *,
    write_report: bool = True,
) -> dict:
    selected_ids = [path.stem for path in artwork_files]
    selected_row_counts: dict[str, int] = {}
    artwork_reports: dict[str, dict] = {}
    for artwork_id in selected_ids:
        product = products_by_artwork.get(artwork_id, {})
        variants = list(product.get("size_variants", []))
        conflicts = list(product.get("size_data_conflicts", []))
        for variant in variants:
            for source_record in variant.get("source_records", []):
                source_id = str(source_record.get("source_id", "unknown"))
                selected_row_counts[source_id] = selected_row_counts.get(source_id, 0) + 1
        artwork_reports[artwork_id] = {
            "status": "BLOCKED_CONFLICT" if conflicts else "PASS",
            "variant_count": len(variants),
            "published_count": sum(item.get("lifecycle") == "published" for item in variants),
            "future_count": sum(item.get("lifecycle") == "future" for item in variants),
            "sizes": [
                {
                    "size": item.get("size"),
                    "seller_article": item.get("seller_article"),
                    "wb_article": item.get("wb_article"),
                    "barcode": item.get("barcode"),
                    "lifecycle": item.get("lifecycle"),
                    "release_allowed": bool(item.get("release_allowed")),
                    "source_records": list(item.get("source_records", [])),
                }
                for item in variants
            ],
            "conflicts": conflicts,
        }
    sources = []
    for item in adapter.get("sources", []):
        source = copy.deepcopy(item)
        source["selected_artwork_rows"] = selected_row_counts.get(str(source.get("id")), 0)
        sources.append(source)
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generator_version": GENERATOR_VERSION,
        "status": "BLOCKED" if adapter.get("global_errors") else "PARTIAL_CONFLICTS" if any(item["conflicts"] for item in artwork_reports.values()) else "PASS",
        "summary": {
            "selected_artworks": len(selected_ids),
            "artworks_with_variants": sum(bool(item["variant_count"]) for item in artwork_reports.values()),
            "blocked_artworks": sum(bool(item["conflicts"]) for item in artwork_reports.values()),
            "total_variants": sum(item["variant_count"] for item in artwork_reports.values()),
            "published_variants": sum(item["published_count"] for item in artwork_reports.values()),
            "future_variants": sum(item["future_count"] for item in artwork_reports.values()),
        },
        "sources": sources,
        "global_errors": list(adapter.get("global_errors", [])),
        "artworks": artwork_reports,
    }
    if write_report:
        _write_json_atomic(output_root / SIZE_SOURCE_REPORT_NAME, report)
    return report


def _cached_dependency_sha256(path: Path, cache: dict) -> str:
    resolved = path.resolve()
    stat = resolved.stat()
    key = str(resolved)
    dependencies = cache.setdefault("dependencies", {})
    previous = dependencies.get(key, {})
    if previous.get("size") == stat.st_size and previous.get("mtime_ns") == stat.st_mtime_ns:
        digest = str(previous.get("sha256", ""))
        if digest:
            return digest
    digest = file_sha256(resolved)
    dependencies[key] = {
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
        "sha256": digest,
    }
    return digest


def _fast_slide_ids(project: dict, selected: set[str] | None) -> list[str]:
    return [
        _slide_output_id(slide)
        for slide in project.get("slides", [])
        if slide.get("enabled", False) and _slide_selected(slide, selected)
    ]


def _fast_slide_definition(project: dict, slide_id: str) -> dict:
    for slide in project.get("slides", []):
        if _slide_output_id(slide) == str(slide_id).zfill(2):
            return slide
    raise ValueError(f"Unknown slide ID: {slide_id}")


def _fast_slide_dependencies(slide: dict, references: Path) -> list[Path]:
    paths = []
    definitions = [slide]
    definitions.extend(
        variant
        for variant in slide.get("format_variants", {}).values()
        if isinstance(variant, dict)
    )
    for definition in definitions:
        template = definition.get("template")
        if template:
            if definition.get("template_scope") == "local":
                paths.append(
                    runtime_config.resolve_contained_child(
                        ROOT, str(template), "slide.template"
                    )
                )
            else:
                paths.append(
                    runtime_config.resolve_contained_child(
                        references, str(template), "slide.approved_template"
                    )
                )
        lighting = definition.get("lighting_template")
        if lighting:
            if definition.get("lighting_template_scope") == "local":
                paths.append(
                    runtime_config.resolve_contained_child(
                        ROOT, str(lighting), "slide.lighting_template"
                    )
                )
            else:
                paths.append(
                    runtime_config.resolve_contained_child(
                        references,
                        str(lighting),
                        "slide.approved_lighting_template",
                    )
                )
    return list(dict.fromkeys(paths))


def _fast_expected_outputs(output_root: Path, artwork_id: str, slide: dict, project: dict) -> list[Path]:
    filename = _slide_filename(slide, "jpg")
    safe_artwork_id = runtime_config.safe_filename_component(artwork_id, "artwork id")
    art_output = output_root / safe_artwork_id
    paths = [
        art_output / filename,
        art_output / "masters" / _slide_filename(slide, "png"),
    ]
    for width in project.get("mobile_export", {}).get("widths", [320, 375, 430]):
        paths.append(art_output / "mobile" / f"{int(width)}px" / filename)
    return paths


def _cleanup_obsolete_size_outputs(
    output_root: Path,
    artwork_id: str,
    expanded_project: dict,
    selected: set[str] | None,
    cached_slides: dict | None = None,
) -> None:
    size_slides = [slide for slide in expanded_project.get("slides", []) if slide.get("renderer") == "sizes_hmos"]
    if not size_slides or not any(_slide_selected(slide, selected) for slide in size_slides):
        return
    expected_ids = {_slide_output_id(slide) for slide in size_slides}
    expected_names = {_slide_filename(slide, "jpg") for slide in size_slides}
    safe_artwork_id = runtime_config.safe_filename_component(artwork_id, "artwork id")
    art_output = (output_root / safe_artwork_id).resolve()
    if art_output.is_dir() and art_output.parent == output_root.resolve():
        directories = [art_output, art_output / "masters"]
        directories.extend((art_output / "mobile").glob("*px"))
        for directory in directories:
            if not directory.is_dir():
                continue
            for path in directory.iterdir():
                if not path.is_file() or not (path.name.startswith("06_") or path.name.startswith("06-")):
                    continue
                comparable = path.name if path.suffix.lower() == ".jpg" else f"{path.stem}.jpg"
                if comparable not in expected_names:
                    path.unlink(missing_ok=True)
    if cached_slides is not None:
        for slide_id in list(cached_slides):
            if (slide_id == "06" or slide_id.startswith("06-")) and slide_id not in expected_ids:
                cached_slides.pop(slide_id, None)


def _fast_slide_fingerprint(
    art_path: Path,
    slide: dict,
    product: dict,
    exact_geometry_plan: geometry_authority.ExactGeometryPlan,
    slide_geometry_policy_fingerprint: object,
    hmos_check: dict,
    project: dict,
    run_meta: dict,
    references: Path,
    cache: dict,
    artwork_sha256: str | None,
) -> str:
    if (
        type(slide_geometry_policy_fingerprint) is not str
        or len(slide_geometry_policy_fingerprint) != 64
        or slide_geometry_policy_fingerprint
        != slide_geometry_policy_fingerprint.casefold()
        or any(
            character not in "0123456789abcdef"
            for character in slide_geometry_policy_fingerprint
        )
    ):
        raise runtime_config.ConfigurationError(
            "slide geometry policy fingerprint failed validation"
        )
    dependency_hashes = []
    for path in _fast_slide_dependencies(slide, references):
        if not path.is_file():
            raise FileNotFoundError(f"Fast Bulk dependency not found: {path}")
        dependency_hashes.append({"path": str(path.resolve()), "sha256": _cached_dependency_sha256(path, cache)})
    fingerprint_product = copy.deepcopy(product)
    consumes_artwork_pixels = _slide_consumes_artwork_pixels(slide)
    if consumes_artwork_pixels and (
        type(artwork_sha256) is not str
        or len(artwork_sha256) != 64
        or artwork_sha256 != artwork_sha256.casefold()
        or any(character not in "0123456789abcdef" for character in artwork_sha256)
    ):
        raise runtime_config.ConfigurationError(
            "shared Artwork fingerprint failed validation"
        )
    source_dependency_kind = _slide_source_dependency_kind(slide)
    exact_geometry_payload = geometry_authority.canonical_geometry_payload(
        exact_geometry_plan
    )
    payload = {
        "render_version": RENDER_VERSION,
        "source_dependency_kind": source_dependency_kind,
        "artwork": art_path.name if consumes_artwork_pixels else None,
        "artwork_sha256": artwork_sha256 if consumes_artwork_pixels else None,
        "slide_id": _slide_output_id(slide),
        "size_render_version": SIZE_RENDER_VERSION if slide.get("renderer") == "sizes_hmos" else None,
        "project_sha256": run_meta.get("project_config_sha256"),
        "visual_config_sha256": run_meta.get("visual_config_sha256"),
        "product": fingerprint_product,
        "exact_geometry_payload_version": geometry_authority.GEOMETRY_PAYLOAD_VERSION,
        "exact_geometry_payload": exact_geometry_payload,
        "raster_partition_contract_version": raster_geometry.RASTER_PARTITION_VERSION,
        "slide_geometry_policy_version": slide_geometry_policy.POLICY_VERSION,
        "slide_geometry_policy_fingerprint": slide_geometry_policy_fingerprint,
        "production_size": project.get("production_size"),
        "mobile_widths": project.get("mobile_export", {}).get("widths", [320, 375, 430]),
        "dependencies": dependency_hashes,
    }
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _fast_cache_hit(entry: dict | None, fingerprint: str, outputs: list[Path]) -> bool:
    return bool(entry and entry.get("fingerprint") == fingerprint and all(path.is_file() and path.stat().st_size > 0 for path in outputs))


def _update_fast_cache_entry(
    cache: dict,
    artwork_id: str,
    slide_id: str,
    fingerprint: str,
    outputs: list[Path],
    output_root: Path,
) -> None:
    artwork_cache = cache.setdefault("artworks", {}).setdefault(artwork_id, {"slides": {}})
    artwork_cache.setdefault("slides", {})[slide_id] = {
        "fingerprint": fingerprint,
        "completed_at": datetime.now().isoformat(timespec="seconds"),
        "generator_version": GENERATOR_VERSION,
        "outputs": [str(path.relative_to(output_root)) for path in outputs],
    }


def _write_fast_bulk_report(output_root: Path, report: dict) -> None:
    _write_json_atomic(output_root / FAST_REPORT_NAME, report)
    if report.get("slides_rendered", 0):
        pending_path = output_root / FAST_PENDING_NAME
        pending_by_artwork: dict[str, set[str]] = {}
        if pending_path.is_file():
            try:
                previous = json.loads(pending_path.read_text(encoding="utf-8"))
                for item in previous.get("affected", []):
                    pending_by_artwork.setdefault(str(item.get("artwork", "")), set()).update(
                        str(slide_id).zfill(2) for slide_id in item.get("slides", [])
                    )
            except (OSError, json.JSONDecodeError):
                pending_by_artwork = {}
        for item in report.get("affected", []):
            pending_by_artwork.setdefault(str(item.get("artwork", "")), set()).update(
                str(slide_id).zfill(2) for slide_id in item.get("slides", [])
            )
        _write_json_atomic(
            pending_path,
            {
                "generated_at": report.get("finished_at"),
                "generator_version": GENERATOR_VERSION,
                "status": "FULL_QA_REQUIRED",
                "affected": [
                    {"artwork": artwork, "slides": sorted(slides)}
                    for artwork, slides in sorted(pending_by_artwork.items())
                    if artwork and slides
                ],
                "message": "Fast Bulk changed production files. Run FULL QA before Release.",
            },
        )


def _clear_fast_pending_after_full_qa(
    output_root: Path,
    processed_artworks: list[str],
    verified_slide_ids_by_artwork: dict[str, list[str]],
    run_ocr: bool,
) -> None:
    pending_path = output_root / FAST_PENDING_NAME
    if not run_ocr or not pending_path.is_file():
        return
    try:
        pending = json.loads(pending_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    processed = set(processed_artworks)
    remaining = []
    for item in pending.get("affected", []):
        artwork = str(item.get("artwork", ""))
        slides = {str(slide_id).zfill(2) for slide_id in item.get("slides", [])}
        if artwork in processed:
            artwork_id = Path(artwork).stem
            verified = set(verified_slide_ids_by_artwork.get(artwork_id, []))
            if any(slide_id.startswith("06-") for slide_id in verified):
                verified.add("06")
            slides -= verified
        if slides:
            remaining.append({"artwork": artwork, "slides": sorted(slides)})
    if remaining:
        pending["affected"] = remaining
        pending["status"] = "FULL_QA_REQUIRED"
        _write_json_atomic(pending_path, pending)
    else:
        pending_path.unlink(missing_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HOLSTORY project slide generator")
    parser.add_argument(
        "--visual-config",
        type=Path,
        help="Reviewed visual JSON; overrides HOLSTORY_VISUAL_CONFIG",
    )
    parser.add_argument(
        "--project-config",
        type=Path,
        help="Reviewed project JSON; overrides HOLSTORY_PROJECT_CONFIG",
    )
    parser.add_argument(
        "--project-overlay",
        type=Path,
        help="Ignored operational overlay; overrides HOLSTORY_PROJECT_OVERLAY",
    )
    parser.add_argument(
        "--product-data",
        type=Path,
        help="Controlled local product JSON; overrides HOLSTORY_PRODUCT_DATA",
    )
    parser.add_argument(
        "--source-stage-index",
        type=Path,
        help=(
            "Exact ignored all-15 source-stage index; validation-only while "
            "the stabilization execution lock remains closed"
        ),
    )
    parser.add_argument(
        "--runtime-root",
        type=Path,
        help="Local inputs, state and outputs; overrides HOLSTORY_RUNTIME_ROOT",
    )
    parser.add_argument(
        "--validate-config-only",
        action="store_true",
        help="Validate selected configuration and exit before creating runtime output",
    )
    parser.add_argument("--mode", choices=("preview", "release"), default="preview")
    parser.add_argument("--slides", default="", help="Comma-separated slide IDs, e.g. 01,02,03")
    parser.add_argument("--artworks", default="", help="Comma-separated artwork file stems, e.g. 1082,1084")
    parser.add_argument("--limit", type=int, default=0, help="Process only first N artworks")
    parser.add_argument("--debug", action="store_true", help="Save diagnostic palette swatch")
    parser.add_argument("--brand-verified", action="store_true", help="Manual confirmation that all scene text/brands were checked")
    parser.add_argument("--ocr", action="store_true", help="Run local Windows OCR brand scan in Preview mode")
    parser.add_argument("--approve-baseline", action="store_true", help="Approve current renders as visual QA baselines")
    parser.add_argument(
        "--fast-bulk",
        action="store_true",
        help="Incremental Preview render: skip unchanged slides and defer OCR, full QA and approval refresh",
    )
    parser.add_argument("--fast-force", action="store_true", help="With --fast-bulk, regenerate selected slides even on cache hit")
    parser.add_argument(
        "--workers",
        type=int,
        default=0,
        help="FAST BULK worker limit: 0=automatic, 1=sequential, 2=parallel",
    )
    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="Check the input batch, write JSON/HTML reports and exit without rendering",
    )
    return parser.parse_args()


def _validate_source_stage_request(args: argparse.Namespace) -> str | None:
    """Allow locked validation or one exact stage-bound one-shot capability."""

    if args.source_stage_index is None:
        return None
    if args.fast_bulk or args.fast_force or args.workers != 0:
        raise runtime_config.ConfigurationError(
            "--source-stage-index cannot be combined with fast workers"
        )
    if not args.validate_config_only:
        preview_active = runtime_config.one_local_preview_source_stage_active(
            args.source_stage_index
        )
        controlled_stage_1_active = (
            runtime_config.controlled_stage_1_source_stage_active(
                args.source_stage_index
            )
        )
        controlled_stage_5_active = (
            runtime_config.controlled_stage_5_source_stage_active(
                args.source_stage_index
            )
        )
        controlled_stage_15_active = (
            runtime_config.controlled_stage_15_source_stage_active(
                args.source_stage_index
            )
        )
        local_release_candidate_15_active = (
            runtime_config.local_release_candidate_15_source_stage_active(
                args.source_stage_index
            )
        )
        if sum(
            (
                preview_active,
                controlled_stage_1_active,
                controlled_stage_5_active,
                controlled_stage_15_active,
                local_release_candidate_15_active,
            )
        ) != 1:
            raise runtime_config.ConfigurationError(
                "--source-stage-index is validation-only while execution is locked"
            )
        expected_ids = (
            set(runtime_config.LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS)
            if local_release_candidate_15_active
            else (
                set(runtime_config.CONTROLLED_STAGE_15_OUTPUT_IDS)
                if controlled_stage_15_active
                else (
                    set(runtime_config.CONTROLLED_STAGE_5_OUTPUT_IDS)
                    if controlled_stage_5_active
                    else (
                        set(runtime_config.CONTROLLED_STAGE_1_OUTPUT_IDS)
                        if controlled_stage_1_active
                        else set(runtime_config.ONE_LOCAL_PREVIEW_OUTPUT_IDS)
                    )
                )
            )
        )
        if local_release_candidate_15_active:
            expected_artworks = ",".join(
                runtime_config.LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS
            )
        elif controlled_stage_15_active:
            expected_artworks = ",".join(
                runtime_config.CONTROLLED_STAGE_15_ARTWORK_IDS
            )
        elif controlled_stage_5_active:
            expected_artworks = ",".join(
                runtime_config.CONTROLLED_STAGE_5_ARTWORK_IDS
            )
        else:
            expected_artworks = SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID
        if (
            args.mode != "preview"
            or args.preflight_only
            or args.ocr
            or args.approve_baseline
            or args.debug
            or args.brand_verified
            or args.limit != 0
            or args.product_data is None
            or args.project_overlay is None
            or args.runtime_root is None
            or args.visual_config is not None
            or args.project_config is not None
            or args.artworks != expected_artworks
            or {
                item.strip()
                for item in args.slides.split(",")
                if item.strip()
            }
            != expected_ids
        ):
            raise runtime_config.ConfigurationError(
                "--source-stage-index one-shot execution envelope is invalid"
            )
        if local_release_candidate_15_active:
            return "local-release-candidate-15"
        if controlled_stage_15_active:
            return "controlled-stage-15"
        if controlled_stage_5_active:
            return "controlled-stage-5"
        return "controlled-stage-1" if controlled_stage_1_active else "one-local-preview"
    if args.fast_bulk or args.fast_force or args.workers != 0:
        raise runtime_config.ConfigurationError(
            "--source-stage-index cannot be combined with fast workers"
        )
    if (
        args.mode != "preview"
        or args.preflight_only
        or args.ocr
        or args.approve_baseline
        or args.debug
        or args.brand_verified
        or bool(args.slides.strip())
        or bool(args.artworks.strip())
        or args.limit != 0
        or args.product_data is not None
        or args.visual_config is not None
        or args.project_config is not None
        or args.project_overlay is not None
        or args.runtime_root is not None
    ):
        raise runtime_config.ConfigurationError(
            "--source-stage-index accepts only the exact no-render validation envelope"
        )
    return "validation"


def _validate_source_stage_bundle(bundle: runtime_config.ConfigBundle) -> None:
    """Require the exact tracked base bundle for the accepted all-15 stage."""

    try:
        valid = (
            bundle.visual.path == (ROOT / "config.base.json").resolve()
            and bundle.project.path == (ROOT / "project.base.json").resolve()
            and bundle.project_overlay.path is None
            and bundle.product_data.source in {"default", "absent"}
            and bundle.runtime_root == (ROOT / ".runtime").resolve()
        )
    except Exception:
        valid = False
    if not valid:
        raise runtime_config.ConfigurationError(
            "--source-stage-index requires the exact tracked base bundle"
        )


def _validate_artwork_1042_source_stage_at_process_boundary(
    *,
    stage_plan: object,
    stage_index: str | Path,
    project: dict,
    visual_cfg: dict,
    references: Path,
    repository: Path,
) -> None:
    """Pass only Artwork 1042 through process_artwork's no-render validator."""

    try:
        artwork_id = SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID
        prepared = batch_source_stage_preflight.prepared_routing_for_artwork(
            stage_plan,
            artwork_id=artwork_id,
        )
        stage_product = batch_source_stage_preflight.validated_product_for_artwork(
            stage_plan,
            stage_index=stage_index,
            artwork_id=artwork_id,
        )
        approved_registry = registry_records(
            repository,
            project,
            include_size_adapter=False,
        )
        marketplace_approval = load_marketplace_copy_approval(repository)
        size_slide_seller_article_approval = (
            load_size_slide_seller_article_approval(repository)
        )
        product = product_for_artwork(
            {"default": {}, "artworks": {artwork_id: stage_product}},
            artwork_id,
            approved_registry,
            marketplace_approval,
            size_slide_seller_article_approval,
        )
        validate_applied_marketplace_copy(product)
        physical_format_plan = data_authority.validate_physical_format_plan(
            prepared.physical_format_plan
        )
        if physical_format_plan.artwork_id != artwork_id:
            raise ValueError("unexpected Artwork identity")
        exact_geometry_plan = geometry_authority.plan_exact_geometry(
            physical_format_plan,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
        (
            policy_fingerprints,
            prevalidated_project,
        ) = _prevalidate_slide_geometry_contract(
            project,
            physical_format_plan,
            exact_geometry_plan,
            references,
        )
        expanded_project = expand_project_for_product(
            prevalidated_project,
            product,
        )
        (
            size_policy_fingerprints,
            expanded_bindings,
        ) = _prevalidate_expanded_size_slide_geometry(
            expanded_project,
            prepared.geometry_set,
            product.get("size_variants"),
        )
        policy_fingerprints.pop(
            slide_geometry_policy.EXACT_SIZE_SLIDE_ID,
            None,
        )
        policy_fingerprints.update(size_policy_fingerprints)
        if expanded_bindings != prepared.expanded_bindings:
            raise ValueError("expanded source bindings diverged")
        integration_plan = (
            generator_source_integration.bind_generator_source_integration(
                prepared.source_handoff,
                project=prevalidated_project,
                physical_format_plan=physical_format_plan,
                geometry_set=prepared.geometry_set,
                expanded_bindings=expanded_bindings,
                geometry_policy_fingerprints=policy_fingerprints,
            )
        )
        result = process_artwork(
            Path(f"{artwork_id}.png"),
            RUNTIME_ROOT,
            references,
            expanded_project,
            visual_cfg,
            set(policy_fingerprints),
            False,
            product,
            physical_format_plan,
            exact_geometry_plan,
            prepared.geometry_set,
            policy_fingerprints,
            {},
            {},
            "preview",
            False,
            False,
            source_integration_plan=integration_plan,
            source_integration_logical_project=prevalidated_project,
            source_integration_validation_only=True,
        )
        summary = generator_source_integration.safe_generator_source_summary(
            integration_plan
        )
        valid = (
            result == 0
            and summary.get("output_count") == 16
            and summary.get("source_mapping_complete") is True
            and summary.get("process_artwork_boundary_connected") is False
            and summary.get("ordinary_entry_source_selection_connected")
            is False
            and summary.get("decode_execution_allowed") is False
            and summary.get("render_execution_allowed") is False
            and summary.get("preview_execution_allowed") is False
            and summary.get("wb_action_allowed") is False
            and summary.get("release_execution_allowed") is False
            and summary.get("push_allowed") is False
        )
    except Exception:
        raise runtime_config.ConfigurationError(
            "Artwork 1042 source plan failed locked process validation"
        ) from None
    if not valid:
        raise runtime_config.ConfigurationError(
            "Artwork 1042 source plan failed locked process validation"
        )


def _validate_matrix_prep_15_content_activation_at_config_boundary(
    *,
    stage_plan: object,
    stage_index: str | Path,
    repository: Path,
    approved_registry: dict[str, list[dict]],
) -> dict[str, int]:
    """Revalidate all 90 article lines and 15 claim sets without output I/O."""

    try:
        marketplace_approval = load_marketplace_copy_approval(repository)
        size_approval = load_size_slide_seller_article_approval(repository)
        profile_approval = load_profile_prep_5_seller_article_approval(
            repository
        )
        matrix_activation = load_matrix_prep_15_no_render_activation(
            repository
        )
        remaining_14_marketplace_copy = (
            load_remaining_14_marketplace_copy_authority(repository)
        )
        seller_binding_count = 0
        material_claim_count = 0
        package_contents_count = 0
        marketplace_copy_count = 0
        for artwork_id in MATRIX_PREP_15_ARTWORK_IDS:
            stage_product = (
                batch_source_stage_preflight.validated_product_for_artwork(
                    stage_plan,
                    stage_index=stage_index,
                    artwork_id=artwork_id,
                )
            )
            product = product_for_artwork(
                {"default": {}, "artworks": {artwork_id: stage_product}},
                artwork_id,
                approved_registry,
                marketplace_approval,
                size_approval,
                profile_approval,
                matrix_activation,
                remaining_14_marketplace_copy,
            )
            if product.get("marketplace_copy_authorized") is True:
                validate_applied_marketplace_copy(product)
            if artwork_id in (
                profile_prep_5_seller_article_authority.EXPECTED_ARTWORK_IDS
            ):
                validate_applied_profile_prep_5_seller_articles(product)
            if artwork_id in (
                matrix_prep_15_no_render_activation_authority
                .EXPECTED_SELLER_ACTIVATION["artwork_ids"]
                + matrix_prep_15_no_render_activation_authority
                .EXPECTED_CLAIM_ACTIVATION["artwork_ids"]
            ):
                validate_applied_matrix_prep_15_no_render_activation(product)
            status_by_article = product.get(
                "slide06_status_by_seller_article"
            )
            if type(status_by_article) is not dict or len(status_by_article) != 6:
                raise ValueError("seller-article coverage is incomplete")
            seller_binding_count += len(status_by_article)
            material_claim_count += int(
                product.get("material_claims_authorized") is True
            )
            package_contents_count += int(
                product.get("package_contents_authorized") is True
            )
            marketplace_copy_count += int(
                product.get("marketplace_copy_authorized") is True
            )
        if (
            seller_binding_count != 90
            or material_claim_count != 15
            or package_contents_count != 15
            or marketplace_copy_count != 15
        ):
            raise ValueError("MATRIX_PREP_15 content totals are invalid")
        return {
            "artworks": 15,
            "seller_article_bindings": seller_binding_count,
            "material_claims": material_claim_count,
            "package_contents": package_contents_count,
            "individual_marketplace_copy": marketplace_copy_count,
        }
    except Exception:
        raise runtime_config.ConfigurationError(
            "MATRIX_PREP_15 no-render content activation failed configuration validation"
        ) from None


def main() -> None:
    global RUNTIME_ROOT
    args = parse_args()
    runtime_config.enforce_stabilization_execution_lock(
        validate_config_only=args.validate_config_only
    )
    source_stage_mode = _validate_source_stage_request(args)
    source_stage_requested = source_stage_mode is not None
    started_at = datetime.now().isoformat(timespec="seconds")
    started_timer = time.perf_counter()
    if args.fast_bulk and args.mode != "preview":
        raise ValueError("FAST BULK is Preview-only. Use FULL QA for Release.")
    if args.fast_force and not args.fast_bulk:
        raise ValueError("--fast-force requires --fast-bulk")
    if args.workers < 0 or args.workers > 2:
        raise ValueError("--workers must be 0, 1 or 2")
    if args.workers and not args.fast_bulk:
        raise ValueError("--workers is available only with --fast-bulk")
    if args.fast_bulk and (args.ocr or args.approve_baseline):
        raise ValueError("FAST BULK cannot run OCR or approve QA baselines. Use FULL QA instead.")
    bundle = runtime_config.resolve_bundle(
        source_root=ROOT,
        visual_config=args.visual_config,
        project_config=args.project_config,
        project_overlay=args.project_overlay,
        product_data=args.product_data,
        runtime_root=args.runtime_root,
        require_product_data=not args.validate_config_only,
    )
    if source_stage_mode == "validation":
        _validate_source_stage_bundle(bundle)
    RUNTIME_ROOT = bundle.runtime_root
    project = runtime_config.load_project(bundle)
    runtime_config.validate_current_authority(project)
    repository, references = validate_project(project, RUNTIME_ROOT)
    runtime_config.validate_project_path_contract(
        project=project,
        runtime_root=RUNTIME_ROOT,
        source_root=ROOT,
        repository_root=repository,
        approved_references=references,
    )
    source_stage_summary = None
    if source_stage_requested:
        try:
            source_stage_plan = (
                batch_source_stage_preflight.prepare_batch_source_stage(
                    args.source_stage_index
                )
            )
            source_stage_summary = (
                batch_source_stage_preflight.safe_batch_source_stage_summary(
                    source_stage_plan
                )
            )
        except Exception:
            raise runtime_config.ConfigurationError(
                "source-stage validation failed"
            ) from None
    visual_cfg = hero.load_config(bundle.visual.path)
    try:
        hero.validate_geometry(visual_cfg)
    except Exception:
        raise runtime_config.ConfigurationError(
            "visual configuration failed geometry validation"
        ) from None
    if source_stage_mode == "validation":
        _validate_artwork_1042_source_stage_at_process_boundary(
            stage_plan=source_stage_plan,
            stage_index=args.source_stage_index,
            project=project,
            visual_cfg=visual_cfg,
            references=references,
            repository=repository,
        )
    registry_readiness_summary = None
    registry_registration_summary = None
    if source_stage_mode == "validation":
        try:
            stage_product = (
                batch_source_stage_preflight.validated_product_for_artwork(
                    source_stage_plan,
                    stage_index=args.source_stage_index,
                    artwork_id=SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID,
                )
            )
        except Exception:
            stage_product = {}
        try:
            approved_registry = registry_records(
                repository,
                project,
                include_size_adapter=False,
            )
        except Exception:
            approved_registry = {}
        _validate_matrix_prep_15_content_activation_at_config_boundary(
            stage_plan=source_stage_plan,
            stage_index=args.source_stage_index,
            repository=repository,
            approved_registry=approved_registry,
        )
        registry_readiness_summary = safe_production_registry_readiness(
            approved_registry,
            stage_product,
        )
        if registry_readiness_summary.get("status") == "READY":
            registry_registration_summary = {
                "status": "COMPLETED",
                "artwork_id": "1042",
                "product_records_required": 1,
                "passport_records_required": 1,
                "sku_records_required": 6,
                "canonical_sizes": [
                    "28×35",
                    "35×44",
                    "44×55",
                    "55×70",
                    "80×100",
                    "100×120",
                ],
                "corporate_identifiers_required": 8,
                "corporate_identifiers_allocated": 8,
                "variant_codes_required": 6,
                "variant_codes_allocated": 6,
                "unresolved_authoritative_input_count": 0,
                "authorized_create_event_present": True,
                "registry_write_allowed": False,
                "decode_execution_allowed": False,
                "render_execution_allowed": False,
                "preview_execution_allowed": False,
                "wb_action_allowed": False,
                "release_execution_allowed": False,
                "push_allowed": False,
            }
        else:
            try:
                registry_registration_summary = (
                    registry_registration_request.safe_registry_registration_request_summary(
                        registry_registration_request.artwork_1042_registration_request()
                    )
                )
            except registry_registration_request.RegistryRegistrationRequestError:
                raise runtime_config.ConfigurationError(
                    "registry registration request failed validation"
                ) from None
    manual_visual_qa_plan = None
    manual_visual_qa_summary = None
    if source_stage_mode == "validation":
        try:
            manual_visual_qa_plan = (
                manual_visual_qa.accepted_artwork_1042_visual_qa()
            )
            manual_visual_qa_summary = (
                manual_visual_qa.safe_manual_visual_qa_summary(
                    manual_visual_qa_plan
                )
            )
        except manual_visual_qa.ManualVisualQaError:
            raise runtime_config.ConfigurationError(
                "manual visual-QA evidence failed validation"
            ) from None
    controlled_stages_summary = None
    if source_stage_mode == "validation":
        try:
            controlled_stages_plan = (
                controlled_stage_readiness.plan_controlled_stage_readiness(
                    source_stage_plan,
                    source_use_authority_plan=(
                        source_use_authority.accepted_all_15_source_use_authority()
                    ),
                    registry_readiness=registry_readiness_summary,
                    manual_visual_plan=manual_visual_qa_plan,
                )
            )
            controlled_stages_summary = (
                controlled_stage_readiness.safe_controlled_stage_readiness_summary(
                    controlled_stages_plan
                )
            )
        except controlled_stage_readiness.ControlledStageReadinessError:
            raise runtime_config.ConfigurationError(
                "controlled stage readiness failed validation"
            ) from None
    product_catalog = None
    if source_stage_mode != "validation" and bundle.product_data.path is not None:
        product_catalog = load_product_catalog(bundle.product_data.path)
    if args.validate_config_only:
        product_data_source = (
            "source-stage" if source_stage_requested else bundle.product_data.source
        )
        print(
            "Configuration validation PASS "
            f"(visual={bundle.visual.source}, project={bundle.project.source}, "
            f"overlay={bundle.project_overlay.source}, "
            f"product_data={product_data_source}, "
            f"runtime={bundle.runtime_root_source})."
        )
        if source_stage_summary is not None:
            print(
                "Source stage validation PASS "
                f"(artworks={source_stage_summary['artwork_count']}, "
                f"outputs={source_stage_summary['output_count']}, "
                "decode=false, render=false, preview=false, "
                "wb=false, release=false, push=false)."
            )
        if registry_readiness_summary is not None:
            print(
                "Production registry readiness "
                f"{registry_readiness_summary['status']} "
                f"(product_id={str(registry_readiness_summary['product_identity_present']).lower()}, "
                f"passport_id={str(registry_readiness_summary['passport_identity_present']).lower()}, "
                f"size_variants={registry_readiness_summary['size_variant_count']}/6, "
                f"sku_ids={registry_readiness_summary['declared_sku_identity_count']}/6, "
                f"variant_codes={registry_readiness_summary['declared_variant_code_count']}/6, "
                f"verified_skus={registry_readiness_summary['verified_sku_row_count']}/6, "
                f"verified_passport_links={registry_readiness_summary['verified_passport_link_count']}/6, "
                f"package_contents={str(registry_readiness_summary['shared_package_contents_verified']).lower()}, "
                "decode=false, render=false, preview=false, "
                "wb=false, release=false, push=false)."
            )
        if registry_registration_summary is not None:
            print(
                "Registry registration "
                f"{registry_registration_summary['status']} "
                f"(artwork={registry_registration_summary['artwork_id']}, "
                f"product={registry_registration_summary['product_records_required']}, "
                f"passport={registry_registration_summary['passport_records_required']}, "
                f"skus={registry_registration_summary['sku_records_required']}, "
                f"ids={registry_registration_summary['corporate_identifiers_allocated']}/8, "
                f"variants={registry_registration_summary['variant_codes_allocated']}/6, "
                "create_event="
                f"{str(registry_registration_summary['authorized_create_event_present']).lower()}, "
                "registry_write=false)."
            )
        if manual_visual_qa_summary is not None:
            print(
                "Manual visual QA "
                f"{manual_visual_qa_summary['status']} "
                f"(artwork={manual_visual_qa_summary['artwork_id']}, "
                f"reviewed_slides={manual_visual_qa_summary['reviewed_slides']}/11, "
                f"blockers={manual_visual_qa_summary['blocker_count']}, "
                "config_changes=true, new_preview=false, render=false, "
                "wb=false, release=false, push=false)."
            )
        if controlled_stages_summary is not None:
            print(
                "Controlled stages "
                f"{controlled_stages_summary['status']} "
                f"(ready_stages={controlled_stages_summary['ready_stage_count']}/3, "
                f"source={controlled_stages_summary['source_ready_artwork_count']}/15, "
                "source_authority="
                f"{controlled_stages_summary['source_use_authority_ready_artwork_count']}/15, "
                "signatures="
                f"{controlled_stages_summary['technical_signature_verified_artwork_count']}/15, "
                f"registry={controlled_stages_summary['registry_ready_artwork_count']}/15, "
                f"visual={controlled_stages_summary['manual_visual_ready_artwork_count']}/15, "
                "preview=false, wb=false, release=false, push=false)."
            )
        return
    run_meta = {
        "project_config_sha256": runtime_config.selection_metadata(bundle.project)["sha256"],
        "project_overlay_sha256": runtime_config.selection_metadata(bundle.project_overlay)["sha256"],
        "visual_config_sha256": runtime_config.selection_metadata(bundle.visual)["sha256"],
        "product_data_sha256": runtime_config.selection_metadata(bundle.product_data)["sha256"],
        "configuration_sources": {
            "project": bundle.project.source,
            "project_overlay": bundle.project_overlay.source,
            "visual": bundle.visual.source,
            "product_data": bundle.product_data.source,
            "runtime_root": bundle.runtime_root_source,
        },
        "brand_verified_manual": bool(args.brand_verified),
        "ocr_enabled": bool((args.ocr or args.mode == "release") and not args.fast_bulk),
        "fast_bulk": bool(args.fast_bulk),
    }

    output_key = "output_directory_preview" if args.mode == "preview" else "output_directory_release"
    output_root = runtime_config.resolve_contained_child(
        RUNTIME_ROOT,
        project.get(output_key, f"project_output_{args.mode}"),
        output_key,
    )
    input_dir = runtime_config.resolve_contained_child(
        RUNTIME_ROOT,
        project.get("input_directory", "input"),
        "input_directory",
    )
    if not input_dir.is_dir():
        raise FileNotFoundError("Configured generator input directory was not found")
    files = hero.allowed_files(input_dir, visual_cfg["extensions"])
    if args.artworks.strip():
        selected_artworks = {item.strip() for item in args.artworks.split(",") if item.strip()}
        files = [path for path in files if path.stem in selected_artworks]
    if args.limit > 0:
        files = files[: args.limit]
    if product_catalog is None:
        raise runtime_config.ConfigurationError(
            "accepted bound product data is required before generator output"
        )
    registry = registry_records(repository, project)
    marketplace_approval = load_marketplace_copy_approval(repository)
    size_slide_seller_article_approval = (
        load_size_slide_seller_article_approval(repository)
    )
    profile_prep_5_seller_article_approval = (
        load_profile_prep_5_seller_article_approval(repository)
    )
    matrix_prep_15_no_render_activation = (
        load_matrix_prep_15_no_render_activation(repository)
    )
    remaining_14_marketplace_copy = (
        load_remaining_14_marketplace_copy_authority(repository)
    )
    prevalidated_products_by_artwork: dict[str, dict] = {}
    physical_format_plans: dict[str, data_authority.PhysicalFormatPlan] = {}
    geometry_plans: dict[str, geometry_authority.ExactGeometryPlan] = {}
    size_geometry_sets: dict[str, size_slide_geometry.SizeSlideGeometrySet] = {}
    size_slide_bindings_by_artwork: dict[
        str,
        tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
    ] = {}
    slide_geometry_policy_fingerprints: dict[str, dict[str, str]] = {}
    prevalidated_projects_by_artwork: dict[str, dict] = {}
    source_integration_plans_by_artwork: dict[str, object] = {}
    source_integration_logical_projects_by_artwork: dict[str, dict] = {}
    source_stage_execution_mode = source_stage_mode in {
        "one-local-preview",
        "controlled-stage-1",
        "controlled-stage-5",
        "controlled-stage-15",
        "local-release-candidate-15",
    }
    if source_stage_mode in {
        "controlled-stage-5",
        "controlled-stage-15",
        "local-release-candidate-15",
    }:
        expected_artwork_ids = (
            runtime_config.LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS
            if source_stage_mode == "local-release-candidate-15"
            else runtime_config.CONTROLLED_STAGE_5_ARTWORK_IDS
        )
        if source_stage_mode == "controlled-stage-15":
            expected_artwork_ids = runtime_config.CONTROLLED_STAGE_15_ARTWORK_IDS
        by_stem = {path.stem: path for path in files}
        if (
            len(files) != len(expected_artwork_ids)
            or len(by_stem) != len(files)
            or set(by_stem) != set(expected_artwork_ids)
        ):
            raise runtime_config.ConfigurationError(
                "controlled batch-stage Artwork selection is invalid"
            )
        files = [
            by_stem[artwork_id]
            for artwork_id in expected_artwork_ids
        ]
    elif source_stage_execution_mode and (
        len(files) != 1 or files[0].stem != SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID
    ):
        raise runtime_config.ConfigurationError(
            "one-shot source-stage Artwork selection is invalid"
        )
    for art_path in files:
        if art_path.stem in physical_format_plans:
            raise runtime_config.ConfigurationError(
                "multiple selected artwork files share one exact identity"
            )
        try:
            product = product_for_artwork(
                product_catalog,
                art_path.stem,
                registry,
                marketplace_approval,
                size_slide_seller_article_approval,
                profile_prep_5_seller_article_approval,
                matrix_prep_15_no_render_activation,
                remaining_14_marketplace_copy,
            )
            if product.get("marketplace_copy_authorized") is True:
                validate_applied_marketplace_copy(product)
            if art_path.stem in (
                profile_prep_5_seller_article_authority.EXPECTED_ARTWORK_IDS
            ):
                validate_applied_profile_prep_5_seller_articles(product)
            if art_path.stem in (
                matrix_prep_15_no_render_activation_authority
                .EXPECTED_SELLER_ACTIVATION["artwork_ids"]
                + matrix_prep_15_no_render_activation_authority
                .EXPECTED_CLAIM_ACTIVATION["artwork_ids"]
            ):
                validate_applied_matrix_prep_15_no_render_activation(product)
            physical_format_plan = data_authority.plan_physical_format(
                product,
                artwork_id=art_path.stem,
            )
            exact_geometry_plan = geometry_authority.plan_exact_geometry(
                physical_format_plan,
                provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
            )
            size_geometry_set = (
                size_slide_geometry.plan_size_slide_geometry_set(
                    physical_format_plan,
                    provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
                )
            )
            (
                policy_fingerprints,
                prevalidated_project,
            ) = _prevalidate_slide_geometry_contract(
                project,
                physical_format_plan,
                exact_geometry_plan,
                references,
            )
            expanded_project = expand_project_for_product(
                prevalidated_project,
                product,
            )
            (
                size_policy_fingerprints,
                size_bindings,
            ) = _prevalidate_expanded_size_slide_geometry(
                expanded_project,
                size_geometry_set,
                product.get("size_variants"),
            )
            policy_fingerprints.pop(
                slide_geometry_policy.EXACT_SIZE_SLIDE_ID,
                None,
            )
            policy_fingerprints.update(size_policy_fingerprints)
            if source_stage_execution_mode:
                prepared = batch_source_stage_preflight.prepared_routing_for_artwork(
                    source_stage_plan,
                    artwork_id=art_path.stem,
                )
                stage_product = (
                    batch_source_stage_preflight.validated_product_for_artwork(
                        source_stage_plan,
                        stage_index=args.source_stage_index,
                        artwork_id=art_path.stem,
                    )
                )
                stage_physical = data_authority.plan_physical_format(
                    stage_product,
                    artwork_id=art_path.stem,
                )
                if (
                    stage_physical != physical_format_plan
                    or prepared.physical_format_plan != physical_format_plan
                    or prepared.geometry_set != size_geometry_set
                    or prepared.expanded_bindings != size_bindings
                ):
                    raise runtime_config.ConfigurationError(
                        "one-shot source-stage plan diverged"
                    )
                source_integration_plans_by_artwork[art_path.stem] = (
                    generator_source_integration.bind_generator_source_integration(
                        prepared.source_handoff,
                        project=prevalidated_project,
                        physical_format_plan=physical_format_plan,
                        geometry_set=size_geometry_set,
                        expanded_bindings=size_bindings,
                        geometry_policy_fingerprints=policy_fingerprints,
                    )
                )
                source_integration_logical_projects_by_artwork[
                    art_path.stem
                ] = copy.deepcopy(prevalidated_project)
            physical_format_plans[art_path.stem] = physical_format_plan
            geometry_plans[art_path.stem] = exact_geometry_plan
            size_geometry_sets[art_path.stem] = size_geometry_set
            size_slide_bindings_by_artwork[art_path.stem] = size_bindings
            slide_geometry_policy_fingerprints[
                art_path.stem
            ] = policy_fingerprints
            prevalidated_projects_by_artwork[
                art_path.stem
            ] = expanded_project
            prevalidated_products_by_artwork[art_path.stem] = copy.deepcopy(product)
        except data_authority.DataAuthorityError:
            raise runtime_config.ConfigurationError(
                "product physical-format binding failed before generator output"
            ) from None
        except geometry_authority.GeometryAuthorityError:
            raise runtime_config.ConfigurationError(
                "product exact geometry failed before generator output"
            ) from None
        except size_slide_geometry.SizeSlideGeometryError:
            raise runtime_config.ConfigurationError(
                "product six-size geometry failed before generator output"
            ) from None
        except (
            batch_source_stage_preflight.BatchSourceStagePreflightError,
            generator_source_integration.GeneratorSourceIntegrationError,
        ):
            raise runtime_config.ConfigurationError(
                "one-shot source-stage integration failed"
            ) from None
    output_root.mkdir(parents=True, exist_ok=True)
    batch_preflight = run_batch_preflight(
        input_dir,
        files,
        output_root,
        project,
        visual_cfg,
        physical_format_plans,
        write_reports=source_stage_mode
        not in {
            "controlled-stage-1",
            "controlled-stage-5",
            "controlled-stage-15",
            "local-release-candidate-15",
        },
    )
    batch_summary = batch_preflight.get("summary", {})
    batch_estimate = batch_preflight.get("estimate", {})
    print(
        "Batch Preflight: "
        f"{batch_summary.get('renderable', 0)} renderable, "
        f"{batch_summary.get('blocked', 0)} blocked, "
        f"{batch_summary.get('warnings', 0)} warning(s). "
        f"Cold estimate {batch_estimate.get('cold_render_time_human', 'unknown')}, "
        f"{batch_estimate.get('required_gb', 0.0):.2f} GB."
    )
    if source_stage_mode not in {
        "controlled-stage-1",
        "controlled-stage-5",
        "controlled-stage-15",
        "local-release-candidate-15",
    }:
        print(f"Preflight report: {output_root / BATCH_PREFLIGHT_HTML}")
    if not batch_preflight.get("can_render"):
        print("Batch Preflight blocked rendering. Fix the reported files or free disk space.")
        raise SystemExit(2)
    ready_names = {str(name).casefold() for name in batch_preflight.get("ready_files", [])}
    files = [path for path in files if path.name.casefold() in ready_names]
    if batch_summary.get("blocked", 0):
        print("Blocked files will be skipped; the remaining artwork batch will continue.")
    if args.preflight_only:
        print("Preflight-only check complete. No slides were rendered.")
        return

    run_meta["batch_preflight"] = {
        "status": batch_preflight.get("status"),
        "summary": batch_summary,
        "estimate": batch_estimate,
        "json": str(output_root / BATCH_PREFLIGHT_JSON),
        "html": str(output_root / BATCH_PREFLIGHT_HTML),
    }

    run_ocr = bool((args.ocr or args.mode == "release") and not args.fast_bulk)
    brand_preflight = None
    if run_ocr:
        scan_paths = list(files)
        seen_paths = {str(path.resolve()).casefold() for path in scan_paths}
        for slide in project.get("slides", []):
            if not slide.get("enabled", False):
                continue
            for path in _fast_slide_dependencies(slide, references):
                key = str(path.resolve()).casefold()
                if key not in seen_paths:
                    scan_paths.append(path)
                    seen_paths.add(key)
        brand_preflight = brand_preflight_scan(scan_paths)
        run_meta["brand_preflight"] = brand_preflight
        run_meta["semantic_clean_plate_preflight"] = semantic_clean_plate_preflight_scan(project, references)
    elif args.fast_bulk:
        cached_output_root = runtime_config.resolve_contained_child(
            RUNTIME_ROOT,
            project.get("output_directory_preview", "project_output_preview"),
            "output_directory_preview",
        )
        cached_brand_states = []
        for art_path in files:
            report_path = cached_output_root / art_path.stem / "HMOS_RELEASE_QA.json"
            if not report_path.is_file():
                cached_brand_states.append("MISSING")
                continue
            try:
                cached_report = json.loads(report_path.read_text(encoding="utf-8"))
                cached_brand_states.append(str(cached_report.get("brand_safety", {}).get("status", "MISSING")))
            except (OSError, json.JSONDecodeError):
                cached_brand_states.append("MISSING")
        if cached_brand_states and all(status == "PASS" for status in cached_brand_states):
            brand_preflight = {"status": "PASS", "method": "cached_full_qa"}
            run_meta["brand_preflight"] = brand_preflight
    preflights: dict[str, dict] = {}
    products_by_artwork: dict[str, dict] = {}
    projects_by_artwork: dict[str, dict] = {}
    for art_path in files:
        product = copy.deepcopy(prevalidated_products_by_artwork[art_path.stem])
        if args.brand_verified or (brand_preflight and brand_preflight.get("status") == "PASS"):
            product["brand_safe_verified"] = True
        products_by_artwork[art_path.stem] = product
        projects_by_artwork[art_path.stem] = copy.deepcopy(
            prevalidated_projects_by_artwork[art_path.stem]
        )
        preflights[art_path.stem] = hmos_preflight(product, registry, project)
    if source_stage_mode == "local-release-candidate-15":
        run_meta["local_visual_candidate_data_readiness"] = (
            validate_local_release_candidate_15_visual_data_readiness(
                products_by_artwork,
                projects_by_artwork,
            )
        )
    size_source_report = write_size_variant_source_report(
        output_root,
        dict(registry.get("_size_adapter", {})),
        products_by_artwork,
        files,
        write_report=source_stage_mode
        not in {
            "controlled-stage-1",
            "controlled-stage-5",
            "controlled-stage-15",
            "local-release-candidate-15",
        },
    )
    blocked_size_artworks = {
        artwork_id
        for artwork_id, item in size_source_report.get("artworks", {}).items()
        if item.get("status") == "BLOCKED_CONFLICT"
    }
    run_meta["size_variant_adapter"] = {
        "status": size_source_report.get("status"),
        "summary": size_source_report.get("summary", {}),
        "sources": size_source_report.get("sources", []),
        "blocked_artworks": sorted(blocked_size_artworks),
        "report": str(output_root / SIZE_SOURCE_REPORT_NAME),
    }
    if blocked_size_artworks:
        for artwork_id in sorted(blocked_size_artworks):
            print(f"Blocked size data: {artwork_id} -> conflicting Artwork + size records")
        files = [path for path in files if path.stem not in blocked_size_artworks]
        if not files:
            print(f"All selected artworks are blocked. See: {output_root / SIZE_SOURCE_REPORT_NAME}")
            raise SystemExit(2)
    run_meta["global_preflight_status"] = (
        "PASS" if all(check["status"] == "PASS" for check in preflights.values()) else "PARTIAL_REVIEW"
    )

    selected = None
    if args.slides.strip():
        selected = {item.strip().zfill(2) for item in args.slides.split(",") if item.strip()}

    requested_slide_ids_by_artwork = {
        art_path.stem: _fast_slide_ids(projects_by_artwork[art_path.stem], selected)
        for art_path in files
    }
    if not any(requested_slide_ids_by_artwork.values()):
        raise ValueError("No enabled slide IDs selected")
    fast_cache = _load_fast_cache()
    total = 0
    processed_artworks = []
    rendered_artworks = []
    skipped_slides = 0
    affected = []
    fast_jobs: list[dict] = []
    fast_plans: dict[str, dict] = {}
    failed_artworks: list[dict] = []
    for art_path in files:
        product = products_by_artwork[art_path.stem]
        artwork_project = projects_by_artwork[art_path.stem]
        size_bindings_by_output = {
            binding.output_id: binding
            for binding in size_slide_bindings_by_artwork[art_path.stem]
        }
        requested_slide_ids = requested_slide_ids_by_artwork[art_path.stem]
        if not requested_slide_ids:
            continue
        artwork_sha256: str | None = None
        artwork_cache = fast_cache.setdefault("artworks", {}).setdefault(art_path.stem, {"slides": {}})
        cached_slides = artwork_cache.setdefault("slides", {})
        _cleanup_obsolete_size_outputs(output_root, art_path.stem, artwork_project, selected, cached_slides)
        fingerprints: dict[str, str] = {}
        output_paths: dict[str, list[Path]] = {}
        changed_ids: set[str] = set()
        for slide_id in requested_slide_ids:
            slide = _fast_slide_definition(artwork_project, slide_id)
            if _slide_consumes_artwork_pixels(slide) and artwork_sha256 is None:
                artwork_sha256 = _cached_dependency_sha256(art_path, fast_cache)
            outputs = _fast_expected_outputs(output_root, art_path.stem, slide, artwork_project)
            output_id = _slide_output_id(slide)
            size_binding = size_bindings_by_output.get(output_id)
            fingerprint_geometry_plan = (
                size_binding.exact_geometry_plan
                if size_binding is not None
                else geometry_plans[art_path.stem]
            )
            fingerprint = _fast_slide_fingerprint(
                art_path,
                slide,
                product,
                fingerprint_geometry_plan,
                slide_geometry_policy_fingerprints.get(
                    art_path.stem,
                    {},
                ).get(output_id),
                preflights[art_path.stem],
                artwork_project,
                run_meta,
                references,
                fast_cache,
                artwork_sha256,
            )
            fingerprints[slide_id] = fingerprint
            output_paths[slide_id] = outputs
            if args.fast_bulk and not args.fast_force and _fast_cache_hit(cached_slides.get(slide_id), fingerprint, outputs):
                skipped_slides += 1
            else:
                changed_ids.add(slide_id)
        render_ids = changed_ids if args.fast_bulk else set(requested_slide_ids)
        if not render_ids:
            print(f"Cached: {art_path.name} -> {len(requested_slide_ids)} slides skipped")
            processed_artworks.append(art_path.name)
            continue
        if args.fast_bulk:
            fast_jobs.append(
                {
                    "art_path": str(art_path),
                    "artwork_name": art_path.name,
                    "artwork_id": art_path.stem,
                    "render_ids": sorted(render_ids),
                    "hmos_check": preflights[art_path.stem],
                    "project": artwork_project,
                    "product": copy.deepcopy(product),
                    "physical_format_plan": physical_format_plans[art_path.stem],
                    "exact_geometry_plan": geometry_plans[art_path.stem],
                    "size_geometry_set": size_geometry_sets[art_path.stem],
                    "slide_geometry_policy_fingerprints": (
                        slide_geometry_policy_fingerprints[art_path.stem]
                    ),
                }
            )
            fast_plans[art_path.stem] = {
                "artwork_name": art_path.name,
                "render_ids": sorted(render_ids),
                "fingerprints": fingerprints,
                "output_paths": output_paths,
            }
            continue
        rendered_count = process_artwork(
            art_path,
            output_root,
            references,
            artwork_project,
            visual_cfg,
            render_ids,
            args.debug,
            product,
            physical_format_plans[art_path.stem],
            geometry_plans[art_path.stem],
            size_geometry_sets[art_path.stem],
            slide_geometry_policy_fingerprints[art_path.stem],
            run_meta,
            preflights[art_path.stem],
            args.mode,
            bool(args.approve_baseline),
            run_ocr,
            source_integration_plan=(
                source_integration_plans_by_artwork.get(art_path.stem)
            ),
            source_integration_logical_project=(
                source_integration_logical_projects_by_artwork.get(
                    art_path.stem
                )
            ),
            finalize_reports=(
                not args.fast_bulk
                and source_stage_mode
                not in {
                    "controlled-stage-1",
                    "controlled-stage-5",
                    "controlled-stage-15",
                    "local-release-candidate-15",
                }
            ),
            media_master_only=source_stage_mode
            in {
                "controlled-stage-1",
                "controlled-stage-5",
                "controlled-stage-15",
                "local-release-candidate-15",
            },
        )
        total += rendered_count
        if rendered_count != len(render_ids):
            raise RuntimeError(f"Rendered {rendered_count} of {len(render_ids)} requested slides for {art_path.name}")
        if source_stage_mode in {
            "controlled-stage-1",
            "controlled-stage-5",
            "controlled-stage-15",
            "local-release-candidate-15",
        }:
            rendered_artworks.append(art_path.name)
            affected.append({"artwork": art_path.name, "slides": sorted(render_ids)})
            processed_artworks.append(art_path.name)
            continue
        for slide_id in render_ids:
            _update_fast_cache_entry(
                fast_cache,
                art_path.stem,
                slide_id,
                fingerprints[slide_id],
                output_paths[slide_id],
                output_root,
            )
        fast_cache["updated_at"] = datetime.now().isoformat(timespec="seconds")
        fast_cache["generator_version"] = GENERATOR_VERSION
        _write_json_atomic(RUNTIME_ROOT / FAST_CACHE_NAME, fast_cache)
        rendered_artworks.append(art_path.name)
        affected.append({"artwork": art_path.name, "slides": sorted(render_ids)})
        processed_artworks.append(art_path.name)
    if source_stage_mode in {
        "controlled-stage-1",
        "controlled-stage-5",
        "controlled-stage-15",
        "local-release-candidate-15",
    }:
        print(
            f"Controlled {source_stage_mode} complete. "
            f"Generated {total} Media Master files."
        )
        return
    if args.fast_bulk:
        parallel_info: dict = {
            "mode": "CACHE_ONLY",
            "workers": 0,
            "requested_workers": args.workers or "auto",
            "worker_cap": 2,
            "logical_processors": max(1, os.cpu_count() or 1),
            "memory": _windows_memory_snapshot_gb(),
            "selection_reason": "no_render_jobs",
        }
        if fast_jobs:
            workers, parallel_info = _smart_parallel_workers(len(fast_jobs), args.workers)
            print(
                f"Smart Parallel: {workers} worker(s), {len(fast_jobs)} artwork job(s), "
                f"memory available {parallel_info['memory'].get('available_gb') or 'unknown'} GB.",
                flush=True,
            )
            worker_context = {
                "runtime_root": str(RUNTIME_ROOT),
                "output_root": str(output_root),
                "references": str(references),
                "project": project,
                "visual_cfg": visual_cfg,
                "debug": bool(args.debug),
                "run_meta": run_meta,
                "mode": args.mode,
            }
            parallel_started = time.perf_counter()
            completed_jobs = 0

            def record_fast_result(result: dict) -> None:
                nonlocal total, completed_jobs
                artwork_id = str(result.get("artwork_id", ""))
                plan = fast_plans.get(artwork_id, {})
                render_ids = [str(slide_id).zfill(2) for slide_id in result.get("render_ids", [])]
                if result.get("ok"):
                    missing_outputs = [
                        str(path)
                        for slide_id in render_ids
                        for path in plan.get("output_paths", {}).get(slide_id, [])
                        if not path.is_file() or path.stat().st_size <= 0
                    ]
                    if missing_outputs:
                        result = {
                            **result,
                            "ok": False,
                            "error": f"Missing or empty outputs after render: {len(missing_outputs)}",
                            "missing_outputs": missing_outputs,
                        }
                if result.get("ok"):
                    rendered_count = int(result.get("rendered", 0))
                    total += rendered_count
                    for slide_id in render_ids:
                        _update_fast_cache_entry(
                            fast_cache,
                            artwork_id,
                            slide_id,
                            plan["fingerprints"][slide_id],
                            plan["output_paths"][slide_id],
                            output_root,
                        )
                    fast_cache["updated_at"] = datetime.now().isoformat(timespec="seconds")
                    fast_cache["generator_version"] = GENERATOR_VERSION
                    _write_json_atomic(RUNTIME_ROOT / FAST_CACHE_NAME, fast_cache)
                    artwork_name = str(result.get("artwork", plan.get("artwork_name", artwork_id)))
                    rendered_artworks.append(artwork_name)
                    affected.append({"artwork": artwork_name, "slides": sorted(render_ids)})
                    processed_artworks.append(artwork_name)
                    outcome = f"OK {artwork_name}: {rendered_count} slide(s)"
                else:
                    failed = {
                        "artwork": str(result.get("artwork", plan.get("artwork_name", artwork_id))),
                        "slides": sorted(render_ids),
                        "error": str(result.get("error", "Unknown worker failure")),
                        "duration_seconds": result.get("duration_seconds"),
                        "worker_pid": result.get("worker_pid"),
                    }
                    if result.get("missing_outputs"):
                        failed["missing_outputs"] = result["missing_outputs"]
                    failed_artworks.append(failed)
                    outcome = f"ERROR {failed['artwork']}: {failed['error']}"
                completed_jobs += 1
                elapsed = max(0.001, time.perf_counter() - parallel_started)
                eta = elapsed / completed_jobs * (len(fast_jobs) - completed_jobs)
                print(f"[{completed_jobs}/{len(fast_jobs)}] {outcome}. ETA {eta:.0f}s", flush=True)

            if workers <= 1:
                _init_fast_worker(worker_context)
                for job in fast_jobs:
                    record_fast_result(_fast_render_worker(job))
            else:
                with ProcessPoolExecutor(
                    max_workers=workers,
                    initializer=_init_fast_worker,
                    initargs=(worker_context,),
                ) as executor:
                    futures = {executor.submit(_fast_render_worker, job): job for job in fast_jobs}
                    for future in as_completed(futures):
                        job = futures[future]
                        try:
                            result = future.result()
                        except Exception as exc:
                            result = {
                                "ok": False,
                                "artwork": job["artwork_name"],
                                "artwork_id": job["artwork_id"],
                                "render_ids": job["render_ids"],
                                "error": f"WorkerProcessError: {type(exc).__name__}: {exc}",
                            }
                        record_fast_result(result)

        duration = round(time.perf_counter() - started_timer, 3)
        requested_count = sum(len(values) for values in requested_slide_ids_by_artwork.values())
        report = {
            "project": project.get("project_name", "HOLSTORY"),
            "generator_version": GENERATOR_VERSION,
            "mode": "FAST_BULK_PREVIEW",
            "status": "COMPLETED_WITH_ERRORS" if failed_artworks else "PASS_WITH_BLOCKED_ARTWORKS" if blocked_size_artworks else "PASS",
            "started_at": started_at,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "duration_seconds": duration,
            "artworks_scanned": len(files),
            "artworks_rendered": len(rendered_artworks),
            "artworks_fully_cached": len(files) - len(fast_jobs),
            "artworks_failed": len(failed_artworks),
            "slides_requested": requested_count,
            "slides_rendered": total,
            "slides_skipped": skipped_slides,
            "cache_hit_rate": round(skipped_slides / max(1, requested_count), 4),
            "affected": affected,
            "errors": failed_artworks,
            "parallel": parallel_info,
            "batch_preflight": run_meta.get("batch_preflight", {}),
            "size_variant_adapter": run_meta.get("size_variant_adapter", {}),
            "ocr": "DEFERRED",
            "full_qa": "REQUIRED" if total else "NOT_REQUIRED_NO_CHANGES",
            "approval_refresh": "DEFERRED_UNTIL_EDITOR_OR_FULL_QA" if total else "NOT_REQUIRED",
            "output_root": str(output_root),
            "cache_path": FAST_CACHE_NAME,
        }
        _write_fast_bulk_report(output_root, report)
        print(
            f"FAST BULK complete in {duration:.2f}s. "
            f"Rendered {total}, skipped {skipped_slides} of {requested_count} slides."
        )
        if total:
            print("Run FULL QA before Release.")
        if failed_artworks:
            print(f"FAST BULK completed with {len(failed_artworks)} artwork error(s). Re-run to retry only unfinished work.")
            raise SystemExit(1)
        return
    readiness_summary = write_readiness_run_summary(output_root, processed_artworks, args.mode)
    diversity_center = build_catalog_diversity_center(output_root, project, processed_artworks, args.mode)
    approval_summary = hero_approval_editor.refresh_approval_outputs(
        RUNTIME_ROOT, output_root, GENERATOR_VERSION
    )
    card_approval_summary = card_approval_editor.refresh_card_approval_outputs(
        RUNTIME_ROOT, output_root, GENERATOR_VERSION
    )
    run_report = {
        "project": project.get("project_name", "HOLSTORY"),
        "generator_version": GENERATOR_VERSION,
        "mode": args.mode,
        "release_status": readiness_summary.get("status", "BLOCKED"),
        "preflight": preflights,
        "configuration": run_meta,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "artworks": processed_artworks,
        "artwork_count": len(processed_artworks),
        "slide_files_written": total,
        "selected_slides": sorted(selected) if selected is not None else "all",
        "batch_preflight": run_meta.get("batch_preflight", {}),
        "size_variant_adapter": run_meta.get("size_variant_adapter", {}),
        "product_readiness": {
            "summary": readiness_summary,
            "center_json": str(output_root / "PRODUCT_READINESS_CENTER.json"),
            "center_html": str(output_root / "PRODUCT_READINESS_CENTER.html"),
            "ready_for_upload": str(output_root / str(project.get("release_readiness", {}).get("ready_directory", "READY_FOR_UPLOAD")))
            if args.mode == "release"
            else None,
        },
        "catalog_diversity": {
            "status": diversity_center.get("status", "NOT_APPLICABLE"),
            "summary": diversity_center.get("summary", {}),
            "center_json": str(output_root / "CATALOG_DIVERSITY_CENTER.json"),
            "center_html": str(output_root / "CATALOG_DIVERSITY_CENTER.html"),
            "hero_variants": diversity_center.get("variant_directory"),
            "contact_sheet": diversity_center.get("contact_sheet"),
        },
        "hero_approval": approval_summary,
        "card_approval": card_approval_summary,
    }
    with (output_root / "generation_report.json").open("w", encoding="utf-8") as handle:
        json.dump(run_report, handle, ensure_ascii=False, indent=2)
    _clear_fast_pending_after_full_qa(output_root, processed_artworks, requested_slide_ids_by_artwork, run_ocr)
    print(f"Done. Generated {total} slides in: {output_root}")


if __name__ == "__main__":
    raise SystemExit(runtime_config.run_cli_safely(main))
