"""Bind reviewed source routing to the locked generator process boundary."""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
import json

import data_authority
import shared_artwork_source_authority
import shared_artwork_source_locator
import size_slide_geometry
import slide_source_routing
import source_routing_handoff


VERSION = "1.0"
STATUS = "GENERATOR_SOURCE_INTEGRATION_PREPARED_NO_DECODE_NO_RENDER"

SOURCE_HANDOFF_INVALID = "GSI001_SOURCE_HANDOFF_INVALID"
POLICY_FINGERPRINTS_INVALID = "GSI002_POLICY_FINGERPRINTS_INVALID"
INTEGRATION_PLAN_INVALID = "GSI003_INTEGRATION_PLAN_INVALID"
OUTPUT_NOT_FOUND = "GSI004_OUTPUT_NOT_FOUND"
SHARED_OUTPUT_REQUIRED = "GSI005_SHARED_OUTPUT_REQUIRED"
SHARED_PAYLOAD_INVALID = "GSI006_SHARED_PAYLOAD_INVALID"

_PLAN_CAPABILITY = object()


class GeneratorSourceIntegrationError(ValueError):
    """Fixed, value-free generator/source integration failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _error(code: str) -> GeneratorSourceIntegrationError:
    return GeneratorSourceIntegrationError(code)


def _deny_serialization(*_args: object, **_kwargs: object) -> object:
    raise _error(INTEGRATION_PLAN_INVALID)


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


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
        raise _error(INTEGRATION_PLAN_INVALID) from None
    return sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class GeneratorSourceOutputBinding:
    output_id: str
    logical_slide_id: str
    source_kind: str
    source_fingerprint_sha256: str
    geometry_policy_fingerprint_sha256: str
    size_cm: tuple[int, int] | None
    source_pixels_required: bool
    exact_size_geometry_evidence_required: bool
    source_independent: bool
    point_of_use_reverification_required: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class GeneratorSourceIntegrationPlan:
    version: str
    status: str
    entries: tuple[GeneratorSourceOutputBinding, ...]
    plan_digest: str
    output_count: int
    shared_artwork_output_count: int
    exact_size_evidence_output_count: int
    source_independent_output_count: int
    source_mapping_complete: bool
    geometry_policy_fingerprints_transport_bound: bool
    geometry_policy_validation_required: bool
    point_of_use_reader_prepared: bool
    process_artwork_boundary_connected: bool
    ordinary_entry_source_selection_connected: bool
    point_of_use_reverification_required: bool
    source_content_reviewed: bool
    source_provenance_approved: bool
    composed_visual_qa_passed: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    preview_execution_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    push_allowed: bool
    _source_handoff: source_routing_handoff.SourceRoutingHandoff = field(
        repr=False,
    )
    _capability: object = field(repr=False, compare=False)

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> GeneratorSourceIntegrationPlan:
        return self


def _entry_payload(entry: GeneratorSourceOutputBinding) -> dict[str, object]:
    return {
        "output_id": entry.output_id,
        "logical_slide_id": entry.logical_slide_id,
        "source_kind": entry.source_kind,
        "source_fingerprint_sha256": entry.source_fingerprint_sha256,
        "geometry_policy_fingerprint_sha256": (
            entry.geometry_policy_fingerprint_sha256
        ),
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


def _plan_payload(
    entries: tuple[GeneratorSourceOutputBinding, ...],
) -> dict[str, object]:
    return {
        "version": VERSION,
        "status": STATUS,
        "entries": [_entry_payload(entry) for entry in entries],
        "source_mapping_complete": True,
        "geometry_policy_fingerprints_transport_bound": True,
        "geometry_policy_validation_required": True,
        "point_of_use_reader_prepared": True,
        "process_artwork_boundary_connected": False,
        "ordinary_entry_source_selection_connected": False,
        "point_of_use_reverification_required": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "composed_visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }


def _policy_fingerprints(
    value: object,
    *,
    output_ids: tuple[str, ...],
) -> dict[str, str]:
    if (
        type(value) is not dict
        or set(value) != set(output_ids)
        or any(
            type(key) is not str or not _valid_digest(digest)
            for key, digest in value.items()
        )
    ):
        raise _error(POLICY_FINGERPRINTS_INVALID)
    return {output_id: value[output_id] for output_id in output_ids}


def _validated_handoff(
    value: object,
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> source_routing_handoff.SourceRoutingHandoff:
    try:
        authority = shared_artwork_source_authority.plan_shared_artwork_identity(
            physical_format_plan
        )
        validated = source_routing_handoff.validate_source_routing_handoff(
            value,
            project=project,
            physical_format_plan=physical_format_plan,
            shared_authority=authority,
            geometry_set=geometry_set,
            expanded_bindings=expanded_bindings,
        )
    except Exception:
        raise _error(SOURCE_HANDOFF_INVALID) from None
    return validated


def _expected_entries(
    handoff: source_routing_handoff.SourceRoutingHandoff,
    fingerprints: dict[str, str],
) -> tuple[GeneratorSourceOutputBinding, ...]:
    return tuple(
        GeneratorSourceOutputBinding(
            output_id=entry.output_id,
            logical_slide_id=entry.logical_slide_id,
            source_kind=entry.source_kind,
            source_fingerprint_sha256=entry.source_fingerprint_sha256,
            geometry_policy_fingerprint_sha256=fingerprints[entry.output_id],
            size_cm=entry.size_cm,
            source_pixels_required=entry.source_pixels_required,
            exact_size_geometry_evidence_required=(
                entry.exact_size_geometry_evidence_required
            ),
            source_independent=entry.source_independent,
            point_of_use_reverification_required=(
                entry.point_of_use_reverification_required
            ),
            decode_execution_allowed=False,
            render_execution_allowed=False,
            release_execution_allowed=False,
        )
        for entry in handoff.entries
    )


def bind_generator_source_integration(
    source_handoff: source_routing_handoff.SourceRoutingHandoff,
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
    geometry_policy_fingerprints: object,
) -> GeneratorSourceIntegrationPlan:
    """Bind exact source and geometry-policy fingerprints without I/O."""

    handoff = _validated_handoff(
        source_handoff,
        project=project,
        physical_format_plan=physical_format_plan,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
    )
    output_ids = tuple(entry.output_id for entry in handoff.entries)
    if len(output_ids) != 16 or len(set(output_ids)) != 16:
        raise _error(SOURCE_HANDOFF_INVALID)
    fingerprints = _policy_fingerprints(
        geometry_policy_fingerprints,
        output_ids=output_ids,
    )
    entries = _expected_entries(handoff, fingerprints)
    return GeneratorSourceIntegrationPlan(
        version=VERSION,
        status=STATUS,
        entries=entries,
        plan_digest=_digest(_plan_payload(entries)),
        output_count=16,
        shared_artwork_output_count=7,
        exact_size_evidence_output_count=6,
        source_independent_output_count=3,
        source_mapping_complete=True,
        geometry_policy_fingerprints_transport_bound=True,
        geometry_policy_validation_required=True,
        point_of_use_reader_prepared=True,
        process_artwork_boundary_connected=False,
        ordinary_entry_source_selection_connected=False,
        point_of_use_reverification_required=True,
        source_content_reviewed=False,
        source_provenance_approved=False,
        composed_visual_qa_passed=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        preview_execution_allowed=False,
        wb_action_allowed=False,
        release_execution_allowed=False,
        push_allowed=False,
        _source_handoff=handoff,
        _capability=_PLAN_CAPABILITY,
    )


def _entry_shape_valid(value: object) -> bool:
    common = (
        type(value) is GeneratorSourceOutputBinding
        and type(value.output_id) is str
        and type(value.logical_slide_id) is str
        and value.logical_slide_id in slide_source_routing.LOGICAL_SLIDE_IDS
        and value.source_kind
        in {
            slide_source_routing.SHARED_ARTWORK_PIXELS,
            slide_source_routing.EXACT_SIZE_GEOMETRY_EVIDENCE,
            slide_source_routing.SOURCE_INDEPENDENT,
        }
        and _valid_digest(value.source_fingerprint_sha256)
        and _valid_digest(value.geometry_policy_fingerprint_sha256)
        and (
            value.size_cm is None
            or (
                type(value.size_cm) is tuple
                and len(value.size_cm) == 2
                and all(type(part) is int and part > 0 for part in value.size_cm)
            )
        )
        and type(value.source_pixels_required) is bool
        and type(value.exact_size_geometry_evidence_required) is bool
        and type(value.source_independent) is bool
        and type(value.point_of_use_reverification_required) is bool
        and value.decode_execution_allowed is False
        and value.render_execution_allowed is False
        and value.release_execution_allowed is False
    )
    if not common:
        return False
    if value.source_kind == slide_source_routing.SHARED_ARTWORK_PIXELS:
        return (
            value.output_id in slide_source_routing.SHARED_ARTWORK_CONSUMER_IDS
            and value.logical_slide_id == value.output_id
            and value.size_cm is None
            and value.source_pixels_required is True
            and value.exact_size_geometry_evidence_required is False
            and value.source_independent is False
            and value.point_of_use_reverification_required is True
        )
    if value.source_kind == slide_source_routing.EXACT_SIZE_GEOMETRY_EVIDENCE:
        return (
            value.output_id.startswith("06-")
            and value.logical_slide_id == "06"
            and value.size_cm is not None
            and value.source_pixels_required is False
            and value.exact_size_geometry_evidence_required is True
            and value.source_independent is False
            and value.point_of_use_reverification_required is True
        )
    return (
        value.output_id in slide_source_routing.SOURCE_INDEPENDENT_IDS
        and value.logical_slide_id == value.output_id
        and value.size_cm is None
        and value.source_pixels_required is False
        and value.exact_size_geometry_evidence_required is False
        and value.source_independent is True
        and value.point_of_use_reverification_required is False
    )


def _plan_shape_valid(value: object) -> bool:
    try:
        return (
            type(value) is GeneratorSourceIntegrationPlan
            and value._capability is _PLAN_CAPABILITY
            and type(value.entries) is tuple
            and len(value.entries) == 16
            and all(_entry_shape_valid(entry) for entry in value.entries)
            and len({entry.output_id for entry in value.entries}) == 16
            and type(value.version) is str
            and value.version == VERSION
            and type(value.status) is str
            and value.status == STATUS
            and _valid_digest(value.plan_digest)
            and value.plan_digest == _digest(_plan_payload(value.entries))
            and type(value.output_count) is int
            and value.output_count == 16
            and type(value.shared_artwork_output_count) is int
            and value.shared_artwork_output_count == 7
            and type(value.exact_size_evidence_output_count) is int
            and value.exact_size_evidence_output_count == 6
            and type(value.source_independent_output_count) is int
            and value.source_independent_output_count == 3
            and value.source_mapping_complete is True
            and value.geometry_policy_fingerprints_transport_bound is True
            and value.geometry_policy_validation_required is True
            and value.point_of_use_reader_prepared is True
            and value.process_artwork_boundary_connected is False
            and value.ordinary_entry_source_selection_connected is False
            and value.point_of_use_reverification_required is True
            and value.source_content_reviewed is False
            and value.source_provenance_approved is False
            and value.composed_visual_qa_passed is False
            and value.decode_execution_allowed is False
            and value.render_execution_allowed is False
            and value.preview_execution_allowed is False
            and value.wb_action_allowed is False
            and value.release_execution_allowed is False
            and value.push_allowed is False
            and type(value._source_handoff)
            is source_routing_handoff.SourceRoutingHandoff
        )
    except Exception:
        return False


def validate_generator_source_integration(
    value: object,
    *,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
    geometry_policy_fingerprints: object,
) -> GeneratorSourceIntegrationPlan:
    if not _plan_shape_valid(value):
        raise _error(INTEGRATION_PLAN_INVALID)
    plan = value
    try:
        expected = bind_generator_source_integration(
            plan._source_handoff,
            project=project,
            physical_format_plan=physical_format_plan,
            geometry_set=geometry_set,
            expanded_bindings=expanded_bindings,
            geometry_policy_fingerprints=geometry_policy_fingerprints,
        )
        invalid = (
            type(plan.version) is not str
            or plan.version != VERSION
            or type(plan.status) is not str
            or plan.status != STATUS
            or plan.entries != expected.entries
            or not _valid_digest(plan.plan_digest)
            or plan.plan_digest != expected.plan_digest
            or type(plan.output_count) is not int
            or plan.output_count != 16
            or type(plan.shared_artwork_output_count) is not int
            or plan.shared_artwork_output_count != 7
            or type(plan.exact_size_evidence_output_count) is not int
            or plan.exact_size_evidence_output_count != 6
            or type(plan.source_independent_output_count) is not int
            or plan.source_independent_output_count != 3
            or plan.source_mapping_complete is not True
            or plan.geometry_policy_fingerprints_transport_bound is not True
            or plan.geometry_policy_validation_required is not True
            or plan.point_of_use_reader_prepared is not True
            or plan.process_artwork_boundary_connected is not False
            or plan.ordinary_entry_source_selection_connected is not False
            or plan.point_of_use_reverification_required is not True
            or plan.source_content_reviewed is not False
            or plan.source_provenance_approved is not False
            or plan.composed_visual_qa_passed is not False
            or plan.decode_execution_allowed is not False
            or plan.render_execution_allowed is not False
            or plan.preview_execution_allowed is not False
            or plan.wb_action_allowed is not False
            or plan.release_execution_allowed is not False
            or plan.push_allowed is not False
        )
    except GeneratorSourceIntegrationError:
        raise
    except Exception:
        raise _error(INTEGRATION_PLAN_INVALID) from None
    if invalid:
        raise _error(INTEGRATION_PLAN_INVALID)
    return plan


def binding_for_output(
    value: object,
    *,
    output_id: str,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
    geometry_policy_fingerprints: object,
) -> GeneratorSourceOutputBinding:
    if type(output_id) is not str:
        raise _error(OUTPUT_NOT_FOUND)
    plan = validate_generator_source_integration(
        value,
        project=project,
        physical_format_plan=physical_format_plan,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
        geometry_policy_fingerprints=geometry_policy_fingerprints,
    )
    matches = [entry for entry in plan.entries if entry.output_id == output_id]
    if len(matches) != 1:
        raise _error(OUTPUT_NOT_FOUND)
    return matches[0]


def read_verified_shared_artwork_payload(
    value: object,
    *,
    output_id: str,
    project: object,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
    geometry_policy_fingerprints: object,
) -> shared_artwork_source_locator.VerifiedSharedArtworkSourcePayload:
    """Reverify shared bytes once for a shared output; never decode or reopen."""

    plan = validate_generator_source_integration(
        value,
        project=project,
        physical_format_plan=physical_format_plan,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
        geometry_policy_fingerprints=geometry_policy_fingerprints,
    )
    binding = next(
        (entry for entry in plan.entries if entry.output_id == output_id),
        None,
    )
    if (
        binding is None
        or binding.source_kind != slide_source_routing.SHARED_ARTWORK_PIXELS
        or binding.source_pixels_required is not True
        or binding.point_of_use_reverification_required is not True
    ):
        raise _error(SHARED_OUTPUT_REQUIRED)
    try:
        shared_plan = plan._source_handoff._shared_plan
        authority = shared_artwork_source_authority.plan_shared_artwork_identity(
            physical_format_plan
        )
        payload = shared_artwork_source_locator.read_verified_shared_artwork_source_bytes(
            shared_plan.handle,
            authority=authority,
            physical_format_plan=physical_format_plan,
        )
        return shared_artwork_source_locator.validate_verified_shared_artwork_source_payload(
            payload,
            authority=authority,
            physical_format_plan=physical_format_plan,
        )
    except Exception:
        raise _error(SHARED_PAYLOAD_INVALID) from None


def safe_generator_source_summary(value: object) -> dict[str, object]:
    if not _plan_shape_valid(value):
        raise _error(INTEGRATION_PLAN_INVALID)
    return {
        "version": value.version,
        "status": value.status,
        "output_count": value.output_count,
        "shared_artwork_output_count": value.shared_artwork_output_count,
        "exact_size_evidence_output_count": (
            value.exact_size_evidence_output_count
        ),
        "source_independent_output_count": value.source_independent_output_count,
        "source_mapping_complete": value.source_mapping_complete,
        "geometry_policy_fingerprints_transport_bound": (
            value.geometry_policy_fingerprints_transport_bound
        ),
        "geometry_policy_validation_required": (
            value.geometry_policy_validation_required
        ),
        "point_of_use_reader_prepared": value.point_of_use_reader_prepared,
        "process_artwork_boundary_connected": (
            value.process_artwork_boundary_connected
        ),
        "ordinary_entry_source_selection_connected": (
            value.ordinary_entry_source_selection_connected
        ),
        "point_of_use_reverification_required": (
            value.point_of_use_reverification_required
        ),
        "source_content_reviewed": value.source_content_reviewed,
        "source_provenance_approved": value.source_provenance_approved,
        "composed_visual_qa_passed": value.composed_visual_qa_passed,
        "decode_execution_allowed": value.decode_execution_allowed,
        "render_execution_allowed": value.render_execution_allowed,
        "preview_execution_allowed": value.preview_execution_allowed,
        "wb_action_allowed": value.wb_action_allowed,
        "release_execution_allowed": value.release_execution_allowed,
        "push_allowed": value.push_allowed,
    }
