from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from collections.abc import Mapping, Sequence
from types import MappingProxyType

import data_authority
import geometry_authority


class SizeSlideGeometryError(ValueError):
    """A fixed, value-free failure at the six-size geometry boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


SIZE_SLIDE_GEOMETRY_VERSION = "1.0"
SIZE_SLIDE_GEOMETRY_STATUS = "SIX_SIZE_EXACT_GEOMETRY_PLANNED_NO_RENDER"
SIZE_SLIDE_ID = "06"
SIZE_SLIDE_RENDERER = "sizes_hmos"
EXACT_GEOMETRY_CLASS = "EXACT_SKU_GEOMETRY"

ERROR_INPUT_INVALID = "SIZE_SLIDE_GEOMETRY_INPUT_INVALID"
ERROR_PHYSICAL_PLAN_INVALID = "SIZE_SLIDE_PHYSICAL_PLAN_INVALID"
ERROR_SET_INVALID = "SIZE_SLIDE_GEOMETRY_SET_INVALID"
ERROR_ENTRY_INVALID = "SIZE_SLIDE_GEOMETRY_ENTRY_INVALID"
ERROR_EXPANDED_SET_INVALID = "SIZE_SLIDE_EXPANDED_SET_INVALID"
ERROR_VARIANT_INVALID = "SIZE_SLIDE_VARIANT_INVALID"
ERROR_HANDOFF_MISMATCH = "SIZE_SLIDE_GEOMETRY_HANDOFF_MISMATCH"


@dataclass(frozen=True, slots=True)
class SizeSlideGeometryEntry:
    """One exact, release-blocked geometry plan for one accepted full size."""

    size_cm: tuple[int, int]
    size_identity: str
    source_size_identity: str
    physical_format_plan: data_authority.PhysicalFormatPlan
    exact_geometry_plan: geometry_authority.ExactGeometryPlan
    exact_geometry_digest: str
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class SizeSlideGeometrySet:
    """The six independent exact plans required by logical slide 06."""

    version: str
    status: str
    source_physical_format_plan: data_authority.PhysicalFormatPlan
    entries: tuple[SizeSlideGeometryEntry, ...]
    plan_digest: str
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class ExpandedSizeSlideBinding:
    """A no-render binding from one expanded output id to one exact plan."""

    output_id: str
    size_cm: tuple[int, int]
    exact_geometry_digest: str
    physical_format_plan: data_authority.PhysicalFormatPlan
    exact_geometry_plan: geometry_authority.ExactGeometryPlan
    render_execution_allowed: bool
    release_execution_allowed: bool


def _error(code: str) -> SizeSlideGeometryError:
    return SizeSlideGeometryError(code)


def _digest(value: object) -> str:
    try:
        encoded = json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        raise _error(ERROR_INPUT_INVALID) from None
    return sha256(encoded).hexdigest()


def _valid_digest(value: object) -> bool:
    return bool(
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _physical_payload(
    value: data_authority.PhysicalFormatPlan,
) -> dict[str, object]:
    try:
        plan = data_authority.validate_physical_format_plan(value)
    except data_authority.DataAuthorityError:
        raise _error(ERROR_PHYSICAL_PLAN_INVALID) from None
    return {
        "version": plan.version,
        "status": plan.status,
        "matrix_sha256": plan.matrix_sha256,
        "artwork_id": plan.artwork_id,
        "group_profile_id": plan.group_profile_id,
        "format_code": plan.format_code,
        "scene_key": plan.scene_key,
        "orientation": plan.orientation,
        "sizes_cm": [list(size) for size in plan.sizes_cm],
        "selected_size_cm": list(plan.selected_size_cm),
        "release_execution_allowed": plan.release_execution_allowed,
    }


def _strict_size(value: object, *, code: str) -> tuple[int, int]:
    if (
        type(value) is not tuple
        or len(value) != 2
        or any(type(item) is not int or item <= 0 for item in value)
    ):
        raise _error(code)
    return value


def physical_format_plan_for_size(
    source: data_authority.PhysicalFormatPlan,
    *,
    size_cm: tuple[int, int],
) -> data_authority.PhysicalFormatPlan:
    """Select one accepted size without parsing display or seller strings."""

    try:
        plan = data_authority.validate_physical_format_plan(source)
    except data_authority.DataAuthorityError:
        raise _error(ERROR_PHYSICAL_PLAN_INVALID) from None
    selected = _strict_size(size_cm, code=ERROR_ENTRY_INVALID)
    if selected not in plan.sizes_cm:
        raise _error(ERROR_ENTRY_INVALID)
    try:
        return data_authority.validate_physical_format_plan(
            data_authority.PhysicalFormatPlan(
                version=plan.version,
                status=plan.status,
                matrix_sha256=plan.matrix_sha256,
                artwork_id=plan.artwork_id,
                group_profile_id=plan.group_profile_id,
                format_code=plan.format_code,
                scene_key=plan.scene_key,
                orientation=plan.orientation,
                sizes_cm=plan.sizes_cm,
                selected_size_cm=selected,
                release_execution_allowed=False,
            )
        )
    except data_authority.DataAuthorityError:
        raise _error(ERROR_ENTRY_INVALID) from None


def _geometry_digest(value: geometry_authority.ExactGeometryPlan) -> str:
    try:
        payload = geometry_authority.canonical_geometry_payload(value)
    except geometry_authority.GeometryAuthorityError:
        raise _error(ERROR_ENTRY_INVALID) from None
    return _digest(payload)


def _entry_payload(entry: SizeSlideGeometryEntry) -> dict[str, object]:
    return {
        "size_cm": list(entry.size_cm),
        "size_identity": entry.size_identity,
        "source_size_identity": entry.source_size_identity,
        "physical_format_plan": _physical_payload(entry.physical_format_plan),
        "exact_geometry_plan": geometry_authority.canonical_geometry_payload(
            entry.exact_geometry_plan
        ),
        "exact_geometry_digest": entry.exact_geometry_digest,
        "render_execution_allowed": entry.render_execution_allowed,
        "release_execution_allowed": entry.release_execution_allowed,
    }


def _set_payload_without_digest(
    source: data_authority.PhysicalFormatPlan,
    entries: tuple[SizeSlideGeometryEntry, ...],
) -> dict[str, object]:
    return {
        "version": SIZE_SLIDE_GEOMETRY_VERSION,
        "status": SIZE_SLIDE_GEOMETRY_STATUS,
        "source_physical_format_plan": _physical_payload(source),
        "entries": [_entry_payload(entry) for entry in entries],
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }


def _validate_entry(
    value: object,
    *,
    source: data_authority.PhysicalFormatPlan,
    expected_size: tuple[int, int],
) -> SizeSlideGeometryEntry:
    if type(value) is not SizeSlideGeometryEntry:
        raise _error(ERROR_ENTRY_INVALID)
    entry = value
    size = _strict_size(entry.size_cm, code=ERROR_ENTRY_INVALID)
    width_cm, height_cm = size
    if (
        size != expected_size
        or type(entry.size_identity) is not str
        or entry.size_identity != f"{width_cm}\u00d7{height_cm}"
        or type(entry.source_size_identity) is not str
        or entry.source_size_identity != f"{width_cm}\u0445{height_cm}"
        or entry.render_execution_allowed is not False
        or entry.release_execution_allowed is not False
        or not _valid_digest(entry.exact_geometry_digest)
    ):
        raise _error(ERROR_ENTRY_INVALID)

    expected_physical = physical_format_plan_for_size(source, size_cm=size)
    try:
        transported_physical = data_authority.validate_physical_format_plan(
            entry.physical_format_plan
        )
    except data_authority.DataAuthorityError:
        raise _error(ERROR_ENTRY_INVALID) from None
    if transported_physical != expected_physical:
        raise _error(ERROR_ENTRY_INVALID)

    try:
        transported_geometry = geometry_authority.validate_exact_geometry_plan(
            entry.exact_geometry_plan
        )
        expected_geometry = geometry_authority.plan_exact_geometry(
            expected_physical,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
    except geometry_authority.GeometryAuthorityError:
        raise _error(ERROR_ENTRY_INVALID) from None
    if transported_geometry != expected_geometry:
        raise _error(ERROR_ENTRY_INVALID)
    if entry.exact_geometry_digest != _geometry_digest(transported_geometry):
        raise _error(ERROR_ENTRY_INVALID)
    return entry


def validate_size_slide_geometry_set(value: object) -> SizeSlideGeometrySet:
    """Strictly validate a transported six-size plan before consumption."""

    if type(value) is not SizeSlideGeometrySet:
        raise _error(ERROR_SET_INVALID)
    plan_set = value
    if (
        type(plan_set.version) is not str
        or plan_set.version != SIZE_SLIDE_GEOMETRY_VERSION
        or type(plan_set.status) is not str
        or plan_set.status != SIZE_SLIDE_GEOMETRY_STATUS
        or plan_set.render_execution_allowed is not False
        or plan_set.release_execution_allowed is not False
        or type(plan_set.entries) is not tuple
        or len(plan_set.entries) != 6
        or not _valid_digest(plan_set.plan_digest)
    ):
        raise _error(ERROR_SET_INVALID)
    try:
        source = data_authority.validate_physical_format_plan(
            plan_set.source_physical_format_plan
        )
    except data_authority.DataAuthorityError:
        raise _error(ERROR_SET_INVALID) from None

    validated_entries = tuple(
        _validate_entry(entry, source=source, expected_size=expected_size)
        for entry, expected_size in zip(plan_set.entries, source.sizes_cm)
    )
    if tuple(entry.size_cm for entry in validated_entries) != source.sizes_cm:
        raise _error(ERROR_SET_INVALID)
    expected_digest = _digest(
        _set_payload_without_digest(source, validated_entries)
    )
    if plan_set.plan_digest != expected_digest:
        raise _error(ERROR_SET_INVALID)
    return plan_set


def plan_size_slide_geometry_set(
    physical_format_plan: data_authority.PhysicalFormatPlan,
    *,
    provenance: Mapping[str, object],
) -> SizeSlideGeometrySet:
    """Derive six independent exact plans; never render, read, or write."""

    try:
        source = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except data_authority.DataAuthorityError:
        raise _error(ERROR_PHYSICAL_PLAN_INVALID) from None
    if type(provenance) not in {dict, MappingProxyType}:
        raise _error(ERROR_INPUT_INVALID)

    entries: list[SizeSlideGeometryEntry] = []
    for size in source.sizes_cm:
        selected = physical_format_plan_for_size(source, size_cm=size)
        try:
            geometry = geometry_authority.plan_exact_geometry(
                selected,
                provenance=provenance,
            )
        except geometry_authority.GeometryAuthorityError:
            raise _error(ERROR_ENTRY_INVALID) from None
        width_cm, height_cm = size
        entries.append(
            SizeSlideGeometryEntry(
                size_cm=size,
                size_identity=f"{width_cm}\u00d7{height_cm}",
                source_size_identity=f"{width_cm}\u0445{height_cm}",
                physical_format_plan=selected,
                exact_geometry_plan=geometry,
                exact_geometry_digest=_geometry_digest(geometry),
                render_execution_allowed=False,
                release_execution_allowed=False,
            )
        )
    frozen_entries = tuple(entries)
    result = SizeSlideGeometrySet(
        version=SIZE_SLIDE_GEOMETRY_VERSION,
        status=SIZE_SLIDE_GEOMETRY_STATUS,
        source_physical_format_plan=source,
        entries=frozen_entries,
        plan_digest=_digest(_set_payload_without_digest(source, frozen_entries)),
        render_execution_allowed=False,
        release_execution_allowed=False,
    )
    return validate_size_slide_geometry_set(result)


def canonical_size_slide_geometry_payload(
    value: SizeSlideGeometrySet,
) -> dict[str, object]:
    """Return the validated, deterministic payload used by fingerprints."""

    plan_set = validate_size_slide_geometry_set(value)
    payload = _set_payload_without_digest(
        plan_set.source_physical_format_plan,
        plan_set.entries,
    )
    payload["plan_digest"] = plan_set.plan_digest
    return payload


def entry_for_size(
    value: SizeSlideGeometrySet,
    *,
    size_cm: tuple[int, int],
) -> SizeSlideGeometryEntry:
    plan_set = validate_size_slide_geometry_set(value)
    selected = _strict_size(size_cm, code=ERROR_ENTRY_INVALID)
    for entry in plan_set.entries:
        if entry.size_cm == selected:
            return entry
    raise _error(ERROR_ENTRY_INVALID)


def _variant_size(value: object) -> tuple[int, int]:
    if type(value) is not dict:
        raise _error(ERROR_VARIANT_INVALID)
    width_cm = value.get("width_cm")
    height_cm = value.get("height_cm")
    if (
        type(width_cm) is not int
        or type(height_cm) is not int
        or width_cm <= 0
        or height_cm <= 0
        or value.get("size") != f"{width_cm}\u00d7{height_cm}"
        or value.get("source_size") != f"{width_cm}\u0445{height_cm}"
        or type(value.get("format")) is not str
        or value.get("verified") is not True
        or value.get("source") != data_authority.BOUND_VARIANT_SOURCE
        or value.get("release_allowed") is not False
    ):
        raise _error(ERROR_VARIANT_INVALID)
    seller_article = value.get("seller_article")
    if (
        type(seller_article) is not str
        or seller_article == ""
        or seller_article.isspace()
    ):
        raise _error(ERROR_VARIANT_INVALID)
    wb_article = value.get("wb_article")
    barcode = value.get("barcode")
    if (wb_article is None) != (barcode is None):
        raise _error(ERROR_VARIANT_INVALID)
    if wb_article is not None and (
        type(wb_article) is not str
        or not wb_article
        or wb_article.isspace()
        or type(barcode) is not str
        or not barcode
        or barcode.isspace()
    ):
        raise _error(ERROR_VARIANT_INVALID)
    return width_cm, height_cm


def _variant_signature(value: object) -> tuple[object, ...]:
    _variant_size(value)
    if type(value) is not dict:
        raise _error(ERROR_VARIANT_INVALID)
    return tuple(
        value.get(key)
        for key in (
            "size",
            "source_size",
            "width_cm",
            "height_cm",
            "format",
            "seller_article",
            "wb_article",
            "barcode",
            "verified",
            "source",
            "release_allowed",
        )
    )


def _expected_variants_by_size(
    value: object,
    plan_set: SizeSlideGeometrySet,
) -> dict[tuple[int, int], dict[str, object]]:
    if type(value) is not list or len(value) != 6:
        raise _error(ERROR_VARIANT_INVALID)
    expected: dict[tuple[int, int], dict[str, object]] = {}
    seller_identities: set[str] = set()
    for variant in value:
        size = _variant_size(variant)
        if type(variant) is not dict:
            raise _error(ERROR_VARIANT_INVALID)
        seller_article = variant["seller_article"]
        if (
            variant.get("format")
            != plan_set.source_physical_format_plan.format_code
            or size in expected
            or seller_article in seller_identities
        ):
            raise _error(ERROR_VARIANT_INVALID)
        expected[size] = variant
        seller_identities.add(seller_article)
    if set(expected) != set(plan_set.source_physical_format_plan.sizes_cm):
        raise _error(ERROR_VARIANT_INVALID)
    return expected


def bind_expanded_size_slides(
    project: object,
    geometry_set: SizeSlideGeometrySet,
    *,
    expected_variants: object,
) -> tuple[ExpandedSizeSlideBinding, ...]:
    """Validate all six expanded slide-06 records and bind exact plans."""

    plan_set = validate_size_slide_geometry_set(geometry_set)
    expected_by_size = _expected_variants_by_size(
        expected_variants,
        plan_set,
    )
    if type(project) is not dict or type(project.get("slides")) is not list:
        raise _error(ERROR_EXPANDED_SET_INVALID)
    candidates: list[dict[str, object]] = []
    for slide in project["slides"]:
        if type(slide) is not dict:
            raise _error(ERROR_EXPANDED_SET_INVALID)
        is_size_id = slide.get("id") == SIZE_SLIDE_ID
        is_size_renderer = slide.get("renderer") == SIZE_SLIDE_RENDERER
        if is_size_id != is_size_renderer:
            raise _error(ERROR_EXPANDED_SET_INVALID)
        if is_size_id:
            candidates.append(slide)
    if len(candidates) != 6:
        raise _error(ERROR_EXPANDED_SET_INVALID)

    bindings: list[ExpandedSizeSlideBinding] = []
    seen_sizes: set[tuple[int, int]] = set()
    seen_outputs: set[str] = set()
    for slide in candidates:
        if (
            slide.get("enabled") is not True
            or slide.get("geometry_class") != EXACT_GEOMETRY_CLASS
        ):
            raise _error(ERROR_EXPANDED_SET_INVALID)
        size = _variant_size(slide.get("current_size_variant"))
        entry = entry_for_size(plan_set, size_cm=size)
        variant = slide["current_size_variant"]
        if (
            variant.get("format") != entry.physical_format_plan.format_code
            or _variant_signature(variant)
            != _variant_signature(expected_by_size[size])
        ):
            raise _error(ERROR_VARIANT_INVALID)
        width_cm, height_cm = size
        expected_output_id = f"{SIZE_SLIDE_ID}-{width_cm}x{height_cm}"
        output_id = slide.get("render_id")
        if type(output_id) is not str or output_id != expected_output_id:
            raise _error(ERROR_VARIANT_INVALID)
        if size in seen_sizes or output_id in seen_outputs:
            raise _error(ERROR_EXPANDED_SET_INVALID)
        seen_sizes.add(size)
        seen_outputs.add(output_id)
        bindings.append(
            ExpandedSizeSlideBinding(
                output_id=output_id,
                size_cm=size,
                exact_geometry_digest=entry.exact_geometry_digest,
                physical_format_plan=entry.physical_format_plan,
                exact_geometry_plan=entry.exact_geometry_plan,
                render_execution_allowed=False,
                release_execution_allowed=False,
            )
        )
    if seen_sizes != set(plan_set.source_physical_format_plan.sizes_cm):
        raise _error(ERROR_EXPANDED_SET_INVALID)
    ordered = tuple(sorted(bindings, key=lambda item: item.size_cm))
    if tuple(item.size_cm for item in ordered) != tuple(
        entry.size_cm for entry in plan_set.entries
    ):
        raise _error(ERROR_HANDOFF_MISMATCH)
    return ordered


def binding_for_output(
    bindings: Sequence[ExpandedSizeSlideBinding],
    *,
    output_id: object,
    geometry_set: SizeSlideGeometrySet,
) -> ExpandedSizeSlideBinding:
    """Select a prevalidated binding without normalizing its output identity."""

    if (
        type(bindings) is not tuple
        or type(output_id) is not str
        or any(type(binding) is not ExpandedSizeSlideBinding for binding in bindings)
    ):
        raise _error(ERROR_HANDOFF_MISMATCH)
    matches = [binding for binding in bindings if binding.output_id == output_id]
    if len(matches) != 1:
        raise _error(ERROR_HANDOFF_MISMATCH)
    return validate_expanded_size_slide_binding(matches[0], geometry_set)


def validate_expanded_size_slide_binding(
    value: object,
    geometry_set: SizeSlideGeometrySet,
) -> ExpandedSizeSlideBinding:
    """Strictly validate one transported point-of-use size binding."""

    if type(value) is not ExpandedSizeSlideBinding:
        raise _error(ERROR_HANDOFF_MISMATCH)
    binding = value
    size = _strict_size(binding.size_cm, code=ERROR_HANDOFF_MISMATCH)
    width_cm, height_cm = size
    if (
        type(binding.output_id) is not str
        or binding.output_id != f"{SIZE_SLIDE_ID}-{width_cm}x{height_cm}"
        or not _valid_digest(binding.exact_geometry_digest)
        or binding.render_execution_allowed is not False
        or binding.release_execution_allowed is not False
    ):
        raise _error(ERROR_HANDOFF_MISMATCH)
    entry = entry_for_size(geometry_set, size_cm=size)
    try:
        physical = data_authority.validate_physical_format_plan(
            binding.physical_format_plan
        )
        geometry = geometry_authority.validate_exact_geometry_plan(
            binding.exact_geometry_plan
        )
    except (
        data_authority.DataAuthorityError,
        geometry_authority.GeometryAuthorityError,
    ):
        raise _error(ERROR_HANDOFF_MISMATCH) from None
    if (
        physical != entry.physical_format_plan
        or geometry != entry.exact_geometry_plan
        or binding.exact_geometry_digest != entry.exact_geometry_digest
    ):
        raise _error(ERROR_HANDOFF_MISMATCH)
    return binding
