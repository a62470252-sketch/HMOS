from __future__ import annotations

import ast
import copy
import inspect
import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


RUNTIME_DIR = Path(__file__).resolve().parents[1] / "runtime"
if str(RUNTIME_DIR) not in sys.path:
    sys.path.insert(0, str(RUNTIME_DIR))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402
import raster_geometry  # noqa: E402


MODULE_PATH = RUNTIME_DIR / "raster_geometry.py"


def accepted_provenance() -> dict[str, object]:
    return dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE)


def size_set(
    format_code: str,
    selected_size_cm: tuple[int, int],
) -> tuple[tuple[int, int], ...]:
    if format_code == "VERTICAL":
        candidates = ((11, 13), (17, 19), (23, 29), selected_size_cm, (41, 47), (53, 59))
    elif format_code == "SQUARE":
        candidates = ((7, 7), (11, 11), (19, 19), selected_size_cm, (47, 47), (59, 59))
    elif format_code == "HORIZONTAL":
        candidates = ((13, 11), (19, 17), (29, 23), selected_size_cm, (47, 41), (59, 53))
    else:
        raise AssertionError("unsupported synthetic format")
    if len(set(candidates)) != 6:
        raise AssertionError("synthetic sizes must be unique")
    return tuple(sorted(candidates))


def physical_plan(
    format_code: str = "VERTICAL",
    selected_size_cm: tuple[int, int] = (35, 44),
) -> data_authority.PhysicalFormatPlan:
    scene_key, orientation = data_authority.FORMAT_CONTRACT[format_code]
    sizes = size_set(format_code, selected_size_cm)
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id="SYNTHETIC-ARTWORK",
        group_profile_id="SYNTHETIC-PROFILE",
        format_code=format_code,
        scene_key=scene_key,
        orientation=orientation,
        sizes_cm=sizes,
        selected_size_cm=selected_size_cm,
        release_execution_allowed=False,
    )


def exact_geometry(
    format_code: str = "VERTICAL",
    selected_size_cm: tuple[int, int] = (35, 44),
) -> geometry_authority.ExactGeometryPlan:
    return geometry_authority.plan_exact_geometry(
        physical_plan(format_code, selected_size_cm),
        provenance=accepted_provenance(),
    )


def raster_plan(
    format_code: str = "VERTICAL",
    selected_size_cm: tuple[int, int] = (35, 44),
    *,
    source_extent_px: object = (350, 440),
) -> raster_geometry.RasterPartitionPlan:
    return raster_geometry.plan_raster_partition(
        exact_geometry(format_code, selected_size_cm),
        physical_format_plan=physical_plan(format_code, selected_size_cm),
        source_extent_px=source_extent_px,  # type: ignore[arg-type]
    )


def assert_fixed_error(
    test_case: unittest.TestCase,
    expected_code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(raster_geometry.RasterGeometryError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(str(caught.exception), expected_code)


def owns(rectangle: object, x: int, y: int) -> bool:
    return (
        rectangle.x_start_px <= x < rectangle.x_end_px
        and rectangle.y_start_px <= y < rectangle.y_end_px
    )


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


class RasterGeometryTests(unittest.TestCase):
    def test_35_by_44_exact_partition_has_distinct_axis_cuts(self) -> None:
        plan = raster_plan(
            source_extent_px=(350, 440),
        )

        self.assertEqual(plan.source_extent_px, (350, 440))
        self.assertEqual(plan.full_size_cm, (35, 44))
        self.assertEqual(plan.x_axis.ideal_band_px_each_side, Fraction(10, 1))
        self.assertEqual(plan.y_axis.ideal_band_px_each_side, Fraction(10, 1))
        self.assertEqual(plan.x_axis.band_px_each_side, 10)
        self.assertEqual(plan.y_axis.band_px_each_side, 10)
        self.assertEqual(plan.x_axis.rounding_error_px_each_side, Fraction(0, 1))
        self.assertEqual(plan.y_axis.rounding_error_px_each_side, Fraction(0, 1))
        self.assertEqual(plan.x_axis.cuts_px, (0, 10, 340, 350))
        self.assertEqual(plan.y_axis.cuts_px, (0, 10, 430, 440))
        self.assertNotEqual(plan.x_axis.cuts_px, plan.y_axis.cuts_px)
        self.assertEqual(len(plan.rectangles), 9)

    def test_vertical_square_horizontal_and_signed_rounding_error(self) -> None:
        cases = (
            (
                "VERTICAL",
                (34, 44),
                (357, 462),
                Fraction(21, 2),
                11,
                Fraction(1, 2),
            ),
            (
                "SQUARE",
                (36, 36),
                (369, 369),
                Fraction(41, 4),
                10,
                Fraction(-1, 4),
            ),
            (
                "HORIZONTAL",
                (44, 34),
                (462, 357),
                Fraction(21, 2),
                11,
                Fraction(1, 2),
            ),
        )
        for (
            format_code,
            physical_size,
            source_extent,
            expected_ideal,
            expected_band,
            expected_error,
        ) in cases:
            with self.subTest(format_code=format_code):
                plan = raster_plan(
                    format_code,
                    physical_size,
                    source_extent_px=source_extent,
                )
                self.assertEqual(plan.format_code, format_code)
                self.assertTrue(plan.source_physical_aspect_exact)
                for axis in (plan.x_axis, plan.y_axis):
                    self.assertEqual(
                        axis.ideal_band_px_each_side,
                        expected_ideal,
                    )
                    self.assertEqual(axis.band_px_each_side, expected_band)
                    self.assertEqual(
                        axis.rounding_error_px_each_side,
                        expected_error,
                    )

    def test_round_half_up_is_exact_and_symmetric_on_each_axis(self) -> None:
        plan = raster_plan(
            "VERTICAL",
            (34, 44),
            source_extent_px=(357, 462),
        )
        self.assertEqual(plan.x_axis.ideal_band_px_each_side, Fraction(21, 2))
        self.assertEqual(plan.x_axis.band_px_each_side, 11)
        self.assertEqual(plan.x_axis.cuts_px, (0, 11, 346, 357))
        self.assertEqual(plan.y_axis.cuts_px, (0, 11, 451, 462))
        self.assertEqual(plan.x_axis.intervals_px[0], (0, 11))
        self.assertEqual(plan.x_axis.intervals_px[-1], (346, 357))
        self.assertEqual(plan.y_axis.intervals_px[0], (0, 11))
        self.assertEqual(plan.y_axis.intervals_px[-1], (451, 462))

    def test_half_open_rectangles_cover_every_pixel_without_overlap(self) -> None:
        plan = raster_plan(
            "VERTICAL",
            (34, 44),
            source_extent_px=(357, 462),
        )
        rectangles = plan.rectangles
        self.assertEqual(
            tuple(item.region_id for item in rectangles),
            geometry_authority.SOURCE_CELL_REGION_IDS,
        )
        self.assertEqual(
            sum(item.area_px for item in rectangles),
            357 * 462,
        )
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
                self.assertFalse(overlap_width > 0 and overlap_height > 0)

        expected_corner_owners = {
            (0, 0): "SOURCE_TOP_LEFT_CORNER",
            (356, 0): "SOURCE_TOP_RIGHT_CORNER",
            (0, 461): "SOURCE_BOTTOM_LEFT_CORNER",
            (356, 461): "SOURCE_BOTTOM_RIGHT_CORNER",
        }
        for point, expected_region in expected_corner_owners.items():
            with self.subTest(point=point):
                owners = [
                    item.region_id for item in rectangles if owns(item, *point)
                ]
                self.assertEqual(owners, [expected_region])

        for row_index in range(3):
            row = rectangles[row_index * 3 : (row_index + 1) * 3]
            self.assertEqual(
                tuple((item.x_start_px, item.x_end_px) for item in row),
                plan.x_axis.intervals_px,
            )
        for column_index in range(3):
            column = rectangles[column_index::3]
            self.assertEqual(
                tuple((item.y_start_px, item.y_end_px) for item in column),
                plan.y_axis.intervals_px,
            )

    def test_center_rectangle_is_exact_visible_front_pixel_region(self) -> None:
        plan = raster_plan(
            source_extent_px=(350, 440),
        )
        center = plan.rectangles[4]
        self.assertEqual(center.region_id, "SOURCE_VISIBLE_FRONT")
        self.assertEqual(
            (
                center.x_start_px,
                center.y_start_px,
                center.x_end_px,
                center.y_end_px,
            ),
            (10, 10, 340, 430),
        )
        self.assertEqual((center.width_px, center.height_px), (330, 420))
        self.assertEqual(center.area_px, 330 * 420)

    def test_source_extent_must_match_exact_physical_aspect(self) -> None:
        for source_extent in ((350, 441), (1200, 1600)):
            with self.subTest(source_extent=source_extent):
                assert_fixed_error(
                    self,
                    raster_geometry.SOURCE_ASPECT_MISMATCH,
                    lambda source_extent=source_extent: raster_plan(
                        source_extent_px=source_extent,
                    ),
                )

    def test_extent_dimensions_are_positive_exact_integers_not_booleans(self) -> None:
        invalid_extents = (
            True,
            (True, 440),
            (350, False),
            (0, 440),
            (350, 0),
            (-350, 440),
            (350.0, 440),
            (350, 440.0),
            [350, 440],
            (350,),
            (350, 440, 1),
            "350x440",
            None,
        )
        for value in invalid_extents:
            with self.subTest(value_type=type(value).__name__):
                assert_fixed_error(
                    self,
                    raster_geometry.INVALID_SOURCE_EXTENT,
                    lambda value=value: raster_plan(
                        source_extent_px=value,
                    ),
                )

    def test_too_small_exact_aspect_extents_fail_without_clamping(self) -> None:
        cases = (
            ("SQUARE", (100, 100), (1, 1)),
            ("SQUARE", (4, 4), (2, 2)),
        )
        for format_code, physical_size, source_extent in cases:
            with self.subTest(physical_size=physical_size):
                assert_fixed_error(
                    self,
                    raster_geometry.UNREPRESENTABLE_PARTITION,
                    lambda format_code=format_code, physical_size=physical_size, source_extent=source_extent: raster_plan(
                        format_code,
                        physical_size,
                        source_extent_px=source_extent,
                    ),
                )

    def test_forged_geometry_contract_provenance_partitions_and_cells_fail(self) -> None:
        geometry = exact_geometry()
        forged_provenance = replace(geometry.provenance, status="FORGED")
        forged_x = replace(
            geometry.x_source_partition,
            source_band_fraction_each_side=Fraction(1, 44),
        )
        forged_cell = replace(
            geometry.source_cells[0],
            x_end=Fraction(1, 2),
        )
        forged_interval = replace(
            geometry.x_source_partition.intervals[0],
            start=False,
        )
        forged_interval_axis = replace(
            geometry.x_source_partition,
            intervals=(forged_interval,)
            + geometry.x_source_partition.intervals[1:],
        )
        defects = (
            object(),
            replace(geometry, version=AlwaysEqual()),  # type: ignore[arg-type]
            replace(
                geometry,
                provenance=replace(
                    geometry.provenance,
                    version=AlwaysEqual(),  # type: ignore[arg-type]
                ),
            ),
            replace(geometry, format_code=[]),  # type: ignore[arg-type]
            replace(geometry, status="FORGED"),
            replace(geometry, render_execution_allowed=True),
            replace(geometry, release_execution_allowed=True),
            replace(geometry, provenance=forged_provenance),
            replace(geometry, x_source_partition=forged_x),
            replace(geometry, x_source_partition=forged_interval_axis),
            replace(
                geometry,
                source_cells=(forged_cell,) + geometry.source_cells[1:],
            ),
            replace(geometry, product_depth_cm=Decimal("1.7")),
            replace(geometry, source_band_cm_each_side=True),  # type: ignore[arg-type]
            replace(geometry, card_canvas_px=(1600, 1200)),
        )
        for index, defect in enumerate(defects):
            with self.subTest(defect=index):
                assert_fixed_error(
                    self,
                    raster_geometry.INVALID_GEOMETRY_PLAN,
                    lambda defect=defect: raster_geometry.plan_raster_partition(
                        defect,  # type: ignore[arg-type]
                        physical_format_plan=physical_plan(),
                        source_extent_px=(350, 440),
                    ),
                )

    def test_phase4_plan_rederivation_blocks_foreign_or_mismatched_geometry(self) -> None:
        accepted_physical = physical_plan()
        accepted_geometry = exact_geometry()
        cases = (
            (
                exact_geometry("VERTICAL", (34, 44)),
                accepted_physical,
                (357, 462),
            ),
            (
                accepted_geometry,
                replace(accepted_physical, artwork_id="SYNTHETIC-OTHER"),
                (350, 440),
            ),
            (
                accepted_geometry,
                replace(accepted_physical, release_execution_allowed=True),
                (350, 440),
            ),
            (accepted_geometry, object(), (350, 440)),
        )
        for index, (geometry, physical, source_extent) in enumerate(cases):
            with self.subTest(case=index):
                assert_fixed_error(
                    self,
                    raster_geometry.GEOMETRY_REDERIVATION_MISMATCH,
                    lambda geometry=geometry, physical=physical, source_extent=source_extent: raster_geometry.plan_raster_partition(
                        geometry,
                        physical_format_plan=physical,  # type: ignore[arg-type]
                        source_extent_px=source_extent,
                    ),
                )

    def test_plan_is_deeply_immutable_and_input_is_unchanged(self) -> None:
        geometry = exact_geometry()
        physical = physical_plan()
        before = copy.deepcopy(geometry)
        physical_before = copy.deepcopy(physical)
        plan = raster_geometry.plan_raster_partition(
            geometry,
            physical_format_plan=physical,
            source_extent_px=(350, 440),
        )
        self.assertEqual(geometry, before)
        self.assertEqual(physical, physical_before)
        self.assertEqual(plan.status, "EXACT_RASTER_PARTITION_PLANNED_NO_RENDER")
        self.assertEqual(plan.version, raster_geometry.RASTER_PARTITION_VERSION)
        self.assertTrue(plan.partition_handoff_validated)
        self.assertFalse(plan.render_execution_allowed)
        self.assertFalse(plan.release_execution_allowed)
        with self.assertRaises(FrozenInstanceError):
            plan.render_execution_allowed = True  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            plan.x_axis.band_px_each_side = 12  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            plan.rectangles[0].x_end_px = 99  # type: ignore[misc]

    def test_errors_are_code_only_and_never_echo_identity_values(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-IDENTITY-SENTINEL"
        geometry = replace(exact_geometry(), artwork_id=sentinel, status=sentinel)
        with self.assertRaises(raster_geometry.RasterGeometryError) as caught:
            raster_geometry.plan_raster_partition(
                geometry,
                physical_format_plan=physical_plan(),
                source_extent_px=(350, 440),
            )
        self.assertEqual(
            str(caught.exception),
            raster_geometry.INVALID_GEOMETRY_PLAN,
        )
        self.assertNotIn(sentinel, str(caught.exception))
        for code in (
            raster_geometry.INVALID_GEOMETRY_PLAN,
            raster_geometry.INVALID_SOURCE_EXTENT,
            raster_geometry.SOURCE_ASPECT_MISMATCH,
            raster_geometry.UNREPRESENTABLE_PARTITION,
            raster_geometry.PARTITION_INVARIANT_FAILED,
            raster_geometry.GEOMETRY_REDERIVATION_MISMATCH,
        ):
            self.assertRegex(code, r"^RG\d{3}_[A-Z_]+$")

    def test_api_is_pure_no_render_and_has_no_identity_output_fields(self) -> None:
        signature = inspect.signature(raster_geometry.plan_raster_partition)
        self.assertEqual(
            tuple(signature.parameters),
            (
                "exact_geometry_plan",
                "physical_format_plan",
                "source_extent_px",
            ),
        )
        for parameter_name in ("physical_format_plan", "source_extent_px"):
            self.assertEqual(
                signature.parameters[parameter_name].kind,
                inspect.Parameter.KEYWORD_ONLY,
            )
        plan_fields = set(raster_geometry.RasterPartitionPlan.__dataclass_fields__)
        self.assertTrue(
            plan_fields.isdisjoint(
                {
                    "artwork_id",
                    "group_profile_id",
                    "matrix_sha256",
                    "seller_article",
                    "wb_article",
                    "barcode",
                    "product_depth_cm",
                }
            )
        )

        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertTrue(
            imported.isdisjoint(
                {
                    "cv2",
                    "numpy",
                    "PIL",
                    "os",
                    "pathlib",
                    "io",
                    "subprocess",
                    "logging",
                }
            )
        )
        for forbidden in (
            "open(",
            "Path(",
            "getenv(",
            "environ",
            "print(",
            "max(1",
            "cv2",
            "PIL",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

        crop_math = inspect.getsource(raster_geometry._axis_partition) + inspect.getsource(
            raster_geometry._rectangles
        )
        self.assertNotIn("depth", crop_math.lower())


if __name__ == "__main__":
    unittest.main()
