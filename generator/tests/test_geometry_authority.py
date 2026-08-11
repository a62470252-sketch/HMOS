from __future__ import annotations

import ast
import copy
import inspect
import json
import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "geometry_authority.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402


def accepted_provenance() -> dict[str, object]:
    return dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE)


def sizes_for(format_code: str) -> tuple[tuple[int, int], ...]:
    if format_code == "VERTICAL":
        return ((10, 20), (20, 30), (30, 40), (35, 44), (40, 50), (50, 60))
    if format_code == "SQUARE":
        return ((10, 10), (20, 20), (30, 30), (35, 35), (40, 40), (50, 50))
    if format_code == "HORIZONTAL":
        return ((20, 10), (30, 20), (40, 30), (44, 35), (50, 40), (60, 50))
    raise AssertionError("unsupported synthetic format")


def physical_plan(format_code: str = "VERTICAL") -> data_authority.PhysicalFormatPlan:
    scene_key, orientation = data_authority.FORMAT_CONTRACT[format_code]
    sizes = sizes_for(format_code)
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
        selected_size_cm=sizes[3],
        release_execution_allowed=False,
    )


def bound_product(format_code: str = "VERTICAL") -> dict[str, object]:
    _, orientation = data_authority.FORMAT_CONTRACT[format_code]
    variants = []
    for index, (width_cm, height_cm) in enumerate(
        sizes_for(format_code),
        start=1,
    ):
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": format_code,
                "seller_article": f"SYNTHETIC-SELLER-{index}",
                "wb_article": None,
                "barcode": None,
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
        )
    selected = variants[3]
    return {
        "artwork_id": "SYNTHETIC-ARTWORK",
        "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
        "binding_verified": True,
        "group_profile_id": "SYNTHETIC-PROFILE",
        "format": format_code,
        "artwork_format": format_code,
        "orientation": orientation,
        "release_execution_allowed": False,
        "size_variants": variants,
        "available_sizes": [item["size"] for item in variants],
        "selected_size": selected["size"],
        "seller_article": selected["seller_article"],
    }


def replace_selected(
    plan: data_authority.PhysicalFormatPlan,
    selected: tuple[object, object],
) -> data_authority.PhysicalFormatPlan:
    sizes = list(plan.sizes_cm)
    sizes[3] = selected
    return replace(plan, sizes_cm=tuple(sizes), selected_size_cm=selected)


def assert_partition(test_case: unittest.TestCase, partition: object) -> None:
    intervals = partition.intervals
    test_case.assertEqual(intervals[0].start, Fraction(0, 1))
    test_case.assertEqual(intervals[-1].end, Fraction(1, 1))
    test_case.assertTrue(all(item.start < item.end for item in intervals))
    test_case.assertEqual(intervals[0].end, intervals[1].start)
    test_case.assertEqual(intervals[1].end, intervals[2].start)
    test_case.assertEqual(
        sum((item.length for item in intervals), Fraction(0, 1)),
        Fraction(1, 1),
    )


def cell_owns_point(cell: object, x: Fraction, y: Fraction) -> bool:
    owns_x = cell.x_start <= x < cell.x_end or (
        cell.x_end_inclusive and x == cell.x_end
    )
    owns_y = cell.y_start <= y < cell.y_end or (
        cell.y_end_inclusive and y == cell.y_end
    )
    return owns_x and owns_y


class ExactGeometryAuthorityTests(unittest.TestCase):
    def test_consumes_real_phase4_plan_without_mutating_bound_product(self) -> None:
        product = bound_product()
        before = copy.deepcopy(product)
        phase4 = data_authority.plan_physical_format(
            product,
            artwork_id="SYNTHETIC-ARTWORK",
        )
        geometry = geometry_authority.plan_exact_geometry(
            phase4,
            provenance=accepted_provenance(),
        )
        self.assertEqual(product, before)
        self.assertEqual(geometry.full_size_cm, (Decimal("35"), Decimal("44")))
        self.assertEqual(geometry.matrix_sha256, phase4.matrix_sha256)

    def test_35_by_44_has_exact_visible_front_and_distinct_axes(self) -> None:
        plan = physical_plan("VERTICAL")
        geometry = geometry_authority.plan_exact_geometry(
            plan,
            provenance=accepted_provenance(),
        )

        self.assertEqual(geometry.full_size_cm, (Decimal("35"), Decimal("44")))
        self.assertEqual(
            geometry.visible_front_size_cm,
            (Decimal("33"), Decimal("42")),
        )
        self.assertEqual(
            geometry.x_source_partition.source_band_fraction_each_side,
            Fraction(1, 35),
        )
        self.assertEqual(
            geometry.y_source_partition.source_band_fraction_each_side,
            Fraction(1, 44),
        )
        self.assertNotEqual(
            geometry.x_source_partition.source_band_fraction_each_side,
            geometry.y_source_partition.source_band_fraction_each_side,
        )
        self.assertEqual(
            tuple(item.region for item in geometry.x_source_partition.intervals),
            ("LEFT_RETURN", "VISIBLE_FRONT", "RIGHT_RETURN"),
        )
        self.assertEqual(
            tuple(item.region for item in geometry.y_source_partition.intervals),
            ("TOP_RETURN", "VISIBLE_FRONT", "BOTTOM_RETURN"),
        )
        assert_partition(self, geometry.x_source_partition)
        assert_partition(self, geometry.y_source_partition)

    def test_exact_3_by_3_cells_own_every_corner_without_overlap(self) -> None:
        geometry = geometry_authority.plan_exact_geometry(
            physical_plan(),
            provenance=accepted_provenance(),
        )
        cells = geometry.source_cells
        self.assertEqual(len(cells), 9)
        self.assertEqual(
            tuple(cell.region_id for cell in cells),
            geometry_authority.SOURCE_CELL_REGION_IDS,
        )
        self.assertEqual(len({cell.region_id for cell in cells}), 9)
        self.assertEqual(
            sum((cell.area for cell in cells), Fraction(0, 1)),
            Fraction(1, 1),
        )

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
                self.assertFalse(overlap_width > 0 and overlap_height > 0)

        expected_corner_owners = {
            (Fraction(0, 1), Fraction(0, 1)): "SOURCE_TOP_LEFT_CORNER",
            (Fraction(1, 1), Fraction(0, 1)): "SOURCE_TOP_RIGHT_CORNER",
            (Fraction(0, 1), Fraction(1, 1)): "SOURCE_BOTTOM_LEFT_CORNER",
            (Fraction(1, 1), Fraction(1, 1)): "SOURCE_BOTTOM_RIGHT_CORNER",
        }
        for point, expected_owner in expected_corner_owners.items():
            with self.subTest(point=point):
                owners = [cell.region_id for cell in cells if cell_owns_point(cell, *point)]
                self.assertEqual(owners, [expected_owner])

        center = cells[4]
        self.assertEqual(center.region_id, "SOURCE_VISIBLE_FRONT")
        self.assertEqual(
            (center.x_start, center.x_end),
            (
                geometry.x_source_partition.intervals[1].start,
                geometry.x_source_partition.intervals[1].end,
            ),
        )
        self.assertEqual(
            (center.y_start, center.y_end),
            (
                geometry.y_source_partition.intervals[1].start,
                geometry.y_source_partition.intervals[1].end,
            ),
        )

    def test_card_canvas_source_band_and_product_depth_have_separate_roles(self) -> None:
        geometry = geometry_authority.plan_exact_geometry(
            physical_plan(),
            provenance=accepted_provenance(),
        )
        self.assertEqual(geometry.card_canvas_px, (1200, 1600))
        self.assertEqual(geometry.card_canvas_aspect, Fraction(3, 4))
        self.assertEqual(geometry.source_band_cm_each_side, Decimal("1"))
        self.assertEqual(geometry.product_depth_cm, Decimal("1"))
        self.assertEqual(
            geometry.source_band_cm_each_side,
            geometry.product_depth_cm,
        )
        self.assertEqual(
            geometry.provenance.status,
            "PINNED_ACCEPTED_SOURCE_INPUTS",
        )
        self.assertEqual(geometry.provenance.version, "1.1")
        self.assertEqual(
            geometry.provenance.product_depth_source,
            "decisions/2026-08-11-product-depth-one-cm-correction.md",
        )
        self.assertNotEqual(
            geometry.provenance.geometry_decision,
            geometry.provenance.product_depth_source,
        )
        self.assertEqual(geometry.version, "1.1")
        self.assertEqual(
            geometry.visible_front_size_cm[0],
            geometry.full_size_cm[0] - geometry.source_band_cm_each_side * 2,
        )
        self.assertNotEqual(
            Fraction(*map(int, geometry.full_size_cm)),
            geometry.card_canvas_aspect,
        )

    def test_vertical_square_and_horizontal_routing_is_preserved(self) -> None:
        selected = {
            "VERTICAL": (Decimal("35"), Decimal("44")),
            "SQUARE": (Decimal("35"), Decimal("35")),
            "HORIZONTAL": (Decimal("44"), Decimal("35")),
        }
        for format_code, expected_size in selected.items():
            with self.subTest(format_code=format_code):
                phase4 = physical_plan(format_code)
                geometry = geometry_authority.plan_exact_geometry(
                    phase4,
                    provenance=accepted_provenance(),
                )
                self.assertEqual(geometry.format_code, format_code)
                self.assertEqual(geometry.scene_key, phase4.scene_key)
                self.assertEqual(geometry.orientation, phase4.orientation)
                self.assertEqual(geometry.full_size_cm, expected_size)
                assert_partition(self, geometry.x_source_partition)
                assert_partition(self, geometry.y_source_partition)
        square = geometry_authority.plan_exact_geometry(
            physical_plan("SQUARE"),
            provenance=accepted_provenance(),
        )
        self.assertEqual(
            square.x_source_partition.source_band_fraction_each_side,
            square.y_source_partition.source_band_fraction_each_side,
        )

    def test_one_canonical_partition_mode_and_no_legacy_aliases(self) -> None:
        self.assertEqual(
            geometry_authority.SUPPORTED_SOURCE_PARTITION_MODES,
            frozenset({"CONTINUOUS_SOURCE_PARTITION_V1"}),
        )
        legacy_modes = (
            "mirror",
            "edge",
            "edge_extend",
            "edge_repeat",
            "repeat",
            "extrapolated",
            "extrapolated_gallery_wrap",
            "flat",
            "flat_color",
            "invented",
            "invented_content",
            "stretch",
            "true_gallery_wrap",
            "source_bleed_gallery_wrap",
            "full_face_source_wrap",
            "CONTINUOUS_IMAGE",
            "CONTINUOUS_SOURCE_IMAGE",
        )
        for mode in legacy_modes:
            with self.subTest(mode=mode):
                provenance = accepted_provenance()
                provenance["source_partition_mode"] = mode
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.plan_exact_geometry(
                        physical_plan(),
                        provenance=provenance,
                    )

    def test_any_placement_or_fraction_override_fails_closed(self) -> None:
        overrides = (
            ("placement_overrides", {}),
            ("source_cells", ()),
            ("wrap_mode", "CONTINUOUS_SOURCE_PARTITION_V1"),
            ("wrap_bleed_fraction", Fraction(1, 35)),
            ("depth_cm", Decimal("1")),
            ("source_image_aspect", Fraction(1, 1)),
        )
        for key, value in overrides:
            with self.subTest(key=key):
                provenance = accepted_provenance()
                provenance[key] = value
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.plan_exact_geometry(
                        physical_plan(),
                        provenance=provenance,
                    )
        with self.assertRaises(TypeError):
            geometry_authority.plan_exact_geometry(
                physical_plan(),
                provenance=accepted_provenance(),
                placement_overrides={},  # type: ignore[call-arg]
            )

    def test_provenance_must_match_every_accepted_fact_and_exact_type(self) -> None:
        for key in tuple(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE):
            with self.subTest(key=key):
                provenance = accepted_provenance()
                provenance.pop(key)
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.plan_exact_geometry(
                        physical_plan(),
                        provenance=provenance,
                    )

        provenance = accepted_provenance()
        provenance["visual_qa_required"] = 1
        with self.assertRaises(geometry_authority.GeometryAuthorityError):
            geometry_authority.plan_exact_geometry(
                physical_plan(),
                provenance=provenance,
            )
        provenance = accepted_provenance()
        provenance["version"] = "1.0"
        with self.assertRaises(geometry_authority.GeometryAuthorityError):
            geometry_authority.plan_exact_geometry(
                physical_plan(),
                provenance=provenance,
            )
        with self.assertRaises(TypeError):
            geometry_authority.EXPECTED_GEOMETRY_PROVENANCE["status"] = "CHANGED"  # type: ignore[index]

    def test_invalid_nonfinite_boolean_and_too_small_dimensions_fail(self) -> None:
        invalid_values = (
            True,
            False,
            0,
            -1,
            2,
            35.0,
            float("nan"),
            float("inf"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Fraction(35, 1),
            "35",
            None,
        )
        for invalid in invalid_values:
            with self.subTest(invalid_type=type(invalid).__name__):
                forged = replace_selected(physical_plan(), (invalid, 44))
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.plan_exact_geometry(
                        forged,
                        provenance=accepted_provenance(),
                    )

    def test_forged_format_routing_and_contracts_fail_closed(self) -> None:
        defects = (
            replace(physical_plan(), format_code="HORIZONTAL"),
            replace(physical_plan(), format_code=["VERTICAL"]),  # type: ignore[arg-type]
            replace(physical_plan(), scene_key="square"),
            replace(physical_plan(), orientation="Landscape"),
            replace(physical_plan(), version="SYNTHETIC"),
            replace(physical_plan(), status="SYNTHETIC"),
            replace(physical_plan(), matrix_sha256="SYNTHETIC"),
            replace(physical_plan(), release_execution_allowed=True),
            replace(physical_plan(), sizes_cm=physical_plan().sizes_cm[:5]),
            replace(
                physical_plan(),
                sizes_cm=physical_plan().sizes_cm[:5]
                + (physical_plan().sizes_cm[0],),
            ),
            replace(physical_plan(), selected_size_cm=(36, 44)),
            replace(
                physical_plan(),
                sizes_cm=((2, 20),) + physical_plan().sizes_cm[1:],
            ),
        )
        for defect in defects:
            with self.subTest(defect=defects.index(defect)):
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.plan_exact_geometry(
                        defect,
                        provenance=accepted_provenance(),
                    )

    def test_plan_is_deeply_immutable_and_keeps_all_execution_locked(self) -> None:
        provenance = accepted_provenance()
        before = copy.deepcopy(provenance)
        geometry = geometry_authority.plan_exact_geometry(
            physical_plan(),
            provenance=provenance,
        )
        self.assertEqual(provenance, before)
        self.assertTrue(geometry.visual_qa_required)
        self.assertFalse(geometry.visual_qa_passed)
        self.assertFalse(geometry.render_execution_allowed)
        self.assertFalse(geometry.release_execution_allowed)
        self.assertEqual(geometry.status, "EXACT_CM_GEOMETRY_PLANNED_NO_RENDER")
        with self.assertRaises(FrozenInstanceError):
            geometry.visual_qa_passed = True  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            geometry.x_source_partition.axis = "Y"  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            geometry.x_source_partition.intervals[0].start = Fraction(1, 2)  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            geometry.source_cells[0].region_id = "FORGED"  # type: ignore[misc]

    def test_canonical_payload_is_deterministic_complete_and_rejects_forgery(self) -> None:
        geometry = geometry_authority.plan_exact_geometry(
            physical_plan(),
            provenance=accepted_provenance(),
        )
        first = geometry_authority.canonical_geometry_payload(geometry)
        second = geometry_authority.canonical_geometry_payload(geometry)
        self.assertEqual(first, second)
        self.assertEqual(first["payload_version"], "1.1")
        self.assertEqual(first["full_size_cm"], ["35", "44"])
        self.assertEqual(first["visible_front_size_cm"], ["33", "42"])
        self.assertEqual(len(first["source_cells"]), 9)
        self.assertEqual(
            json.dumps(first, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
            json.dumps(second, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
        )

        forged_cell = replace(
            geometry.source_cells[0],
            region_id="SOURCE_FORGED_CORNER",
        )
        for forged in (
            replace(geometry, product_depth_cm=Decimal("1.7")),
            replace(geometry, product_depth_cm=Decimal("1.0")),
            replace(geometry, product_depth_cm=Decimal("1.70")),
            replace(geometry, version="1.0"),
            replace(
                geometry,
                provenance=replace(geometry.provenance, version="1.0"),
            ),
            replace(
                geometry,
                full_size_cm=(Decimal("35.0"), Decimal("44")),
            ),
            replace(geometry, card_canvas_aspect=0.75),  # type: ignore[arg-type]
            replace(geometry, visual_qa_passed=True),
            replace(
                geometry,
                source_cells=(forged_cell,) + geometry.source_cells[1:],
            ),
            replace(
                geometry,
                source_cells=(
                    replace(geometry.source_cells[0], x_start=0.0),  # type: ignore[arg-type]
                )
                + geometry.source_cells[1:],
            ),
        ):
            with self.subTest(status=forged.status):
                with self.assertRaises(geometry_authority.GeometryAuthorityError):
                    geometry_authority.canonical_geometry_payload(forged)

    def test_public_transport_validator_rejects_comparable_forgery(self) -> None:
        class AlwaysEqual:
            def __eq__(self, other: object) -> bool:
                return True

        geometry = geometry_authority.plan_exact_geometry(
            physical_plan(),
            provenance=accepted_provenance(),
        )
        forged = replace(geometry, artwork_id=AlwaysEqual())  # type: ignore[arg-type]
        self.assertEqual(geometry, forged)
        with self.assertRaises(geometry_authority.GeometryAuthorityError) as caught:
            geometry_authority.validate_exact_geometry_plan(forged)
        self.assertEqual(
            str(caught.exception),
            "exact geometry plan is missing or invalid",
        )

    def test_errors_are_fixed_and_do_not_echo_input_values(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-GEOMETRY-SENTINEL"
        provenance = accepted_provenance()
        provenance["source_partition_mode"] = sentinel
        with self.assertRaises(geometry_authority.GeometryAuthorityError) as caught:
            geometry_authority.plan_exact_geometry(
                physical_plan(),
                provenance=provenance,
            )
        self.assertEqual(
            str(caught.exception),
            "geometry provenance is missing or invalid",
        )
        self.assertNotIn(sentinel, str(caught.exception))

        forged = replace(physical_plan(), artwork_id=sentinel, group_profile_id="")
        with self.assertRaises(geometry_authority.GeometryAuthorityError) as caught:
            geometry_authority.plan_exact_geometry(
                forged,
                provenance=accepted_provenance(),
            )
        self.assertNotIn(sentinel, str(caught.exception))

    def test_module_has_no_image_path_environment_or_io_surface(self) -> None:
        signature = inspect.signature(geometry_authority.plan_exact_geometry)
        self.assertEqual(
            tuple(signature.parameters),
            ("physical_format_plan", "provenance"),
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
                {"cv2", "numpy", "PIL", "os", "pathlib", "io", "subprocess"}
            )
        )
        for forbidden in (
            "open(",
            "Path(",
            "getenv(",
            "environ",
            "source_image_width",
            "source_image_height",
            "source_image_aspect",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
