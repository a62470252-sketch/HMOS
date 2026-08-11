from __future__ import annotations

import ast
import copy
import json
import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "size_slide_geometry.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402
import size_slide_geometry as subject  # noqa: E402


SIZES = ((10, 20), (20, 30), (30, 40), (35, 44), (40, 50), (50, 60))


def physical_plan(
    *,
    selected: tuple[int, int] = (35, 44),
) -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id="SYNTHETIC-ARTWORK",
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=SIZES,
        selected_size_cm=selected,
        release_execution_allowed=False,
    )


def plan_set() -> subject.SizeSlideGeometrySet:
    return subject.plan_size_slide_geometry_set(
        physical_plan(),
        provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
    )


def variant(
    size: tuple[int, int],
    *,
    seller_article: object = "SYNTHETIC-SELLER",
    wb_article: object = None,
    barcode: object = None,
) -> dict[str, object]:
    width_cm, height_cm = size
    return {
        "size": f"{width_cm}\u00d7{height_cm}",
        "source_size": f"{width_cm}\u0445{height_cm}",
        "width_cm": width_cm,
        "height_cm": height_cm,
        "format": "VERTICAL",
        "seller_article": seller_article,
        "wb_article": wb_article,
        "barcode": barcode,
        "verified": True,
        "source": data_authority.BOUND_VARIANT_SOURCE,
        "release_allowed": False,
    }


def expected_variants() -> list[dict[str, object]]:
    return [
        variant(size, seller_article=f"SYNTHETIC-SELLER-{index}")
        for index, size in enumerate(SIZES, start=1)
    ]


def expanded_project() -> dict[str, object]:
    slides: list[dict[str, object]] = [
        {
            "id": slide_id,
            "name": "SYNTHETIC",
            "renderer": "static",
            "enabled": True,
        }
        for slide_id in ("01", "02", "03", "04", "05")
    ]
    slides.extend(
        {
            "id": "06",
            "render_id": f"06-{width_cm}x{height_cm}",
            "name": "Size",
            "renderer": "sizes_hmos",
            "geometry_class": "EXACT_SKU_GEOMETRY",
            "current_size_variant": copy.deepcopy(bound_variant),
            "enabled": True,
        }
        for size, bound_variant in zip(SIZES, expected_variants())
        for width_cm, height_cm in (size,)
    )
    slides.extend(
        {
            "id": slide_id,
            "name": "SYNTHETIC",
            "renderer": "static",
            "enabled": True,
        }
        for slide_id in ("07", "08", "09", "10", "11")
    )
    return {"slides": slides}


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


class SizeSlideGeometryTests(unittest.TestCase):
    def test_plans_six_independent_sizes_without_render_permission(self) -> None:
        planned = plan_set()
        self.assertIs(subject.validate_size_slide_geometry_set(planned), planned)
        self.assertEqual(tuple(entry.size_cm for entry in planned.entries), SIZES)
        self.assertEqual(
            tuple(
                entry.physical_format_plan.selected_size_cm
                for entry in planned.entries
            ),
            SIZES,
        )
        self.assertEqual(
            tuple(entry.exact_geometry_plan.full_size_cm for entry in planned.entries),
            tuple(tuple(map(geometry_authority.Decimal, size)) for size in SIZES),
        )
        self.assertEqual(len({entry.exact_geometry_digest for entry in planned.entries}), 6)
        self.assertFalse(planned.render_execution_allowed)
        self.assertFalse(planned.release_execution_allowed)
        self.assertTrue(
            all(not entry.render_execution_allowed for entry in planned.entries)
        )

    def test_each_visible_front_uses_its_own_exact_centimetres(self) -> None:
        for entry in plan_set().entries:
            width_cm, height_cm = entry.size_cm
            self.assertEqual(
                entry.exact_geometry_plan.visible_front_size_cm,
                (
                    geometry_authority.Decimal(width_cm - 2),
                    geometry_authority.Decimal(height_cm - 2),
                ),
            )

    def test_physical_selector_does_not_parse_strings(self) -> None:
        selected = subject.physical_format_plan_for_size(
            physical_plan(),
            size_cm=(30, 40),
        )
        self.assertEqual(selected.selected_size_cm, (30, 40))
        for invalid in ("30×40", [30, 40], (30.0, 40), (30, 41), True):
            with self.subTest(invalid=type(invalid).__name__):
                with self.assertRaisesRegex(
                    subject.SizeSlideGeometryError,
                    f"^{subject.ERROR_ENTRY_INVALID}$",
                ):
                    subject.physical_format_plan_for_size(
                        physical_plan(),
                        size_cm=invalid,  # type: ignore[arg-type]
                    )

    def test_payload_and_digest_are_deterministic(self) -> None:
        first = plan_set()
        second = plan_set()
        self.assertEqual(first, second)
        self.assertEqual(first.plan_digest, second.plan_digest)
        payload = subject.canonical_size_slide_geometry_payload(first)
        self.assertEqual(payload["plan_digest"], first.plan_digest)
        json.dumps(payload, ensure_ascii=False, allow_nan=False, sort_keys=True)

    def test_plans_are_deeply_frozen(self) -> None:
        planned = plan_set()
        with self.assertRaises(FrozenInstanceError):
            planned.plan_digest = "0" * 64  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            planned.entries[0].size_cm = (30, 40)  # type: ignore[misc]

    def test_wrong_provenance_fails_with_fixed_code(self) -> None:
        provenance = dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE)
        provenance["source_band_cm_each_side"] = "SYNTHETIC-SENTINEL"
        with self.assertRaises(subject.SizeSlideGeometryError) as caught:
            subject.plan_size_slide_geometry_set(
                physical_plan(),
                provenance=provenance,
            )
        self.assertEqual(caught.exception.code, subject.ERROR_ENTRY_INVALID)
        self.assertNotIn("SYNTHETIC-SENTINEL", str(caught.exception))

    def test_invalid_source_plan_fails_before_entry_planning(self) -> None:
        forged = replace(physical_plan(), scene_key="square")
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_PHYSICAL_PLAN_INVALID}$",
        ):
            subject.plan_size_slide_geometry_set(
                forged,
                provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
            )

    def test_strict_validation_rejects_forged_comparable_fields(self) -> None:
        planned = plan_set()
        forged_physical = replace(
            planned.entries[0].physical_format_plan,
            scene_key=AlwaysEqual(),  # type: ignore[arg-type]
        )
        forged_entry = replace(planned.entries[0], physical_format_plan=forged_physical)
        forged = replace(planned, entries=(forged_entry, *planned.entries[1:]))
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_ENTRY_INVALID}$",
        ):
            subject.validate_size_slide_geometry_set(forged)

        forged_geometry = replace(
            planned.entries[0].exact_geometry_plan,
            scene_key=AlwaysEqual(),  # type: ignore[arg-type]
        )
        forged_entry = replace(planned.entries[0], exact_geometry_plan=forged_geometry)
        forged = replace(planned, entries=(forged_entry, *planned.entries[1:]))
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_ENTRY_INVALID}$",
        ):
            subject.validate_size_slide_geometry_set(forged)

    def test_digest_tampering_fails_closed(self) -> None:
        planned = plan_set()
        for forged in (
            replace(planned, plan_digest="0" * 64),
            replace(
                planned,
                entries=(
                    replace(planned.entries[0], exact_geometry_digest="0" * 64),
                    *planned.entries[1:],
                ),
            ),
        ):
            with self.subTest(field=forged.plan_digest):
                with self.assertRaises(subject.SizeSlideGeometryError):
                    subject.validate_size_slide_geometry_set(forged)

    def test_binds_exactly_six_expanded_size_slides(self) -> None:
        bindings = subject.bind_expanded_size_slides(
            expanded_project(),
            plan_set(),
            expected_variants=expected_variants(),
        )
        self.assertEqual(len(bindings), 6)
        self.assertEqual(tuple(binding.size_cm for binding in bindings), SIZES)
        self.assertEqual(
            tuple(binding.output_id for binding in bindings),
            tuple(f"06-{width}x{height}" for width, height in SIZES),
        )
        for binding in bindings:
            self.assertEqual(
                binding.physical_format_plan.selected_size_cm,
                binding.size_cm,
            )
            self.assertEqual(
                binding.exact_geometry_plan.full_size_cm,
                tuple(map(geometry_authority.Decimal, binding.size_cm)),
            )
            self.assertFalse(binding.render_execution_allowed)

    def test_binding_does_not_mutate_project_or_geometry_set(self) -> None:
        project = expanded_project()
        before_project = copy.deepcopy(project)
        planned = plan_set()
        before_plan = copy.deepcopy(planned)
        subject.bind_expanded_size_slides(
            project,
            planned,
            expected_variants=expected_variants(),
        )
        self.assertEqual(project, before_project)
        self.assertEqual(planned, before_plan)

    def test_each_expanded_size_must_be_present_once(self) -> None:
        project = expanded_project()
        size_positions = [
            index
            for index, slide in enumerate(project["slides"])
            if slide.get("id") == "06"
        ]
        variants = (
            project["slides"][: size_positions[0]] + project["slides"][size_positions[0] + 1 :],
            project["slides"] + [copy.deepcopy(project["slides"][size_positions[0]])],
        )
        for slides in variants:
            with self.subTest(count=len(slides)):
                with self.assertRaisesRegex(
                    subject.SizeSlideGeometryError,
                    f"^{subject.ERROR_EXPANDED_SET_INVALID}$",
                ):
                    subject.bind_expanded_size_slides(
                        {"slides": slides},
                        plan_set(),
                        expected_variants=expected_variants(),
                    )

    def test_expanded_variant_identity_is_exact(self) -> None:
        mutations = (
            ("render_id", "06-30X40"),
            ("geometry_class", "GEOMETRY_NEUTRAL"),
            ("renderer", "static"),
            ("enabled", False),
        )
        for key, value in mutations:
            project = expanded_project()
            slide = next(item for item in project["slides"] if item.get("id") == "06")
            slide[key] = value
            with self.subTest(key=key):
                with self.assertRaises(subject.SizeSlideGeometryError):
                    subject.bind_expanded_size_slides(
                        project,
                        plan_set(),
                        expected_variants=expected_variants(),
                    )

    def test_variant_physical_fields_are_exact(self) -> None:
        mutations = (
            ("size", "10x20"),
            ("source_size", "10x20"),
            ("width_cm", True),
            ("height_cm", 21),
            ("format", "SQUARE"),
            ("verified", 1),
            ("source", "SYNTHETIC"),
            ("release_allowed", True),
            ("seller_article", " "),
            ("seller_article", "SYNTHETIC-OTHER-IDENTITY"),
        )
        for key, value in mutations:
            project = expanded_project()
            slide = next(item for item in project["slides"] if item.get("id") == "06")
            slide["current_size_variant"][key] = value
            with self.subTest(key=key):
                with self.assertRaises(subject.SizeSlideGeometryError):
                    subject.bind_expanded_size_slides(
                        project,
                        plan_set(),
                        expected_variants=expected_variants(),
                    )

    def test_expected_product_variants_are_an_exact_authority_boundary(self) -> None:
        project = expanded_project()
        expected = expected_variants()
        expected[0]["seller_article"] = "SYNTHETIC-CHANGED-IDENTITY"
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_VARIANT_INVALID}$",
        ):
            subject.bind_expanded_size_slides(
                project,
                plan_set(),
                expected_variants=expected,
            )

        duplicate = expected_variants()
        duplicate[1]["seller_article"] = duplicate[0]["seller_article"]
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_VARIANT_INVALID}$",
        ):
            subject.bind_expanded_size_slides(
                expanded_project(),
                plan_set(),
                expected_variants=duplicate,
            )

    def test_expected_variant_identity_preserves_x_cyrillic_x_and_spaces(self) -> None:
        project = expanded_project()
        expected = expected_variants()
        exact_identity = "  SYNTHETIC-х-x-×  "
        project["slides"][5]["current_size_variant"]["seller_article"] = exact_identity
        expected[0]["seller_article"] = exact_identity
        bindings = subject.bind_expanded_size_slides(
            project,
            plan_set(),
            expected_variants=expected,
        )
        self.assertEqual(len(bindings), 6)
        expected[0]["seller_article"] = exact_identity.strip()
        with self.assertRaises(subject.SizeSlideGeometryError):
            subject.bind_expanded_size_slides(
                project,
                plan_set(),
                expected_variants=expected,
            )

    def test_wb_pair_can_be_both_missing_but_not_partial(self) -> None:
        self.assertEqual(
            len(
                subject.bind_expanded_size_slides(
                    expanded_project(),
                    plan_set(),
                    expected_variants=expected_variants(),
                )
            ),
            6,
        )
        for key, value in (("wb_article", "SYNTHETIC-WB"), ("barcode", "123")):
            project = expanded_project()
            slide = next(item for item in project["slides"] if item.get("id") == "06")
            slide["current_size_variant"][key] = value
            with self.subTest(key=key):
                with self.assertRaisesRegex(
                    subject.SizeSlideGeometryError,
                    f"^{subject.ERROR_VARIANT_INVALID}$",
                ):
                    subject.bind_expanded_size_slides(
                        project,
                        plan_set(),
                        expected_variants=expected_variants(),
                    )

    def test_output_lookup_is_exact_and_requires_validated_tuple(self) -> None:
        geometry_set = plan_set()
        bindings = subject.bind_expanded_size_slides(
            expanded_project(),
            geometry_set,
            expected_variants=expected_variants(),
        )
        selected = subject.binding_for_output(
            bindings,
            output_id="06-35x44",
            geometry_set=geometry_set,
        )
        self.assertEqual(selected.size_cm, (35, 44))
        for invalid_bindings, output_id in (
            (list(bindings), "06-35x44"),
            ((AlwaysEqual(),), "06-35x44"),
            (bindings, "06-35X44"),
            (bindings, AlwaysEqual()),
        ):
            with self.subTest(output_type=type(output_id).__name__):
                with self.assertRaisesRegex(
                    subject.SizeSlideGeometryError,
                    f"^{subject.ERROR_HANDOFF_MISMATCH}$",
                ):
                    subject.binding_for_output(
                        invalid_bindings,  # type: ignore[arg-type]
                        output_id=output_id,
                        geometry_set=geometry_set,
                    )

    def test_point_of_use_binding_rejects_forged_nested_plans(self) -> None:
        geometry_set = plan_set()
        bindings = subject.bind_expanded_size_slides(
            expanded_project(),
            geometry_set,
            expected_variants=expected_variants(),
        )
        forged = replace(
            bindings[0],
            physical_format_plan=replace(
                bindings[0].physical_format_plan,
                scene_key=AlwaysEqual(),  # type: ignore[arg-type]
            ),
        )
        with self.assertRaisesRegex(
            subject.SizeSlideGeometryError,
            f"^{subject.ERROR_HANDOFF_MISMATCH}$",
        ):
            subject.validate_expanded_size_slide_binding(forged, geometry_set)

    def test_module_has_no_io_image_environment_or_render_dependency(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        imported_roots: set[str] = set()
        calls: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots.add(node.module.split(".", 1)[0])
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    calls.add(node.func.attr)
        self.assertTrue(
            imported_roots.isdisjoint(
                {"cv2", "numpy", "PIL", "os", "pathlib", "subprocess", "hero"}
            )
        )
        self.assertTrue(
            calls.isdisjoint(
                {
                    "open",
                    "mkdir",
                    "write_bytes",
                    "write_text",
                    "unlink",
                    "render",
                }
            )
        )


if __name__ == "__main__":
    unittest.main()
