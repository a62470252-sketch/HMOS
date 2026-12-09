"""Validation and resolution for HOLSTORY implementation-only bindings."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, Dict, Mapping

from group_profile_engine_v1 import ConfirmedProfileBundle, ConfirmationError


EXPECTED_SLIDE_IDS = tuple(f"{index:02d}" for index in range(1, 12))
EXPECTED_TECHNICAL_SLIDES = ("06", "07", "08", "11")
EXPECTED_AXES = {
    "angle": ("A1", "A2", "A3"),
    "background": ("B1", "B2", "B3"),
    "details": ("D1", "D2", "D3"),
    "text": ("T1", "T2", "T3"),
}


class BindingError(ConfirmationError):
    """The implementation binding manifest is invalid or unsafe."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BindingError(message)


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def _read_json(path: Path) -> Dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BindingError(f"Cannot read binding manifest: {path}") from exc
    _require(isinstance(payload, dict), "Binding manifest root must be an object")
    return payload


def _scan_for_unsafe_values(value: Any, key: str | None = None) -> None:
    forbidden_keys = {"api_key", "apikey", "access_token", "refresh_token", "secret", "password", "private_key"}
    if key is not None and key.casefold() in forbidden_keys:
        raise BindingError(f"Secret-bearing key is forbidden: {key}")
    if isinstance(value, dict):
        for child_key, child_value in value.items():
            _scan_for_unsafe_values(child_value, str(child_key))
    elif isinstance(value, list):
        for child in value:
            _scan_for_unsafe_values(child)
    elif isinstance(value, str):
        lowered = value.casefold()
        _require(not any(scheme in lowered for scheme in ("http://", "https://", "s3://", "gs://")), "Remote asset or endpoint is forbidden")
        _require(re.search(r"\bsk-[A-Za-z0-9_-]{16,}\b", value) is None, "Secret-like value is forbidden")


def load_binding_manifest(path: Path | str, bundle: ConfirmedProfileBundle) -> Dict[str, Any]:
    manifest_path = Path(path).resolve()
    manifest = _read_json(manifest_path)
    _scan_for_unsafe_values(manifest)

    _require(manifest.get("schema_version") == "1.0", "Unsupported binding schema")
    _require(
        manifest.get("artifact_status") == "CANDIDATE_LOGIC_COMPLETE_ASSETS_PENDING",
        "Unexpected implementation binding lifecycle status",
    )
    immutable = manifest.get("immutable_sources")
    _require(isinstance(immutable, dict), "Immutable source references are missing")
    _require(
        immutable.get("profile_definition_sha256") == bundle.profile_definition_sha256,
        "Binding manifest points to another profile definition",
    )
    _require(
        immutable.get("slide_contract_sha256") == bundle.slide_contract_sha256,
        "Binding manifest points to another slide contract",
    )

    runtime = manifest.get("runtime_contract")
    _require(isinstance(runtime, dict), "Runtime contract is missing")
    _require(runtime.get("network_required") is False, "Bindings must remain local-only")
    _require(runtime.get("external_api_required") is False, "Bindings must not require an external API")
    _require(runtime.get("secrets_allowed") is False, "Bindings must forbid secrets")
    _require(runtime.get("automatic_profile_fallback_allowed") is False, "Profile fallback is forbidden")
    _require(runtime.get("automatic_asset_fallback_allowed") is False, "Asset fallback is forbidden")
    _require(runtime.get("generation_allowed") is False, "Candidate bindings cannot authorize generation")

    override_policy = manifest.get("project_override_policy")
    _require(isinstance(override_policy, dict), "Project override policy is missing")
    allowed = override_policy.get("allowed")
    forbidden = override_policy.get("forbidden")
    _require(isinstance(allowed, list) and len(allowed) == len(set(allowed)), "Allowed override paths must be unique")
    _require(isinstance(forbidden, list) and len(forbidden) == len(set(forbidden)), "Forbidden override paths must be unique")
    _require(not (set(allowed) & set(forbidden)), "An override path cannot be both allowed and forbidden")
    for protected in ("slide.id", "slide.renderer", "release_readiness", "product_registry", "repository_root"):
        _require(protected in forbidden, f"Required protected project path is missing: {protected}")

    axes = manifest.get("symbolic_axis_bindings")
    _require(isinstance(axes, dict), "Symbolic axis bindings are missing")
    for family, expected_keys in EXPECTED_AXES.items():
        family_payload = axes.get(family)
        _require(isinstance(family_payload, dict), f"Axis family is missing: {family}")
        _require(tuple(family_payload.keys()) == expected_keys, f"Axis family {family} must be exactly {expected_keys}")

    for angle_payload in axes["angle"].values():
        _require(isinstance(angle_payload, dict), "Angle route must be an object")
        _require(tuple(angle_payload.keys()) == ("01", "02", "03", "09", "10"), "Angle routes must cover Slides 01, 02, 03, 09 and 10")
        _require(angle_payload["01"] != angle_payload["02"], "Slides 01 and 02 must use opposite angle bindings")

    for background_payload in axes["background"].values():
        _require(isinstance(background_payload, dict), "Background route must be an object")
        _require(tuple(background_payload.keys()) == EXPECTED_SLIDE_IDS, "Background route must cover all eleven slides")
        for slide_id in EXPECTED_TECHNICAL_SLIDES:
            _require(background_payload[slide_id] == "technical_subsystem", f"Slide {slide_id} must use the technical subsystem")

    for details_payload in axes["details"].values():
        _require(details_payload.get("crop_count") in (3, 4), "Details route must contain three or four crops")
        _require(details_payload.get("overlap_allowed") is False, "Detail crop overlap is forbidden")
        _require(details_payload.get("full_artwork_allowed") is False, "Full artwork is forbidden on the Details slide")

    for text_payload in axes["text"].values():
        _require(text_payload.get("product_claim_allowed") is False, "Symbolic text route cannot authorize a product claim")
        _require(isinstance(text_payload.get("maximum_characters"), int), "Text route character limit is missing")

    profile_bindings = manifest.get("profile_bindings")
    _require(isinstance(profile_bindings, list) and len(profile_bindings) == 3, "Exactly three profile bindings are required")
    by_id: Dict[str, Dict[str, Any]] = {}
    for item in profile_bindings:
        _require(isinstance(item, dict), "Invalid profile binding")
        profile_id = str(item.get("profile_id", ""))
        vcc_id = str(item.get("visual_collection_cluster_id", ""))
        _require(profile_id in bundle.profiles_by_id, f"Binding references an unknown profile: {profile_id}")
        _require(profile_id not in by_id, f"Duplicate profile binding: {profile_id}")
        profile = bundle.profiles_by_id[profile_id]
        _require(profile.get("visual_collection_cluster_id") == vcc_id, f"Binding VCC mismatch for {profile_id}")
        expected_hero = {f"H{index}": value for index, value in enumerate(profile["approved_hero_layouts"], start=1)}
        expected_scene = {f"S{index}": value for index, value in enumerate(profile["approved_scene_families"], start=1)}
        _require(item.get("hero") == expected_hero, f"Hero binding changes confirmed meaning for {profile_id}")
        _require(item.get("scene") == expected_scene, f"Scene binding changes confirmed meaning for {profile_id}")
        _require(item.get("asset_pack") is None, "Candidate manifest must not invent an asset pack")
        _require(item.get("asset_status") == "MISSING", "Candidate asset status must remain MISSING")
        by_id[profile_id] = item
    _require(set(by_id) == set(bundle.profiles_by_id), "Not all confirmed profiles have bindings")

    return {
        "manifest": manifest,
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256(manifest_path.read_bytes()).hexdigest(),
        "profile_bindings_by_id": by_id,
    }


def resolve_candidate_binding(
    selection: Mapping[str, Any],
    loaded_bindings: Mapping[str, Any],
) -> Dict[str, Any]:
    profile_id = str(selection.get("profile_id", ""))
    profile_binding = loaded_bindings["profile_bindings_by_id"].get(profile_id)
    if profile_binding is None:
        raise BindingError(f"No implementation binding exists for {profile_id}")
    axes = selection.get("recipe_axes")
    _require(isinstance(axes, dict), "Selection recipe axes are missing")
    manifest = loaded_bindings["manifest"]
    symbolic = manifest["symbolic_axis_bindings"]

    resolved = {
        "schema_version": "1.0",
        "binding_status": "LOGIC_COMPLETE_ASSETS_PENDING",
        "profile_id": profile_id,
        "visual_collection_cluster_id": selection.get("visual_collection_cluster_id"),
        "artwork_id": selection.get("artwork_id"),
        "sku_id": selection.get("sku_id"),
        "selection_sha256": selection.get("render_contract_sha256"),
        "binding_manifest_sha256": loaded_bindings["manifest_sha256"],
        "resolved_logic": {
            "hero_layout": profile_binding["hero"][axes["hero"]],
            "angle_route": symbolic["angle"][axes["angle"]],
            "scene_family": profile_binding["scene"][axes["scene"]],
            "background_route": symbolic["background"][axes["background"]],
            "detail_route": symbolic["details"][axes["details"]],
            "copy_shape": symbolic["text"][axes["text"]],
        },
        "asset_pack": None,
        "unresolved_requirements": [
            "profile_specific_clean_plates",
            "profile_specific_scene_assets",
            "profile_specific_masks_and_placements",
            "asset_sha256_manifest",
            "font_availability_preflight",
            "generator_integration_tests",
        ],
        "generation_allowed": False,
    }
    resolved["binding_resolution_sha256"] = _canonical_hash(resolved)
    return resolved


__all__ = ["BindingError", "load_binding_manifest", "resolve_candidate_binding"]
