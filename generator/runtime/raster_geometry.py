from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from data_authority import (
    EXPECTED_BINDING_CONTRACT,
    FORMAT_CONTRACT,
    PhysicalFormatPlan,
)
from geometry_authority import (
    CARD_CANVAS_ASPECT,
    CARD_CANVAS_PX,
    CONTINUOUS_SOURCE_PARTITION_V1,
    EXACT_GEOMETRY_PLAN_VERSION,
    EXPECTED_GEOMETRY_PROVENANCE,
    PRODUCT_DEPTH_CM,
    SOURCE_BAND_CM_EACH_SIDE,
    SOURCE_CELL_REGION_IDS,
    AxisSourcePartition,
    ExactGeometryPlan,
    GeometryAuthorityError,
    GeometryProvenance,
    SourceCell,
    SourceInterval,
    plan_exact_geometry,
    validate_exact_geometry_plan,
)


class RasterGeometryError(ValueError):
    """Raised with a fixed code when a raster partition cannot be proven."""


INVALID_GEOMETRY_PLAN = "RG001_INVALID_GEOMETRY_PLAN"
INVALID_SOURCE_EXTENT = "RG002_INVALID_SOURCE_EXTENT"
SOURCE_ASPECT_MISMATCH = "RG003_SOURCE_ASPECT_MISMATCH"
UNREPRESENTABLE_PARTITION = "RG004_UNREPRESENTABLE_PARTITION"
PARTITION_INVARIANT_FAILED = "RG005_PARTITION_INVARIANT_FAILED"
GEOMETRY_REDERIVATION_MISMATCH = "RG006_GEOMETRY_REDERIVATION_MISMATCH"
RASTER_PARTITION_VERSION = "1.0"


@dataclass(frozen=True, slots=True)
class RasterAxisPartition:
    """One exact three-part half-open pixel partition on a source axis."""

    axis: str
    extent_px: int
    full_cm: Decimal
    ideal_band_px_each_side: Fraction
    band_px_each_side: int
    rounding_error_px_each_side: Fraction
    cuts_px: tuple[int, int, int, int]
    intervals_px: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]


@dataclass(frozen=True, slots=True)
class RasterRectangle:
    """A half-open source-pixel rectangle: starts inclusive, ends exclusive."""

    region_id: str
    row_index: int
    column_index: int
    x_start_px: int
    y_start_px: int
    x_end_px: int
    y_end_px: int

    @property
    def width_px(self) -> int:
        return self.x_end_px - self.x_start_px

    @property
    def height_px(self) -> int:
        return self.y_end_px - self.y_start_px

    @property
    def area_px(self) -> int:
        return self.width_px * self.height_px


@dataclass(frozen=True, slots=True)
class RasterPartitionPlan:
    """Validated no-render handoff from exact centimetres to source pixels."""

    version: str
    status: str
    geometry_version: str
    geometry_status: str
    format_code: str
    source_partition_mode: str
    source_extent_px: tuple[int, int]
    full_size_cm: tuple[Decimal, Decimal]
    source_band_cm_each_side: Decimal
    source_physical_aspect_exact: bool
    x_axis: RasterAxisPartition
    y_axis: RasterAxisPartition
    rectangles: tuple[RasterRectangle, ...]
    partition_handoff_validated: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


def _error(code: str) -> RasterGeometryError:
    return RasterGeometryError(code)


def _validated_source_axis(
    value: object,
    *,
    axis: str,
    full_cm: Decimal,
    expected_regions: tuple[str, str, str],
) -> None:
    if type(value) is not AxisSourcePartition:
        raise _error(INVALID_GEOMETRY_PLAN)
    partition = value
    expected_band_fraction = Fraction(SOURCE_BAND_CM_EACH_SIDE) / Fraction(
        full_cm
    )
    if (
        type(partition.axis) is not str
        or type(partition.full_cm) is not Decimal
        or type(partition.source_band_cm_each_side) is not Decimal
        or type(partition.source_band_fraction_each_side) is not Fraction
        or partition.axis != axis
        or partition.full_cm != full_cm
        or partition.source_band_cm_each_side != SOURCE_BAND_CM_EACH_SIDE
        or partition.source_band_fraction_each_side != expected_band_fraction
        or type(partition.intervals) is not tuple
        or len(partition.intervals) != 3
    ):
        raise _error(INVALID_GEOMETRY_PLAN)

    expected_cuts = (
        Fraction(0, 1),
        expected_band_fraction,
        Fraction(1, 1) - expected_band_fraction,
        Fraction(1, 1),
    )
    for index, interval in enumerate(partition.intervals):
        if (
            type(interval) is not SourceInterval
            or type(interval.region) is not str
            or type(interval.start) is not Fraction
            or type(interval.end) is not Fraction
            or interval.region != expected_regions[index]
            or interval.start != expected_cuts[index]
            or interval.end != expected_cuts[index + 1]
            or interval.start >= interval.end
        ):
            raise _error(INVALID_GEOMETRY_PLAN)


def _validated_source_cells(
    value: object,
    *,
    x_partition: AxisSourcePartition,
    y_partition: AxisSourcePartition,
) -> None:
    if type(value) is not tuple or len(value) != 9:
        raise _error(INVALID_GEOMETRY_PLAN)
    for index, cell in enumerate(value):
        row_index, column_index = divmod(index, 3)
        expected_x = x_partition.intervals[column_index]
        expected_y = y_partition.intervals[row_index]
        if (
            type(cell) is not SourceCell
            or type(cell.region_id) is not str
            or cell.region_id != SOURCE_CELL_REGION_IDS[index]
            or type(cell.row_index) is not int
            or type(cell.column_index) is not int
            or cell.row_index != row_index
            or cell.column_index != column_index
            or type(cell.x_region) is not str
            or type(cell.y_region) is not str
            or type(cell.x_start) is not Fraction
            or type(cell.x_end) is not Fraction
            or type(cell.y_start) is not Fraction
            or type(cell.y_end) is not Fraction
            or type(cell.x_end_inclusive) is not bool
            or type(cell.y_end_inclusive) is not bool
            or cell.x_region != expected_x.region
            or cell.y_region != expected_y.region
            or cell.x_start != expected_x.start
            or cell.x_end != expected_x.end
            or cell.y_start != expected_y.start
            or cell.y_end != expected_y.end
            or cell.x_end_inclusive is not (column_index == 2)
            or cell.y_end_inclusive is not (row_index == 2)
            or cell.width <= 0
            or cell.height <= 0
        ):
            raise _error(INVALID_GEOMETRY_PLAN)


def _validated_provenance(value: object) -> None:
    if type(value) is not GeometryProvenance:
        raise _error(INVALID_GEOMETRY_PLAN)
    expected = EXPECTED_GEOMETRY_PROVENANCE
    if (
        value.version != expected["version"]
        or value.status != expected["status"]
        or value.geometry_decision != expected["geometry_decision"]
        or value.physical_format_source != expected["physical_format_source"]
        or value.front_corner_source != expected["front_corner_source"]
        or value.product_depth_source != expected["product_depth_source"]
        or value.source_partition_mode != expected["source_partition_mode"]
    ):
        raise _error(INVALID_GEOMETRY_PLAN)


def _validated_geometry(
    value: object,
) -> tuple[ExactGeometryPlan, Decimal, Decimal]:
    try:
        plan = validate_exact_geometry_plan(value)
    except GeometryAuthorityError:
        raise _error(INVALID_GEOMETRY_PLAN)
    if type(plan.format_code) is not str:
        raise _error(INVALID_GEOMETRY_PLAN)
    expected_routing = FORMAT_CONTRACT.get(plan.format_code)
    if (
        type(plan.version) is not str
        or type(plan.status) is not str
        or type(plan.source_partition_mode) is not str
        or type(plan.physical_format_version) is not str
        or type(plan.physical_format_status) is not str
        or type(plan.matrix_sha256) is not str
        or type(plan.scene_key) is not str
        or type(plan.orientation) is not str
        or plan.version != EXACT_GEOMETRY_PLAN_VERSION
        or plan.status != "EXACT_CM_GEOMETRY_PLANNED_NO_RENDER"
        or plan.format_code not in {"VERTICAL", "SQUARE", "HORIZONTAL"}
        or expected_routing is None
        or plan.scene_key != expected_routing[0]
        or plan.orientation != expected_routing[1]
        or plan.physical_format_version
        != EXPECTED_BINDING_CONTRACT["version"]
        or plan.physical_format_status != EXPECTED_BINDING_CONTRACT["status"]
        or plan.matrix_sha256 != EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        or type(plan.artwork_id) is not str
        or not plan.artwork_id
        or plan.artwork_id.isspace()
        or type(plan.group_profile_id) is not str
        or not plan.group_profile_id
        or plan.group_profile_id.isspace()
        or plan.source_partition_mode != CONTINUOUS_SOURCE_PARTITION_V1
        or type(plan.source_band_cm_each_side) is not Decimal
        or plan.source_band_cm_each_side != SOURCE_BAND_CM_EACH_SIDE
        or type(plan.product_depth_cm) is not Decimal
        or plan.product_depth_cm != PRODUCT_DEPTH_CM
        or type(plan.card_canvas_px) is not tuple
        or len(plan.card_canvas_px) != 2
        or any(type(item) is not int for item in plan.card_canvas_px)
        or plan.card_canvas_px != CARD_CANVAS_PX
        or type(plan.card_canvas_aspect) is not Fraction
        or plan.card_canvas_aspect != CARD_CANVAS_ASPECT
        or plan.visual_qa_required is not True
        or plan.visual_qa_passed is not False
        or plan.render_execution_allowed is not False
        or plan.release_execution_allowed is not False
        or type(plan.full_size_cm) is not tuple
        or len(plan.full_size_cm) != 2
        or type(plan.visible_front_size_cm) is not tuple
        or len(plan.visible_front_size_cm) != 2
    ):
        raise _error(INVALID_GEOMETRY_PLAN)

    full_width_cm, full_height_cm = plan.full_size_cm
    if (
        type(full_width_cm) is not Decimal
        or type(full_height_cm) is not Decimal
        or not full_width_cm.is_finite()
        or not full_height_cm.is_finite()
        or full_width_cm != full_width_cm.to_integral_value()
        or full_height_cm != full_height_cm.to_integral_value()
        or full_width_cm <= SOURCE_BAND_CM_EACH_SIDE * 2
        or full_height_cm <= SOURCE_BAND_CM_EACH_SIDE * 2
        or plan.visible_front_size_cm
        != (
            full_width_cm - (SOURCE_BAND_CM_EACH_SIDE * 2),
            full_height_cm - (SOURCE_BAND_CM_EACH_SIDE * 2),
        )
    ):
        raise _error(INVALID_GEOMETRY_PLAN)

    geometric_format = (
        "VERTICAL"
        if full_height_cm > full_width_cm
        else "SQUARE"
        if full_height_cm == full_width_cm
        else "HORIZONTAL"
    )
    if plan.format_code != geometric_format:
        raise _error(INVALID_GEOMETRY_PLAN)

    _validated_provenance(plan.provenance)

    _validated_source_axis(
        plan.x_source_partition,
        axis="X",
        full_cm=full_width_cm,
        expected_regions=("LEFT_RETURN", "VISIBLE_FRONT", "RIGHT_RETURN"),
    )
    _validated_source_axis(
        plan.y_source_partition,
        axis="Y",
        full_cm=full_height_cm,
        expected_regions=("TOP_RETURN", "VISIBLE_FRONT", "BOTTOM_RETURN"),
    )
    _validated_source_cells(
        plan.source_cells,
        x_partition=plan.x_source_partition,
        y_partition=plan.y_source_partition,
    )
    return plan, full_width_cm, full_height_cm


def _validated_extent(value: object) -> tuple[int, int]:
    if type(value) is not tuple or len(value) != 2:
        raise _error(INVALID_SOURCE_EXTENT)
    width_px, height_px = value
    if (
        type(width_px) is not int
        or type(height_px) is not int
        or width_px <= 0
        or height_px <= 0
    ):
        raise _error(INVALID_SOURCE_EXTENT)
    return width_px, height_px


def _round_half_up(value: Fraction) -> int:
    if value <= 0:
        raise _error(UNREPRESENTABLE_PARTITION)
    whole, remainder = divmod(value.numerator, value.denominator)
    if remainder * 2 >= value.denominator:
        whole += 1
    return whole


def _axis_partition(
    *,
    axis: str,
    extent_px: int,
    full_cm: Decimal,
) -> RasterAxisPartition:
    ideal_band_px = (
        Fraction(extent_px)
        * Fraction(SOURCE_BAND_CM_EACH_SIDE)
        / Fraction(full_cm)
    )
    band_px = _round_half_up(ideal_band_px)
    if band_px <= 0 or band_px * 2 >= extent_px:
        raise _error(UNREPRESENTABLE_PARTITION)

    cuts = (0, band_px, extent_px - band_px, extent_px)
    intervals = tuple(
        (cuts[index], cuts[index + 1]) for index in range(3)
    )
    if (
        cuts[0] != 0
        or cuts[-1] != extent_px
        or any(start >= end for start, end in intervals)
        or any(
            intervals[index][1] != intervals[index + 1][0]
            for index in range(2)
        )
    ):
        raise _error(PARTITION_INVARIANT_FAILED)

    return RasterAxisPartition(
        axis=axis,
        extent_px=extent_px,
        full_cm=full_cm,
        ideal_band_px_each_side=ideal_band_px,
        band_px_each_side=band_px,
        rounding_error_px_each_side=Fraction(band_px) - ideal_band_px,
        cuts_px=cuts,
        intervals_px=intervals,
    )


def _rectangles(
    x_axis: RasterAxisPartition,
    y_axis: RasterAxisPartition,
) -> tuple[RasterRectangle, ...]:
    rectangles = tuple(
        RasterRectangle(
            region_id=SOURCE_CELL_REGION_IDS[(row_index * 3) + column_index],
            row_index=row_index,
            column_index=column_index,
            x_start_px=x_interval[0],
            y_start_px=y_interval[0],
            x_end_px=x_interval[1],
            y_end_px=y_interval[1],
        )
        for row_index, y_interval in enumerate(y_axis.intervals_px)
        for column_index, x_interval in enumerate(x_axis.intervals_px)
    )
    _assert_rectangle_invariants(rectangles, x_axis, y_axis)
    return rectangles


def _assert_rectangle_invariants(
    rectangles: tuple[RasterRectangle, ...],
    x_axis: RasterAxisPartition,
    y_axis: RasterAxisPartition,
) -> None:
    if (
        len(rectangles) != 9
        or tuple(item.region_id for item in rectangles)
        != SOURCE_CELL_REGION_IDS
        or sum(item.area_px for item in rectangles)
        != x_axis.extent_px * y_axis.extent_px
    ):
        raise _error(PARTITION_INVARIANT_FAILED)

    for index, rectangle in enumerate(rectangles):
        row_index, column_index = divmod(index, 3)
        expected_x = x_axis.intervals_px[column_index]
        expected_y = y_axis.intervals_px[row_index]
        if (
            rectangle.row_index != row_index
            or rectangle.column_index != column_index
            or (rectangle.x_start_px, rectangle.x_end_px) != expected_x
            or (rectangle.y_start_px, rectangle.y_end_px) != expected_y
            or rectangle.width_px <= 0
            or rectangle.height_px <= 0
        ):
            raise _error(PARTITION_INVARIANT_FAILED)

    for left_index, left in enumerate(rectangles):
        for right in rectangles[left_index + 1 :]:
            overlap_width = min(left.x_end_px, right.x_end_px) - max(
                left.x_start_px,
                right.x_start_px,
            )
            overlap_height = min(left.y_end_px, right.y_end_px) - max(
                left.y_start_px,
                right.y_start_px,
            )
            if overlap_width > 0 and overlap_height > 0:
                raise _error(PARTITION_INVARIANT_FAILED)

    center = rectangles[4]
    if (
        center.region_id != "SOURCE_VISIBLE_FRONT"
        or (
            center.x_start_px,
            center.y_start_px,
            center.x_end_px,
            center.y_end_px,
        )
        != (
            x_axis.cuts_px[1],
            y_axis.cuts_px[1],
            x_axis.cuts_px[2],
            y_axis.cuts_px[2],
        )
    ):
        raise _error(PARTITION_INVARIANT_FAILED)


def plan_raster_partition(
    exact_geometry_plan: ExactGeometryPlan,
    *,
    physical_format_plan: PhysicalFormatPlan,
    source_extent_px: tuple[int, int],
) -> RasterPartitionPlan:
    """Convert accepted exact-centimetre geometry to a no-render pixel plan."""

    geometry, full_width_cm, full_height_cm = _validated_geometry(
        exact_geometry_plan
    )
    if type(physical_format_plan) is not PhysicalFormatPlan:
        raise _error(GEOMETRY_REDERIVATION_MISMATCH)
    try:
        rederived_geometry = plan_exact_geometry(
            physical_format_plan,
            provenance=EXPECTED_GEOMETRY_PROVENANCE,
        )
    except GeometryAuthorityError:
        raise _error(GEOMETRY_REDERIVATION_MISMATCH) from None
    if geometry != rederived_geometry:
        raise _error(GEOMETRY_REDERIVATION_MISMATCH)

    width_px, height_px = _validated_extent(source_extent_px)
    if (
        Fraction(width_px) * Fraction(full_height_cm)
        != Fraction(height_px) * Fraction(full_width_cm)
    ):
        raise _error(SOURCE_ASPECT_MISMATCH)

    x_axis = _axis_partition(
        axis="X",
        extent_px=width_px,
        full_cm=full_width_cm,
    )
    y_axis = _axis_partition(
        axis="Y",
        extent_px=height_px,
        full_cm=full_height_cm,
    )
    if x_axis.ideal_band_px_each_side != y_axis.ideal_band_px_each_side:
        raise _error(PARTITION_INVARIANT_FAILED)
    rectangles = _rectangles(x_axis, y_axis)

    return RasterPartitionPlan(
        version=RASTER_PARTITION_VERSION,
        status="EXACT_RASTER_PARTITION_PLANNED_NO_RENDER",
        geometry_version=geometry.version,
        geometry_status=geometry.status,
        format_code=geometry.format_code,
        source_partition_mode=geometry.source_partition_mode,
        source_extent_px=(width_px, height_px),
        full_size_cm=(full_width_cm, full_height_cm),
        source_band_cm_each_side=SOURCE_BAND_CM_EACH_SIDE,
        source_physical_aspect_exact=True,
        x_axis=x_axis,
        y_axis=y_axis,
        rectangles=rectangles,
        partition_handoff_validated=True,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )
