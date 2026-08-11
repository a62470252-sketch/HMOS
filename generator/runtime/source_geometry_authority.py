from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import sha256
import json

import data_authority
import geometry_authority
import raster_geometry


class SourceGeometryAuthorityError(ValueError):
    """A fixed, value-free failure at the exact-size source boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


SOURCE_GEOMETRY_VERSION = "1.0"
SOURCE_EVIDENCE_ROLE = "FULL_CONTINUOUS_SOURCE_FOR_EXACT_PHYSICAL_SIZE"
SOURCE_EVIDENCE_STATUS = "SIX_SIZE_RASTER_COMPATIBILITY_PLANNED_NO_RENDER"

INVALID_PHYSICAL_PLAN = "SG001_INVALID_PHYSICAL_PLAN"
INVALID_EVIDENCE_SET = "SG002_INVALID_EVIDENCE_SET"
SIZE_SET_MISMATCH = "SG003_SIZE_SET_MISMATCH"
SOURCE_DIGEST_INVALID = "SG004_SOURCE_DIGEST_INVALID"
SOURCE_METADATA_CONFLICT = "SG005_SOURCE_METADATA_CONFLICT"
RASTER_INCOMPATIBLE = "SG006_RASTER_INCOMPATIBLE"
INTERNAL_INVARIANT_FAILED = "SG007_INTERNAL_INVARIANT_FAILED"


@dataclass(frozen=True, slots=True)
class SourceRasterEvidence:
    """Path-free metadata for one proposed exact-size source raster."""

    size_cm: tuple[int, int]
    source_sha256: str
    source_extent_px: tuple[int, int]
    source_role: str


@dataclass(frozen=True, slots=True)
class PerSizeRasterCompatibility:
    """One deterministic, no-render compatibility result."""

    size_cm: tuple[int, int]
    source_sha256: str
    source_extent_px: tuple[int, int]
    exact_geometry_payload_sha256: str
    raster_partition_payload_sha256: str
    raster_partition: raster_geometry.RasterPartitionPlan


@dataclass(frozen=True, slots=True)
class PerSizeSourceGeometryPlan:
    """Geometry compatibility only; it grants no source provenance authority."""

    version: str
    status: str
    binding_matrix_sha256: str
    format_code: str
    sizes_cm: tuple[tuple[int, int], ...]
    entries: tuple[PerSizeRasterCompatibility, ...]
    distinct_source_digest_count: int
    exact_size_set_validated: bool
    exact_raster_aspects_validated: bool
    source_locator_validated: bool
    source_content_reviewed: bool
    visual_qa_required: bool
    visual_qa_passed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


def _error(code: str) -> SourceGeometryAuthorityError:
    return SourceGeometryAuthorityError(code)


def _digest(value: object) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def _fraction_text(value: object) -> str:
    if type(value) is not Fraction:
        raise _error(INTERNAL_INVARIANT_FAILED)
    return f"{value.numerator}/{value.denominator}"


def _raster_payload(
    value: raster_geometry.RasterPartitionPlan,
) -> dict[str, object]:
    if type(value) is not raster_geometry.RasterPartitionPlan:
        raise _error(INTERNAL_INVARIANT_FAILED)
    return {
        "version": value.version,
        "status": value.status,
        "geometry_version": value.geometry_version,
        "geometry_status": value.geometry_status,
        "format_code": value.format_code,
        "source_partition_mode": value.source_partition_mode,
        "source_extent_px": list(value.source_extent_px),
        "full_size_cm": [str(item) for item in value.full_size_cm],
        "source_band_cm_each_side": str(value.source_band_cm_each_side),
        "source_physical_aspect_exact": value.source_physical_aspect_exact,
        "axes": [
            {
                "axis": axis.axis,
                "extent_px": axis.extent_px,
                "full_cm": str(axis.full_cm),
                "ideal_band_px_each_side": _fraction_text(
                    axis.ideal_band_px_each_side
                ),
                "band_px_each_side": axis.band_px_each_side,
                "rounding_error_px_each_side": _fraction_text(
                    axis.rounding_error_px_each_side
                ),
                "cuts_px": list(axis.cuts_px),
                "intervals_px": [list(item) for item in axis.intervals_px],
            }
            for axis in (value.x_axis, value.y_axis)
        ],
        "rectangles": [
            {
                "region_id": item.region_id,
                "row_index": item.row_index,
                "column_index": item.column_index,
                "x_start_px": item.x_start_px,
                "y_start_px": item.y_start_px,
                "x_end_px": item.x_end_px,
                "y_end_px": item.y_end_px,
            }
            for item in value.rectangles
        ],
        "partition_handoff_validated": value.partition_handoff_validated,
        "render_execution_allowed": value.render_execution_allowed,
        "release_execution_allowed": value.release_execution_allowed,
    }


def _validated_evidence(
    value: object,
    *,
    expected_sizes: tuple[tuple[int, int], ...],
) -> tuple[SourceRasterEvidence, ...]:
    if type(value) is not tuple or len(value) != 6:
        raise _error(INVALID_EVIDENCE_SET)
    records: list[SourceRasterEvidence] = []
    digest_extents: dict[str, tuple[int, int]] = {}
    for item in value:
        if type(item) is not SourceRasterEvidence:
            raise _error(INVALID_EVIDENCE_SET)
        if (
            type(item.size_cm) is not tuple
            or len(item.size_cm) != 2
            or any(type(part) is not int or part <= 0 for part in item.size_cm)
            or type(item.source_extent_px) is not tuple
            or len(item.source_extent_px) != 2
            or any(
                type(part) is not int or part <= 0
                for part in item.source_extent_px
            )
            or type(item.source_role) is not str
            or item.source_role != SOURCE_EVIDENCE_ROLE
        ):
            raise _error(INVALID_EVIDENCE_SET)
        if (
            type(item.source_sha256) is not str
            or len(item.source_sha256) != 64
            or item.source_sha256 != item.source_sha256.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in item.source_sha256
            )
        ):
            raise _error(SOURCE_DIGEST_INVALID)
        previous_extent = digest_extents.get(item.source_sha256)
        if previous_extent is not None and previous_extent != item.source_extent_px:
            raise _error(SOURCE_METADATA_CONFLICT)
        digest_extents[item.source_sha256] = item.source_extent_px
        records.append(item)

    sizes = tuple(sorted(item.size_cm for item in records))
    if len(set(sizes)) != 6 or sizes != expected_sizes:
        raise _error(SIZE_SET_MISMATCH)
    return tuple(sorted(records, key=lambda item: item.size_cm))


def plan_per_size_source_geometry(
    physical_format_plan: data_authority.PhysicalFormatPlan,
    *,
    source_evidence: tuple[SourceRasterEvidence, ...],
) -> PerSizeSourceGeometryPlan:
    """Prove six path-free raster/geometry pairings without approving content."""

    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except data_authority.DataAuthorityError:
        raise _error(INVALID_PHYSICAL_PLAN) from None

    evidence = _validated_evidence(
        source_evidence,
        expected_sizes=physical.sizes_cm,
    )
    entries: list[PerSizeRasterCompatibility] = []
    for item in evidence:
        per_size_physical = replace(
            physical,
            selected_size_cm=item.size_cm,
        )
        try:
            geometry = geometry_authority.plan_exact_geometry(
                per_size_physical,
                provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
            )
            raster = raster_geometry.plan_raster_partition(
                geometry,
                physical_format_plan=per_size_physical,
                source_extent_px=item.source_extent_px,
            )
            geometry_digest = _digest(
                geometry_authority.canonical_geometry_payload(geometry)
            )
            raster_digest = _digest(_raster_payload(raster))
        except (
            data_authority.DataAuthorityError,
            geometry_authority.GeometryAuthorityError,
            raster_geometry.RasterGeometryError,
        ):
            raise _error(RASTER_INCOMPATIBLE) from None
        entries.append(
            PerSizeRasterCompatibility(
                size_cm=item.size_cm,
                source_sha256=item.source_sha256,
                source_extent_px=item.source_extent_px,
                exact_geometry_payload_sha256=geometry_digest,
                raster_partition_payload_sha256=raster_digest,
                raster_partition=raster,
            )
        )

    result = PerSizeSourceGeometryPlan(
        version=SOURCE_GEOMETRY_VERSION,
        status=SOURCE_EVIDENCE_STATUS,
        binding_matrix_sha256=physical.matrix_sha256,
        format_code=physical.format_code,
        sizes_cm=physical.sizes_cm,
        entries=tuple(entries),
        distinct_source_digest_count=len(
            {item.source_sha256 for item in evidence}
        ),
        exact_size_set_validated=True,
        exact_raster_aspects_validated=True,
        source_locator_validated=False,
        source_content_reviewed=False,
        visual_qa_required=True,
        visual_qa_passed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )
    if (
        len(result.entries) != 6
        or tuple(item.size_cm for item in result.entries) != result.sizes_cm
        or any(
            item.raster_partition.render_execution_allowed is not False
            or item.raster_partition.release_execution_allowed is not False
            for item in result.entries
        )
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    return result
