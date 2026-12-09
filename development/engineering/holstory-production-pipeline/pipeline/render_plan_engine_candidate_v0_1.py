from __future__ import annotations

import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable, Mapping

from group_profile_binding_engine_v1 import (
    load_binding_manifest,
    resolve_candidate_binding,
)
from group_profile_engine_v1 import (
    load_confirmed_profile_bundle,
    select_group_profile,
)


SCHEMA_VERSION = "1.0-candidate"
ARTIFACT_TYPE = "HOLSTORY_RENDER_PLAN_DRY_RUN"
ARTIFACT_STATUS = "CANDIDATE_BLOCKED_NO_RENDER"
GALLERY_WRAP_EDGE_CM = 1
GALLERY_WRAP_MODE = "CONTINUOUS_IMAGE"
GALLERY_WRAP_SIZE_SEMANTICS = "FULL_IMAGE_INCLUDES_WRAP_EDGES"

CONFIRMATION_FILENAME = "group_profiles_confirmation_v1.0.json"
PROFILE_FILENAME = "group_profiles_candidate_v1.0.json"
CONTRACT_FILENAME = "holstory_11_slide_contract_v1.0.json"
BINDING_FILENAME = "group_profile_implementation_bindings_candidate_v1.0.json"
READINESS_FILENAME = "pilot_product_data_readiness_v0.1.json"
SCHEMA_FILENAME = "render_plan_schema_candidate_v1.0.json"
DEFAULT_OUTPUT_FILENAME = "render_plan_dry_run_15x11_candidate_v0.1.json"

EXPECTED_ARTWORK_IDS = [
    518,
    510,
    525,
    512,
    966,
    1101,
    2008,
    1136,
    396,
    598,
    1048,
    1042,
    1047,
    1050,
    1043,
]
BLOCKED_ARTWORK_IDS = {965}
TECHNICAL_SLIDES = {"Slide06", "Slide07", "Slide08", "Slide11"}

ROLE_BY_SLIDE = {
    "Slide01": "Hero",
    "Slide02": "Atmosphere",
    "Slide03": "Interior",
    "Slide04": "Palette",
    "Slide05": "Details",
    "Slide06": "Sizes",
    "Slide07": "Materials",
    "Slide08": "Completeness",
    "Slide09": "Gift",
    "Slide10": "Closing",
    "Slide11": "Support",
}

COMMERCIAL_LAYER_BY_SLIDE = {
    "Slide01": "PREMIUM_VISUAL_GALLERY",
    "Slide02": "EMOTIONAL_ENGAGEMENT",
    "Slide03": "PREMIUM_VISUAL_GALLERY",
    "Slide04": "PRACTICAL_PRODUCT_EVIDENCE",
    "Slide05": "PREMIUM_VISUAL_GALLERY",
    "Slide06": "PRACTICAL_PRODUCT_EVIDENCE",
    "Slide07": "PRACTICAL_PRODUCT_EVIDENCE",
    "Slide08": "PRACTICAL_PRODUCT_EVIDENCE",
    "Slide09": "EMOTIONAL_ENGAGEMENT",
    "Slide10": "PREMIUM_VISUAL_GALLERY",
    "Slide11": "TRUST_AND_SUPPORT",
}

VARIANT_BINDING_POLICY_BY_SLIDE = {
    "Slide01": "EXACT_CURRENT_SKU_REQUIRED",
    "Slide02": "EXACT_CURRENT_SKU_REQUIRED",
    "Slide03": "EXACT_CURRENT_SKU_REQUIRED",
    "Slide04": "ARTWORK_IDENTITY_WITH_CURRENT_SKU_CONTEXT",
    "Slide05": "ARTWORK_IDENTITY_WITH_CURRENT_SKU_CONTEXT",
    "Slide06": "EXACT_CURRENT_SKU_AND_REGISTERED_SIZE_SET_REQUIRED",
    "Slide07": "VERIFIED_CURRENT_SKU_PRODUCT_FACTS_REQUIRED",
    "Slide08": "VERIFIED_CURRENT_SKU_COMPLETENESS_REQUIRED",
    "Slide09": "ARTWORK_IDENTITY_WITH_CURRENT_SKU_CONTEXT",
    "Slide10": "EXACT_CURRENT_SKU_REQUIRED",
    "Slide11": "VERIFIED_CURRENT_SKU_SUPPORT_FACTS_REQUIRED",
}

GALLERY_WRAP_VIEW_POLICY_BY_SLIDE = {
    "Slide01": "ANGLED_FRONT_PLUS_EXACT_CONTINUOUS_SIDE",
    "Slide02": "ANGLED_FRONT_PLUS_EXACT_CONTINUOUS_OPPOSITE_SIDE",
    "Slide03": "FRONT_VISIBLE_GEOMETRY_IN_PERSPECTIVE",
    "Slide04": "SMALL_FRONT_VISIBLE_CONTEXT",
    "Slide05": "SOURCE_DETAILS_NO_PRODUCT_GEOMETRY_CLAIM",
    "Slide06": "TECHNICAL_FULL_AND_FRONT_GEOMETRY",
    "Slide07": "TECHNICAL_CONTINUOUS_WRAP_CONSTRUCTION",
    "Slide08": "FRONT_VISIBLE_OR_VERIFIED_COMPONENT_CONTEXT",
    "Slide09": "FRONT_VISIBLE_GIFT_CONTEXT",
    "Slide10": "FRONT_VISIBLE_GEOMETRY_IN_PERSPECTIVE",
    "Slide11": "NO_PRODUCT_GEOMETRY_CLAIM",
}

IDENTIFIER_PATTERNS = {
    "product_id": re.compile(r"^PROD-\d+$"),
    "passport_id": re.compile(r"^PASS-\d+$"),
    "sku_id": re.compile(r"^SKU-\d+$"),
}
VCC_PATTERN = re.compile(r"^VCC-[A-Z0-9-]+$")
SIZE_PATTERN = re.compile(
    r"^\s*(?P<width>\d+(?:[.,]\d+)?)\s*[xхXХ×]\s*"
    r"(?P<height>\d+(?:[.,]\d+)?)\s*$"
)
SECRET_KEYS = {
    "api_key",
    "apikey",
    "access_token",
    "refresh_token",
    "password",
    "authorization",
    "private_key",
}
SECRET_VALUE_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{12,}", re.IGNORECASE),
)


class RenderPlanError(RuntimeError):
    """Raised when candidate evidence cannot produce a safe RenderPlan."""


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise RenderPlanError(f"Required input is missing: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RenderPlanError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise RenderPlanError(f"Expected a JSON object in {path}")
    return value


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _unique(values: Iterable[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result


def _walk(value: Any) -> Iterable[tuple[str | None, Any]]:
    if isinstance(value, Mapping):
        for key, child in value.items():
            yield str(key), child
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield None, child
            yield from _walk(child)


def _find_identifier(value: Any, kind: str) -> str | None:
    pattern = IDENTIFIER_PATTERNS[kind]
    for _, child in _walk(value):
        if isinstance(child, str) and pattern.fullmatch(child.strip()):
            return child.strip()
    return None


def _find_vcc_id(value: Any) -> str | None:
    for _, child in _walk(value):
        if isinstance(child, str) and VCC_PATTERN.fullmatch(child.strip()):
            return child.strip()
    return None


def _ordered_confirmed_artwork_ids(confirmation: Mapping[str, Any]) -> list[int]:
    confirmed = confirmation.get("confirmed_profiles")
    if not isinstance(confirmed, list):
        nested = confirmation.get("confirmation")
        if isinstance(nested, Mapping):
            confirmed = nested.get("confirmed_profiles")
    if not isinstance(confirmed, list):
        raise RenderPlanError("Confirmation does not expose confirmed_profiles")

    artwork_ids: list[int] = []
    for profile in confirmed:
        if not isinstance(profile, Mapping):
            raise RenderPlanError("Invalid confirmed profile entry")
        values = profile.get("artwork_ids")
        if not isinstance(values, list):
            values = profile.get("confirmed_artwork_ids")
        if not isinstance(values, list):
            raise RenderPlanError("Confirmed profile has no artwork_ids")
        artwork_ids.extend(int(value) for value in values)

    if artwork_ids != EXPECTED_ARTWORK_IDS:
        raise RenderPlanError(
            "Confirmed artwork order differs from the immutable 15-ID contract: "
            f"{artwork_ids}"
        )
    if len(set(artwork_ids)) != 15 or BLOCKED_ARTWORK_IDS.intersection(artwork_ids):
        raise RenderPlanError("Duplicate or blocked artwork ID in confirmation")
    return artwork_ids


def _index_readiness(
    readiness: Mapping[str, Any],
    expected_artwork_ids: list[int],
) -> dict[int, dict[str, Any]]:
    records = readiness.get("records")
    if not isinstance(records, list):
        raise RenderPlanError("Readiness artifact does not expose records")

    indexed: dict[int, dict[str, Any]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise RenderPlanError("Invalid readiness record")
        artwork_id = int(record.get("artwork_id"))
        if artwork_id in indexed:
            raise RenderPlanError(f"Duplicate readiness record for {artwork_id}")
        indexed[artwork_id] = record

    expected = set(expected_artwork_ids)
    actual = set(indexed)
    if actual != expected:
        raise RenderPlanError(
            "Readiness coverage differs from confirmed scope; "
            f"missing={sorted(expected - actual)}, extra={sorted(actual - expected)}"
        )
    return indexed


def _normalize_slide_id(raw_value: Any, position: int) -> str:
    raw = str(raw_value or "").strip()
    if not raw:
        return f"Slide{position:02d}"
    if re.fullmatch(r"\d{1,2}", raw):
        return f"Slide{int(raw):02d}"
    return raw


def _contract_slides(contract: Mapping[str, Any]) -> list[dict[str, Any]]:
    slides = contract.get("slides")
    if not isinstance(slides, list):
        nested = contract.get("slide_contract")
        if isinstance(nested, Mapping):
            slides = nested.get("slides")
    if not isinstance(slides, list) or len(slides) != 11:
        raise RenderPlanError("The confirmed slide contract must contain 11 slides")

    normalized: list[dict[str, Any]] = []
    for position, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            raise RenderPlanError("Invalid slide contract entry")
        slide_id = _normalize_slide_id(
            slide.get("slide_id") or slide.get("id"),
            position,
        )
        if slide_id != f"Slide{position:02d}":
            raise RenderPlanError(
                f"Slide order mismatch at {position}: received {slide_id}"
            )
        normalized.append(slide)
    return normalized


def _profile_binding(
    binding_manifest: Mapping[str, Any],
    profile_id: str,
) -> dict[str, Any]:
    values = binding_manifest.get("profile_bindings")
    if isinstance(values, Mapping):
        candidate = values.get(profile_id)
        if isinstance(candidate, dict):
            return candidate
    if isinstance(values, list):
        for candidate in values:
            if (
                isinstance(candidate, dict)
                and str(candidate.get("profile_id")) == profile_id
            ):
                return candidate
    raise RenderPlanError(f"No implementation binding for profile {profile_id}")


def _axis_tokens(selection: Mapping[str, Any]) -> dict[str, str]:
    axes = selection.get("recipe_axes")
    if not isinstance(axes, Mapping):
        raise RenderPlanError("Selector result has no recipe_axes")
    result: dict[str, str] = {}
    for value in axes.values():
        if not isinstance(value, str):
            continue
        token = value.strip().upper()
        if re.fullmatch(r"[HASBDT]\d+", token):
            result[token[0]] = token
    missing = set("HASBDT") - set(result)
    if missing:
        raise RenderPlanError(f"Selector recipe is missing axes: {sorted(missing)}")
    return result


def _axis_route_for_slide(
    binding_manifest: Mapping[str, Any],
    axis_name: str,
    token: str,
    slide_id: str,
) -> Any:
    symbolic = binding_manifest.get("symbolic_axis_bindings")
    if not isinstance(symbolic, Mapping):
        return None
    axis = symbolic.get(axis_name)
    if not isinstance(axis, Mapping):
        return None
    route = axis.get(token)
    if not isinstance(route, Mapping):
        return route
    if slide_id in route:
        return route[slide_id]
    slides = route.get("slides")
    if isinstance(slides, Mapping):
        return slides.get(slide_id)
    return None


def _selector_sku_token(record: Mapping[str, Any]) -> tuple[str, str]:
    corporate = record.get("corporate_product_data")
    sku_id = _find_identifier(corporate, "sku_id")
    if sku_id:
        return sku_id, "CORPORATE_SKU_IDENTIFIER"

    operational = record.get("operational_35x44_record")
    if isinstance(operational, Mapping):
        seller_article = operational.get("seller_article")
        if isinstance(seller_article, str) and seller_article.strip():
            return seller_article.strip(), "OPERATIONAL_SELLER_ARTICLE_NOT_RELEASE_SKU"

    raise RenderPlanError(
        f"No deterministic existing selector token for artwork {record.get('artwork_id')}"
    )


def _normalized_number(value: float) -> float | int:
    return int(value) if value.is_integer() else value


def _ratio_label(width: float | int, height: float | int) -> str:
    if width <= 0 or height <= 0:
        raise RenderPlanError("Ratio dimensions must be positive")
    ratio = Fraction(str(width)) / Fraction(str(height))
    return f"{ratio.numerator}:{ratio.denominator}"


def _parse_size(label: Any) -> tuple[float | None, float | None, str | None]:
    if not isinstance(label, str):
        return None, None, None
    match = SIZE_PATTERN.fullmatch(label)
    if not match:
        return None, None, None
    width = float(match.group("width").replace(",", "."))
    height = float(match.group("height").replace(",", "."))
    width_out = _normalized_number(width)
    height_out = _normalized_number(height)
    return width_out, height_out, _ratio_label(width_out, height_out)


def _gallery_wrap_geometry(
    full_width_cm: float | int | None,
    full_height_cm: float | int | None,
) -> dict[str, Any]:
    if full_width_cm is None or full_height_cm is None:
        raise RenderPlanError(
            "Gallery-wrap geometry requires parseable full-image dimensions"
        )
    if (
        full_width_cm <= 2 * GALLERY_WRAP_EDGE_CM
        or full_height_cm <= 2 * GALLERY_WRAP_EDGE_CM
    ):
        raise RenderPlanError(
            "Full-image dimensions are too small for 1 cm wrap on every side"
        )

    front_width_cm = _normalized_number(
        float(full_width_cm) - 2 * GALLERY_WRAP_EDGE_CM
    )
    front_height_cm = _normalized_number(
        float(full_height_cm) - 2 * GALLERY_WRAP_EDGE_CM
    )
    right = _normalized_number(float(full_width_cm) - GALLERY_WRAP_EDGE_CM)
    bottom = _normalized_number(float(full_height_cm) - GALLERY_WRAP_EDGE_CM)

    return {
        "size_semantics": GALLERY_WRAP_SIZE_SEMANTICS,
        "full_image_width_cm": full_width_cm,
        "full_image_height_cm": full_height_cm,
        "wrap_edge_cm_each_side": GALLERY_WRAP_EDGE_CM,
        "wrap_mode": GALLERY_WRAP_MODE,
        "front_visible_width_cm": front_width_cm,
        "front_visible_height_cm": front_height_cm,
        "full_image_ratio": _ratio_label(full_width_cm, full_height_cm),
        "front_visible_ratio": _ratio_label(
            front_width_cm,
            front_height_cm,
        ),
        "front_source_region_cm": {
            "left": GALLERY_WRAP_EDGE_CM,
            "top": GALLERY_WRAP_EDGE_CM,
            "right": right,
            "bottom": bottom,
        },
        "edge_source_policy": "EXACT_CONTINUOUS_SOURCE_STRIPS_ONLY",
        "mirror_wrap_allowed": False,
        "stretched_wrap_allowed": False,
        "solid_or_generated_wrap_allowed": False,
        "runtime_geometry_calculation_implemented": True,
        "source_region_continuity_verified": False,
        "release_eligible": False,
    }


def _normalized_canvas(contract: Mapping[str, Any]) -> dict[str, Any]:
    candidate = contract.get("canvas")
    if candidate is None:
        set_contract = contract.get("set_contract")
        if isinstance(set_contract, Mapping):
            candidate = set_contract.get("canvas")

    if (
        isinstance(candidate, list)
        and len(candidate) == 2
        and all(isinstance(value, (int, float)) for value in candidate)
    ):
        width, height = int(candidate[0]), int(candidate[1])
    elif isinstance(candidate, Mapping):
        width = int(candidate.get("width_px") or candidate.get("width") or 1200)
        height = int(candidate.get("height_px") or candidate.get("height") or 1600)
    else:
        width, height = 1200, 1600

    if (width, height) != (1200, 1600):
        raise RenderPlanError(
            f"Canvas must remain 1200 x 1600 (3:4), received {width} x {height}"
        )
    return {
        "width_px": width,
        "height_px": height,
        "ratio": "3:4",
        "purpose": "FINISHED_MARKETPLACE_CARD_WITH_ALL_INFOGRAPHICS",
    }


def _copy_contract_field(slide: Mapping[str, Any], *names: str) -> Any:
    for name in names:
        if name in slide:
            return slide[name]
    return []


def _build_slides(
    contract_slides: list[dict[str, Any]],
    canvas: Mapping[str, Any],
    selection: Mapping[str, Any],
    binding_manifest: Mapping[str, Any],
) -> list[dict[str, Any]]:
    tokens = _axis_tokens(selection)
    selected_route = selection.get("selected_visual_route")
    slides: list[dict[str, Any]] = []

    for sequence, source in enumerate(contract_slides, start=1):
        slide_id = _normalize_slide_id(
            source.get("slide_id") or source.get("id"),
            sequence,
        )
        visual_routes = {
            "recipe_axis_tokens": dict(tokens),
            "selector_visual_route": selected_route,
            "angle_route": _axis_route_for_slide(
                binding_manifest, "angle", tokens["A"], slide_id
            ),
            "background_route": _axis_route_for_slide(
                binding_manifest, "background", tokens["B"], slide_id
            ),
            "detail_route": _axis_route_for_slide(
                binding_manifest, "details", tokens["D"], slide_id
            ),
            "text_route": _axis_route_for_slide(
                binding_manifest, "text", tokens["T"], slide_id
            ),
        }
        slides.append(
            {
                "slide_id": slide_id,
                "sequence": sequence,
                "role": str(source.get("role") or ROLE_BY_SLIDE[slide_id]),
                "buyer_question": source.get("buyer_question"),
                "commercial_layer": COMMERCIAL_LAYER_BY_SLIDE[slide_id],
                "technical": slide_id in TECHNICAL_SLIDES,
                "required_inputs": _copy_contract_field(
                    source, "required", "required_inputs"
                ),
                "composition": _copy_contract_field(
                    source, "composition", "composition_rules"
                ),
                "forbidden": _copy_contract_field(
                    source, "forbidden", "forbidden_content"
                ),
                "canvas": dict(canvas),
                "variant_binding_policy": VARIANT_BINDING_POLICY_BY_SLIDE[slide_id],
                "artwork_fit_policy": (
                    "CONTAIN_NO_STRETCH_NO_ASPECT_RATIO_SUBSTITUTION"
                ),
                "gallery_wrap_geometry_ref": (
                    "artwork_geometry.gallery_wrap_geometry"
                ),
                "gallery_wrap_view_policy": (
                    GALLERY_WRAP_VIEW_POLICY_BY_SLIDE[slide_id]
                ),
                "visual_routes": visual_routes,
                "placeholder_policy": (
                    "TECHNICAL_PREVIEW_ONLY_IF_SEPARATELY_AUTHORIZED"
                    if slide_id in TECHNICAL_SLIDES
                    else "NO_PLACEHOLDER_OR_FALLBACK"
                ),
                "inherits_plan_blockers": True,
                "plan_status": "BLOCKED_NO_RENDER",
            }
        )
    return slides


def _record_blockers(
    record: Mapping[str, Any],
    profile_binding: Mapping[str, Any],
) -> list[str]:
    blockers = [
        "AUTHORITATIVE_REGISTRY_RECONCILIATION_REQUIRED",
        "ARTWORK_TO_PRODUCT_MAPPING_NOT_HASH_PINNED",
        "PRODUCT_SKU_GATE_NOT_PASSED",
        "RELEASE_GATE_NOT_PASSED",
        "VARIANT_COMPATIBILITY_NOT_APPROVED",
        "GALLERY_WRAP_SOURCE_CONTINUITY_NOT_VISUALLY_VERIFIED",
        "GALLERY_WRAP_RELEASE_EVIDENCE_NOT_APPROVED",
    ]

    asset_status = str(profile_binding.get("asset_status") or "").upper()
    asset_pack = profile_binding.get("asset_pack")
    if asset_status != "READY" or not asset_pack:
        blockers.extend(
            [
                "PROFILE_ASSET_PACK_MISSING",
                "GENERATION_DISABLED_BY_BINDING",
            ]
        )

    corporate = record.get("corporate_product_data")
    if not _find_identifier(corporate, "product_id"):
        blockers.append("APPROVED_PRODUCT_IDENTITY_NOT_AVAILABLE")
    if not _find_identifier(corporate, "passport_id"):
        blockers.append("APPROVED_PRODUCT_PASSPORT_NOT_AVAILABLE")
    if not _find_identifier(corporate, "sku_id"):
        blockers.append("CORPORATE_SKU_LINK_NOT_AVAILABLE")

    source = record.get("source_image")
    if not isinstance(source, Mapping) or source.get("source_exists") is not True:
        blockers.append("SOURCE_IMAGE_MISSING")

    operational = record.get("operational_35x44_record")
    if isinstance(operational, Mapping):
        frozen_values = " ".join(
            str(value)
            for key, value in operational.items()
            if "frozen" in str(key).lower() or "permission" in str(key).lower()
        ).upper()
        if "FROZEN" in frozen_values:
            blockers.append("WB_GROUP_CHANGE_FROZEN")
        if "PERMISSION" in frozen_values or "OWNER" in frozen_values:
            blockers.append("WB_OWNER_PERMISSION_REQUIRED")

    return _unique(blockers)


def _build_plan(
    artwork_id: int,
    record: dict[str, Any],
    selector_bundle: Any,
    contract: Mapping[str, Any],
    contract_slides: list[dict[str, Any]],
    binding_manifest: Mapping[str, Any],
    loaded_bindings: Any,
) -> dict[str, Any]:
    selector_token, token_authority = _selector_sku_token(record)
    selection = select_group_profile(
        selector_bundle,
        artwork_id=artwork_id,
        sku_id=selector_token,
    )
    profile_id = str(selection.get("profile_id"))
    profile_version = str(selection.get("profile_version"))
    vcc_id = _find_vcc_id(selection)
    if not profile_id or not profile_version or not vcc_id:
        raise RenderPlanError(f"Incomplete selector result for artwork {artwork_id}")

    resolved_binding = resolve_candidate_binding(selection, loaded_bindings)
    raw_profile_binding = _profile_binding(binding_manifest, profile_id)
    blockers = _record_blockers(record, raw_profile_binding)

    operational = record.get("operational_35x44_record")
    if not isinstance(operational, dict):
        operational = {}
    corporate = record.get("corporate_product_data")
    if not isinstance(corporate, dict):
        corporate = {}
    source = record.get("source_image")
    if not isinstance(source, dict):
        source = {}

    size_label = operational.get("size")
    width_cm, height_cm, physical_ratio = _parse_size(size_label)
    gallery_wrap_geometry = _gallery_wrap_geometry(width_cm, height_cm)
    corporate_chain = {
        "product_id": _find_identifier(corporate, "product_id"),
        "passport_id": _find_identifier(corporate, "passport_id"),
        "sku_id": _find_identifier(corporate, "sku_id"),
    }
    corporate_chain_present = all(corporate_chain.values())
    canvas = _normalized_canvas(contract)

    return {
        "render_plan_id": f"RP-{artwork_id}-V0.1",
        "media_master_id": f"MM-{artwork_id}-V1",
        "artwork_id": artwork_id,
        "profile_id": profile_id,
        "profile_version": profile_version,
        "vcc_id": vcc_id,
        "plan_status": "BLOCKED_NO_RENDER",
        "selector_sku_token": selector_token,
        "selector_sku_token_authority": token_authority,
        "canvas": canvas,
        "artwork_geometry": {
            "current_operational_size_label": size_label,
            "width_cm": width_cm,
            "height_cm": height_cm,
            "physical_ratio": physical_ratio,
            "size_semantics": GALLERY_WRAP_SIZE_SEMANTICS,
            "full_image_width_cm": width_cm,
            "full_image_height_cm": height_cm,
            "front_visible_width_cm": gallery_wrap_geometry[
                "front_visible_width_cm"
            ],
            "front_visible_height_cm": gallery_wrap_geometry[
                "front_visible_height_cm"
            ],
            "full_image_ratio": gallery_wrap_geometry["full_image_ratio"],
            "front_visible_ratio": gallery_wrap_geometry[
                "front_visible_ratio"
            ],
            "gallery_wrap_geometry": gallery_wrap_geometry,
            "is_universal_artwork_ratio": False,
            "other_registered_sizes_may_exist": True,
            "fit_policy": (
                "CONTAIN_NO_STRETCH_NO_FALSE_3_TO_4_PRODUCT_REPRESENTATION"
            ),
        },
        "variant_binding": {
            "corporate_chain_present": corporate_chain_present,
            "corporate_chain": corporate_chain,
            "data_status": (
                "CORPORATE_CHAIN_PRESENT_BUT_RELEASE_BLOCKED"
                if corporate_chain_present
                else "OPERATIONAL_ONLY_NOT_CORPORATE_SKU"
            ),
            "compatibility_status": "NOT_APPROVED",
            "current_operational_evidence_only": True,
        },
        "selection": selection,
        "resolved_implementation_binding": resolved_binding,
        "profile_asset_binding": raw_profile_binding,
        "data_evidence": {
            "source_image": source,
            "operational_35x44_record": operational,
            "corporate_product_data": corporate,
            "authority_note": (
                "Readiness evidence is preserved verbatim; it does not reconcile "
                "the two registry copies or create an artwork-to-product mapping."
            ),
        },
        "set_constraints": {
            "logical_slide_count": 11,
            "release_assets_per_sku": 11,
            "commercial_system": [
                "PREMIUM_VISUAL_GALLERY",
                "EMOTIONAL_ENGAGEMENT",
                "PRACTICAL_PRODUCT_EVIDENCE",
                "TRUST_AND_SUPPORT",
            ],
            "non_duplication": contract.get("non_duplication"),
            "artwork_frequency": contract.get("artwork_frequency"),
            "technical_subsystem": contract.get("technical_subsystem"),
        },
        "slides": _build_slides(
            contract_slides,
            canvas,
            selection,
            binding_manifest,
        ),
        "blockers": blockers,
        "release": {
            "media_master_generation_allowed": False,
            "wb_package_generation_allowed": False,
            "wb_upload_allowed": False,
            "reason": (
                "All blockers must be closed through Product/SKU and Release Gates."
            ),
        },
    }


def _assert_safe_output(value: Any) -> None:
    for key, child in _walk(value):
        if key is not None and key.lower() in SECRET_KEYS:
            raise RenderPlanError(f"Secret-bearing field is forbidden: {key}")
        if isinstance(child, str):
            for pattern in SECRET_VALUE_PATTERNS:
                if pattern.search(child):
                    raise RenderPlanError("Potential secret detected in RenderPlan")
            if child.lower().startswith(("http://", "https://")):
                raise RenderPlanError(
                    "Remote URL detected; candidate RenderPlan must remain local-only"
                )


def build_render_plan_bundle(base_dir: str | Path) -> dict[str, Any]:
    base = Path(base_dir).resolve()
    paths = {
        "profiles": base / PROFILE_FILENAME,
        "confirmation": base / CONFIRMATION_FILENAME,
        "contract": base / CONTRACT_FILENAME,
        "bindings": base / BINDING_FILENAME,
        "readiness": base / READINESS_FILENAME,
        "schema": base / SCHEMA_FILENAME,
    }
    for path in paths.values():
        if not path.is_file():
            raise RenderPlanError(f"Required input is missing: {path}")

    confirmation = _read_json(paths["confirmation"])
    contract = _read_json(paths["contract"])
    binding_manifest = _read_json(paths["bindings"])
    readiness = _read_json(paths["readiness"])
    expected_ids = _ordered_confirmed_artwork_ids(confirmation)
    records = _index_readiness(readiness, expected_ids)
    slides = _contract_slides(contract)

    selector_bundle = load_confirmed_profile_bundle(base)
    loaded_bindings = load_binding_manifest(paths["bindings"], selector_bundle)

    plans = [
        _build_plan(
            artwork_id=artwork_id,
            record=records[artwork_id],
            selector_bundle=selector_bundle,
            contract=contract,
            contract_slides=slides,
            binding_manifest=binding_manifest,
            loaded_bindings=loaded_bindings,
        )
        for artwork_id in expected_ids
    ]

    result: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "artifact_type": ARTIFACT_TYPE,
        "artifact_status": ARTIFACT_STATUS,
        "scope": {
            "purpose": "DETERMINISTIC_NON_RENDERING_15_X_11_PLAN",
            "project_knowledge_status": "TEMPORARY_CANDIDATE_NOT_APPROVED",
            "exact_artwork_ids": expected_ids,
            "blocked_artwork_ids": sorted(BLOCKED_ARTWORK_IDS),
        },
        "runtime_policy": {
            "local_only": True,
            "network_used": False,
            "external_api_called": False,
            "future_api_use_policy": (
                "PERMITTED_ONLY_WITH_SECRET_AND_DATA_PROTECTION"
            ),
            "secrets_embedded": False,
            "profile_fallback_allowed": False,
            "asset_fallback_allowed": False,
            "aspect_ratio_substitution_allowed": False,
            "gallery_wrap_size_semantics": GALLERY_WRAP_SIZE_SEMANTICS,
            "gallery_wrap_edge_cm_each_side": GALLERY_WRAP_EDGE_CM,
            "gallery_wrap_mode": GALLERY_WRAP_MODE,
            "front_visible_geometry_derived": True,
            "source_continuity_visual_qa_performed": False,
            "image_rendering_performed": False,
            "heavy_work_min_available_memory_gb": 1.0,
            "dirty_repository_policy": "READ_ONLY_NO_STAGE_NO_COMMIT",
        },
        "input_artifacts": [
            {"filename": path.name, "sha256": _sha256_file(path)}
            for path in paths.values()
        ],
        "summary": {
            "artwork_count": len(plans),
            "logical_slides_per_artwork": 11,
            "slide_instruction_count": sum(len(plan["slides"]) for plan in plans),
            "blocked_plan_count": sum(
                plan["plan_status"] == "BLOCKED_NO_RENDER" for plan in plans
            ),
            "media_master_generation_allowed_count": sum(
                plan["release"]["media_master_generation_allowed"]
                for plan in plans
            ),
            "wb_release_allowed_count": sum(
                plan["release"]["wb_upload_allowed"] for plan in plans
            ),
            "corporate_chain_present_count": sum(
                plan["variant_binding"]["corporate_chain_present"]
                for plan in plans
            ),
            "gallery_wrap_geometry_derived_count": sum(
                plan["artwork_geometry"]["gallery_wrap_geometry"][
                    "runtime_geometry_calculation_implemented"
                ]
                for plan in plans
            ),
            "gallery_wrap_source_continuity_verified_count": sum(
                plan["artwork_geometry"]["gallery_wrap_geometry"][
                    "source_region_continuity_verified"
                ]
                for plan in plans
            ),
        },
        "plans": plans,
    }
    _assert_safe_output(result)
    result["canonical_payload_sha256"] = hashlib.sha256(
        _canonical_bytes(result)
    ).hexdigest()
    return result


def write_render_plan_bundle(
    base_dir: str | Path,
    output_path: str | Path | None = None,
) -> tuple[Path, dict[str, Any]]:
    base = Path(base_dir).resolve()
    output = (
        Path(output_path).resolve()
        if output_path is not None
        else base / DEFAULT_OUTPUT_FILENAME
    )
    payload = build_render_plan_bundle(base)
    output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return output, payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a local-only, blocked HOLSTORY RenderPlan dry run."
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    output, payload = write_render_plan_bundle(args.base_dir, args.output)
    summary = payload["summary"]
    print(
        json.dumps(
            {
                "output": str(output),
                "artwork_count": summary["artwork_count"],
                "slide_instruction_count": summary["slide_instruction_count"],
                "blocked_plan_count": summary["blocked_plan_count"],
                "image_rendering_performed": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
