"""
Engineering candidate requiring review; not approved Project Knowledge.

Build a local-only HOLSTORY generation preflight from the confirmed scope,
mapping confirmations, profile asset-pack registry, RenderPlans, registry
authority decision, release state, and current available memory. The engine
never renders, uploads, calls a network service, or invents missing data.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence


SCHEMA_VERSION = "0.1-candidate"
ARTIFACT_TYPE = "HOLSTORY_PROFILE_AWARE_GENERATION_PREFLIGHT"
PROJECT_KNOWLEDGE_STATUS = "ENGINEERING_CANDIDATE_REVIEW_REQUIRED"
RETIRED_IMAGE_MEMORY_THRESHOLD_MB = 1024
CORPORATE_REGISTRY_SHA256 = (
    "9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9"
)
EXPECTED_PROFILE_ARTWORKS = {
    "GP-CEREMONIAL-FIGURE-01": [518, 510, 525, 512, 966],
    "GP-LIGHT-LARGE-FLORAL-01": [1101, 2008, 1136, 396, 598],
    "GP-URBAN-REFLECTIONS-01": [1048, 1042, 1047, 1050, 1043],
}
EXPECTED_PACKS = {
    "GP-CEREMONIAL-FIGURE-01": "ASSET-PACK-CEREMONIAL-FIGURE-01",
    "GP-LIGHT-LARGE-FLORAL-01": "ASSET-PACK-LIGHT-LARGE-FLORAL-01",
    "GP-URBAN-REFLECTIONS-01": "ASSET-PACK-URBAN-REFLECTIONS-01",
}
DEFAULT_FILES = {
    "group_profile_confirmation": "group_profiles_confirmation_v1.0.json",
    "visual_direction_confirmation": (
        "profile_visual_directions_confirmation_v1.0.json"
    ),
    "generation_policy": "profile_aware_generation_policy_candidate_v0.1.json",
    "registry_confirmation": "registry_reconciliation_confirmation_v1.0.json",
    "product_readiness": "pilot_product_data_readiness_v0.1.json",
    "asset_pack_registry": (
        "profile_asset_packs/"
        "profile_asset_pack_registry_report_candidate_v0.1.json"
    ),
    "render_plan": "render_plan_dry_run_15x11_candidate_v0.1.json",
    "release_state": "release_gate_state_machine_candidate_v0.1.json",
}
DEFAULT_MAPPING_FILES = [
    "artwork_product_sku_mapping_confirmation_525_v1.0.json"
]
READY_RENDER_STATUSES = {
    "READY",
    "READY_FOR_LOCAL_RENDER",
    "READY_FOR_MEDIA_MASTER",
}
BOUND_REGISTRY_STATUSES = {
    "ACCEPTED_HASH_PINNED_AND_GENERATOR_BOUND",
    "PROMOTED_HASH_PINNED_AND_GENERATOR_BOUND",
}


class PreflightError(ValueError):
    """Raised when preflight evidence is missing, inconsistent, or unsafe."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightError(message)


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PreflightError(f"Cannot load {path.name}: {exc}") from exc
    _require(isinstance(value, dict), f"{path.name} must contain an object")
    return value


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _as_artwork_id(value: Any, label: str) -> int:
    try:
        artwork_id = int(value)
    except (TypeError, ValueError) as exc:
        raise PreflightError(f"{label} must be an integer artwork id") from exc
    _require(artwork_id > 0, f"{label} must be positive")
    return artwork_id


def _expected_artwork_ids() -> list[int]:
    return [
        artwork_id
        for profile_id in EXPECTED_PROFILE_ARTWORKS
        for artwork_id in EXPECTED_PROFILE_ARTWORKS[profile_id]
    ]


def _expected_profile_for(artwork_id: int) -> str:
    for profile_id, artwork_ids in EXPECTED_PROFILE_ARTWORKS.items():
        if artwork_id in artwork_ids:
            return profile_id
    raise PreflightError(f"Artwork {artwork_id} is outside confirmed scope")


def detect_available_memory_mb() -> float | None:
    """Return available physical memory without spawning a heavy process."""
    if os.name == "nt":
        class MemoryStatusEx(ctypes.Structure):
            _fields_ = [
                ("length", ctypes.c_ulong),
                ("memory_load", ctypes.c_ulong),
                ("total_phys", ctypes.c_ulonglong),
                ("avail_phys", ctypes.c_ulonglong),
                ("total_page_file", ctypes.c_ulonglong),
                ("avail_page_file", ctypes.c_ulonglong),
                ("total_virtual", ctypes.c_ulonglong),
                ("avail_virtual", ctypes.c_ulonglong),
                ("avail_extended_virtual", ctypes.c_ulonglong),
            ]

        status = MemoryStatusEx()
        status.length = ctypes.sizeof(MemoryStatusEx)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return round(status.avail_phys / (1024 * 1024), 1)
        return None
    try:
        pages = os.sysconf("SC_AVPHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        return round((pages * page_size) / (1024 * 1024), 1)
    except (AttributeError, OSError, ValueError):
        return None


def _memory_telemetry(available_memory_mb: float | None) -> dict[str, Any]:
    """Report available memory without using the retired 1 GB generation gate."""

    measured_memory = (
        float(available_memory_mb)
        if available_memory_mb is not None
        else detect_available_memory_mb()
    )
    _require(
        measured_memory is None or measured_memory >= 0,
        "Available memory cannot be negative",
    )
    if available_memory_mb is not None:
        source = "EXPLICIT_VALUE"
    elif measured_memory is not None:
        source = "LOCAL_OS_QUERY"
    else:
        source = "UNAVAILABLE_TELEMETRY_ONLY"
    return {
        "available_memory_mb": measured_memory,
        "minimum_required_mb": None,
        "retired_threshold_mb": RETIRED_IMAGE_MEMORY_THRESHOLD_MB,
        "source": source,
        "status": "NOT_A_GATE",
        "telemetry_status": "OBSERVED" if measured_memory is not None else "UNAVAILABLE",
        "is_generation_gate": False,
        "must_refresh_immediately_before_image_or_heavy_work": False,
    }


def _validate_scope(
    group_confirmation: Mapping[str, Any],
    visual_confirmation: Mapping[str, Any],
) -> dict[str, Any]:
    _require(
        group_confirmation.get("artifact_status") == "CONFIRMED",
        "Group Profile confirmation is not confirmed",
    )
    _require(
        visual_confirmation.get("artifact_status") == "CONFIRMED",
        "Visual direction confirmation is not confirmed",
    )
    group_profiles = group_confirmation.get("confirmed_profiles")
    visual_profiles = visual_confirmation.get("confirmed_profiles")
    _require(isinstance(group_profiles, list), "Confirmed profiles are missing")
    _require(isinstance(visual_profiles, list), "Visual profiles are missing")

    def index_profiles(values: Sequence[Mapping[str, Any]]) -> dict[str, list[int]]:
        result: dict[str, list[int]] = {}
        for profile in values:
            profile_id = profile.get("profile_id")
            ids = [
                _as_artwork_id(value, f"{profile_id}.artwork_ids")
                for value in profile.get("artwork_ids", [])
            ]
            _require(profile_id not in result, f"Duplicate profile {profile_id}")
            result[str(profile_id)] = ids
        return result

    group_index = index_profiles(group_profiles)
    visual_index = index_profiles(visual_profiles)
    _require(group_index == EXPECTED_PROFILE_ARTWORKS, "Confirmed Group Profile scope drift")
    _require(visual_index == EXPECTED_PROFILE_ARTWORKS, "Visual direction scope drift")
    expected_ids = _expected_artwork_ids()
    _require(len(expected_ids) == 15 and len(set(expected_ids)) == 15, "Scope must be 15 unique artworks")
    _require(966 in expected_ids, "Artwork 966 is required")
    _require(965 not in expected_ids, "Artwork 965 is forbidden")
    immutable = visual_confirmation.get("immutable_scope", {})
    _require(immutable.get("logical_slides_per_set") == 11, "Exactly 11 slides are required")
    _require(
        visual_confirmation.get("confirmation_effect", {}).get(
            "visual_direction_gate_passed"
        )
        is True,
        "Visual direction gate is not passed",
    )
    return {
        "profile_count": 3,
        "artwork_count": 15,
        "logical_slides_per_artwork": 11,
        "exact_artwork_ids": expected_ids,
        "artwork_966_required_and_present": True,
        "artwork_965_forbidden_and_absent": True,
        "visual_direction_gate_passed": True,
    }


def _validate_policy(policy: Mapping[str, Any]) -> dict[str, Any]:
    hard_blocks = policy.get("hard_blocks", {})
    required_blocks = [
        "missing_or_wrong_profile_pack",
        "missing_product_passport_sku",
        "aspect_ratio_substitution",
        "automatic_fallback",
        "missing_gallery_wrap_geometry",
    ]
    _require(
        all(hard_blocks.get(name) is True for name in required_blocks),
        "Generation policy is missing a mandatory hard block",
    )
    _require(
        hard_blocks.get("available_memory_is_not_a_gate") is True,
        "Generation policy must mark available memory as telemetry, not a gate",
    )
    canvas = policy.get("geometry_policy", {}).get("output_canvas", {})
    _require(
        canvas.get("width_px") == 1200
        and canvas.get("height_px") == 1600
        and canvas.get("ratio") == "3:4",
        "Finished card canvas must be 1200x1600 (3:4)",
    )
    return {
        "hard_blocks_present": True,
        "card_canvas": {"width_px": 1200, "height_px": 1600, "ratio": "3:4"},
        "card_canvas_is_product_ratio": False,
        "automatic_fallback_allowed": False,
        "aspect_ratio_substitution_allowed": False,
    }


def _validate_registry_confirmation(value: Mapping[str, Any]) -> dict[str, Any]:
    decision = value.get("confirmed_decision", {})
    authority = decision.get("corporate_data_authority_snapshot", {})
    observed_hash = str(authority.get("sha256") or "").upper()
    authority_confirmed = (
        value.get("artifact_status") == "CONFIRMED"
        and observed_hash == CORPORATE_REGISTRY_SHA256
    )
    _require(authority_confirmed, "Corporate registry authority hash is not confirmed")
    full_status = str(decision.get("full_canonical_workbook_status") or "")
    generator_bound = full_status in BOUND_REGISTRY_STATUSES
    return {
        "corporate_authority_confirmed": True,
        "corporate_registry_sha256": observed_hash,
        "reconciled_registry_status": full_status,
        "reconciled_registry_accepted_and_generator_bound": generator_bound,
        "gate_status": "PASS" if generator_bound else "BLOCKED_NOT_ACCEPTED_OR_BOUND",
    }


def _index_mapping_confirmations(
    values: Sequence[Mapping[str, Any]],
) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    for value in values:
        _require(value.get("artifact_status") == "CONFIRMED", "Mapping is not confirmed")
        mapping = value.get("mapping", {})
        artwork_id = _as_artwork_id(mapping.get("artwork_id"), "mapping.artwork_id")
        _require(artwork_id in _expected_artwork_ids(), f"Unexpected mapping for {artwork_id}")
        _require(artwork_id not in result, f"Duplicate mapping for {artwork_id}")
        profile_id = mapping.get("profile_id")
        _require(profile_id == _expected_profile_for(artwork_id), f"Wrong profile mapping for {artwork_id}")
        authority_hash = str(
            value.get("authority_evidence", {}).get(
                "corporate_data_snapshot_sha256"
            )
            or ""
        ).upper()
        _require(authority_hash == CORPORATE_REGISTRY_SHA256, f"Wrong authority hash for {artwork_id}")
        for field in ("product_id", "passport_id", "sku_id"):
            _require(mapping.get(field), f"{field} is missing for artwork {artwork_id}")
        effect = value.get("confirmation_effect", {})
        _require(effect.get("corporate_chain_present") is True, f"Corporate chain is not confirmed for {artwork_id}")
        result[artwork_id] = {
            "mapping_id": value.get("mapping_id"),
            "profile_id": profile_id,
            "product_id": mapping["product_id"],
            "passport_id": mapping["passport_id"],
            "sku_id": mapping["sku_id"],
            "authority_sha256": authority_hash,
            "mapping_gate": "PASS_CONFIRMED",
        }
    return result


def _index_asset_packs(value: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    _require(
        value.get("artifact_type") == "HOLSTORY_PROFILE_ASSET_PACK_REGISTRY_REPORT",
        "Wrong asset-pack registry artifact",
    )
    report = value.get("report", {})
    reports = report.get("reports")
    _require(isinstance(reports, list) and len(reports) == 3, "Exactly three asset-pack reports required")
    result: dict[str, dict[str, Any]] = {}
    for item in reports:
        profile_id = item.get("profile_id")
        _require(profile_id in EXPECTED_PROFILE_ARTWORKS, f"Unexpected asset-pack profile {profile_id}")
        _require(profile_id not in result, f"Duplicate asset-pack profile {profile_id}")
        _require(item.get("pack_id") == EXPECTED_PACKS[profile_id], f"Wrong pack for {profile_id}")
        result[profile_id] = {
            "pack_id": item["pack_id"],
            "gate_status": item.get("gate_status"),
            "generation_allowed": item.get("generation_allowed") is True,
            "present_slot_count": item.get("present_slot_count"),
            "missing_slot_count": item.get("missing_slot_count"),
            "errors": list(item.get("errors") or []),
        }
    _require(set(result) == set(EXPECTED_PROFILE_ARTWORKS), "Asset-pack profile set drift")
    return result


def _index_product_readiness(value: Mapping[str, Any]) -> dict[int, dict[str, Any]]:
    records = value.get("records")
    _require(isinstance(records, list), "Product readiness records are missing")
    result: dict[int, dict[str, Any]] = {}
    for record in records:
        artwork_id = _as_artwork_id(record.get("artwork_id"), "readiness.artwork_id")
        if artwork_id not in _expected_artwork_ids():
            continue
        _require(artwork_id not in result, f"Duplicate readiness row for {artwork_id}")
        source = record.get("source_image", {})
        operational = record.get("operational_35x44_record", {})
        _require(source.get("source_exists") is True, f"Source image is missing for {artwork_id}")
        _require(source.get("sha256"), f"Source SHA-256 is missing for {artwork_id}")
        _require(operational.get("size"), f"Operational size evidence is missing for {artwork_id}")
        result[artwork_id] = {
            "source_sha256": str(source["sha256"]).upper(),
            "source_pixels": source.get("pixels"),
            "operational_size_evidence": operational.get("size"),
            "operational_evidence_is_corporate_mapping": False,
        }
    _require(set(result) == set(_expected_artwork_ids()), "Product readiness scope must contain exact 15 artworks")
    return result


def _index_render_plans(value: Mapping[str, Any]) -> dict[int, dict[str, Any]]:
    summary = value.get("summary", {})
    _require(summary.get("artwork_count") == 15, "RenderPlan must cover 15 artworks")
    _require(summary.get("logical_slides_per_artwork") == 11, "RenderPlan must use 11 slides")
    _require(summary.get("slide_instruction_count") == 165, "RenderPlan must contain 165 slide instructions")
    plans = value.get("plans")
    _require(isinstance(plans, list) and len(plans) == 15, "Exactly 15 RenderPlans required")
    result: dict[int, dict[str, Any]] = {}
    for plan in plans:
        artwork_id = _as_artwork_id(plan.get("artwork_id"), "render_plan.artwork_id")
        _require(artwork_id in _expected_artwork_ids(), f"Unexpected RenderPlan {artwork_id}")
        _require(artwork_id not in result, f"Duplicate RenderPlan {artwork_id}")
        profile_id = plan.get("profile_id")
        _require(profile_id == _expected_profile_for(artwork_id), f"Wrong RenderPlan profile for {artwork_id}")
        slides = plan.get("slides")
        _require(isinstance(slides, list) and len(slides) == 11, f"Artwork {artwork_id} must have 11 slide instructions")
        release = plan.get("release", {})
        geometry = plan.get("artwork_geometry", {}).get("gallery_wrap_geometry", {})
        result[artwork_id] = {
            "profile_id": profile_id,
            "plan_status": plan.get("plan_status"),
            "structural_slide_count": len(slides),
            "structural_gate": "PASS",
            "blockers": list(plan.get("blockers") or []),
            "media_master_generation_allowed": (
                release.get("media_master_generation_allowed") is True
            ),
            "wb_upload_allowed": release.get("wb_upload_allowed") is True,
            "corporate_chain": plan.get("variant_binding", {}).get(
                "corporate_chain"
            ),
            "gallery_wrap_geometry_derived": (
                geometry.get("runtime_geometry_calculation_implemented") is True
            ),
            "gallery_wrap_source_continuity_verified": (
                geometry.get("source_region_continuity_verified") is True
            ),
        }
    _require(set(result) == set(_expected_artwork_ids()), "RenderPlan scope drift")
    return result


def _mapping_matches_plan(
    mapping: Mapping[str, Any] | None,
    plan: Mapping[str, Any],
) -> bool:
    if mapping is None:
        return False
    chain = plan.get("corporate_chain")
    if not isinstance(chain, Mapping):
        return False
    return all(
        chain.get(field) == mapping.get(field)
        for field in ("product_id", "passport_id", "sku_id")
    )


def build_preflight_report(
    base_dir: str | Path,
    available_memory_mb: float | None = None,
    mapping_confirmation_paths: Sequence[str | Path] | None = None,
) -> dict[str, Any]:
    base = Path(base_dir).resolve()
    paths = {name: base / relative for name, relative in DEFAULT_FILES.items()}
    mapping_paths = [
        (Path(path) if Path(path).is_absolute() else base / path)
        for path in (mapping_confirmation_paths or DEFAULT_MAPPING_FILES)
    ]
    for path in [*paths.values(), *mapping_paths]:
        _require(path.is_file(), f"Required input is missing: {path}")

    values = {name: _load_json(path) for name, path in paths.items()}
    mappings = [_load_json(path) for path in mapping_paths]
    scope = _validate_scope(
        values["group_profile_confirmation"],
        values["visual_direction_confirmation"],
    )
    policy = _validate_policy(values["generation_policy"])
    registry = _validate_registry_confirmation(values["registry_confirmation"])
    mapping_index = _index_mapping_confirmations(mappings)
    pack_index = _index_asset_packs(values["asset_pack_registry"])
    readiness_index = _index_product_readiness(values["product_readiness"])
    render_index = _index_render_plans(values["render_plan"])

    memory_telemetry = _memory_telemetry(available_memory_mb)

    work_items: list[dict[str, Any]] = []
    generation_jobs: list[dict[str, Any]] = []
    for artwork_id in _expected_artwork_ids():
        profile_id = _expected_profile_for(artwork_id)
        mapping = mapping_index.get(artwork_id)
        pack = pack_index[profile_id]
        plan = render_index[artwork_id]
        readiness = readiness_index[artwork_id]
        mapping_matches_plan = _mapping_matches_plan(mapping, plan)
        plan_executable = (
            plan["plan_status"] in READY_RENDER_STATUSES
            and plan["media_master_generation_allowed"]
        )
        blockers: list[str] = []
        if not registry["reconciled_registry_accepted_and_generator_bound"]:
            blockers.append("RECONCILED_REGISTRY_NOT_ACCEPTED_AND_GENERATOR_BOUND")
        if mapping is None:
            blockers.append("PRODUCT_PASSPORT_SKU_MAPPING_NOT_CONFIRMED")
        elif not mapping_matches_plan:
            blockers.append("CONFIRMED_MAPPING_NOT_IN_CURRENT_RENDER_PLAN")
        if not pack["generation_allowed"]:
            blockers.append("PROFILE_ASSET_PACK_INCOMPLETE")
        if not plan_executable:
            blockers.append("RENDER_PLAN_NOT_EXECUTABLE")
        if not plan["gallery_wrap_geometry_derived"]:
            blockers.append("GALLERY_WRAP_GEOMETRY_NOT_DERIVED")
        if not plan["gallery_wrap_source_continuity_verified"]:
            blockers.append("GALLERY_WRAP_SOURCE_CONTINUITY_NOT_VERIFIED")

        generation_allowed = not blockers
        work_item = {
            "artwork_id": artwork_id,
            "profile_id": profile_id,
            "pack_id": pack["pack_id"],
            "source_sha256": readiness["source_sha256"],
            "card_canvas": policy["card_canvas"],
            "product_geometry_source": "EXACT_CONFIRMED_SKU_ONLY",
            "mapping": mapping,
            "mapping_gate": (
                "PASS_CONFIRMED" if mapping is not None else "BLOCKED_MISSING"
            ),
            "mapping_matches_current_render_plan": mapping_matches_plan,
            "asset_pack_gate": pack,
            "render_plan_gate": plan,
            "generation_allowed": generation_allowed,
            "blockers": blockers,
            "fallback_used": False,
        }
        work_items.append(work_item)
        if generation_allowed:
            generation_jobs.append(
                {
                    "artwork_id": artwork_id,
                    "profile_id": profile_id,
                    "pack_id": pack["pack_id"],
                    "logical_slide_count": 11,
                    "output_canvas": policy["card_canvas"],
                    "local_render_only": True,
                }
            )

    confirmed_mapping_count = sum(
        item["mapping_gate"] == "PASS_CONFIRMED" for item in work_items
    )
    ready_pack_count = sum(pack["generation_allowed"] for pack in pack_index.values())
    render_structure_count = sum(
        item["render_plan_gate"]["structural_gate"] == "PASS"
        for item in work_items
    )
    render_execution_count = sum(
        item["render_plan_gate"]["plan_status"] in READY_RENDER_STATUSES
        and item["render_plan_gate"]["media_master_generation_allowed"]
        for item in work_items
    )
    wb_ready_count = sum(
        item["render_plan_gate"]["wb_upload_allowed"] for item in work_items
    )
    release_state = values["release_state"].get("current_state", {})

    all_input_paths = [*paths.values(), *mapping_paths]
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_type": ARTIFACT_TYPE,
        "artifact_status": "BLOCKED_NO_GENERATION" if not generation_jobs else "PARTIALLY_READY",
        "project_knowledge_status": PROJECT_KNOWLEDGE_STATUS,
        "scope": scope,
        "policy": policy,
        "memory_gate": memory_telemetry,
        "registry_gate": registry,
        "summary": {
            "profile_count": 3,
            "artwork_count": 15,
            "slide_work_item_count": 165,
            "confirmed_mapping_count": confirmed_mapping_count,
            "missing_mapping_count": 15 - confirmed_mapping_count,
            "ready_asset_pack_count": ready_pack_count,
            "blocked_asset_pack_count": 3 - ready_pack_count,
            "render_plan_structure_ready_count": render_structure_count,
            "render_plan_execution_ready_count": render_execution_count,
            "generation_ready_artwork_count": len(generation_jobs),
            "blocked_artwork_count": 15 - len(generation_jobs),
            "wb_ready_artwork_count": wb_ready_count,
        },
        "work_items": work_items,
        "generation_jobs": generation_jobs,
        "release_state_snapshot": {
            "project_scope": release_state.get("project_scope"),
            "artwork_525": release_state.get("artwork_525"),
            "other_14_artworks": release_state.get("other_14_artworks"),
            "profile_asset_packs": release_state.get("profile_asset_packs"),
            "wb_package_ready_count": release_state.get("wb_package_ready_count"),
        },
        "latest_decision_resolution": {
            "earlier_registry_confirmation_statement": (
                "Mapping 525 was not confirmed at registry-decision time"
            ),
            "later_owner_confirmation": (
                "MAP-ART-525-PROD-000001-SKU-000001 is confirmed"
            ),
            "effective_result": (
                "525 mapping gate passes; registry promotion/binding, asset pack, "
                "RenderPlan refresh, visual continuity, QA, and release remain blocked"
            ),
        },
        "next_actions": [
            {
                "priority": 1,
                "action": "Treat available memory as non-blocking operational telemetry",
                "current_status": "NOT_A_GATE",
            },
            {
                "priority": 2,
                "action": "Accept, hash-pin, and bind the reconciled corporate registry",
                "current_status": registry["gate_status"],
            },
            {
                "priority": 3,
                "action": "Register and confirm Product/Passport/SKU mappings for the other 14 artworks",
                "current_status": f"{confirmed_mapping_count}/15 confirmed",
            },
            {
                "priority": 4,
                "action": "Complete and human-approve all three 17-slot profile asset packs",
                "current_status": f"{ready_pack_count}/3 ready",
            },
            {
                "priority": 5,
                "action": "Regenerate executable RenderPlans using confirmed mappings and pinned packs",
                "current_status": f"{render_execution_count}/15 executable",
            },
            {
                "priority": 6,
                "action": "Create one approved pilot per profile, then expand to 15x11",
                "current_status": "NOT_STARTED",
            },
        ],
        "runtime_safety": {
            "local_only": True,
            "network_used": False,
            "external_api_called": False,
            "image_generation_performed": False,
            "heavy_process_performed": False,
            "fallback_used": False,
            "invented_product_data_used": False,
            "secrets_embedded": False,
            "wb_package_created": False,
        },
        "input_artifacts": [
            {
                "path": path.relative_to(base).as_posix(),
                "sha256": _sha256_file(path),
            }
            for path in all_input_paths
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a local-only HOLSTORY profile-aware preflight."
    )
    parser.add_argument(
        "--base-dir", type=Path, default=Path(__file__).resolve().parent
    )
    parser.add_argument("--available-memory-mb", type=float)
    parser.add_argument("--mapping-confirmation", action="append", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent
        / "profile_aware_preflight_report_candidate_v0.1.json",
    )
    args = parser.parse_args()
    report = build_preflight_report(
        args.base_dir,
        available_memory_mb=args.available_memory_mb,
        mapping_confirmation_paths=args.mapping_confirmation,
    )
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "output": str(args.output),
                "available_memory_mb": report["memory_gate"]["available_memory_mb"],
                "confirmed_mapping_count": report["summary"]["confirmed_mapping_count"],
                "ready_asset_pack_count": report["summary"]["ready_asset_pack_count"],
                "generation_ready_artwork_count": report["summary"]["generation_ready_artwork_count"],
                "blocked_artwork_count": report["summary"]["blocked_artwork_count"],
                "image_generation_performed": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
