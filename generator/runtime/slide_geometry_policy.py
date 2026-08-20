from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import math
from types import MappingProxyType

import data_authority
import geometry_authority


class SlideGeometryPolicyError(ValueError):
    """A fixed, code-only failure at the slide geometry trust boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


POLICY_VERSION = "1.1"
GEOMETRY_NEUTRAL = "GEOMETRY_NEUTRAL"
EXACT_SKU_GEOMETRY = "EXACT_SKU_GEOMETRY"
GEOMETRY_CLASS_UNPROVEN = "GEOMETRY_CLASS_UNPROVEN"

ACCEPTED_SHARED_SLIDE_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "07",
    "08",
    "09",
    "10",
    "11",
)
EXACT_SIZE_SLIDE_ID = "06"
ACCEPTED_SLIDE_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06",
    "07",
    "08",
    "09",
    "10",
    "11",
)
SUPPORTED_FORMAT_KEYS = frozenset({"vertical", "square", "horizontal"})

DECLARATION_KEY = "geometry_class"
RESOLVED_TEMPLATE_SHA256_KEY = "_resolved_template_sha256"
RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY = "_resolved_lighting_template_sha256"
EXACT_RENDERERS = frozenset({"hero_uv", "sizes_hmos", "artwork_quads"})
NEUTRAL_CAPABLE_RENDERERS = frozenset(
    {
        "artwork_crops",
        "static",
        "support_hmos",
        "template",
        "text",
        "verified_fact_guard",
    }
)

# Authority record: decisions/2026-08-10-vertical-neutral-slide-certifications.md
# Narrow, reviewed physical-geometry certifications.  They approve only the
# exact vertical effective configuration and verified template bytes recorded
# here; they do not approve content, visual QA, rendering, release, or any
# square/horizontal variant.
PINNED_NEUTRAL_CERTIFICATIONS = MappingProxyType(
    {
        ("01", "vertical"): (
            "57f3abeeb4b5546fac176f734ad9a06ffffefd17cd915e96c30163506d79d579"
        ),
        ("02", "vertical"): (
            "33f6079844fb04af7b378a4e74334aad4f5d42f3c274f07824c4172858d6d483"
        ),
        ("03", "vertical"): (
            "f6e005afa5c8c0e423bcd2582ab2e47ea243471d8657f77c2bbed7c09cf1db11"
        ),
        ("04", "vertical"): (
            "331ce538b3c6e026cf0c4be61c0fc5cfaf71b50e4bd20cdf70541d9aed281655"
        ),
        ("05", "vertical"): (
            "915d05f994a668f3a1e3e939ce2b037346744781251ec658348ef31f82f9488a"
        ),
        ("07", "vertical"): (
            "3020a53053fa7234763844a0cf0f2b30d2b996dba6019ab5ee531617db893d51"
        ),
        ("08", "vertical"): (
            "a4804e2f7863d6b3f80ec1dc186c98acfb9ea5f830887f75b7dc0584f3c870d8"
        ),
        ("09", "vertical"): (
            "04250b93aa3ae0fe82ae96e499f6e5642902704f9a1d7630b124a12f8a880f60"
        ),
        ("10", "vertical"): (
            "f5ef34f9622698db6443c9a4500caf038a085f81309224ca1b815a9f9368fb3d"
        ),
        ("11", "vertical"): (
            "a3f5851a3871472f48546b54701a19c9e2b2c2fbd2176e5b39a2597471d8a6e9"
        ),
    }
)

# Authority record:
# decisions/2026-08-10-vertical-shared-slide-asset-conflicts.md
#
# These are negative, byte-pinned findings.  The exact reviewed vertical
# historical effective configurations for slides 01, 02, 03, 04, 07, 08, 09,
# and 10 visibly contained product form
# (canvas/subframe/returns or a product back/package).  They therefore cannot
# satisfy the accepted shared-slide GEOMETRY_NEUTRAL contract.  A changed
# config or changed asset does not inherit this classification: it returns to
# GEOMETRY_CLASS_UNPROVEN until separately reviewed.
PINNED_GEOMETRY_BEARING_CONFLICTS = MappingProxyType(
    {
        ("01", "vertical"): (
            "2ce0f849dcecc8f975162032abd8d327dbc0ad7eb7f1ca894b3b6f666361faea"
        ),
        ("02", "vertical"): (
            "da9088a36a3c1e4a75750181cc8e88b25df5b54284ba8b19bb899a3d6f3baaae"
        ),
        ("03", "vertical"): (
            "045e5eb5021c3d058e790100f42dffd2acc32499dc9d51208681b02c1a4cbc07"
        ),
        ("04", "vertical"): (
            "0b73239ad80952e9721b5d6bf652f973d7bd19bc87b2707a52f7287f7f34bbdc"
        ),
        ("07", "vertical"): (
            "c4dab74b957df36d98140a9df756ab7883170f283ada791bc372f86749848007"
        ),
        ("08", "vertical"): (
            "3742604b1cabac9c24460a0763dbf81abea86d2efa392e0250b4cd9e13b8036f"
        ),
        ("09", "vertical"): (
            "4e74a2a31a9c6c589c0dc2de87a073e1d942c59f37524b9c8e981e49849a132f"
        ),
        ("10", "vertical"): (
            "957ade0909720e22ddab9b8b9ee16cae6d5e600fc92f53ec1ba6968fbc7441e9"
        ),
    }
)
PINNED_GEOMETRY_BEARING_ASSET_SHA256 = MappingProxyType(
    {
        ("01", "vertical"): (
            "80eb579345cc5b930d874601e6977fd9aa669e1276d2ec7c6d4257c826e3e982"
        ),
        ("02", "vertical"): (
            "33075efb0becf6cf2a69967eacce376dac620dbd0e0fd37d163ff3b2cb0307bd"
        ),
        ("03", "vertical"): (
            "908b783f5cabd36aeb67c998fe191c5d8b6f6ddc629fcf90eb52a00a5c465c06"
        ),
        ("04", "vertical"): (
            "142a15a436272622952cf9fd6c3228044538caad43dabb1ac75144c8fa7f0186"
        ),
        ("07", "vertical"): (
            "80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7"
        ),
        ("08", "vertical"): (
            "4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546"
        ),
        ("09", "vertical"): (
            "736cab792967bb15ae6cbabeea99b8c02f83f0d78b99ae306a6917b53bd4f935"
        ),
        ("10", "vertical"): (
            "d97eb91c61dda1a4086daa2be8e6e8325b1b6f14f1577746262b03d49ebd824e"
        ),
    }
)

FORBIDDEN_OVERRIDE_KEYS = frozenset(
    {
        "wrap_mode",
        "wrap_bleed_fraction",
        "side_source_fraction",
        "top_source_fraction",
        "bottom_source_fraction",
        "physical_front_width",
        "physical_front_height",
        "wrap_thickness",
        "working_front_width_px",
        "working_front_height_px",
        "expected_input_ratio",
        "ratio_warning_tolerance",
    }
)
FORBIDDEN_OVERRIDE_TOKENS = frozenset(
    "".join(character for character in key if character.isalnum())
    for key in FORBIDDEN_OVERRIDE_KEYS
)
LEGACY_MODE_STRINGS = frozenset(
    {
        "extrapolated_gallery_wrap",
        "full_face_source_wrap",
        "true_gallery_wrap",
        "source_bleed_gallery_wrap",
        "edge_extend",
        "mirror",
    }
)
UNPROVEN_MODE_STRINGS = frozenset(
    {"", "missing", "missing_mode", "none", "unknown", "unknown_mode"}
)

TRIGGER_RENDERER = "EXACT_TRIGGER_RENDERER"
TRIGGER_DESTINATION_QUAD = "EXACT_TRIGGER_DESTINATION_QUAD"
TRIGGER_SIDE_PLANE = "EXACT_TRIGGER_SIDE_PLANE"
TRIGGER_PHYSICAL_KEY = "EXACT_TRIGGER_PHYSICAL_KEY"
TRIGGER_SOURCE_PARTITION = "EXACT_TRIGGER_SOURCE_PARTITION"
TRIGGER_DEPTH = "EXACT_TRIGGER_DEPTH"
TRIGGER_SELECTED_SIZE = "EXACT_TRIGGER_SELECTED_SIZE"
TRIGGER_WRAP = "EXACT_TRIGGER_WRAP"
TRIGGER_PRODUCT_PROJECTION = "EXACT_TRIGGER_PRODUCT_PROJECTION"
TRIGGER_PRODUCT_FORM_SHADOW = "EXACT_TRIGGER_PRODUCT_FORM_SHADOW"
TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY = (
    "EXACT_TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY"
)

ERROR_INPUT_INVALID = "GEOMETRY_POLICY_INPUT_INVALID"
ERROR_SLIDE_ID_INVALID = "GEOMETRY_SLIDE_ID_INVALID"
ERROR_SLIDE_DISABLED = "GEOMETRY_SLIDE_DISABLED"
ERROR_SLIDE_SET_INVALID = "GEOMETRY_SLIDE_SET_INVALID"
ERROR_FORMAT_INVALID = "GEOMETRY_FORMAT_INVALID"
ERROR_RENDERER_INVALID = "GEOMETRY_RENDERER_INVALID"
ERROR_FORMAT_VARIANT_MISSING = "GEOMETRY_FORMAT_VARIANT_MISSING"
ERROR_FORMAT_VARIANT_INVALID = "GEOMETRY_FORMAT_VARIANT_INVALID"
ERROR_LEGACY_OVERRIDE = "GEOMETRY_LEGACY_OVERRIDE_FORBIDDEN"
ERROR_LEGACY_MODE = "GEOMETRY_LEGACY_MODE_FORBIDDEN"
ERROR_NEUTRAL_CERTIFICATE_INVALID = "GEOMETRY_NEUTRAL_CERTIFICATE_INVALID"
ERROR_EXACT_HANDOFF_INVALID = "GEOMETRY_EXACT_HANDOFF_INVALID"
ERROR_EXACT_HANDOFF_FORBIDDEN = "GEOMETRY_EXACT_HANDOFF_FORBIDDEN"
ERROR_CLASS_UNPROVEN = GEOMETRY_CLASS_UNPROVEN
ERROR_CLASS_CONTRACT_MISMATCH = "GEOMETRY_CLASS_CONTRACT_MISMATCH"
ERROR_SHARED_ASSET_CONFLICT = "GEOMETRY_SHARED_ASSET_CONFLICT"
ERROR_DECLARATION_MISSING = "GEOMETRY_CLASS_DECLARATION_MISSING"
ERROR_DECLARATION_INVALID = "GEOMETRY_CLASS_DECLARATION_INVALID"
ERROR_DECLARATION_MISMATCH = "GEOMETRY_CLASS_DECLARATION_MISMATCH"
MAX_JSON_DEPTH = 64


@dataclass(frozen=True, slots=True)
class SlideGeometryCapability:
    """Independently derived capability for one already-effective slide."""

    slide_id: str
    format_key: str
    renderer: str
    derived_class: str
    trigger_codes: tuple[str, ...]
    candidate_effective_slide_digest: str
    neutral_certification_digest: str | None


@dataclass(frozen=True, slots=True)
class SlideGeometryPolicy:
    """Frozen, deterministic policy metadata; it grants no render permission."""

    version: str
    status: str
    slide_id: str
    format_key: str
    accepted_class: str
    declared_class: str
    derived_class: str
    renderer: str
    trigger_codes: tuple[str, ...]
    effective_slide_digest: str
    neutral_certification_digest: str | None
    exact_geometry_plan_digest: str | None
    policy_fingerprint: str
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class SlideGeometryAudit:
    """Code-only static result for one slide; no input value is retained."""

    slide_id: str
    format_key: str
    accepted_class: str
    derived_class: str | None
    status: str
    blocker_code: str | None
    trigger_codes: tuple[str, ...]
    candidate_effective_slide_digest: str | None
    policy_fingerprint: str | None


def _error(code: str) -> SlideGeometryPolicyError:
    return SlideGeometryPolicyError(code)


def _json_clone(value: object, _depth: int = 0) -> object:
    if _depth > MAX_JSON_DEPTH:
        raise _error(ERROR_INPUT_INVALID)
    if value is None or type(value) in {bool, int, str}:
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise _error(ERROR_INPUT_INVALID)
        return value
    if type(value) is dict:
        cloned: dict[str, object] = {}
        folded: set[str] = set()
        for key, item in value.items():
            if type(key) is not str or not key:
                raise _error(ERROR_INPUT_INVALID)
            normalized = key.casefold()
            if normalized in folded:
                raise _error(ERROR_INPUT_INVALID)
            folded.add(normalized)
            cloned[key] = _json_clone(item, _depth + 1)
        return cloned
    if type(value) in {list, tuple}:
        return [_json_clone(item, _depth + 1) for item in value]
    raise _error(ERROR_INPUT_INVALID)


def _canonical_digest(value: object) -> str:
    cloned = _json_clone(value)
    encoded = json.dumps(
        cloned,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def _sha256_digest(value: object, error_code: str) -> str:
    if (
        type(value) is not str
        or len(value) != 64
        or value != value.casefold()
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise _error(error_code)
    return value


def _slide_id(value: object) -> str:
    if type(value) is not str or value not in ACCEPTED_SLIDE_IDS:
        raise _error(ERROR_SLIDE_ID_INVALID)
    return value


def accepted_geometry_class(slide_id: object) -> str:
    normalized = _slide_id(slide_id)
    if normalized == EXACT_SIZE_SLIDE_ID:
        return EXACT_SKU_GEOMETRY
    return GEOMETRY_NEUTRAL


def canonical_effective_slide_digest(effective_slide: object) -> str:
    """Fingerprint the exact effective config that a neutral review certifies."""

    cloned = _json_clone(effective_slide)
    if type(cloned) is not dict:
        raise _error(ERROR_INPUT_INVALID)
    _slide_id(cloned.get("id"))
    if cloned.get("enabled") is not True:
        raise _error(ERROR_SLIDE_DISABLED)
    format_key = cloned.get("_format_key")
    if type(format_key) is not str or format_key not in SUPPORTED_FORMAT_KEYS:
        raise _error(ERROR_FORMAT_INVALID)
    return _canonical_digest(cloned)


def effective_slide_for_format(
    slide: object,
    format_key: object,
) -> dict[str, object]:
    """Apply the active generator's top-level format-variant merge safely."""

    if type(format_key) is not str or format_key not in SUPPORTED_FORMAT_KEYS:
        raise _error(ERROR_FORMAT_INVALID)
    cloned = _json_clone(slide)
    if type(cloned) is not dict:
        raise _error(ERROR_INPUT_INVALID)
    slide_id = _slide_id(cloned.get("id"))
    base_name = cloned.get("name")

    variants = cloned.pop("format_variants", {})
    if type(variants) is not dict:
        raise _error(ERROR_FORMAT_VARIANT_INVALID)
    if any(key not in SUPPORTED_FORMAT_KEYS for key in variants):
        raise _error(ERROR_FORMAT_VARIANT_INVALID)
    variant = variants.get(format_key)
    if not variant:
        if format_key != "vertical":
            raise _error(ERROR_FORMAT_VARIANT_MISSING)
        effective = cloned
    else:
        if type(variant) is not dict:
            raise _error(ERROR_FORMAT_VARIANT_INVALID)
        effective = dict(cloned)
        for key, value in variant.items():
            if key != "placement_overrides":
                effective[key] = value
        if "placement_overrides" in variant:
            placements = effective.get("placements", [])
            overrides = variant["placement_overrides"]
            if type(placements) is not list or type(overrides) is not list:
                raise _error(ERROR_FORMAT_VARIANT_INVALID)
            if len(placements) != len(overrides):
                raise _error(ERROR_FORMAT_VARIANT_INVALID)
            merged_placements: list[dict[str, object]] = []
            for placement, override in zip(placements, overrides):
                if type(placement) is not dict or type(override) is not dict:
                    raise _error(ERROR_FORMAT_VARIANT_INVALID)
                merged = dict(placement)
                merged.update(override)
                merged_placements.append(merged)
            effective["placements"] = merged_placements

    effective["id"] = slide_id
    if base_name is not None:
        effective["name"] = base_name
    effective.pop("format_variants", None)
    effective["_format_key"] = format_key
    return effective


def _is_editorial_crop_quad(node: dict[str, object], renderer: str) -> bool:
    if renderer != "artwork_crops":
        return False
    keys = {key.casefold() for key in node if type(key) is str}
    return bool(
        keys.intersection({"crop_role", "smart_crop", "source_crop"})
    ) and not bool(
        keys.intersection(
            {
                "bottom_side_quad",
                "left_side_quad",
                "right_side_quad",
                "top_side_quad",
            }
        )
    )


def _key_trigger(key: str, node: dict[str, object], renderer: str) -> str | None:
    normalized = key.casefold()
    compact = "".join(character for character in normalized if character.isalnum())
    if compact == "quad":
        if _is_editorial_crop_quad(node, renderer):
            return None
        return TRIGGER_DESTINATION_QUAD
    if "quad" in compact:
        return TRIGGER_SIDE_PLANE
    if (
        "plane" in compact
        and any(
            token in compact
            for token in ("bottom", "front", "left", "return", "right", "side", "top")
        )
    ):
        return TRIGGER_SIDE_PLANE
    if "physical" in compact:
        return TRIGGER_PHYSICAL_KEY
    if any(
        token in compact
        for token in ("sourceband", "sourcecell", "sourcefraction", "sourcepartition")
    ):
        return TRIGGER_SOURCE_PARTITION
    if "depth" in compact:
        return TRIGGER_DEPTH
    if "selectedsize" in compact:
        return TRIGGER_SELECTED_SIZE
    if "wrap" in compact:
        return TRIGGER_WRAP
    if compact == "mountmode" or any(
        token in compact for token in ("fullproduct", "projection", "silhouette")
    ):
        return TRIGGER_PRODUCT_PROJECTION
    if "outline" in compact or "shadow" in compact:
        return TRIGGER_PRODUCT_FORM_SHADOW
    if compact.endswith("cm") and any(
        token in compact for token in ("band", "depth", "height", "size", "width")
    ):
        return TRIGGER_PHYSICAL_KEY
    return None


def _collect_exact_triggers(value: object, renderer: str) -> tuple[str, ...]:
    triggers: set[str] = set()

    def visit(node: object, parent_key: str = "", depth: int = 0) -> None:
        if depth > MAX_JSON_DEPTH:
            raise _error(ERROR_INPUT_INVALID)
        if type(node) is dict:
            for key, item in node.items():
                normalized = key.casefold()
                compact = "".join(
                    character for character in normalized if character.isalnum()
                )
                if compact in FORBIDDEN_OVERRIDE_TOKENS:
                    raise _error(ERROR_LEGACY_OVERRIDE)
                if type(item) is str:
                    mode = item.strip().casefold()
                    if mode in LEGACY_MODE_STRINGS:
                        raise _error(ERROR_LEGACY_MODE)
                    if (
                        ("mode" in compact or "wrap" in compact)
                        and mode in UNPROVEN_MODE_STRINGS
                    ):
                        raise _error(ERROR_LEGACY_MODE)
                trigger = _key_trigger(key, node, renderer)
                if trigger is not None:
                    triggers.add(trigger)
                visit(item, normalized, depth + 1)
        elif type(node) is list:
            for item in node:
                visit(item, parent_key, depth + 1)
        elif type(node) is str:
            if node.strip().casefold() in LEGACY_MODE_STRINGS:
                raise _error(ERROR_LEGACY_MODE)

    visit(value)
    if renderer in EXACT_RENDERERS:
        triggers.add(TRIGGER_RENDERER)
    return tuple(sorted(triggers))


def _pinned_neutral_certification(
    slide_id: str,
    format_key: str,
    candidate_digest: str,
    effective_slide: dict[str, object],
) -> str | None:
    value = PINNED_NEUTRAL_CERTIFICATIONS.get((slide_id, format_key))
    if value is None:
        return None
    _sha256_digest(
        effective_slide.get(RESOLVED_TEMPLATE_SHA256_KEY),
        ERROR_NEUTRAL_CERTIFICATE_INVALID,
    )
    if effective_slide.get("lighting_template"):
        _sha256_digest(
            effective_slide.get(RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY),
            ERROR_NEUTRAL_CERTIFICATE_INVALID,
        )
    certificate = _sha256_digest(value, ERROR_NEUTRAL_CERTIFICATE_INVALID)
    if certificate != candidate_digest:
        raise _error(ERROR_NEUTRAL_CERTIFICATE_INVALID)
    return certificate


def _pinned_geometry_bearing_conflict(
    slide_id: str,
    format_key: str,
    candidate_digest: str,
    effective_slide: dict[str, object],
) -> str | None:
    """Return a reviewed negative finding only for the exact pinned bytes."""

    value = PINNED_GEOMETRY_BEARING_CONFLICTS.get((slide_id, format_key))
    if value is None:
        return None
    expected_asset_digest = PINNED_GEOMETRY_BEARING_ASSET_SHA256.get(
        (slide_id, format_key)
    )
    if expected_asset_digest is None:
        raise _error(ERROR_INPUT_INVALID)
    conflict_digest = _sha256_digest(value, ERROR_INPUT_INVALID)
    if candidate_digest != conflict_digest:
        return None
    actual_asset_digest = _sha256_digest(
        effective_slide.get(RESOLVED_TEMPLATE_SHA256_KEY),
        ERROR_INPUT_INVALID,
    )
    if actual_asset_digest != _sha256_digest(
        expected_asset_digest,
        ERROR_INPUT_INVALID,
    ):
        return None
    if effective_slide.get("lighting_template"):
        _sha256_digest(
            effective_slide.get(RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY),
            ERROR_INPUT_INVALID,
        )
    return conflict_digest


def classify_slide_geometry_capability(
    effective_slide: object,
) -> SlideGeometryCapability:
    """Derive capability without trusting ``geometry_class``."""

    cloned = _json_clone(effective_slide)
    if type(cloned) is not dict:
        raise _error(ERROR_INPUT_INVALID)
    slide_id = _slide_id(cloned.get("id"))
    if cloned.get("enabled") is not True:
        raise _error(ERROR_SLIDE_DISABLED)
    format_key = cloned.get("_format_key")
    if type(format_key) is not str or format_key not in SUPPORTED_FORMAT_KEYS:
        raise _error(ERROR_FORMAT_INVALID)
    renderer_value = cloned.get("renderer")
    if (
        type(renderer_value) is not str
        or not renderer_value
        or renderer_value != renderer_value.strip().casefold()
    ):
        raise _error(ERROR_RENDERER_INVALID)
    renderer = renderer_value
    candidate_digest = canonical_effective_slide_digest(cloned)
    triggers = set(_collect_exact_triggers(cloned, renderer))
    if _pinned_geometry_bearing_conflict(
        slide_id,
        format_key,
        candidate_digest,
        cloned,
    ) is not None:
        triggers.add(TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY)
    ordered_triggers = tuple(sorted(triggers))
    if ordered_triggers:
        derived_class = EXACT_SKU_GEOMETRY
        certificate = None
    elif renderer in NEUTRAL_CAPABLE_RENDERERS:
        certificate = _pinned_neutral_certification(
            slide_id,
            format_key,
            candidate_digest,
            cloned,
        )
        derived_class = (
            GEOMETRY_NEUTRAL
            if certificate is not None
            else GEOMETRY_CLASS_UNPROVEN
        )
    else:
        derived_class = GEOMETRY_CLASS_UNPROVEN
        certificate = None

    return SlideGeometryCapability(
        slide_id=slide_id,
        format_key=format_key,
        renderer=renderer,
        derived_class=derived_class,
        trigger_codes=ordered_triggers,
        candidate_effective_slide_digest=candidate_digest,
        neutral_certification_digest=certificate,
    )


def _trusted_exact_geometry_digest(
    physical_format_plan: object,
    exact_geometry_plan: object,
) -> str:
    if (
        type(physical_format_plan) is not data_authority.PhysicalFormatPlan
        or type(exact_geometry_plan) is not geometry_authority.ExactGeometryPlan
    ):
        raise _error(ERROR_EXACT_HANDOFF_INVALID)
    try:
        rebuilt = geometry_authority.plan_exact_geometry(
            physical_format_plan,
            provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
        )
        if exact_geometry_plan != rebuilt:
            raise _error(ERROR_EXACT_HANDOFF_INVALID)
        payload = geometry_authority.canonical_geometry_payload(exact_geometry_plan)
        return _canonical_digest(payload)
    except (
        geometry_authority.GeometryAuthorityError,
        SlideGeometryPolicyError,
        TypeError,
        ValueError,
    ):
        raise _error(ERROR_EXACT_HANDOFF_INVALID) from None


def plan_slide_geometry_policy(
    effective_slide: object,
    *,
    physical_format_plan: object = None,
    exact_geometry_plan: object = None,
) -> SlideGeometryPolicy:
    """Build a locked policy only when accepted, declared and derived classes agree."""

    cloned = _json_clone(effective_slide)
    if type(cloned) is not dict:
        raise _error(ERROR_INPUT_INVALID)
    capability = classify_slide_geometry_capability(cloned)
    accepted_class = accepted_geometry_class(capability.slide_id)
    if capability.derived_class == GEOMETRY_CLASS_UNPROVEN:
        raise _error(ERROR_CLASS_UNPROVEN)
    if capability.derived_class != accepted_class:
        if (
            accepted_class == GEOMETRY_NEUTRAL
            and TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY
            in capability.trigger_codes
        ):
            raise _error(ERROR_SHARED_ASSET_CONFLICT)
        raise _error(ERROR_CLASS_CONTRACT_MISMATCH)

    if DECLARATION_KEY not in cloned:
        raise _error(ERROR_DECLARATION_MISSING)
    declared_class = cloned[DECLARATION_KEY]
    if (
        type(declared_class) is not str
        or declared_class not in {GEOMETRY_NEUTRAL, EXACT_SKU_GEOMETRY}
    ):
        raise _error(ERROR_DECLARATION_INVALID)
    if declared_class != capability.derived_class:
        raise _error(ERROR_DECLARATION_MISMATCH)

    if capability.derived_class == EXACT_SKU_GEOMETRY:
        exact_digest = _trusted_exact_geometry_digest(
            physical_format_plan,
            exact_geometry_plan,
        )
        neutral_digest = None
    else:
        if physical_format_plan is not None or exact_geometry_plan is not None:
            raise _error(ERROR_EXACT_HANDOFF_FORBIDDEN)
        if capability.neutral_certification_digest is None:
            raise _error(ERROR_NEUTRAL_CERTIFICATE_INVALID)
        exact_digest = None
        neutral_digest = capability.neutral_certification_digest

    effective_digest = _canonical_digest(cloned)
    fingerprint_payload = {
        "accepted_class": accepted_class,
        "declared_class": declared_class,
        "derived_class": capability.derived_class,
        "effective_slide_digest": effective_digest,
        "exact_geometry_plan_digest": exact_digest,
        "format_key": capability.format_key,
        "neutral_certification_digest": neutral_digest,
        "policy_version": POLICY_VERSION,
        "renderer": capability.renderer,
        "slide_id": capability.slide_id,
        "trigger_codes": list(capability.trigger_codes),
    }
    policy_fingerprint = _canonical_digest(fingerprint_payload)
    return SlideGeometryPolicy(
        version=POLICY_VERSION,
        status="SLIDE_GEOMETRY_CLASSIFIED_NO_RENDER",
        slide_id=capability.slide_id,
        format_key=capability.format_key,
        accepted_class=accepted_class,
        declared_class=declared_class,
        derived_class=capability.derived_class,
        renderer=capability.renderer,
        trigger_codes=capability.trigger_codes,
        effective_slide_digest=effective_digest,
        neutral_certification_digest=neutral_digest,
        exact_geometry_plan_digest=exact_digest,
        policy_fingerprint=policy_fingerprint,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )


def audit_effective_slide(
    effective_slide: object,
    *,
    physical_format_plan: object = None,
    exact_geometry_plan: object = None,
) -> SlideGeometryAudit:
    """Return a non-throwing, code-only audit result for one effective slide."""

    slide_id = "UNPROVEN"
    format_key = "UNPROVEN"
    accepted_class = GEOMETRY_CLASS_UNPROVEN
    derived_class: str | None = None
    triggers: tuple[str, ...] = ()
    candidate_digest: str | None = None
    try:
        cloned = _json_clone(effective_slide)
        if type(cloned) is not dict:
            raise _error(ERROR_INPUT_INVALID)
        if type(cloned.get("id")) is str:
            slide_id = cloned["id"]
        if type(cloned.get("_format_key")) is str:
            format_key = cloned["_format_key"]
        accepted_class = accepted_geometry_class(slide_id)
        capability = classify_slide_geometry_capability(cloned)
        derived_class = capability.derived_class
        triggers = capability.trigger_codes
        candidate_digest = capability.candidate_effective_slide_digest
        policy = plan_slide_geometry_policy(
            cloned,
            physical_format_plan=physical_format_plan,
            exact_geometry_plan=exact_geometry_plan,
        )
    except SlideGeometryPolicyError as error:
        return SlideGeometryAudit(
            slide_id=slide_id if slide_id in ACCEPTED_SLIDE_IDS else "UNPROVEN",
            format_key=(
                format_key if format_key in SUPPORTED_FORMAT_KEYS else "UNPROVEN"
            ),
            accepted_class=accepted_class,
            derived_class=derived_class,
            status="BLOCKED",
            blocker_code=error.code,
            trigger_codes=triggers,
            candidate_effective_slide_digest=candidate_digest,
            policy_fingerprint=None,
        )
    except Exception:
        return SlideGeometryAudit(
            slide_id=slide_id if slide_id in ACCEPTED_SLIDE_IDS else "UNPROVEN",
            format_key=(
                format_key if format_key in SUPPORTED_FORMAT_KEYS else "UNPROVEN"
            ),
            accepted_class=accepted_class,
            derived_class=derived_class,
            status="BLOCKED",
            blocker_code=ERROR_INPUT_INVALID,
            trigger_codes=triggers,
            candidate_effective_slide_digest=candidate_digest,
            policy_fingerprint=None,
        )
    return SlideGeometryAudit(
        slide_id=policy.slide_id,
        format_key=policy.format_key,
        accepted_class=policy.accepted_class,
        derived_class=policy.derived_class,
        status="PASS_NO_RENDER",
        blocker_code=None,
        trigger_codes=policy.trigger_codes,
        candidate_effective_slide_digest=capability.candidate_effective_slide_digest,
        policy_fingerprint=policy.policy_fingerprint,
    )


def audit_project_slides(
    project: object,
    *,
    format_key: object,
    physical_format_plans: object = None,
    exact_geometry_plans: object = None,
) -> tuple[SlideGeometryAudit, ...]:
    """Audit the exact accepted 10+1 slide set without rendering or I/O."""

    cloned = _json_clone(project)
    if type(cloned) is not dict or type(cloned.get("slides")) is not list:
        raise _error(ERROR_INPUT_INVALID)
    if type(format_key) is not str or format_key not in SUPPORTED_FORMAT_KEYS:
        raise _error(ERROR_FORMAT_INVALID)
    slides = cloned["slides"]
    ids = [slide.get("id") if type(slide) is dict else None for slide in slides]
    if (
        len(ids) != len(ACCEPTED_SLIDE_IDS)
        or any(type(slide_id) is not str for slide_id in ids)
        or tuple(sorted(ids)) != ACCEPTED_SLIDE_IDS
        or any(type(slide) is not dict or slide.get("enabled") is not True for slide in slides)
    ):
        raise _error(ERROR_SLIDE_SET_INVALID)

    physical_map = {} if physical_format_plans is None else physical_format_plans
    exact_map = {} if exact_geometry_plans is None else exact_geometry_plans
    if type(physical_map) is not dict or type(exact_map) is not dict:
        raise _error(ERROR_INPUT_INVALID)
    if any(type(key) is not str or key not in ACCEPTED_SLIDE_IDS for key in physical_map):
        raise _error(ERROR_INPUT_INVALID)
    if any(type(key) is not str or key not in ACCEPTED_SLIDE_IDS for key in exact_map):
        raise _error(ERROR_INPUT_INVALID)
    if set(physical_map) != set(exact_map) or not set(physical_map).issubset(
        {EXACT_SIZE_SLIDE_ID}
    ):
        raise _error(ERROR_INPUT_INVALID)

    by_id = {slide["id"]: slide for slide in slides}
    results: list[SlideGeometryAudit] = []
    for slide_id in ACCEPTED_SLIDE_IDS:
        try:
            effective = effective_slide_for_format(by_id[slide_id], format_key)
        except SlideGeometryPolicyError as error:
            results.append(
                SlideGeometryAudit(
                    slide_id=slide_id,
                    format_key=(
                        format_key
                        if type(format_key) is str and format_key in SUPPORTED_FORMAT_KEYS
                        else "UNPROVEN"
                    ),
                    accepted_class=accepted_geometry_class(slide_id),
                    derived_class=None,
                    status="BLOCKED",
                    blocker_code=error.code,
                    trigger_codes=(),
                    candidate_effective_slide_digest=None,
                    policy_fingerprint=None,
                )
            )
            continue
        results.append(
            audit_effective_slide(
                effective,
                physical_format_plan=physical_map.get(slide_id),
                exact_geometry_plan=exact_map.get(slide_id),
            )
        )
    return tuple(results)
