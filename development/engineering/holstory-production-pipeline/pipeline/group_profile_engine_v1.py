"""Confirmed HOLSTORY Group Profile selection engine.

This module is deliberately independent from HeroGenerator.  It validates the
immutable confirmation record, resolves only explicitly confirmed artwork
assignments, and returns a deterministic variation recipe.  It performs no
network access and contains no product-fact inference.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple
import unicodedata


CONFIRMATION_FILENAME = "group_profiles_confirmation_v1.0.json"
EXPECTED_SCHEMA_VERSION = "1.0"
EXPECTED_PROFILE_COUNT = 3
EXPECTED_ARTWORK_COUNT = 15
EXPECTED_SLIDE_IDS = tuple(f"{index:02d}" for index in range(1, 12))

FORBIDDEN_SECRET_KEYS = {
    "api_key",
    "apikey",
    "access_token",
    "refresh_token",
    "secret",
    "password",
    "private_key",
}

SECRET_VALUE_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}\b"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
)


class GroupProfileError(RuntimeError):
    """Base exception for all Group Profile failures."""


class ConfirmationError(GroupProfileError):
    """The confirmation record or an immutable artifact is invalid."""


class ProfileSelectionError(GroupProfileError):
    """A confirmed profile cannot be resolved for the requested artwork."""


@dataclass(frozen=True)
class ConfirmedProfileBundle:
    base_dir: Path
    confirmation_sha256: str
    profile_definition_sha256: str
    slide_contract_sha256: str
    profile_definition: Mapping[str, Any]
    slide_contract: Mapping[str, Any]
    confirmation: Mapping[str, Any]
    profiles_by_id: Mapping[str, Mapping[str, Any]]
    assignments_by_artwork_id: Mapping[str, Tuple[str, str, int]]
    pilot_recipes: Tuple[Mapping[str, Any], ...]


def _read_json(path: Path) -> Dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except FileNotFoundError as exc:
        raise ConfirmationError(f"Required artifact is missing: {path}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ConfirmationError(f"Artifact is not valid UTF-8 JSON: {path}") from exc
    if not isinstance(payload, dict):
        raise ConfirmationError(f"JSON root must be an object: {path}")
    return payload


def _file_sha256(path: Path) -> str:
    digest = sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
    except FileNotFoundError as exc:
        raise ConfirmationError(f"Required artifact is missing: {path}") from exc
    return digest.hexdigest()


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ConfirmationError(message)


def _normalize_identifier(value: str | int, label: str) -> str:
    normalized = unicodedata.normalize("NFC", str(value)).strip()
    if not normalized:
        raise ProfileSelectionError(f"{label} is required")
    if "|" in normalized or any(unicodedata.category(char) == "Cc" for char in normalized):
        raise ProfileSelectionError(f"{label} contains a forbidden delimiter or control character")
    return normalized


def _axis_number(axis: str, prefix: str, maximum: int = 3) -> int:
    match = re.fullmatch(rf"{re.escape(prefix)}([1-{maximum}])", str(axis))
    if not match:
        raise ConfirmationError(f"Invalid {prefix}-axis value: {axis!r}")
    return int(match.group(1))


def _iter_key_values(value: Any) -> Iterable[Tuple[str | None, Any]]:
    if isinstance(value, dict):
        for key, item in value.items():
            yield str(key), item
            yield from _iter_key_values(item)
    elif isinstance(value, list):
        for item in value:
            yield None, item
            yield from _iter_key_values(item)


def _validate_no_secrets(*payloads: Mapping[str, Any]) -> None:
    for payload in payloads:
        for key, value in _iter_key_values(payload):
            if key is not None and key.casefold() in FORBIDDEN_SECRET_KEYS:
                raise ConfirmationError(f"Secret-bearing key is forbidden: {key}")
            if isinstance(value, str):
                for pattern in SECRET_VALUE_PATTERNS:
                    if pattern.search(value):
                        raise ConfirmationError("Secret-like value is forbidden in profile artifacts")


def _validate_recipe_contract(
    recipes: Sequence[Mapping[str, Any]],
    minimum_distance: int,
    hero_cap: int,
    scene_cap: int,
) -> None:
    _require(len(recipes) == 5, "Pilot variation contract must contain exactly five recipes")
    expected_axis_prefixes = ("H", "A", "S", "B", "D", "T")
    slots: List[int] = []
    axes_by_recipe: List[Tuple[str, ...]] = []
    for recipe in recipes:
        slot = recipe.get("slot")
        axes = recipe.get("axes")
        _require(isinstance(slot, int), "Every pilot recipe requires an integer slot")
        _require(isinstance(axes, list) and len(axes) == 6, "Every pilot recipe requires six axes")
        normalized = tuple(str(axis) for axis in axes)
        for expected_prefix, axis in zip(expected_axis_prefixes, normalized):
            _axis_number(axis, expected_prefix)
        slots.append(slot)
        axes_by_recipe.append(normalized)

    _require(sorted(slots) == [1, 2, 3, 4, 5], "Pilot recipe slots must be exactly 1..5")

    for left_index, left in enumerate(axes_by_recipe):
        for right in axes_by_recipe[left_index + 1 :]:
            distance = sum(left_axis != right_axis for left_axis, right_axis in zip(left, right))
            _require(
                distance >= minimum_distance,
                f"Pilot recipes violate minimum pairwise axis distance: {distance} < {minimum_distance}",
            )

    hero_counts = Counter(axes[0] for axes in axes_by_recipe)
    scene_counts = Counter(axes[2] for axes in axes_by_recipe)
    _require(max(hero_counts.values()) <= hero_cap, "Pilot recipes exceed the hero-layout repetition cap")
    _require(max(scene_counts.values()) <= scene_cap, "Pilot recipes exceed the scene repetition cap")


def load_confirmed_profile_bundle(
    base_dir: Path | str,
    confirmation_filename: str = CONFIRMATION_FILENAME,
) -> ConfirmedProfileBundle:
    """Load and fully validate the confirmed pilot profile bundle.

    The definition files are trusted only when their byte-level SHA-256 hashes
    match the immutable references in the confirmation record.
    """

    root = Path(base_dir).resolve()
    confirmation_path = root / confirmation_filename
    confirmation = _read_json(confirmation_path)

    _require(confirmation.get("schema_version") == EXPECTED_SCHEMA_VERSION, "Unsupported confirmation schema")
    _require(confirmation.get("artifact_status") == "CONFIRMED", "Group Profiles are not confirmed")

    lifecycle = confirmation.get("lifecycle_controls")
    _require(isinstance(lifecycle, dict), "Confirmation lifecycle controls are missing")
    _require(lifecycle.get("profile_selection_implementation_allowed") is True, "Profile selection is not authorized")
    _require(lifecycle.get("controlled_variation_implementation_allowed") is True, "Controlled variation is not authorized")
    _require(lifecycle.get("implementation_may_change_confirmed_profile_meaning") is False, "Profile meaning must remain immutable")
    _require(lifecycle.get("pilot_generation_allowed_before_implementation_tests_pass") is False, "Unsafe pilot-generation lifecycle state")
    _require(lifecycle.get("automatic_extension_to_unlisted_artworks_allowed") is False, "Automatic membership extension is forbidden")

    artifact_records = confirmation.get("confirmed_definition_artifacts")
    _require(isinstance(artifact_records, list) and len(artifact_records) == 2, "Exactly two confirmed definition artifacts are required")
    artifacts: Dict[str, Tuple[Path, str]] = {}
    for record in artifact_records:
        _require(isinstance(record, dict), "Invalid confirmed artifact record")
        relative_path = record.get("path")
        expected_hash = str(record.get("sha256", "")).casefold()
        adopted_status = record.get("adopted_status")
        _require(isinstance(relative_path, str) and Path(relative_path).name == relative_path, "Confirmed artifact path must be a local filename")
        _require(re.fullmatch(r"[0-9a-f]{64}", expected_hash) is not None, "Invalid confirmed artifact SHA-256")
        _require(adopted_status == "CONFIRMED_PILOT", "Definition artifact is not adopted as CONFIRMED_PILOT")
        artifact_path = (root / relative_path).resolve()
        _require(artifact_path.parent == root, "Confirmed artifact path escapes the bundle directory")
        actual_hash = _file_sha256(artifact_path)
        _require(actual_hash == expected_hash, f"SHA-256 mismatch for {relative_path}")
        artifacts[relative_path] = (artifact_path, actual_hash)

    profile_name = "group_profiles_candidate_v1.0.json"
    contract_name = "holstory_11_slide_contract_v1.0.json"
    _require(profile_name in artifacts, f"Confirmed profile definition is missing: {profile_name}")
    _require(contract_name in artifacts, f"Confirmed slide contract is missing: {contract_name}")
    profile_path, profile_hash = artifacts[profile_name]
    contract_path, contract_hash = artifacts[contract_name]
    profile_definition = _read_json(profile_path)
    slide_contract = _read_json(contract_path)

    _validate_no_secrets(confirmation, profile_definition, slide_contract)

    _require(profile_definition.get("schema_version") == EXPECTED_SCHEMA_VERSION, "Unsupported profile-definition schema")
    _require(slide_contract.get("schema_version") == EXPECTED_SCHEMA_VERSION, "Unsupported slide-contract schema")
    _require(profile_definition.get("shared_slide_contract") == contract_name, "Profile definition points to another slide contract")

    set_contract = slide_contract.get("set_contract")
    _require(isinstance(set_contract, dict), "Slide set contract is missing")
    _require(set_contract.get("logical_slide_count") == 11, "Slide contract must contain eleven logical roles")
    _require(set_contract.get("release_assets_per_sku") == 11, "Release contract must contain exactly eleven assets per SKU")
    _require(set_contract.get("network_required") is False, "Network access is forbidden")
    _require(set_contract.get("external_api_required") is False, "External API access is forbidden")
    _require(set_contract.get("secrets_allowed_in_profile_or_output") is False, "Secrets are forbidden")

    slides = slide_contract.get("slides")
    _require(isinstance(slides, list), "Slide definitions are missing")
    slide_ids = tuple(str(slide.get("id")) for slide in slides if isinstance(slide, dict))
    _require(slide_ids == EXPECTED_SLIDE_IDS, "Slide IDs must be exactly 01..11 in order")

    technical_subsystem = slide_contract.get("technical_subsystem")
    _require(isinstance(technical_subsystem, dict), "Technical slide subsystem is missing")
    technical_slide_ids = tuple(str(item) for item in technical_subsystem.get("slide_ids", []))
    _require(
        technical_slide_ids == ("06", "07", "08", "11"),
        "Technical slide IDs must be exactly 06, 07, 08 and 11",
    )

    variation = profile_definition.get("variation_contract")
    _require(isinstance(variation, dict), "Variation contract is missing")
    _require(variation.get("seed") == "sha256(profile_id|profile_version|artwork_id|sku_id)", "Unexpected seed contract")
    recipes = variation.get("pilot_recipes")
    _require(isinstance(recipes, list), "Pilot recipes are missing")
    minimum_distance = int(variation.get("same_group_pairwise_minimum_different_axes", 0))
    hero_cap = int(variation.get("maximum_same_hero_layout_in_five_card_pilot", 0))
    scene_cap = int(variation.get("maximum_same_interior_scene_in_five_card_pilot", 0))
    _validate_recipe_contract(recipes, minimum_distance, hero_cap, scene_cap)

    profile_items = profile_definition.get("profiles")
    confirmed_items = confirmation.get("confirmed_profiles")
    _require(isinstance(profile_items, list) and len(profile_items) == EXPECTED_PROFILE_COUNT, "Exactly three profile definitions are required")
    _require(isinstance(confirmed_items, list) and len(confirmed_items) == EXPECTED_PROFILE_COUNT, "Exactly three confirmed profiles are required")

    profiles_by_id: Dict[str, Mapping[str, Any]] = {}
    definition_by_vcc: Dict[str, Mapping[str, Any]] = {}
    all_definition_artworks: List[str] = []
    for profile in profile_items:
        _require(isinstance(profile, dict), "Invalid profile definition")
        profile_id = str(profile.get("profile_id", ""))
        vcc_id = str(profile.get("visual_collection_cluster_id", ""))
        artwork_ids = profile.get("pilot_artwork_ids")
        _require(profile_id and profile_id not in profiles_by_id, f"Duplicate or empty profile ID: {profile_id!r}")
        _require(vcc_id and vcc_id not in definition_by_vcc, f"Duplicate or empty VCC ID: {vcc_id!r}")
        _require(isinstance(artwork_ids, list) and len(artwork_ids) == 5, f"Profile {profile_id} must contain five artworks")
        normalized_artworks = [str(item) for item in artwork_ids]
        _require(len(set(normalized_artworks)) == 5, f"Profile {profile_id} contains duplicate artworks")
        _require(len(profile.get("approved_hero_layouts", [])) == 3, f"Profile {profile_id} requires three hero layouts")
        _require(len(profile.get("approved_scene_families", [])) == 3, f"Profile {profile_id} requires three scene families")
        color_system = profile.get("color_system")
        _require(isinstance(color_system, dict), f"Profile {profile_id} color system is missing")
        _require(color_system.get("decorative_color_role_count") == 3, f"Profile {profile_id} must have three color roles")
        _require(len(color_system.get("roles", [])) == 3, f"Profile {profile_id} color-role definitions are incomplete")
        _require(len(color_system.get("representative_values", [])) == 3, f"Profile {profile_id} representative colors are incomplete")
        color_role_ids = [
            str(role.get("id", ""))
            for role in color_system.get("roles", [])
            if isinstance(role, dict)
        ]
        _require(
            len(color_role_ids) == 3 and len(set(color_role_ids)) == 3,
            f"Profile {profile_id} color-role IDs must be unique",
        )
        _require(
            all(
                re.fullmatch(r"#[0-9A-Fa-f]{6}", str(value))
                for value in color_system.get("representative_values", [])
            ),
            f"Profile {profile_id} representative colors must use #RRGGBB",
        )
        profiles_by_id[profile_id] = profile
        definition_by_vcc[vcc_id] = profile
        all_definition_artworks.extend(normalized_artworks)

    _require(len(all_definition_artworks) == EXPECTED_ARTWORK_COUNT, "Profile definitions must contain fifteen artworks")
    _require(len(set(all_definition_artworks)) == EXPECTED_ARTWORK_COUNT, "An artwork is assigned to more than one profile")

    assignments: Dict[str, Tuple[str, str, int]] = {}
    confirmed_profile_ids: set[str] = set()
    confirmed_vcc_ids: set[str] = set()
    for confirmed in confirmed_items:
        _require(isinstance(confirmed, dict), "Invalid confirmed profile record")
        profile_id = str(confirmed.get("profile_id", ""))
        vcc_id = str(confirmed.get("visual_collection_cluster_id", ""))
        artwork_ids = confirmed.get("artwork_ids")
        _require(profile_id in profiles_by_id, f"Confirmed profile is undefined: {profile_id}")
        _require(vcc_id in definition_by_vcc, f"Confirmed VCC is undefined: {vcc_id}")
        _require(profile_id not in confirmed_profile_ids, f"Duplicate confirmed profile: {profile_id}")
        _require(vcc_id not in confirmed_vcc_ids, f"Duplicate confirmed VCC: {vcc_id}")
        definition = profiles_by_id[profile_id]
        _require(definition.get("visual_collection_cluster_id") == vcc_id, f"Profile/VCC mismatch for {profile_id}")
        _require(isinstance(artwork_ids, list), f"Confirmed artworks are missing for {profile_id}")
        normalized_artworks = [str(item) for item in artwork_ids]
        _require(normalized_artworks == [str(item) for item in definition.get("pilot_artwork_ids", [])], f"Confirmed artwork order differs from {profile_id} definition")
        for position, artwork_id in enumerate(normalized_artworks):
            _require(artwork_id not in assignments, f"Artwork is confirmed more than once: {artwork_id}")
            assignments[artwork_id] = (profile_id, vcc_id, position)
        confirmed_profile_ids.add(profile_id)
        confirmed_vcc_ids.add(vcc_id)

    _require(len(assignments) == EXPECTED_ARTWORK_COUNT, "Confirmation must assign exactly fifteen unique artworks")
    _require(confirmed_profile_ids == set(profiles_by_id), "Not all profile definitions are confirmed")

    return ConfirmedProfileBundle(
        base_dir=root,
        confirmation_sha256=_file_sha256(confirmation_path),
        profile_definition_sha256=profile_hash,
        slide_contract_sha256=contract_hash,
        profile_definition=profile_definition,
        slide_contract=slide_contract,
        confirmation=confirmation,
        profiles_by_id=profiles_by_id,
        assignments_by_artwork_id=assignments,
        pilot_recipes=tuple(recipes),
    )


def select_group_profile(
    bundle: ConfirmedProfileBundle,
    artwork_id: str | int,
    sku_id: str,
    expected_vcc_id: str | None = None,
) -> Dict[str, Any]:
    """Resolve one confirmed artwork and its deterministic pilot recipe."""

    normalized_artwork_id = _normalize_identifier(artwork_id, "Artwork ID")
    normalized_sku_id = _normalize_identifier(sku_id, "SKU ID")
    if normalized_artwork_id not in bundle.assignments_by_artwork_id:
        raise ProfileSelectionError(
            f"Artwork {normalized_artwork_id!r} has no confirmed Group Profile; automatic extension is forbidden"
        )

    profile_id, vcc_id, position = bundle.assignments_by_artwork_id[normalized_artwork_id]
    if expected_vcc_id is not None:
        normalized_expected_vcc = _normalize_identifier(expected_vcc_id, "Expected VCC ID")
        if normalized_expected_vcc != vcc_id:
            raise ProfileSelectionError(
                f"Expected VCC {normalized_expected_vcc!r} does not match confirmed VCC {vcc_id!r}"
            )
    profile = bundle.profiles_by_id[profile_id]
    profile_version = str(profile.get("profile_version", ""))
    recipe = bundle.pilot_recipes[position]
    axes = tuple(str(axis) for axis in recipe["axes"])
    axis_map = dict(zip(("hero", "angle", "scene", "background", "details", "text"), axes))

    seed_material = "|".join((profile_id, profile_version, normalized_artwork_id, normalized_sku_id))
    seed_sha256 = sha256(seed_material.encode("utf-8")).hexdigest()

    hero_index = _axis_number(axis_map["hero"], "H") - 1
    scene_index = _axis_number(axis_map["scene"], "S") - 1
    text_index = _axis_number(axis_map["text"], "T") - 1
    approved_hero_layouts = tuple(str(item) for item in profile["approved_hero_layouts"])
    approved_scene_families = tuple(str(item) for item in profile["approved_scene_families"])
    text_tone = tuple(str(item) for item in profile.get("text_tone", []))

    selected = {
        "schema_version": "1.0",
        "selection_status": "CONFIRMED_PILOT_SELECTION",
        "adopted_status": "CONFIRMED_PILOT",
        "artwork_id": normalized_artwork_id,
        "sku_id": normalized_sku_id,
        "profile_id": profile_id,
        "profile_version": profile_version,
        "visual_collection_cluster_id": vcc_id,
        "confirmed_member_position": position + 1,
        "recipe_slot": int(recipe["slot"]),
        "recipe_axes": axis_map,
        "seed_contract": "sha256(profile_id|profile_version|artwork_id|sku_id)",
        "seed_sha256": seed_sha256,
        "selected_visual_route": {
            "hero_layout": approved_hero_layouts[hero_index],
            "scene_family": approved_scene_families[scene_index],
            "text_tone_token": text_tone[text_index % len(text_tone)] if text_tone else None,
        },
        "implementation_binding": {
            "status": "INCOMPLETE",
            "unresolved_symbolic_axes": [
                axis_map["angle"],
                axis_map["background"],
                axis_map["details"],
                axis_map["text"],
            ],
            "unresolved_assets": [
                "hero_layout_template_path",
                "scene_family_template_path",
                "profile_color_role_numeric_ranges",
            ],
            "generation_allowed": False,
        },
        "profile_tokens": {
            "color_system": profile["color_system"],
            "typography": profile["typography"],
            "geometry": profile["geometry"],
            "technical_subsystem": profile["technical_subsystem"],
        },
        "immutable_sources": {
            "confirmation_sha256": bundle.confirmation_sha256,
            "profile_definition_sha256": bundle.profile_definition_sha256,
            "slide_contract_sha256": bundle.slide_contract_sha256,
        },
        "lifecycle": {
            "implementation_allowed": True,
            "pilot_generation_allowed_before_tests_pass": False,
            "automatic_extension_allowed": False,
            "ready_for_upload_implied": False,
        },
    }
    selected["render_contract_sha256"] = _canonical_sha256(selected)
    return selected


def recipe_axis_distance(left: Mapping[str, str], right: Mapping[str, str]) -> int:
    """Return the number of differing controlled-variation axes."""

    axis_names = ("hero", "angle", "scene", "background", "details", "text")
    return sum(str(left.get(name)) != str(right.get(name)) for name in axis_names)


def select_confirmed_pilot(
    bundle: ConfirmedProfileBundle,
    sku_ids_by_artwork_id: Mapping[str, str],
) -> List[Dict[str, Any]]:
    """Select all confirmed pilot artworks in confirmation order."""

    expected = set(bundle.assignments_by_artwork_id)
    supplied = {str(key) for key in sku_ids_by_artwork_id}
    missing = sorted(expected - supplied)
    unknown = sorted(supplied - expected)
    if missing:
        raise ProfileSelectionError(f"SKU IDs are missing for confirmed artworks: {', '.join(missing)}")
    if unknown:
        raise ProfileSelectionError(f"SKU IDs were supplied for unconfirmed artworks: {', '.join(unknown)}")

    ordered_artworks = sorted(
        bundle.assignments_by_artwork_id,
        key=lambda item: (
            bundle.assignments_by_artwork_id[item][0],
            bundle.assignments_by_artwork_id[item][2],
        ),
    )
    return [
        select_group_profile(bundle, artwork_id, sku_ids_by_artwork_id[artwork_id])
        for artwork_id in ordered_artworks
    ]


__all__ = [
    "ConfirmedProfileBundle",
    "ConfirmationError",
    "GroupProfileError",
    "ProfileSelectionError",
    "load_confirmed_profile_bundle",
    "recipe_axis_distance",
    "select_confirmed_pilot",
    "select_group_profile",
]
