from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
import json

import data_authority
import shared_artwork_source_authority
import shared_artwork_source_locator
import size_slide_geometry
import size_slide_source_handoff
import slide_source_routing


class SourceRoutingHandoffError(ValueError):
    """Fixed, value-free failure for the combined source mapping."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


HANDOFF_VERSION = "1.0"
HANDOFF_STATUS = "SIXTEEN_OUTPUT_SOURCE_ROUTING_BOUND_NO_IO_NO_DECODE"

ROUTING_INVALID = "SRH001_ROUTING_INVALID"
SHARED_SOURCE_INVALID = "SRH002_SHARED_SOURCE_INVALID"
SIZE_SOURCE_INVALID = "SRH003_SIZE_SOURCE_INVALID"
HANDOFF_INVALID = "SRH004_HANDOFF_INVALID"
OUTPUT_NOT_FOUND = "SRH005_OUTPUT_NOT_FOUND"

_PLAN_CAPABILITY = object()


def _error(code: str) -> SourceRoutingHandoffError:
    return SourceRoutingHandoffError(code)


def _digest(value: object) -> str:
    try:
        encoded = json.dumps(
            value,
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError):
        raise _error(HANDOFF_INVALID) from None
    return sha256(encoded).hexdigest()


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


@dataclass(frozen=True, slots=True)
class RoutedSourceBinding:
    output_id: str
    logical_slide_id: str
    source_kind: str
    source_fingerprint_sha256: str
    size_cm: tuple[int, int] | None
    source_pixels_required: bool
    exact_size_geometry_evidence_required: bool
    source_independent: bool
    point_of_use_reverification_required: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class SourceRoutingHandoff:
    version: str
    status: str
    entries: tuple[RoutedSourceBinding, ...]
    plan_digest: str
    output_count: int
    shared_artwork_output_count: int
    exact_size_evidence_output_count: int
    source_independent_output_count: int
    source_mapping_complete: bool
    geometry_policy_validation_required: bool
    point_of_use_reverification_required: bool
    source_content_reviewed: bool
    source_provenance_approved: bool
    visual_qa_passed: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool
    _routing_plan: slide_source_routing.SlideSourceRoutingPlan = field(
        repr=False,
    )
    _shared_plan: shared_artwork_source_locator.SharedArtworkSourceLocatorPlan = field(
        repr=False,
    )
    _size_handoff: size_slide_source_handoff.SizeSlideSourceHandoff = field(
        repr=False,
    )
    _capability: object = field(repr=False, compare=False)


def _entry_payload(entry: RoutedSourceBinding) -> dict[str, object]:
    return {
        "output_id": entry.output_id,
        "logical_slide_id": entry.logical_slide_id,
        "source_kind": entry.source_kind,
        "source_fingerprint_sha256": entry.source_fingerprint_sha256,
        "size_cm": list(entry.size_cm) if entry.size_cm is not None else None,
        "source_pixels_required": entry.source_pixels_required,
        "exact_size_geometry_evidence_required": (
            entry.exact_size_geometry_evidence_required
        ),
        "source_independent": entry.source_independent,
        "point_of_use_reverification_required": (
            entry.point_of_use_reverification_required
        ),
        "decode_execution_allowed": entry.decode_execution_allowed,
        "render_execution_allowed": entry.render_execution_allowed,
        "release_execution_allowed": entry.release_execution_allowed,
    }


def _plan_payload(entries: tuple[RoutedSourceBinding, ...]) -> dict[str, object]:
    return {
        "version": HANDOFF_VERSION,
        "status": HANDOFF_STATUS,
        "entries": [_entry_payload(entry) for entry in entries],
        "source_mapping_complete": True,
        "geometry_policy_validation_required": True,
        "point_of_use_reverification_required": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }


def _entry_shape_valid(value: object) -> bool:
    if type(value) is not RoutedSourceBinding:
        return False
    entry = value
    try:
        if (
            type(entry.output_id) is not str
            or type(entry.logical_slide_id) is not str
            or type(entry.source_kind) is not str
            or not _valid_digest(entry.source_fingerprint_sha256)
            or type(entry.source_pixels_required) is not bool
            or type(entry.exact_size_geometry_evidence_required) is not bool
            or type(entry.source_independent) is not bool
            or type(entry.point_of_use_reverification_required) is not bool
            or entry.decode_execution_allowed is not False
            or entry.render_execution_allowed is not False
            or entry.release_execution_allowed is not False
        ):
            return False
        if entry.source_kind == slide_source_routing.SHARED_ARTWORK_PIXELS:
            return (
                entry.output_id == entry.logical_slide_id
                and entry.logical_slide_id
                in slide_source_routing.SHARED_ARTWORK_CONSUMER_IDS
                and entry.size_cm is None
                and entry.source_pixels_required is True
                and entry.exact_size_geometry_evidence_required is False
                and entry.source_independent is False
                and entry.point_of_use_reverification_required is True
            )
        if entry.source_kind == slide_source_routing.EXACT_SIZE_GEOMETRY_EVIDENCE:
            size = entry.size_cm
            return (
                entry.logical_slide_id == "06"
                and type(size) is tuple
                and len(size) == 2
                and all(type(part) is int and part > 0 for part in size)
                and entry.output_id == f"06-{size[0]}x{size[1]}"
                and entry.source_pixels_required is False
                and entry.exact_size_geometry_evidence_required is True
                and entry.source_independent is False
                and entry.point_of_use_reverification_required is True
            )
        if entry.source_kind == slide_source_routing.SOURCE_INDEPENDENT:
            return (
                entry.output_id == entry.logical_slide_id
                and entry.logical_slide_id
                in slide_source_routing.SOURCE_INDEPENDENT_IDS
                and entry.size_cm is None
                and entry.source_pixels_required is False
                and entry.exact_size_geometry_evidence_required is False
                and entry.source_independent is True
                and entry.point_of_use_reverification_required is False
            )
    except Exception:
        return False
    return False


def _handoff_shape_valid(value: object) -> bool:
    if (
        type(value) is not SourceRoutingHandoff
        or getattr(value, "_capability", None) is not _PLAN_CAPABILITY
    ):
        return False
    handoff = value
    try:
        entries = handoff.entries
        return (
            type(handoff.version) is str
            and handoff.version == HANDOFF_VERSION
            and type(handoff.status) is str
            and handoff.status == HANDOFF_STATUS
            and type(entries) is tuple
            and len(entries) == 16
            and all(_entry_shape_valid(entry) for entry in entries)
            and len({entry.output_id for entry in entries}) == 16
            and _valid_digest(handoff.plan_digest)
            and handoff.plan_digest == _digest(_plan_payload(entries))
            and type(handoff.output_count) is int
            and handoff.output_count == 16
            and type(handoff.shared_artwork_output_count) is int
            and handoff.shared_artwork_output_count == 7
            and type(handoff.exact_size_evidence_output_count) is int
            and handoff.exact_size_evidence_output_count == 6
            and type(handoff.source_independent_output_count) is int
            and handoff.source_independent_output_count == 3
            and handoff.source_mapping_complete is True
            and handoff.geometry_policy_validation_required is True
            and handoff.point_of_use_reverification_required is True
            and handoff.source_content_reviewed is False
            and handoff.source_provenance_approved is False
            and handoff.visual_qa_passed is False
            and handoff.decode_execution_allowed is False
            and handoff.render_execution_allowed is False
            and handoff.release_execution_allowed is False
        )
    except Exception:
        return False


def _shared_fingerprint(
    plan: shared_artwork_source_locator.SharedArtworkSourceLocatorPlan,
) -> str:
    handle = plan.handle
    return _digest(
        {
            "kind": slide_source_routing.SHARED_ARTWORK_PIXELS,
            "source_role": handle.source_role,
            "source_sha256": handle.source_sha256,
            "source_extent_px": list(handle.source_extent_px),
            "byte_count": handle.byte_count,
            "identity_commitment_sha256": plan._identity_commitment_sha256,
            "plan_commitment_sha256": plan._plan_commitment_sha256,
        }
    )


def _source_independent_fingerprint(output_id: str) -> str:
    return _digest(
        {
            "kind": slide_source_routing.SOURCE_INDEPENDENT,
            "output_id": output_id,
        }
    )


def _validated_inputs(
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    shared_authority: shared_artwork_source_authority.SharedArtworkIdentityAuthority,
    shared_locator_plan: shared_artwork_source_locator.SharedArtworkSourceLocatorPlan,
    size_handoff: size_slide_source_handoff.SizeSlideSourceHandoff,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> tuple[
    slide_source_routing.SlideSourceRoutingPlan,
    shared_artwork_source_locator.SharedArtworkSourceLocatorPlan,
    size_slide_source_handoff.SizeSlideSourceHandoff,
]:
    try:
        routing = slide_source_routing.plan_slide_source_routing(project)
        if not routing.renderer_partition_compatible:
            raise _error(ROUTING_INVALID)
    except SourceRoutingHandoffError:
        raise
    except Exception:
        raise _error(ROUTING_INVALID) from None
    try:
        shared = shared_artwork_source_locator.validate_shared_artwork_source_locator_plan(
            shared_locator_plan,
            authority=shared_authority,
            physical_format_plan=physical_format_plan,
        )
    except Exception:
        raise _error(SHARED_SOURCE_INVALID) from None
    try:
        size = size_slide_source_handoff.validate_size_slide_source_handoff(
            size_handoff,
            geometry_set=geometry_set,
            expanded_bindings=expanded_bindings,
        )
    except Exception:
        raise _error(SIZE_SOURCE_INVALID) from None
    return routing, shared, size


def _expected_entries(
    routing: slide_source_routing.SlideSourceRoutingPlan,
    shared: shared_artwork_source_locator.SharedArtworkSourceLocatorPlan,
    size: size_slide_source_handoff.SizeSlideSourceHandoff,
) -> tuple[RoutedSourceBinding, ...]:
    shared_fingerprint = _shared_fingerprint(shared)
    entries: list[RoutedSourceBinding] = []
    for route in routing.routes:
        if route.source_kind == slide_source_routing.SHARED_ARTWORK_PIXELS:
            entries.append(
                RoutedSourceBinding(
                    output_id=route.slide_id,
                    logical_slide_id=route.slide_id,
                    source_kind=route.source_kind,
                    source_fingerprint_sha256=shared_fingerprint,
                    size_cm=None,
                    source_pixels_required=True,
                    exact_size_geometry_evidence_required=False,
                    source_independent=False,
                    point_of_use_reverification_required=True,
                    decode_execution_allowed=False,
                    render_execution_allowed=False,
                    release_execution_allowed=False,
                )
            )
        elif route.source_kind == slide_source_routing.EXACT_SIZE_GEOMETRY_EVIDENCE:
            for binding in size.entries:
                material = size_slide_source_handoff.source_fingerprint_material(
                    binding
                )
                entries.append(
                    RoutedSourceBinding(
                        output_id=binding.output_id,
                        logical_slide_id=route.slide_id,
                        source_kind=route.source_kind,
                        source_fingerprint_sha256=_digest(material),
                        size_cm=binding.size_cm,
                        source_pixels_required=False,
                        exact_size_geometry_evidence_required=True,
                        source_independent=False,
                        point_of_use_reverification_required=True,
                        decode_execution_allowed=False,
                        render_execution_allowed=False,
                        release_execution_allowed=False,
                    )
                )
        elif route.source_kind == slide_source_routing.SOURCE_INDEPENDENT:
            entries.append(
                RoutedSourceBinding(
                    output_id=route.slide_id,
                    logical_slide_id=route.slide_id,
                    source_kind=route.source_kind,
                    source_fingerprint_sha256=_source_independent_fingerprint(
                        route.slide_id
                    ),
                    size_cm=None,
                    source_pixels_required=False,
                    exact_size_geometry_evidence_required=False,
                    source_independent=True,
                    point_of_use_reverification_required=False,
                    decode_execution_allowed=False,
                    render_execution_allowed=False,
                    release_execution_allowed=False,
                )
            )
        else:
            raise _error(HANDOFF_INVALID)
    if len(entries) != 16 or len({entry.output_id for entry in entries}) != 16:
        raise _error(HANDOFF_INVALID)
    return tuple(entries)


def bind_source_routing_handoff(
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    shared_authority: shared_artwork_source_authority.SharedArtworkIdentityAuthority,
    shared_locator_plan: shared_artwork_source_locator.SharedArtworkSourceLocatorPlan,
    size_handoff: size_slide_source_handoff.SizeSlideSourceHandoff,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> SourceRoutingHandoff:
    """Bind all 16 outputs to path-free source fingerprints without I/O."""

    routing, shared, size = _validated_inputs(
        project=project,
        physical_format_plan=physical_format_plan,
        shared_authority=shared_authority,
        shared_locator_plan=shared_locator_plan,
        size_handoff=size_handoff,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
    )
    entries = _expected_entries(routing, shared, size)
    return SourceRoutingHandoff(
        version=HANDOFF_VERSION,
        status=HANDOFF_STATUS,
        entries=entries,
        plan_digest=_digest(_plan_payload(entries)),
        output_count=16,
        shared_artwork_output_count=7,
        exact_size_evidence_output_count=6,
        source_independent_output_count=3,
        source_mapping_complete=True,
        geometry_policy_validation_required=True,
        point_of_use_reverification_required=True,
        source_content_reviewed=False,
        source_provenance_approved=False,
        visual_qa_passed=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
        _routing_plan=routing,
        _shared_plan=shared,
        _size_handoff=size,
        _capability=_PLAN_CAPABILITY,
    )


def validate_source_routing_handoff(
    value: object,
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    shared_authority: shared_artwork_source_authority.SharedArtworkIdentityAuthority,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> SourceRoutingHandoff:
    if not _handoff_shape_valid(value):
        raise _error(HANDOFF_INVALID)
    handoff = value
    try:
        expected = bind_source_routing_handoff(
            project=project,
            physical_format_plan=physical_format_plan,
            shared_authority=shared_authority,
            shared_locator_plan=handoff._shared_plan,
            size_handoff=handoff._size_handoff,
            geometry_set=geometry_set,
            expanded_bindings=expanded_bindings,
        )
        invalid = (
            type(handoff.version) is not str
            or handoff.version != HANDOFF_VERSION
            or type(handoff.status) is not str
            or handoff.status != HANDOFF_STATUS
            or type(handoff.entries) is not tuple
            or handoff.entries != expected.entries
            or not _valid_digest(handoff.plan_digest)
            or handoff.plan_digest != expected.plan_digest
            or type(handoff.output_count) is not int
            or handoff.output_count != 16
            or handoff.shared_artwork_output_count != 7
            or handoff.exact_size_evidence_output_count != 6
            or handoff.source_independent_output_count != 3
            or handoff.source_mapping_complete is not True
            or handoff.geometry_policy_validation_required is not True
            or handoff.point_of_use_reverification_required is not True
            or handoff.source_content_reviewed is not False
            or handoff.source_provenance_approved is not False
            or handoff.visual_qa_passed is not False
            or handoff.decode_execution_allowed is not False
            or handoff.render_execution_allowed is not False
            or handoff.release_execution_allowed is not False
        )
    except SourceRoutingHandoffError:
        raise
    except Exception:
        raise _error(HANDOFF_INVALID) from None
    if invalid:
        raise _error(HANDOFF_INVALID)
    return handoff


def binding_for_output(
    handoff: SourceRoutingHandoff,
    *,
    output_id: str,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    shared_authority: shared_artwork_source_authority.SharedArtworkIdentityAuthority,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> RoutedSourceBinding:
    if type(output_id) is not str:
        raise _error(OUTPUT_NOT_FOUND)
    validated = validate_source_routing_handoff(
        handoff,
        project=project,
        physical_format_plan=physical_format_plan,
        shared_authority=shared_authority,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
    )
    matches = [entry for entry in validated.entries if entry.output_id == output_id]
    if len(matches) != 1:
        raise _error(OUTPUT_NOT_FOUND)
    return matches[0]


def safe_source_routing_summary(value: SourceRoutingHandoff) -> dict[str, object]:
    if not _handoff_shape_valid(value):
        raise _error(HANDOFF_INVALID)
    return {
        "version": value.version,
        "status": value.status,
        "output_count": value.output_count,
        "shared_artwork_output_count": value.shared_artwork_output_count,
        "exact_size_evidence_output_count": value.exact_size_evidence_output_count,
        "source_independent_output_count": value.source_independent_output_count,
        "source_mapping_complete": value.source_mapping_complete,
        "geometry_policy_validation_required": (
            value.geometry_policy_validation_required
        ),
        "point_of_use_reverification_required": (
            value.point_of_use_reverification_required
        ),
        "source_content_reviewed": value.source_content_reviewed,
        "source_provenance_approved": value.source_provenance_approved,
        "visual_qa_passed": value.visual_qa_passed,
        "decode_execution_allowed": value.decode_execution_allowed,
        "render_execution_allowed": value.render_execution_allowed,
        "release_execution_allowed": value.release_execution_allowed,
    }
