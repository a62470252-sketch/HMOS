from __future__ import annotations

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json

import size_slide_geometry
import source_geometry_authority
import source_locator_runtime


class SizeSlideSourceHandoffError(ValueError):
    """A fixed, value-free failure at the size-specific source boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


HANDOFF_VERSION = "1.0"
HANDOFF_STATUS = "SIX_SIZE_SOURCE_HANDOFF_BOUND_NO_IO_NO_DECODE"
SOURCE_USAGE_MODE = "EXACT_SIZE_GEOMETRY_EVIDENCE_ONLY"

LOCATOR_PLAN_INVALID = "SSH001_LOCATOR_PLAN_INVALID"
GEOMETRY_SET_INVALID = "SSH002_GEOMETRY_SET_INVALID"
EXPANDED_BINDINGS_INVALID = "SSH003_EXPANDED_BINDINGS_INVALID"
HANDOFF_INVALID = "SSH004_HANDOFF_INVALID"
BINDING_INVALID = "SSH005_BINDING_INVALID"
SIZE_SOURCE_SHARED_SLIDE_FORBIDDEN = "SSH006_SIZE_SOURCE_SHARED_SLIDE_FORBIDDEN"
OUTPUT_NOT_FOUND = "SSH007_OUTPUT_NOT_FOUND"
OPAQUE_SERIALIZATION_DENIED = "SSH008_OPAQUE_SERIALIZATION_DENIED"

_BINDING_CAPABILITY = object()
_HANDOFF_CAPABILITY = object()
_SHARED_OUTPUT_IDS = frozenset(
    {"01", "02", "03", "04", "05", "07", "08", "09", "10", "11"}
)


def _error(code: str) -> SizeSlideSourceHandoffError:
    return SizeSlideSourceHandoffError(code)


def _deny_opaque_serialization(*_args: object, **_kwargs: object) -> object:
    raise TypeError(OPAQUE_SERIALIZATION_DENIED)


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
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        raise _error(HANDOFF_INVALID) from None
    return sha256(encoded).hexdigest()


class SizeSlideSourceBinding:
    __slots__ = (
        "output_id",
        "size_cm",
        "exact_geometry_digest",
        "source_sha256",
        "source_extent_px",
        "raster_partition_payload_sha256",
        "source_usage_mode",
        "source_handle",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_binding_digest",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("size source bindings are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "SizeSlideSourceBinding("
            f"output_id={self.output_id!r}, "
            f"size_cm={self.size_cm!r}, "
            "source_bound=True, "
            f"decode_execution_allowed={self.decode_execution_allowed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> SizeSlideSourceBinding:
        return self


class SizeSlideSourceHandoff:
    __slots__ = (
        "version",
        "status",
        "entries",
        "plan_digest",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_passed",
        "source_pixels_consumed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_locator_plan",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("size source handoffs are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "SizeSlideSourceHandoff("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"source_count={len(self.entries)!r}, "
            f"source_content_reviewed={self.source_content_reviewed!r}, "
            f"source_provenance_approved={self.source_provenance_approved!r}, "
            f"visual_qa_passed={self.visual_qa_passed!r}, "
            f"decode_execution_allowed={self.decode_execution_allowed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> SizeSlideSourceHandoff:
        return self


def _new_binding(**values: object) -> SizeSlideSourceBinding:
    result = object.__new__(SizeSlideSourceBinding)
    for key, value in values.items():
        object.__setattr__(result, key, value)
    object.__setattr__(result, "_capability", _BINDING_CAPABILITY)
    object.__setattr__(result, "_binding_digest", _digest(_binding_payload(result)))
    return result


def _new_handoff(**values: object) -> SizeSlideSourceHandoff:
    result = object.__new__(SizeSlideSourceHandoff)
    for key, value in values.items():
        object.__setattr__(result, key, value)
    object.__setattr__(result, "_capability", _HANDOFF_CAPABILITY)
    return result


def _validated_inputs(
    locator_plan: object,
    geometry_set: object,
    expanded_bindings: object,
) -> tuple[
    source_locator_runtime.PerSizeSourceLocatorPlan,
    size_slide_geometry.SizeSlideGeometrySet,
    tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
]:
    try:
        geometry = size_slide_geometry.validate_size_slide_geometry_set(
            geometry_set
        )
    except size_slide_geometry.SizeSlideGeometryError:
        raise _error(GEOMETRY_SET_INVALID) from None
    except Exception:
        raise _error(GEOMETRY_SET_INVALID) from None
    try:
        locator = source_locator_runtime.validate_source_locator_plan(
            locator_plan,
            physical_format_plan=geometry.source_physical_format_plan,
        )
    except source_locator_runtime.SourceLocatorError:
        raise _error(LOCATOR_PLAN_INVALID) from None
    except Exception:
        raise _error(LOCATOR_PLAN_INVALID) from None
    if type(expanded_bindings) is not tuple or len(expanded_bindings) != 6:
        raise _error(EXPANDED_BINDINGS_INVALID)
    try:
        expanded = tuple(
            size_slide_geometry.validate_expanded_size_slide_binding(
                binding,
                geometry,
            )
            for binding in expanded_bindings
        )
    except size_slide_geometry.SizeSlideGeometryError:
        raise _error(EXPANDED_BINDINGS_INVALID) from None
    except Exception:
        raise _error(EXPANDED_BINDINGS_INVALID) from None
    try:
        expected_sizes = geometry.source_physical_format_plan.sizes_cm
        invalid = (
            tuple(binding.size_cm for binding in expanded) != expected_sizes
            or len({binding.output_id for binding in expanded}) != 6
            or tuple(handle.size_cm for handle in locator.handles)
            != expected_sizes
            or tuple(
                entry.size_cm for entry in locator.source_geometry_plan.entries
            )
            != expected_sizes
            or tuple(entry.size_cm for entry in geometry.entries)
            != expected_sizes
        )
    except Exception:
        raise _error(EXPANDED_BINDINGS_INVALID) from None
    if invalid:
        raise _error(EXPANDED_BINDINGS_INVALID)
    return locator, geometry, expanded


def _binding_payload(binding: SizeSlideSourceBinding) -> dict[str, object]:
    return {
        "output_id": binding.output_id,
        "size_cm": list(binding.size_cm),
        "exact_geometry_digest": binding.exact_geometry_digest,
        "source_sha256": binding.source_sha256,
        "source_extent_px": list(binding.source_extent_px),
        "raster_partition_payload_sha256": (
            binding.raster_partition_payload_sha256
        ),
        "source_usage_mode": binding.source_usage_mode,
        "decode_execution_allowed": binding.decode_execution_allowed,
        "render_execution_allowed": binding.render_execution_allowed,
        "release_execution_allowed": binding.release_execution_allowed,
    }


def _new_expected_entries(
    locator: source_locator_runtime.PerSizeSourceLocatorPlan,
    geometry: size_slide_geometry.SizeSlideGeometrySet,
    expanded: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> tuple[SizeSlideSourceBinding, ...]:
    entries: list[SizeSlideSourceBinding] = []
    for handle, compatibility, geometry_entry, expanded_binding in zip(
        locator.handles,
        locator.source_geometry_plan.entries,
        geometry.entries,
        expanded,
    ):
        size = handle.size_cm
        width_cm, height_cm = size
        if (
            compatibility.size_cm != size
            or geometry_entry.size_cm != size
            or expanded_binding.size_cm != size
            or expanded_binding.output_id != f"06-{width_cm}x{height_cm}"
            or compatibility.exact_geometry_payload_sha256
            != geometry_entry.exact_geometry_digest
            or compatibility.exact_geometry_payload_sha256
            != expanded_binding.exact_geometry_digest
            or compatibility.source_sha256 != handle.source_sha256
            or compatibility.source_extent_px != handle.source_extent_px
            or compatibility.raster_partition.source_extent_px
            != handle.source_extent_px
            or not _valid_digest(
                compatibility.raster_partition_payload_sha256
            )
            or expanded_binding.render_execution_allowed is not False
            or expanded_binding.release_execution_allowed is not False
            or compatibility.raster_partition.render_execution_allowed is not False
            or compatibility.raster_partition.release_execution_allowed is not False
        ):
            raise _error(HANDOFF_INVALID)
        entries.append(
            _new_binding(
                output_id=expanded_binding.output_id,
                size_cm=size,
                exact_geometry_digest=expanded_binding.exact_geometry_digest,
                source_sha256=handle.source_sha256,
                source_extent_px=handle.source_extent_px,
                raster_partition_payload_sha256=(
                    compatibility.raster_partition_payload_sha256
                ),
                source_usage_mode=SOURCE_USAGE_MODE,
                source_handle=handle,
                decode_execution_allowed=False,
                render_execution_allowed=False,
                release_execution_allowed=False,
            )
        )
    return tuple(entries)


def _handoff_payload(entries: tuple[SizeSlideSourceBinding, ...]) -> dict[str, object]:
    return {
        "version": HANDOFF_VERSION,
        "status": HANDOFF_STATUS,
        "entries": [_binding_payload(entry) for entry in entries],
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "source_pixels_consumed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }


def bind_size_slide_sources(
    locator_plan: source_locator_runtime.PerSizeSourceLocatorPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> SizeSlideSourceHandoff:
    """Bind six opaque source handles to six slide-06 outputs without I/O."""

    locator, geometry, expanded = _validated_inputs(
        locator_plan,
        geometry_set,
        expanded_bindings,
    )
    entries = _new_expected_entries(locator, geometry, expanded)
    return _new_handoff(
        version=HANDOFF_VERSION,
        status=HANDOFF_STATUS,
        entries=entries,
        plan_digest=_digest(_handoff_payload(entries)),
        source_content_reviewed=False,
        source_provenance_approved=False,
        visual_qa_passed=False,
        source_pixels_consumed=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
        _locator_plan=locator,
    )


def _binding_matches(
    actual: object,
    expected: SizeSlideSourceBinding,
) -> bool:
    if not _binding_shape_valid(actual):
        return False
    fields = (
        "output_id",
        "size_cm",
        "exact_geometry_digest",
        "source_sha256",
        "source_extent_px",
        "raster_partition_payload_sha256",
        "source_usage_mode",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
    )
    return all(
        getattr(actual, name, None) == getattr(expected, name) for name in fields
    ) and (
        actual.source_handle == expected.source_handle
        and getattr(actual, "_binding_digest", None) == expected._binding_digest
    )


def _binding_shape_valid(value: object) -> bool:
    if (
        type(value) is not SizeSlideSourceBinding
        or getattr(value, "_capability", None) is not _BINDING_CAPABILITY
    ):
        return False
    binding = value
    try:
        size = binding.size_cm
        extent = binding.source_extent_px
        handle = binding.source_handle
        return (
            type(size) is tuple
            and len(size) == 2
            and all(type(part) is int and part > 0 for part in size)
            and type(binding.output_id) is str
            and binding.output_id == f"06-{size[0]}x{size[1]}"
            and _valid_digest(binding.exact_geometry_digest)
            and _valid_digest(binding.source_sha256)
            and type(extent) is tuple
            and len(extent) == 2
            and all(type(part) is int and part > 0 for part in extent)
            and _valid_digest(binding.raster_partition_payload_sha256)
            and type(binding.source_usage_mode) is str
            and binding.source_usage_mode == SOURCE_USAGE_MODE
            and type(handle) is source_locator_runtime.VerifiedSourceHandle
            and getattr(handle, "_capability", None)
            is source_locator_runtime._HANDLE_CAPABILITY
            and source_locator_runtime._handle_shape_valid(handle)
            and type(handle.size_cm) is tuple
            and len(handle.size_cm) == 2
            and all(
                type(part) is int and part > 0 for part in handle.size_cm
            )
            and type(handle.source_sha256) is str
            and _valid_digest(handle.source_sha256)
            and type(handle.source_extent_px) is tuple
            and len(handle.source_extent_px) == 2
            and all(
                type(part) is int and part > 0
                for part in handle.source_extent_px
            )
            and type(handle.source_role) is str
            and handle.size_cm == size
            and handle.source_sha256 == binding.source_sha256
            and handle.source_extent_px == extent
            and handle.source_role
            == source_geometry_authority.SOURCE_EVIDENCE_ROLE
            and binding.decode_execution_allowed is False
            and binding.render_execution_allowed is False
            and binding.release_execution_allowed is False
            and getattr(binding, "_binding_digest", None)
            == _digest(_binding_payload(binding))
        )
    except (AttributeError, TypeError, ValueError):
        return False


def validate_size_slide_source_handoff(
    value: object,
    *,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> SizeSlideSourceHandoff:
    """Strictly revalidate a transported in-memory handoff without file access."""

    if (
        type(value) is not SizeSlideSourceHandoff
        or getattr(value, "_capability", None) is not _HANDOFF_CAPABILITY
    ):
        raise _error(HANDOFF_INVALID)
    handoff = value
    locator, geometry, expanded = _validated_inputs(
        getattr(handoff, "_locator_plan", None),
        geometry_set,
        expanded_bindings,
    )
    expected_entries = _new_expected_entries(locator, geometry, expanded)
    try:
        invalid = (
            type(handoff.version) is not str
            or handoff.version != HANDOFF_VERSION
            or type(handoff.status) is not str
            or handoff.status != HANDOFF_STATUS
            or type(handoff.entries) is not tuple
            or len(handoff.entries) != 6
            or not all(
                _binding_matches(actual, expected)
                for actual, expected in zip(handoff.entries, expected_entries)
            )
            or not _valid_digest(handoff.plan_digest)
            or handoff.plan_digest != _digest(_handoff_payload(expected_entries))
            or handoff.source_content_reviewed is not False
            or handoff.source_provenance_approved is not False
            or handoff.visual_qa_passed is not False
            or handoff.source_pixels_consumed is not False
            or handoff.decode_execution_allowed is not False
            or handoff.render_execution_allowed is not False
            or handoff.release_execution_allowed is not False
        )
    except Exception:
        raise _error(HANDOFF_INVALID) from None
    if invalid:
        raise _error(HANDOFF_INVALID)
    return handoff


def source_binding_for_output(
    handoff: SizeSlideSourceHandoff,
    *,
    output_id: str,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
    expanded_bindings: tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...],
) -> SizeSlideSourceBinding:
    """Select one exact size source; shared-slide identities have no fallback."""

    if type(output_id) is not str:
        raise _error(BINDING_INVALID)
    if output_id in _SHARED_OUTPUT_IDS:
        raise _error(SIZE_SOURCE_SHARED_SLIDE_FORBIDDEN)
    validated = validate_size_slide_source_handoff(
        handoff,
        geometry_set=geometry_set,
        expanded_bindings=expanded_bindings,
    )
    matches = [entry for entry in validated.entries if entry.output_id == output_id]
    if len(matches) != 1:
        raise _error(OUTPUT_NOT_FOUND)
    return matches[0]


def source_fingerprint_material(
    binding: SizeSlideSourceBinding,
) -> dict[str, object]:
    """Return path-free cache material; callers must hash it before storage."""

    if not _binding_shape_valid(binding):
        raise _error(BINDING_INVALID)
    return {
        "kind": "EXACT_SIZE_GEOMETRY_EVIDENCE",
        "output_id": binding.output_id,
        "size_cm": list(binding.size_cm),
        "exact_geometry_digest": binding.exact_geometry_digest,
        "source_sha256": binding.source_sha256,
        "source_extent_px": list(binding.source_extent_px),
        "raster_partition_payload_sha256": (
            binding.raster_partition_payload_sha256
        ),
        "source_usage_mode": binding.source_usage_mode,
    }
