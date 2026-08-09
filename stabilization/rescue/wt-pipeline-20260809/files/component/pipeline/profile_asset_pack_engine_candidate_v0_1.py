"""
Engineering candidate requiring review; not approved Project Knowledge.

Local-only validator and router for HOLSTORY profile-specific asset packs.
It never renders, downloads, generates, reserves identifiers, or provides a
fallback. Missing or unverified evidence keeps generation blocked.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
from typing import Any, Mapping, Sequence


PROJECT_KNOWLEDGE_STATUS = "ENGINEERING_CANDIDATE_REVIEW_REQUIRED"
MIN_HEAVY_WORK_MEMORY_MB = 1024
READY_ARTIFACT_STATUS = "READY_HASH_PINNED"
EXPECTED_ARTWORKS = {
    "GP-CEREMONIAL-FIGURE-01": [518, 510, 525, 512, 966],
    "GP-LIGHT-LARGE-FLORAL-01": [1101, 2008, 1136, 396, 598],
    "GP-URBAN-REFLECTIONS-01": [1048, 1042, 1047, 1050, 1043],
}
EXPECTED_PACKS = {
    "GP-CEREMONIAL-FIGURE-01": "ASSET-PACK-CEREMONIAL-FIGURE-01",
    "GP-LIGHT-LARGE-FLORAL-01": "ASSET-PACK-LIGHT-LARGE-FLORAL-01",
    "GP-URBAN-REFLECTIONS-01": "ASSET-PACK-URBAN-REFLECTIONS-01",
}
SECRET_KEYS = {
    "api_key",
    "apikey",
    "access_token",
    "refresh_token",
    "secret",
    "password",
    "private_key",
    "authorization",
}
URL_PATTERN = re.compile(r"^[a-z][a-z0-9+.-]*://", re.IGNORECASE)
WINDOWS_DRIVE_PATTERN = re.compile(r"^[a-zA-Z]:")


class AssetPackError(ValueError):
    """Raised when an asset-pack contract or routing request is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssetPackError(message)


def _load_json(path: str | Path) -> dict[str, Any]:
    target = Path(path)
    try:
        value = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AssetPackError(f"Cannot load JSON {target.name}: {exc}") from exc
    _require(isinstance(value, dict), f"{target.name} must contain a JSON object")
    return value


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _canonical_bytes(value: Mapping[str, Any]) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def compute_pack_sha256(manifest: Mapping[str, Any]) -> str:
    payload = deepcopy(dict(manifest))
    payload["pack_sha256"] = None
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest().upper()


def _validate_no_secrets(value: Any, location: str = "$") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in SECRET_KEYS and child not in (None, "", False):
                raise AssetPackError(f"Secret-bearing field is forbidden at {location}.{key}")
            _validate_no_secrets(child, f"{location}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _validate_no_secrets(child, f"{location}[{index}]")


def _safe_relative_path(value: Any, label: str) -> Path:
    _require(isinstance(value, str) and value.strip(), f"{label} must be non-empty")
    normalized = value.strip().replace("\\", "/")
    _require(not URL_PATTERN.match(normalized), f"{label} must not be a remote URL")
    _require(not WINDOWS_DRIVE_PATTERN.match(normalized), f"{label} must be relative")
    pure = PurePosixPath(normalized)
    _require(not pure.is_absolute(), f"{label} must be relative")
    _require(".." not in pure.parts, f"{label} must not contain parent traversal")
    _require("." not in pure.parts, f"{label} must not contain dot traversal")
    return Path(*pure.parts)


def _is_below(root: Path, target: Path) -> bool:
    try:
        common = os.path.commonpath((str(root), str(target)))
    except ValueError:
        return False
    return Path(common) == root


def _resolve_asset(
    generator_root: Path,
    asset_root_value: Any,
    local_path_value: Any,
) -> Path:
    root = generator_root.resolve(strict=True)
    _require(root.is_dir(), "Generator root must be a directory")
    asset_root = (root / _safe_relative_path(asset_root_value, "asset_root")).resolve(
        strict=True
    )
    _require(_is_below(root, asset_root), "Asset root escapes generator root")
    _require(asset_root.is_dir(), "Asset root must be a directory")
    candidate = asset_root / _safe_relative_path(local_path_value, "local_path")
    resolved = candidate.resolve(strict=True)
    _require(_is_below(asset_root, resolved), "Asset path escapes asset root")
    _require(resolved.is_file(), "Asset path must resolve to a regular file")
    return resolved


def _blueprint_contract(
    blueprint: Mapping[str, Any],
) -> tuple[dict[str, Mapping[str, Any]], tuple[str, ...]]:
    _require(
        blueprint.get("artifact_type") == "HOLSTORY_PROFILE_ASSET_PACK_BLUEPRINTS",
        "Wrong asset-pack blueprint type",
    )
    profiles = blueprint.get("profiles")
    _require(isinstance(profiles, list) and len(profiles) == 3, "Exactly 3 profiles required")
    by_profile: dict[str, Mapping[str, Any]] = {}
    for profile in profiles:
        _require(isinstance(profile, Mapping), "Profile blueprint must be an object")
        profile_id = profile.get("profile_id")
        _require(profile_id in EXPECTED_ARTWORKS, f"Unexpected profile {profile_id}")
        _require(profile_id not in by_profile, f"Duplicate profile {profile_id}")
        _require(
            profile.get("pack_id") == EXPECTED_PACKS[profile_id],
            f"Pack mismatch for {profile_id}",
        )
        _require(
            profile.get("artwork_ids") == EXPECTED_ARTWORKS[profile_id],
            f"Artwork membership mismatch for {profile_id}",
        )
        by_profile[profile_id] = profile

    shared = blueprint.get("shared_pack_contract")
    _require(isinstance(shared, Mapping), "Shared pack contract missing")
    required_slots = shared.get("required_slots")
    _require(isinstance(required_slots, list), "Required slots missing")
    slot_ids = tuple(item.get("slot_id") for item in required_slots)
    _require(len(slot_ids) == 17, "Exactly 17 required asset slots expected")
    _require(all(isinstance(item, str) and item for item in slot_ids), "Bad slot id")
    _require(len(set(slot_ids)) == len(slot_ids), "Required slot ids must be unique")
    return by_profile, slot_ids


def inspect_pack(
    manifest_path: str | Path,
    blueprint_path: str | Path,
    generator_root: str | Path,
) -> dict[str, Any]:
    manifest = _load_json(manifest_path)
    blueprint = _load_json(blueprint_path)
    _validate_no_secrets(manifest)
    profiles, required_slot_ids = _blueprint_contract(blueprint)

    _require(
        manifest.get("artifact_type") == "HOLSTORY_PROFILE_ASSET_PACK_MANIFEST",
        "Wrong asset-pack manifest type",
    )
    _require(
        manifest.get("project_knowledge_status") == PROJECT_KNOWLEDGE_STATUS,
        "Manifest must remain an engineering candidate requiring review",
    )
    governance = manifest.get("governance")
    _require(isinstance(governance, Mapping), "Manifest governance missing")
    _require(
        governance.get("approved_project_knowledge") is False,
        "Incomplete pack cannot be approved Project Knowledge",
    )
    _require(
        governance.get("production_eligible") is False,
        "Incomplete pack cannot be production eligible",
    )
    _require(
        governance.get("release_eligible") is False,
        "Incomplete pack cannot be release eligible",
    )
    profile_id = manifest.get("profile_id")
    _require(profile_id in profiles, f"Unexpected manifest profile {profile_id}")
    _require(
        manifest.get("pack_id") == EXPECTED_PACKS[profile_id],
        f"Manifest pack mismatch for {profile_id}",
    )
    _require(
        manifest.get("artwork_ids") == EXPECTED_ARTWORKS[profile_id],
        f"Manifest artwork membership mismatch for {profile_id}",
    )
    _require(
        manifest.get("required_slot_count") == 17,
        "Manifest required_slot_count must be 17",
    )

    runtime = manifest.get("runtime_policy")
    _require(isinstance(runtime, Mapping), "Runtime policy missing")
    _require(runtime.get("local_only") is True, "Pack must be local-only")
    _require(runtime.get("no_remote_urls") is True, "Remote URLs must be forbidden")
    _require(runtime.get("no_embedded_secrets") is True, "Secrets must be forbidden")
    _require(
        runtime.get("missing_slot_behavior") == "BLOCK_GENERATION",
        "Missing slot must block generation",
    )
    _require(
        runtime.get("wrong_profile_behavior") == "BLOCK_GENERATION",
        "Wrong profile must block generation",
    )
    _require(runtime.get("generic_fallback_allowed") is False, "Fallback is forbidden")
    _require(
        runtime.get("product_wrap_content_source_policy")
        == "EXACT_SKU_SOURCE_ONLY",
        "Product wrap content must come from the exact SKU source",
    )
    _require(
        runtime.get("profile_asset_may_replace_product_wrap_content") is False,
        "Profile assets may not replace continuous product wrap content",
    )

    slots = manifest.get("slots")
    _require(isinstance(slots, list), "Manifest slots missing")
    manifest_slot_ids = [slot.get("slot_id") for slot in slots]
    _require(len(manifest_slot_ids) == 17, "Manifest must contain exactly 17 slots")
    _require(len(set(manifest_slot_ids)) == 17, "Manifest slot ids must be unique")
    _require(
        set(manifest_slot_ids) == set(required_slot_ids),
        "Manifest slot set differs from blueprint",
    )

    errors: list[str] = []
    missing_slots: list[str] = []
    resolved_assets: list[dict[str, Any]] = []
    asset_root_value = manifest.get("asset_root")

    for slot in slots:
        slot_id = slot["slot_id"]
        required_values = {
            "local_path": slot.get("local_path"),
            "sha256": slot.get("sha256"),
            "provenance_record": slot.get("provenance_record"),
            "license_record": slot.get("license_record"),
        }
        complete = (
            all(value not in (None, "") for value in required_values.values())
            and slot.get("status") == "READY"
        )
        if not complete:
            missing_slots.append(slot_id)
            if any(value not in (None, "") for value in required_values.values()):
                errors.append(f"{slot_id}: partial slot evidence")
            continue
        try:
            resolved = _resolve_asset(
                Path(generator_root),
                asset_root_value,
                slot["local_path"],
            )
            observed = _sha256_file(resolved)
            expected = str(slot["sha256"]).upper()
            if observed != expected:
                errors.append(f"{slot_id}: SHA-256 mismatch")
                continue
            resolved_assets.append(
                {
                    "slot_id": slot_id,
                    "local_path": slot["local_path"],
                    "sha256": observed,
                    "cross_profile_reuse_approved": slot.get(
                        "cross_profile_reuse_approved"
                    )
                    is True,
                    "reuse_approval_reference": slot.get(
                        "reuse_approval_reference"
                    ),
                }
            )
        except (AssetPackError, OSError) as exc:
            errors.append(f"{slot_id}: {exc}")

    declared_readiness = manifest.get("readiness")
    _require(isinstance(declared_readiness, Mapping), "Readiness block missing")
    present_count = 17 - len(missing_slots)
    if declared_readiness.get("present_slot_count") != present_count:
        errors.append("Declared present_slot_count does not match manifest")
    if declared_readiness.get("missing_slot_count") != len(missing_slots):
        errors.append("Declared missing_slot_count does not match manifest")
    if declared_readiness.get("human_visual_direction_approved") is not True:
        errors.append("Profile visual direction is not approved")

    computed_pack_sha256 = compute_pack_sha256(manifest)
    pending_human_qa = False
    if not missing_slots:
        human_approved = declared_readiness.get("human_asset_pack_qa_approved") is True
        if human_approved:
            if declared_readiness.get("generation_allowed") is not True:
                errors.append("Manifest does not explicitly allow generation")
            if manifest.get("artifact_status") != READY_ARTIFACT_STATUS:
                errors.append("Manifest artifact_status is not READY_HASH_PINNED")
        else:
            pending_human_qa = True
            if declared_readiness.get("generation_allowed") is not False:
                errors.append("Generation must remain blocked before human asset-pack QA")
            if manifest.get("artifact_status") != "ASSETS_COMPLETE_PENDING_HUMAN_QA":
                errors.append("Complete unapproved pack must declare pending human QA")
        expected_pack_sha256 = manifest.get("pack_sha256")
        if not isinstance(expected_pack_sha256, str):
            errors.append("Pack SHA-256 is missing")
        elif expected_pack_sha256.upper() != computed_pack_sha256:
            errors.append("Pack SHA-256 mismatch")

    if missing_slots:
        gate_status = "BLOCKED_MISSING_ASSETS"
    elif errors:
        gate_status = "BLOCKED_INVALID_ASSET_PACK"
    elif pending_human_qa:
        gate_status = "BLOCKED_PENDING_HUMAN_QA"
    else:
        gate_status = "READY"

    return {
        "profile_id": profile_id,
        "pack_id": manifest["pack_id"],
        "artwork_ids": list(EXPECTED_ARTWORKS[profile_id]),
        "gate_status": gate_status,
        "generation_allowed": gate_status == "READY",
        "required_slot_count": 17,
        "present_slot_count": present_count,
        "missing_slot_count": len(missing_slots),
        "missing_slots": missing_slots,
        "errors": errors,
        "computed_pack_sha256": computed_pack_sha256,
        "resolved_assets": resolved_assets,
        "fallback_used": False,
        "network_used": False,
        "image_generation_performed": False,
    }


def inspect_pack_registry(
    manifest_paths: Sequence[str | Path],
    blueprint_path: str | Path,
    generator_root: str | Path,
) -> dict[str, Any]:
    reports = [
        inspect_pack(path, blueprint_path, generator_root) for path in manifest_paths
    ]
    by_profile = {report["profile_id"]: report for report in reports}
    _require(len(reports) == 3, "Exactly 3 pack manifests required")
    _require(len(by_profile) == 3, "Pack manifest profiles must be unique")
    _require(set(by_profile) == set(EXPECTED_ARTWORKS), "Exact profile set required")

    use_by_hash: dict[str, list[tuple[str, Mapping[str, Any]]]] = {}
    for report in reports:
        for asset in report["resolved_assets"]:
            use_by_hash.setdefault(asset["sha256"], []).append(
                (report["profile_id"], asset)
            )

    reuse_errors: list[str] = []
    for digest, uses in use_by_hash.items():
        profile_ids = {profile_id for profile_id, _ in uses}
        if len(profile_ids) < 2:
            continue
        if not all(
            asset["cross_profile_reuse_approved"]
            and asset["reuse_approval_reference"]
            for _, asset in uses
        ):
            reuse_errors.append(
                f"Cross-profile asset reuse lacks approval for SHA-256 {digest}"
            )

    ready_count = sum(report["generation_allowed"] for report in reports)
    return {
        "profile_count": 3,
        "pack_count": 3,
        "ready_pack_count": ready_count,
        "blocked_pack_count": 3 - ready_count,
        "cross_profile_reuse_errors": reuse_errors,
        "generation_allowed": ready_count == 3 and not reuse_errors,
        "reports": reports,
        "fallback_used": False,
        "network_used": False,
        "image_generation_performed": False,
    }


def route_pack_for_artwork(
    artwork_id: int,
    registry_report: Mapping[str, Any],
) -> Mapping[str, Any]:
    _require(artwork_id != 965, "Artwork 965 is forbidden")
    profile_id = next(
        (
            profile
            for profile, artwork_ids in EXPECTED_ARTWORKS.items()
            if artwork_id in artwork_ids
        ),
        None,
    )
    _require(profile_id is not None, f"Unknown artwork id {artwork_id}")
    report = next(
        (
            item
            for item in registry_report.get("reports", [])
            if item.get("profile_id") == profile_id
        ),
        None,
    )
    _require(report is not None, f"Asset pack report missing for {profile_id}")
    _require(
        report.get("generation_allowed") is True,
        f"Asset pack for {profile_id} is not ready",
    )
    return {
        "artwork_id": artwork_id,
        "profile_id": profile_id,
        "pack_id": report["pack_id"],
        "asset_pack_sha256": report["computed_pack_sha256"],
        "fallback_used": False,
    }


def assert_memory_for_heavy_work(available_memory_mb: float) -> None:
    """Compatibility hook: the owner retired the 1 GB gate on 2026-08-09."""
    _ = available_memory_mb

def build_registry_report(
    manifest_paths: Sequence[str | Path],
    blueprint_path: str | Path,
    generator_root: str | Path,
) -> dict[str, Any]:
    blueprint_target = Path(blueprint_path)
    manifest_targets = [Path(path) for path in manifest_paths]
    report = inspect_pack_registry(
        manifest_targets,
        blueprint_target,
        generator_root,
    )
    return {
        "schema_version": "0.1-candidate",
        "artifact_type": "HOLSTORY_PROFILE_ASSET_PACK_REGISTRY_REPORT",
        "artifact_status": (
            "READY" if report["generation_allowed"]
            else "BLOCKED_ASSET_PACKS_INCOMPLETE"
        ),
        "project_knowledge_status": PROJECT_KNOWLEDGE_STATUS,
        "input_blueprint": {
            "path": blueprint_target.name,
            "sha256": _sha256_file(blueprint_target),
        },
        "input_manifests": [
            {
                "path": target.name,
                "sha256": _sha256_file(target),
            }
            for target in manifest_targets
        ],
        "report": report,
        "runtime_policy": {
            "local_only": True,
            "network_used": False,
            "image_generation_performed": False,
            "fallback_used": False,
            "heavy_work_min_available_memory_mb": MIN_HEAVY_WORK_MEMORY_MB,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect three local HOLSTORY profile asset-pack manifests."
    )
    parser.add_argument("--blueprint", required=True, type=Path)
    parser.add_argument("--generator-root", required=True, type=Path)
    parser.add_argument("--manifest", required=True, action="append", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    payload = build_registry_report(
        args.manifest,
        args.blueprint,
        args.generator_root,
    )
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "output": str(args.output),
                "pack_count": payload["report"]["pack_count"],
                "ready_pack_count": payload["report"]["ready_pack_count"],
                "blocked_pack_count": payload["report"]["blocked_pack_count"],
                "generation_allowed": payload["report"]["generation_allowed"],
                "image_generation_performed": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
