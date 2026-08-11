from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from types import MappingProxyType

from data_authority import (
    DataAuthorityError,
    EXPECTED_BINDING_CONTRACT,
    FORMAT_CONTRACT,
    PhysicalFormatPlan,
    validate_physical_format_plan,
)


class GeometryAuthorityError(ValueError):
    """Raised when exact physical geometry cannot be proven safely."""


CONTINUOUS_SOURCE_PARTITION_V1 = "CONTINUOUS_SOURCE_PARTITION_V1"
SUPPORTED_SOURCE_PARTITION_MODES = frozenset({CONTINUOUS_SOURCE_PARTITION_V1})
EXACT_GEOMETRY_PLAN_VERSION = "1.1"
GEOMETRY_PAYLOAD_VERSION = "1.1"

SOURCE_BAND_CM_EACH_SIDE = Decimal("1")
PRODUCT_DEPTH_CM = Decimal("1")
CARD_CANVAS_PX = (1200, 1600)
CARD_CANVAS_ASPECT = Fraction(3, 4)

SOURCE_CELL_REGION_IDS = (
    "SOURCE_TOP_LEFT_CORNER",
    "SOURCE_TOP_RETURN",
    "SOURCE_TOP_RIGHT_CORNER",
    "SOURCE_LEFT_RETURN",
    "SOURCE_VISIBLE_FRONT",
    "SOURCE_RIGHT_RETURN",
    "SOURCE_BOTTOM_LEFT_CORNER",
    "SOURCE_BOTTOM_RETURN",
    "SOURCE_BOTTOM_RIGHT_CORNER",
)

EXPECTED_GEOMETRY_PROVENANCE = MappingProxyType(
    {
        "version": "1.1",
        "status": "PINNED_ACCEPTED_SOURCE_INPUTS",
        "geometry_decision": (
            "decisions/2026-08-09-product-geometry-and-gallery-wrap.md"
        ),
        "physical_format_source": "PHASE_4_PHYSICAL_FORMAT_PLAN",
        "front_corner_source": (
            "HOLSTORY_Front_Gallery_Wrap_Corner_Reference_v1.0"
        ),
        "product_depth_source": (
            "decisions/2026-08-11-product-depth-one-cm-correction.md"
        ),
        "source_partition_mode": CONTINUOUS_SOURCE_PARTITION_V1,
        "source_band_cm_each_side": "1",
        "product_depth_cm": "1",
        "card_canvas_px": CARD_CANVAS_PX,
        "visual_qa_required": True,
        "visual_qa_passed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }
)


@dataclass(frozen=True, slots=True)
class GeometryProvenance:
    """Immutable references to the accepted inputs used by the plan."""

    version: str
    status: str
    geometry_decision: str
    physical_format_source: str
    front_corner_source: str
    product_depth_source: str
    source_partition_mode: str


@dataclass(frozen=True, slots=True)
class SourceInterval:
    """One exact normalized source interval on a physical axis."""

    region: str
    start: Fraction
    end: Fraction

    @property
    def length(self) -> Fraction:
        return self.end - self.start


@dataclass(frozen=True, slots=True)
class AxisSourcePartition:
    """Three adjacent source intervals for one physical axis."""

    axis: str
    full_cm: Decimal
    source_band_cm_each_side: Decimal
    source_band_fraction_each_side: Fraction
    intervals: tuple[SourceInterval, SourceInterval, SourceInterval]


@dataclass(frozen=True, slots=True)
class SourceCell:
    """One exact source rectangle with half-open internal seams.

    Starts are inclusive. Ends are exclusive except on the terminal unit-square
    boundary, where the rightmost or bottommost cell owns coordinate ``1``.
    """

    region_id: str
    row_index: int
    column_index: int
    x_region: str
    y_region: str
    x_start: Fraction
    x_end: Fraction
    y_start: Fraction
    y_end: Fraction
    x_end_inclusive: bool
    y_end_inclusive: bool

    @property
    def width(self) -> Fraction:
        return self.x_end - self.x_start

    @property
    def height(self) -> Fraction:
        return self.y_end - self.y_start

    @property
    def area(self) -> Fraction:
        return self.width * self.height


@dataclass(frozen=True, slots=True)
class ExactGeometryPlan:
    """Exact no-render geometry derived only from an accepted Phase 4 plan."""

    version: str
    status: str
    physical_format_version: str
    physical_format_status: str
    matrix_sha256: str
    artwork_id: str
    group_profile_id: str
    format_code: str
    scene_key: str
    orientation: str
    full_size_cm: tuple[Decimal, Decimal]
    visible_front_size_cm: tuple[Decimal, Decimal]
    source_band_cm_each_side: Decimal
    product_depth_cm: Decimal
    card_canvas_px: tuple[int, int]
    card_canvas_aspect: Fraction
    source_partition_mode: str
    x_source_partition: AxisSourcePartition
    y_source_partition: AxisSourcePartition
    source_cells: tuple[SourceCell, ...]
    provenance: GeometryProvenance
    visual_qa_required: bool
    visual_qa_passed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


def _invalid_provenance() -> GeometryAuthorityError:
    return GeometryAuthorityError("geometry provenance is missing or invalid")


def _validated_provenance(value: object) -> GeometryProvenance:
    if not isinstance(value, Mapping):
        raise _invalid_provenance()
    if set(value) != set(EXPECTED_GEOMETRY_PROVENANCE):
        raise _invalid_provenance()
    for key, expected in EXPECTED_GEOMETRY_PROVENANCE.items():
        actual = value[key]
        if type(actual) is not type(expected) or actual != expected:
            raise _invalid_provenance()
    return GeometryProvenance(
        version=str(EXPECTED_GEOMETRY_PROVENANCE["version"]),
        status=str(EXPECTED_GEOMETRY_PROVENANCE["status"]),
        geometry_decision=str(
            EXPECTED_GEOMETRY_PROVENANCE["geometry_decision"]
        ),
        physical_format_source=str(
            EXPECTED_GEOMETRY_PROVENANCE["physical_format_source"]
        ),
        front_corner_source=str(
            EXPECTED_GEOMETRY_PROVENANCE["front_corner_source"]
        ),
        product_depth_source=str(
            EXPECTED_GEOMETRY_PROVENANCE["product_depth_source"]
        ),
        source_partition_mode=CONTINUOUS_SOURCE_PARTITION_V1,
    )


def _geometric_format(width_cm: int, height_cm: int) -> str:
    if height_cm > width_cm:
        return "VERTICAL"
    if height_cm == width_cm:
        return "SQUARE"
    return "HORIZONTAL"


def _validated_physical_plan(
    value: object,
) -> tuple[PhysicalFormatPlan, int, int]:
    try:
        plan = validate_physical_format_plan(value)
    except DataAuthorityError:
        raise GeometryAuthorityError("physical format plan is missing or invalid")
    for width_cm, height_cm in plan.sizes_cm:
        if width_cm <= 2 or height_cm <= 2:
            raise GeometryAuthorityError(
                "physical dimensions are too small for the accepted source partition"
            )
    selected_width_cm, selected_height_cm = plan.selected_size_cm
    if selected_width_cm <= 2 or selected_height_cm <= 2:
        raise GeometryAuthorityError(
            "physical dimensions are too small for the accepted source partition"
        )
    return plan, selected_width_cm, selected_height_cm


def _axis_partition(
    *,
    axis: str,
    full_cm: Decimal,
    first_region: str,
    last_region: str,
) -> AxisSourcePartition:
    band_fraction = Fraction(SOURCE_BAND_CM_EACH_SIDE) / Fraction(full_cm)
    front_end = Fraction(1, 1) - band_fraction
    intervals = (
        SourceInterval(first_region, Fraction(0, 1), band_fraction),
        SourceInterval("VISIBLE_FRONT", band_fraction, front_end),
        SourceInterval(last_region, front_end, Fraction(1, 1)),
    )
    partition = AxisSourcePartition(
        axis=axis,
        full_cm=full_cm,
        source_band_cm_each_side=SOURCE_BAND_CM_EACH_SIDE,
        source_band_fraction_each_side=band_fraction,
        intervals=intervals,
    )
    _assert_partition_invariants(partition)
    return partition


def _assert_partition_invariants(partition: AxisSourcePartition) -> None:
    intervals = partition.intervals
    if (
        intervals[0].start != 0
        or intervals[-1].end != 1
        or any(interval.start >= interval.end for interval in intervals)
        or any(
            left.end != right.start
            for left, right in zip(intervals, intervals[1:])
        )
        or sum((interval.length for interval in intervals), Fraction(0, 1)) != 1
    ):
        raise GeometryAuthorityError("source partition invariant failed")


def _cell_owns_point(cell: SourceCell, x: Fraction, y: Fraction) -> bool:
    owns_x = cell.x_start <= x < cell.x_end or (
        cell.x_end_inclusive and x == cell.x_end
    )
    owns_y = cell.y_start <= y < cell.y_end or (
        cell.y_end_inclusive and y == cell.y_end
    )
    return owns_x and owns_y


def _source_cells(
    x_partition: AxisSourcePartition,
    y_partition: AxisSourcePartition,
) -> tuple[SourceCell, ...]:
    cells = tuple(
        SourceCell(
            region_id=SOURCE_CELL_REGION_IDS[(row_index * 3) + column_index],
            row_index=row_index,
            column_index=column_index,
            x_region=x_interval.region,
            y_region=y_interval.region,
            x_start=x_interval.start,
            x_end=x_interval.end,
            y_start=y_interval.start,
            y_end=y_interval.end,
            x_end_inclusive=column_index == 2,
            y_end_inclusive=row_index == 2,
        )
        for row_index, y_interval in enumerate(y_partition.intervals)
        for column_index, x_interval in enumerate(x_partition.intervals)
    )
    _assert_source_cell_invariants(cells, x_partition, y_partition)
    return cells


def _assert_source_cell_invariants(
    cells: tuple[SourceCell, ...],
    x_partition: AxisSourcePartition,
    y_partition: AxisSourcePartition,
) -> None:
    if (
        len(cells) != 9
        or tuple(cell.region_id for cell in cells) != SOURCE_CELL_REGION_IDS
        or len({cell.region_id for cell in cells}) != 9
        or sum((cell.area for cell in cells), Fraction(0, 1)) != 1
    ):
        raise GeometryAuthorityError("source cell topology invariant failed")

    for index, cell in enumerate(cells):
        row_index, column_index = divmod(index, 3)
        x_interval = x_partition.intervals[column_index]
        y_interval = y_partition.intervals[row_index]
        if (
            cell.row_index != row_index
            or cell.column_index != column_index
            or cell.x_region != x_interval.region
            or cell.y_region != y_interval.region
            or cell.x_start != x_interval.start
            or cell.x_end != x_interval.end
            or cell.y_start != y_interval.start
            or cell.y_end != y_interval.end
            or cell.x_end_inclusive is not (column_index == 2)
            or cell.y_end_inclusive is not (row_index == 2)
            or cell.width <= 0
            or cell.height <= 0
        ):
            raise GeometryAuthorityError("source cell topology invariant failed")

    for left_index, left in enumerate(cells):
        for right in cells[left_index + 1 :]:
            overlap_width = min(left.x_end, right.x_end) - max(
                left.x_start,
                right.x_start,
            )
            overlap_height = min(left.y_end, right.y_end) - max(
                left.y_start,
                right.y_start,
            )
            if overlap_width > 0 and overlap_height > 0:
                raise GeometryAuthorityError("source cell topology invariant failed")

    center = cells[4]
    if (
        center.region_id != "SOURCE_VISIBLE_FRONT"
        or center.x_start != x_partition.intervals[1].start
        or center.x_end != x_partition.intervals[1].end
        or center.y_start != y_partition.intervals[1].start
        or center.y_end != y_partition.intervals[1].end
    ):
        raise GeometryAuthorityError("source cell topology invariant failed")

    x_points = tuple(
        sorted(
            {
                Fraction(0, 1),
                Fraction(1, 1),
                *(interval.start for interval in x_partition.intervals),
                *(interval.end for interval in x_partition.intervals),
                *(
                    (interval.start + interval.end) / 2
                    for interval in x_partition.intervals
                ),
            }
        )
    )
    y_points = tuple(
        sorted(
            {
                Fraction(0, 1),
                Fraction(1, 1),
                *(interval.start for interval in y_partition.intervals),
                *(interval.end for interval in y_partition.intervals),
                *(
                    (interval.start + interval.end) / 2
                    for interval in y_partition.intervals
                ),
            }
        )
    )
    if any(
        sum(_cell_owns_point(cell, x, y) for cell in cells) != 1
        for x in x_points
        for y in y_points
    ):
        raise GeometryAuthorityError("source cell topology invariant failed")


def _axis_storage_is_exact(value: object) -> bool:
    return bool(
        type(value) is AxisSourcePartition
        and type(value.axis) is str
        and type(value.full_cm) is Decimal
        and type(value.source_band_cm_each_side) is Decimal
        and type(value.source_band_fraction_each_side) is Fraction
        and type(value.intervals) is tuple
        and len(value.intervals) == 3
        and all(type(interval) is SourceInterval for interval in value.intervals)
        and all(type(interval.region) is str for interval in value.intervals)
        and all(type(interval.start) is Fraction for interval in value.intervals)
        and all(type(interval.end) is Fraction for interval in value.intervals)
    )


def _cell_storage_is_exact(value: object) -> bool:
    return bool(
        type(value) is SourceCell
        and type(value.region_id) is str
        and type(value.row_index) is int
        and type(value.column_index) is int
        and type(value.x_region) is str
        and type(value.y_region) is str
        and type(value.x_start) is Fraction
        and type(value.x_end) is Fraction
        and type(value.y_start) is Fraction
        and type(value.y_end) is Fraction
        and type(value.x_end_inclusive) is bool
        and type(value.y_end_inclusive) is bool
    )


def _provenance_storage_is_exact(value: object) -> bool:
    return bool(
        type(value) is GeometryProvenance
        and all(
            type(field) is str
            for field in (
                value.version,
                value.status,
                value.geometry_decision,
                value.physical_format_source,
                value.front_corner_source,
                value.product_depth_source,
                value.source_partition_mode,
            )
        )
    )


def _validated_exact_geometry_plan(value: object) -> ExactGeometryPlan:
    if type(value) is not ExactGeometryPlan:
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")
    plan = value
    if (
        type(plan.version) is not str
        or plan.version != EXACT_GEOMETRY_PLAN_VERSION
        or type(plan.status) is not str
        or plan.status != "EXACT_CM_GEOMETRY_PLANNED_NO_RENDER"
        or type(plan.physical_format_version) is not str
        or type(plan.physical_format_status) is not str
        or type(plan.matrix_sha256) is not str
        or plan.physical_format_version != EXPECTED_BINDING_CONTRACT["version"]
        or plan.physical_format_status != EXPECTED_BINDING_CONTRACT["status"]
        or plan.matrix_sha256 != EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        or type(plan.artwork_id) is not str
        or not plan.artwork_id
        or plan.artwork_id.isspace()
        or type(plan.group_profile_id) is not str
        or not plan.group_profile_id
        or plan.group_profile_id.isspace()
        or type(plan.format_code) is not str
        or type(plan.scene_key) is not str
        or type(plan.orientation) is not str
    ):
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")

    format_contract = FORMAT_CONTRACT.get(plan.format_code)
    if format_contract != (plan.scene_key, plan.orientation):
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")
    if (
        type(plan.full_size_cm) is not tuple
        or len(plan.full_size_cm) != 2
        or any(type(value) is not Decimal for value in plan.full_size_cm)
        or any(not value.is_finite() for value in plan.full_size_cm)
        or any(value != value.to_integral_value() for value in plan.full_size_cm)
        or any(value.as_tuple().exponent != 0 for value in plan.full_size_cm)
        or any(value <= 2 for value in plan.full_size_cm)
    ):
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")
    width_cm, height_cm = plan.full_size_cm
    if _geometric_format(int(width_cm), int(height_cm)) != plan.format_code:
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")
    expected_visible = (
        width_cm - (SOURCE_BAND_CM_EACH_SIDE * 2),
        height_cm - (SOURCE_BAND_CM_EACH_SIDE * 2),
    )
    if (
        type(plan.visible_front_size_cm) is not tuple
        or len(plan.visible_front_size_cm) != 2
        or any(
            type(value) is not Decimal or value.as_tuple().exponent != 0
            for value in plan.visible_front_size_cm
        )
        or plan.visible_front_size_cm != expected_visible
        or type(plan.source_band_cm_each_side) is not Decimal
        or plan.source_band_cm_each_side.as_tuple()
        != SOURCE_BAND_CM_EACH_SIDE.as_tuple()
        or type(plan.product_depth_cm) is not Decimal
        or plan.product_depth_cm.as_tuple() != PRODUCT_DEPTH_CM.as_tuple()
        or type(plan.card_canvas_px) is not tuple
        or len(plan.card_canvas_px) != 2
        or any(type(value) is not int for value in plan.card_canvas_px)
        or plan.card_canvas_px != CARD_CANVAS_PX
        or type(plan.card_canvas_aspect) is not Fraction
        or plan.card_canvas_aspect != CARD_CANVAS_ASPECT
        or type(plan.source_partition_mode) is not str
        or plan.source_partition_mode != CONTINUOUS_SOURCE_PARTITION_V1
        or not _provenance_storage_is_exact(plan.provenance)
        or plan.provenance
        != _validated_provenance(EXPECTED_GEOMETRY_PROVENANCE)
        or plan.visual_qa_required is not True
        or plan.visual_qa_passed is not False
        or plan.render_execution_allowed is not False
        or plan.release_execution_allowed is not False
    ):
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")

    expected_x = _axis_partition(
        axis="X",
        full_cm=width_cm,
        first_region="LEFT_RETURN",
        last_region="RIGHT_RETURN",
    )
    expected_y = _axis_partition(
        axis="Y",
        full_cm=height_cm,
        first_region="TOP_RETURN",
        last_region="BOTTOM_RETURN",
    )
    if (
        not _axis_storage_is_exact(plan.x_source_partition)
        or not _axis_storage_is_exact(plan.y_source_partition)
        or plan.x_source_partition != expected_x
        or plan.y_source_partition != expected_y
        or type(plan.source_cells) is not tuple
        or any(not _cell_storage_is_exact(cell) for cell in plan.source_cells)
        or plan.source_cells != _source_cells(expected_x, expected_y)
    ):
        raise GeometryAuthorityError("exact geometry plan is missing or invalid")
    return plan


def _fraction_payload(value: Fraction) -> dict[str, int]:
    return {
        "numerator": value.numerator,
        "denominator": value.denominator,
    }


def _axis_payload(partition: AxisSourcePartition) -> dict[str, object]:
    return {
        "axis": partition.axis,
        "full_cm": format(partition.full_cm, "f"),
        "source_band_cm_each_side": format(
            partition.source_band_cm_each_side,
            "f",
        ),
        "source_band_fraction_each_side": _fraction_payload(
            partition.source_band_fraction_each_side
        ),
        "intervals": [
            {
                "region": interval.region,
                "start": _fraction_payload(interval.start),
                "end": _fraction_payload(interval.end),
            }
            for interval in partition.intervals
        ],
    }


def canonical_geometry_payload(value: ExactGeometryPlan) -> dict[str, object]:
    """Return a validated JSON-safe payload for cache and audit identity."""

    plan = _validated_exact_geometry_plan(value)
    return {
        "payload_version": GEOMETRY_PAYLOAD_VERSION,
        "plan_version": plan.version,
        "status": plan.status,
        "physical_format": {
            "version": plan.physical_format_version,
            "status": plan.physical_format_status,
            "matrix_sha256": plan.matrix_sha256,
            "artwork_id": plan.artwork_id,
            "group_profile_id": plan.group_profile_id,
            "format_code": plan.format_code,
            "scene_key": plan.scene_key,
            "orientation": plan.orientation,
        },
        "full_size_cm": [format(value, "f") for value in plan.full_size_cm],
        "visible_front_size_cm": [
            format(value, "f") for value in plan.visible_front_size_cm
        ],
        "source_band_cm_each_side": format(
            plan.source_band_cm_each_side,
            "f",
        ),
        "product_depth_cm": format(plan.product_depth_cm, "f"),
        "card_canvas_px": list(plan.card_canvas_px),
        "card_canvas_aspect": _fraction_payload(plan.card_canvas_aspect),
        "source_partition_mode": plan.source_partition_mode,
        "x_source_partition": _axis_payload(plan.x_source_partition),
        "y_source_partition": _axis_payload(plan.y_source_partition),
        "source_cells": [
            {
                "region_id": cell.region_id,
                "row_index": cell.row_index,
                "column_index": cell.column_index,
                "x_region": cell.x_region,
                "y_region": cell.y_region,
                "x_start": _fraction_payload(cell.x_start),
                "x_end": _fraction_payload(cell.x_end),
                "y_start": _fraction_payload(cell.y_start),
                "y_end": _fraction_payload(cell.y_end),
                "x_end_inclusive": cell.x_end_inclusive,
                "y_end_inclusive": cell.y_end_inclusive,
            }
            for cell in plan.source_cells
        ],
        "provenance": {
            "version": plan.provenance.version,
            "status": plan.provenance.status,
            "geometry_decision": plan.provenance.geometry_decision,
            "physical_format_source": plan.provenance.physical_format_source,
            "front_corner_source": plan.provenance.front_corner_source,
            "product_depth_source": plan.provenance.product_depth_source,
            "source_partition_mode": plan.provenance.source_partition_mode,
        },
        "visual_qa_required": plan.visual_qa_required,
        "visual_qa_passed": plan.visual_qa_passed,
        "render_execution_allowed": plan.render_execution_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
    }


def validate_exact_geometry_plan(value: object) -> ExactGeometryPlan:
    """Strictly validate a transported plan before comparison or consumption."""

    return _validated_exact_geometry_plan(value)


def plan_exact_geometry(
    physical_format_plan: PhysicalFormatPlan,
    *,
    provenance: Mapping[str, object],
) -> ExactGeometryPlan:
    """Return exact physical geometry without images, files, or execution.

    Strict provenance supplies the only accepted partition mode. Extra keys,
    including placement-level geometry overrides, therefore fail closed.
    """

    accepted_provenance = _validated_provenance(provenance)
    plan, selected_width_cm, selected_height_cm = _validated_physical_plan(
        physical_format_plan
    )

    full_width_cm = Decimal(selected_width_cm)
    full_height_cm = Decimal(selected_height_cm)
    visible_width_cm = full_width_cm - (SOURCE_BAND_CM_EACH_SIDE * 2)
    visible_height_cm = full_height_cm - (SOURCE_BAND_CM_EACH_SIDE * 2)

    x_partition = _axis_partition(
        axis="X",
        full_cm=full_width_cm,
        first_region="LEFT_RETURN",
        last_region="RIGHT_RETURN",
    )
    y_partition = _axis_partition(
        axis="Y",
        full_cm=full_height_cm,
        first_region="TOP_RETURN",
        last_region="BOTTOM_RETURN",
    )
    if (
        full_width_cm != full_height_cm
        and x_partition.source_band_fraction_each_side
        == y_partition.source_band_fraction_each_side
    ):
        raise GeometryAuthorityError("source partition invariant failed")
    source_cells = _source_cells(x_partition, y_partition)

    return ExactGeometryPlan(
        version=EXACT_GEOMETRY_PLAN_VERSION,
        status="EXACT_CM_GEOMETRY_PLANNED_NO_RENDER",
        physical_format_version=plan.version,
        physical_format_status=plan.status,
        matrix_sha256=plan.matrix_sha256,
        artwork_id=plan.artwork_id,
        group_profile_id=plan.group_profile_id,
        format_code=plan.format_code,
        scene_key=plan.scene_key,
        orientation=plan.orientation,
        full_size_cm=(full_width_cm, full_height_cm),
        visible_front_size_cm=(visible_width_cm, visible_height_cm),
        source_band_cm_each_side=SOURCE_BAND_CM_EACH_SIDE,
        product_depth_cm=PRODUCT_DEPTH_CM,
        card_canvas_px=CARD_CANVAS_PX,
        card_canvas_aspect=CARD_CANVAS_ASPECT,
        source_partition_mode=CONTINUOUS_SOURCE_PARTITION_V1,
        x_source_partition=x_partition,
        y_source_partition=y_partition,
        source_cells=source_cells,
        provenance=accepted_provenance,
        visual_qa_required=True,
        visual_qa_passed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )
