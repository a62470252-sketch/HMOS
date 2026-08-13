from __future__ import annotations

import ast
import copy
import json
import re
import sys
import unittest
from dataclasses import replace
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
PROJECT_BASE = RUNTIME / "project.base.json"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402
import runtime_config  # noqa: E402
import size_slide_geometry  # noqa: E402
import slide_geometry_policy  # noqa: E402


ARTWORK_ID = "SYNTHETIC-ARTWORK"
SIZES = ((10, 20), (20, 30), (30, 40), (35, 44), (40, 50), (50, 60))


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def physical_plan() -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id=ARTWORK_ID,
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=SIZES,
        selected_size_cm=(35, 44),
        release_execution_allowed=False,
    )


def geometry_set() -> size_slide_geometry.SizeSlideGeometrySet:
    return size_slide_geometry.plan_size_slide_geometry_set(
        physical_plan(),
        provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
    )


def expanded_project() -> dict[str, object]:
    slides: list[dict[str, object]] = []
    for width_cm, height_cm in SIZES:
        slides.append(
            {
                "id": "06",
                "render_id": f"06-{width_cm}x{height_cm}",
                "name": "Size",
                "renderer": "sizes_hmos",
                "geometry_class": "EXACT_SKU_GEOMETRY",
                "_format_key": "vertical",
                "enabled": True,
                "current_size_variant": {
                    "size": f"{width_cm}\u00d7{height_cm}",
                    "source_size": f"{width_cm}\u0445{height_cm}",
                    "width_cm": width_cm,
                    "height_cm": height_cm,
                    "format": "VERTICAL",
                    "seller_article": f"SYNTHETIC-SELLER-{width_cm}-{height_cm}",
                    "wb_article": None,
                    "barcode": None,
                    "verified": True,
                    "source": data_authority.BOUND_VARIANT_SOURCE,
                    "release_allowed": False,
                },
            }
        )
    return {"slides": slides}


def expected_variants(project: dict[str, object]) -> list[dict[str, object]]:
    return [
        copy.deepcopy(slide["current_size_variant"])
        for slide in project["slides"]
        if slide.get("id") == "06"
    ]


def function_nodes(*names: str) -> list[ast.FunctionDef]:
    tree = ast.parse(PROJECT_GENERATOR.read_text(encoding="utf-8-sig"))
    wanted = set(names)
    nodes = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in wanted
    ]
    if {node.name for node in nodes} != wanted:
        raise AssertionError("generator size handoff helpers are incomplete")
    return nodes


def load_helpers():
    nodes = function_nodes(
        "_prevalidate_expanded_size_slide_geometry",
        "_validate_runtime_size_slide_handoff",
    )
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    namespace = {
        "data_authority": data_authority,
        "geometry_authority": geometry_authority,
        "runtime_config": runtime_config,
        "size_slide_geometry": size_slide_geometry,
        "slide_geometry_policy": slide_geometry_policy,
        "_slide_output_id": lambda slide: str(
            slide.get("render_id") or slide.get("id")
        ),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return (
        namespace["_prevalidate_expanded_size_slide_geometry"],
        namespace["_validate_runtime_size_slide_handoff"],
    )


def load_expand_project_for_product():
    nodes = function_nodes(
        "_size_from_registry",
        "_size_slug",
        "expand_project_for_product",
    )
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    namespace = {"copy": copy, "re": re}
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["expand_project_for_product"]


class SizeSlideHandoffTests(unittest.TestCase):
    def test_active_expander_ids_match_the_exact_six_size_boundary(self) -> None:
        expand = load_expand_project_for_product()
        variants = [slide["current_size_variant"] for slide in expanded_project()["slides"]]
        logical_project = {
            "slides": [
                {
                    "id": "06",
                    "name": "Sizes",
                    "renderer": "sizes_hmos",
                    "geometry_class": "EXACT_SKU_GEOMETRY",
                    "_format_key": "vertical",
                    "enabled": True,
                }
            ]
        }
        original = copy.deepcopy(logical_project)
        expanded = expand(logical_project, {"size_variants": variants})
        bindings = size_slide_geometry.bind_expanded_size_slides(
            expanded,
            geometry_set(),
            expected_variants=variants,
        )
        self.assertEqual(
            tuple(binding.output_id for binding in bindings),
            tuple(f"06-{width_cm}x{height_cm}" for width_cm, height_cm in SIZES),
        )
        self.assertEqual(logical_project, original)

    def test_six_effective_slides_get_six_distinct_policy_fingerprints(self) -> None:
        prevalidate, _ = load_helpers()
        project = expanded_project()
        fingerprints, bindings = prevalidate(
            project,
            geometry_set(),
            expected_variants(project),
        )
        self.assertEqual(set(fingerprints), {
            f"06-{width_cm}x{height_cm}" for width_cm, height_cm in SIZES
        })
        self.assertEqual(len(set(fingerprints.values())), 6)
        self.assertEqual(tuple(binding.size_cm for binding in bindings), SIZES)
        self.assertEqual(
            tuple(binding.exact_geometry_plan.full_size_cm for binding in bindings),
            tuple(
                (
                    geometry_authority.Decimal(width_cm),
                    geometry_authority.Decimal(height_cm),
                )
                for width_cm, height_cm in SIZES
            ),
        )

    def test_runtime_rebuild_matches_only_the_exact_prevalidated_set(self) -> None:
        prevalidate, validate_runtime = load_helpers()
        project = expanded_project()
        planned = geometry_set()
        variants = expected_variants(project)
        fingerprints, expected_bindings = prevalidate(project, planned, variants)
        expected = {
            **{
                slide_id: "a" * 64
                for slide_id in slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS
            },
            **fingerprints,
        }
        actual = validate_runtime(
            project,
            physical_plan(),
            planned,
            expected,
            variants,
        )
        self.assertEqual(actual, expected_bindings)

        changed = dict(expected)
        changed["06-35x44"] = "0" * 64
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime six-size slide policy diverges from prevalidation$",
        ):
            validate_runtime(project, physical_plan(), planned, changed, variants)

        forged_value = dict(expected)
        forged_value["06-35x44"] = AlwaysEqual()
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime six-size slide policy diverges from prevalidation$",
        ):
            validate_runtime(
                project,
                physical_plan(),
                planned,
                forged_value,
                variants,
            )

        missing_shared = dict(expected)
        missing_shared.pop("08")
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime six-size slide policy diverges from prevalidation$",
        ):
            validate_runtime(
                project,
                physical_plan(),
                planned,
                missing_shared,
                variants,
            )

        extra = dict(expected)
        extra["SYNTHETIC-EXTRA"] = "a" * 64
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime six-size slide policy diverges from prevalidation$",
        ):
            validate_runtime(
                project,
                physical_plan(),
                planned,
                extra,
                variants,
            )

    def test_runtime_rejects_transport_spoof_and_selected_plan_mismatch(self) -> None:
        prevalidate, validate_runtime = load_helpers()
        project = expanded_project()
        planned = geometry_set()
        variants = expected_variants(project)
        fingerprints, _ = prevalidate(project, planned, variants)
        expected = {
            **{
                slide_id: "a" * 64
                for slide_id in slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS
            },
            **fingerprints,
        }
        forged = replace(planned, plan_digest="0" * 64)
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime six-size geometry failed strict validation$",
        ):
            validate_runtime(
                project,
                physical_plan(),
                forged,
                expected,
                variants,
            )

        other_source = replace(physical_plan(), selected_size_cm=(30, 40))
        other_set = size_slide_geometry.plan_size_slide_geometry_set(
            other_source,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
        with self.assertRaisesRegex(
            runtime_config.ConfigurationError,
            "^runtime product facts diverge from the six-size geometry plan$",
        ):
            validate_runtime(
                project,
                physical_plan(),
                other_set,
                expected,
                variants,
            )

    def test_expanded_handoff_sanitizes_variant_values(self) -> None:
        prevalidate, _ = load_helpers()
        project = expanded_project()
        sentinel = "SYNTHETIC-SENSITIVE-SIZE-VALUE"
        project["slides"][0]["render_id"] = sentinel
        with self.assertRaises(runtime_config.ConfigurationError) as caught:
            prevalidate(project, geometry_set(), expected_variants(project))
        self.assertEqual(
            str(caught.exception),
            "six-size slide geometry handoff failed validation",
        )
        self.assertNotIn(sentinel, str(caught.exception))

    def test_base_declares_only_logical_slide_06_as_exact(self) -> None:
        project = json.loads(PROJECT_BASE.read_text(encoding="utf-8"))
        by_id = {slide["id"]: slide for slide in project["slides"]}
        self.assertEqual(
            by_id["06"].get("geometry_class"),
            slide_geometry_policy.EXACT_SKU_GEOMETRY,
        )
        for slide_id in slide_geometry_policy.ACCEPTED_SHARED_SLIDE_IDS:
            self.assertNotEqual(
                by_id[slide_id].get("geometry_class"),
                slide_geometry_policy.EXACT_SKU_GEOMETRY,
            )

    def test_main_builds_and_validates_six_plans_before_first_output_mkdir(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        main_node = function_nodes("main")[0]
        main = ast.get_source_segment(source, main_node)
        self.assertIsNotNone(main)
        assert main is not None
        planned = main.index("plan_size_slide_geometry_set")
        expanded = main.index("expand_project_for_product", planned)
        validated = main.index("_prevalidate_expanded_size_slide_geometry", expanded)
        first_output_mkdir = main.index("output_root.mkdir")
        self.assertLess(planned, expanded)
        self.assertLess(expanded, validated)
        self.assertLess(validated, first_output_mkdir)

    def test_process_revalidates_size_handoff_before_lock_image_and_output(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        node = function_nodes("process_artwork")[0]
        text = ast.get_source_segment(source, node)
        self.assertIsNotNone(text)
        assert text is not None
        validate_index = text.index("_validate_runtime_size_slide_handoff")
        lock_index = text.index("enforce_stabilization_execution_lock")
        image_index = text.index("hero.load_rgb")
        mkdir_index = text.index("art_output.mkdir")
        self.assertLess(validate_index, lock_index)
        self.assertLess(lock_index, image_index)
        self.assertLess(image_index, mkdir_index)
        argument_names = [argument.arg for argument in node.args.args]
        self.assertIn("size_geometry_set", argument_names)
        self.assertIn("slide_geometry_policy_fingerprints", argument_names)

    def test_size_renderer_validates_binding_before_image_mutation(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        node = function_nodes("render_sizes_hmos")[0]
        text = ast.get_source_segment(source, node)
        self.assertIsNotNone(text)
        assert text is not None
        self.assertLess(
            text.index("validate_expanded_size_slide_binding"),
            text.index("Image.fromarray"),
        )
        self.assertIn("size_geometry_binding", text)
        self.assertIn("size_geometry_set", text)

    def test_fast_cache_and_worker_receive_size_specific_geometry(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        main = source[source.index("def main(") :]
        worker_node = function_nodes("_fast_render_worker")[0]
        worker = ast.get_source_segment(source, worker_node)
        self.assertIsNotNone(worker)
        assert worker is not None
        for required in (
            "size_slide_bindings_by_artwork",
            "fingerprint_geometry_plan",
            "size_binding.exact_geometry_plan",
            ".get(output_id)",
            '"size_geometry_set"',
            '"slide_geometry_policy_fingerprints"',
        ):
            self.assertIn(required, main)
        self.assertIn('job["size_geometry_set"]', worker)
        self.assertIn('job["slide_geometry_policy_fingerprints"]', worker)

    def test_new_contract_remains_no_render_no_release_and_no_io(self) -> None:
        planned = geometry_set()
        self.assertFalse(planned.render_execution_allowed)
        self.assertFalse(planned.release_execution_allowed)
        tree = ast.parse(
            (RUNTIME / "size_slide_geometry.py").read_text(encoding="utf-8")
        )
        calls = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(
            calls.isdisjoint(
                {"mkdir", "open", "read_bytes", "write_bytes", "write_text", "unlink"}
            )
        )


if __name__ == "__main__":
    unittest.main()
