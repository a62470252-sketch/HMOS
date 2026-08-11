from __future__ import annotations

import ast
import copy
import hashlib
import json
import pickle
import sys
import tempfile
import unittest
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402
import raster_geometry  # noqa: E402
import runtime_config  # noqa: E402
import size_slide_geometry  # noqa: E402
import slide_geometry_policy  # noqa: E402


ARTWORK_ID = "SYNTHETIC-ARTWORK"
SIZES = ((10, 20), (20, 30), (30, 40), (35, 44), (40, 50), (50, 60))


def bound_product(selected_index: int = 3) -> dict[str, object]:
    variants = []
    for index, (width_cm, height_cm) in enumerate(SIZES, start=1):
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": "VERTICAL",
                "seller_article": f"SYNTHETIC-SELLER-{index}",
                "wb_article": None,
                "barcode": None,
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
        )
    selected = variants[selected_index]
    return {
        "artwork_id": ARTWORK_ID,
        "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
        "binding_verified": True,
        "group_profile_id": "SYNTHETIC-PROFILE",
        "format": "VERTICAL",
        "artwork_format": "VERTICAL",
        "orientation": "Portrait",
        "release_execution_allowed": False,
        "size_variants": variants,
        "available_sizes": [item["size"] for item in variants],
        "selected_size": selected["size"],
        "seller_article": selected["seller_article"],
    }


def plans(selected_index: int = 3) -> tuple[object, object, dict[str, object]]:
    product = bound_product(selected_index)
    physical = data_authority.plan_physical_format(product, artwork_id=ARTWORK_ID)
    geometry = geometry_authority.plan_exact_geometry(
        physical,
        provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
    )
    return physical, geometry, product


def six_size_plan(
    physical: data_authority.PhysicalFormatPlan,
) -> size_slide_geometry.SizeSlideGeometrySet:
    return size_slide_geometry.plan_size_slide_geometry_set(
        physical,
        provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
    )


def function_node(name: str) -> ast.FunctionDef:
    source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
    return next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )


def load_fast_fingerprint():
    node = function_node("_fast_slide_fingerprint")
    module = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    namespace = {
        "Path": Path,
        "copy": copy,
        "hashlib": hashlib,
        "json": json,
        "geometry_authority": geometry_authority,
        "raster_geometry": raster_geometry,
        "runtime_config": runtime_config,
        "slide_geometry_policy": slide_geometry_policy,
        "RENDER_VERSION": "SYNTHETIC-RENDER-VERSION",
        "SIZE_RENDER_VERSION": "SYNTHETIC-SIZE-VERSION",
        "_fast_slide_dependencies": lambda slide, references: [],
        "_cached_dependency_sha256": lambda path, cache: "SYNTHETIC-HASH",
        "_slide_output_id": lambda slide: str(slide["id"]),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["_fast_slide_fingerprint"]


class HeroProbe:
    def __init__(self) -> None:
        self.called = False

    def load_rgb(self, path: Path) -> object:
        self.called = True
        raise RuntimeError("SYNTHETIC-HERO-CALLED-AFTER-GEOMETRY")


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def load_process_artwork(hero_probe: HeroProbe):
    node = function_node("process_artwork")
    module = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    namespace = {
        "Path": Path,
        "copy": copy,
        "data_authority": data_authority,
        "geometry_authority": geometry_authority,
        "raster_geometry": raster_geometry,
        "runtime_config": runtime_config,
        "size_slide_geometry": size_slide_geometry,
        "hero": hero_probe,
        "_validate_runtime_size_slide_handoff": lambda *args: (),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["process_artwork"]


class GeometryHandoffTests(unittest.TestCase):
    def test_comparable_forged_physical_plan_is_blocked_before_image_or_output(self) -> None:
        from dataclasses import replace

        physical, geometry, product = plans(3)
        forged = replace(physical, scene_key=AlwaysEqual())  # type: ignore[arg-type]
        self.assertEqual(physical, forged)
        hero_probe = HeroProbe()
        process_artwork = load_process_artwork(hero_probe)

        with tempfile.TemporaryDirectory() as raw:
            output_root = Path(raw) / "output-not-created"
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                process_artwork(
                    Path(f"{ARTWORK_ID}.png"),
                    output_root,
                    Path(raw) / "references",
                    {},
                    {},
                    None,
                    False,
                    product,
                    forged,
                    geometry,
                    six_size_plan(physical),
                    {},
                    {},
                    {},
                    "preview",
                    False,
                    False,
                )
            self.assertEqual(
                str(caught.exception),
                "prevalidated physical-format plan failed strict validation",
            )
            self.assertFalse(hero_probe.called)
            self.assertFalse(output_root.exists())

    def test_comparable_forged_plan_is_blocked_before_image_or_output(self) -> None:
        from dataclasses import replace

        physical, geometry, product = plans(3)
        forged = replace(geometry, artwork_id=AlwaysEqual())  # type: ignore[arg-type]
        self.assertEqual(geometry, forged)
        hero_probe = HeroProbe()
        process_artwork = load_process_artwork(hero_probe)

        with tempfile.TemporaryDirectory() as raw:
            output_root = Path(raw) / "output-not-created"
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                process_artwork(
                    Path(f"{ARTWORK_ID}.png"),
                    output_root,
                    Path(raw) / "references",
                    {},
                    {},
                    None,
                    False,
                    product,
                    physical,
                    forged,
                    six_size_plan(physical),
                    {},
                    {},
                    {},
                    "preview",
                    False,
                    False,
                )
            self.assertEqual(
                str(caught.exception),
                "prevalidated exact geometry plan failed strict validation",
            )
            self.assertFalse(hero_probe.called)
            self.assertFalse(output_root.exists())

    def test_process_rederives_and_compares_geometry_before_image_or_output(self) -> None:
        physical, geometry, product = plans(3)
        _, different_geometry, _ = plans(2)
        hero_probe = HeroProbe()
        process_artwork = load_process_artwork(hero_probe)

        with tempfile.TemporaryDirectory() as raw:
            output_root = Path(raw) / "output-not-created"
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                process_artwork(
                    Path(f"{ARTWORK_ID}.png"),
                    output_root,
                    Path(raw) / "references",
                    {},
                    {},
                    None,
                    False,
                    product,
                    physical,
                    different_geometry,
                    six_size_plan(physical),
                    {},
                    {},
                    {},
                    "preview",
                    False,
                    False,
                )
            self.assertEqual(
                str(caught.exception),
                "runtime product facts diverge from the prevalidated exact geometry plan",
            )
            self.assertFalse(hero_probe.called)
            self.assertFalse(output_root.exists())

            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                process_artwork(
                    Path(f"{ARTWORK_ID}.png"),
                    output_root,
                    Path(raw) / "references",
                    {},
                    {},
                    None,
                    False,
                    product,
                    physical,
                    geometry,
                    six_size_plan(physical),
                    {},
                    {},
                    {},
                    "preview",
                    False,
                    False,
                )
            self.assertIn("generator execution is blocked", str(caught.exception))
            self.assertFalse(hero_probe.called)
            self.assertFalse(output_root.exists())

    def test_fast_fingerprint_is_geometry_and_selected_size_sensitive_for_all_slides(self) -> None:
        fingerprint = load_fast_fingerprint()
        _, geometry_35_by_44, product_35_by_44 = plans(3)
        _, geometry_30_by_40, product_30_by_40 = plans(2)
        common = {
            "art_path": Path(f"{ARTWORK_ID}.png"),
            "hmos_check": {},
            "project": {
                "production_size": [1200, 1600],
                "mobile_export": {"widths": [320, 430]},
            },
            "run_meta": {
                "project_config_sha256": "SYNTHETIC-PROJECT-HASH",
                "visual_config_sha256": "SYNTHETIC-VISUAL-HASH",
            },
            "references": Path("synthetic-references"),
            "cache": {},
            "artwork_sha256": "a" * 64,
            "slide_geometry_policy_fingerprint": "b" * 64,
        }
        for renderer in ("hero_uv", "sizes_hmos"):
            with self.subTest(renderer=renderer):
                slide = {"id": "01", "renderer": renderer}
                first = fingerprint(
                    slide=slide,
                    product=product_35_by_44,
                    exact_geometry_plan=geometry_35_by_44,
                    **common,
                )
                repeated = fingerprint(
                    slide=slide,
                    product=copy.deepcopy(product_35_by_44),
                    exact_geometry_plan=geometry_35_by_44,
                    **common,
                )
                changed_geometry = fingerprint(
                    slide=slide,
                    product=product_30_by_40,
                    exact_geometry_plan=geometry_30_by_40,
                    **common,
                )
                changed_selected_product = copy.deepcopy(product_35_by_44)
                changed_selected_product["selected_size"] = "SYNTHETIC-CHANGED"
                changed_selected = fingerprint(
                    slide=slide,
                    product=changed_selected_product,
                    exact_geometry_plan=geometry_35_by_44,
                    **common,
                )
                changed_policy = fingerprint(
                    slide=slide,
                    product=product_35_by_44,
                    exact_geometry_plan=geometry_35_by_44,
                    **{
                        **common,
                        "slide_geometry_policy_fingerprint": "c" * 64,
                    },
                )
                self.assertEqual(first, repeated)
                self.assertNotEqual(first, changed_geometry)
                self.assertNotEqual(first, changed_selected)
                self.assertNotEqual(first, changed_policy)

    def test_fast_fingerprint_rejects_untrusted_policy_digest_before_io(self) -> None:
        fingerprint = load_fast_fingerprint()
        _, geometry, product = plans(3)
        sentinel = "SYNTHETIC-SENSITIVE-POLICY-SENTINEL"
        with self.assertRaises(runtime_config.ConfigurationError) as caught:
            fingerprint(
                art_path=Path(f"{ARTWORK_ID}.png"),
                slide={"id": "01", "renderer": "hero_uv"},
                product=product,
                exact_geometry_plan=geometry,
                slide_geometry_policy_fingerprint=sentinel,
                hmos_check={},
                project={},
                run_meta={},
                references=Path("synthetic-references"),
                cache={},
                artwork_sha256="a" * 64,
            )
        self.assertEqual(
            str(caught.exception),
            "slide geometry policy fingerprint failed validation",
        )
        self.assertNotIn(sentinel, str(caught.exception))

    def test_execution_and_geometry_release_locks_remain_false(self) -> None:
        _, geometry, _ = plans()
        worker_copy = pickle.loads(pickle.dumps(geometry))
        self.assertEqual(worker_copy, geometry)
        self.assertIsNot(worker_copy, geometry)
        self.assertTrue(geometry.visual_qa_required)
        self.assertFalse(geometry.visual_qa_passed)
        self.assertFalse(geometry.render_execution_allowed)
        self.assertFalse(geometry.release_execution_allowed)
        runtime_config.enforce_stabilization_execution_lock(
            validate_config_only=True
        )
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.enforce_stabilization_execution_lock(
                validate_config_only=False
            )


if __name__ == "__main__":
    unittest.main()
