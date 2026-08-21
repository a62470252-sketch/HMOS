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
        "_slide_consumes_artwork_pixels": lambda slide: (
            type(slide) is not dict
            or type(slide.get("id")) is not str
            or slide["id"] not in {"06", "07", "08", "11"}
        ),
        "_slide_source_dependency_kind": lambda slide: (
            "EXACT_SIZE_GEOMETRY_EVIDENCE"
            if type(slide) is dict
            and type(slide.get("id")) is str
            and slide["id"] == "06"
            else "SOURCE_INDEPENDENT"
            if type(slide) is dict
            and type(slide.get("id")) is str
            and slide["id"] in {"07", "08", "11"}
            else "SHARED_ARTWORK_PIXELS"
        ),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["_fast_slide_fingerprint"]


def load_source_channel_helpers():
    nodes = [
        function_node("_slide_source_dependency_kind"),
        function_node("_slide_consumes_artwork_pixels"),
        function_node("_slide_artwork_accent"),
    ]
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    namespace = {
        "np": type("NumpyTypingStub", (), {"ndarray": object}),
        "NON_ARTWORK_PIXEL_SLIDE_IDS": frozenset({"06", "07", "08", "11"}),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return (
        namespace["_slide_source_dependency_kind"],
        namespace["_slide_consumes_artwork_pixels"],
        namespace["_slide_artwork_accent"],
    )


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
        "RUNTIME_ROOT": RUNTIME / ".runtime",
        "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": ARTWORK_ID,
        "copy": copy,
        "data_authority": data_authority,
        "geometry_authority": geometry_authority,
        "raster_geometry": raster_geometry,
        "runtime_config": runtime_config,
        "size_slide_geometry": size_slide_geometry,
        "hero": hero_probe,
        "_validate_runtime_size_slide_handoff": lambda *args: (),
        "_validate_runtime_generator_source_integration": lambda *args, **kwargs: object(),
        "expand_project_for_product": lambda project, _product: project,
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

    def test_exact_no_render_process_branch_returns_before_source_or_output(self) -> None:
        physical, geometry, product = plans(3)
        hero_probe = HeroProbe()
        process_artwork = load_process_artwork(hero_probe)
        logical_project: dict[str, object] = {}
        policy = {f"OUT-{index:02d}": f"{index:064x}" for index in range(16)}
        result = process_artwork(
            Path(f"{ARTWORK_ID}.png"),
            RUNTIME / ".runtime",
            Path("references"),
            logical_project,
            {},
            set(policy),
            False,
            product,
            physical,
            geometry,
            six_size_plan(physical),
            policy,
            {},
            {},
            "preview",
            False,
            False,
            source_integration_plan=object(),
            source_integration_logical_project=logical_project,
            source_integration_validation_only=True,
        )
        self.assertEqual(result, 0)
        self.assertFalse(hero_probe.called)
        with self.assertRaises(runtime_config.ConfigurationError) as invalid:
            process_artwork(
                Path(f"{ARTWORK_ID}.png"),
                Path("wrong-output-root"),
                Path("references"),
                logical_project,
                {},
                set(policy),
                False,
                product,
                physical,
                geometry,
                six_size_plan(physical),
                policy,
                {},
                {},
                "preview",
                False,
                False,
                source_integration_plan=object(),
                source_integration_logical_project=logical_project,
                source_integration_validation_only=True,
            )
        self.assertEqual(
            str(invalid.exception),
            "process source integration validation request is invalid",
        )
        self.assertFalse(hero_probe.called)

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

    def test_non_pixel_fingerprints_do_not_inherit_artwork_bytes_or_name(self) -> None:
        fingerprint = load_fast_fingerprint()
        _, geometry, product = plans(3)
        common = {
            "product": product,
            "exact_geometry_plan": geometry,
            "slide_geometry_policy_fingerprint": "b" * 64,
            "hmos_check": {},
            "project": {
                "production_size": [1086, 1448],
                "mobile_export": {"widths": [320, 375, 430]},
            },
            "run_meta": {},
            "references": Path("synthetic-references"),
            "cache": {},
        }
        for slide_id, renderer in (
            ("06", "sizes_hmos"),
            ("07", "verified_fact_guard"),
            ("08", "verified_fact_guard"),
            ("11", "support_hmos"),
        ):
            with self.subTest(slide_id=slide_id):
                first = fingerprint(
                    art_path=Path("SYNTHETIC-A.png"),
                    slide={"id": slide_id, "renderer": renderer},
                    artwork_sha256="a" * 64,
                    **common,
                )
                changed_artwork = fingerprint(
                    art_path=Path("SYNTHETIC-B.png"),
                    slide={"id": slide_id, "renderer": renderer},
                    artwork_sha256=None,
                    **common,
                )
                self.assertEqual(first, changed_artwork)

        shared_first = fingerprint(
            art_path=Path("SYNTHETIC-A.png"),
            slide={"id": "05", "renderer": "artwork_crops"},
            artwork_sha256="a" * 64,
            **common,
        )
        shared_changed = fingerprint(
            art_path=Path("SYNTHETIC-B.png"),
            slide={"id": "05", "renderer": "artwork_crops"},
            artwork_sha256="b" * 64,
            **common,
        )
        self.assertNotEqual(shared_first, shared_changed)
        with self.assertRaises(runtime_config.ConfigurationError):
            fingerprint(
                art_path=Path("SYNTHETIC-A.png"),
                slide={"id": "05", "renderer": "artwork_crops"},
                artwork_sha256=None,
                **common,
            )

    def test_artwork_accent_is_confined_to_pixel_renderers(self) -> None:
        dependency_kind, consumes_pixels, select_accent = load_source_channel_helpers()
        first = object()
        second = object()
        for slide_id, renderer in (
            ("06", "sizes_hmos"),
            ("07", "verified_fact_guard"),
            ("08", "verified_fact_guard"),
            ("11", "support_hmos"),
        ):
            with self.subTest(slide_id=slide_id):
                slide = {"id": slide_id, "renderer": renderer}
                expected_kind = (
                    "EXACT_SIZE_GEOMETRY_EVIDENCE"
                    if slide_id == "06"
                    else "SOURCE_INDEPENDENT"
                )
                self.assertEqual(dependency_kind(slide), expected_kind)
                self.assertFalse(consumes_pixels(slide))
                self.assertIsNone(select_accent(slide, first))
                self.assertIsNone(select_accent(slide, second))
        for slide_id, renderer in (
            ("01", "hero_uv"),
            ("04", "artwork_quads"),
            ("05", "artwork_crops"),
            ("09", "artwork_crops"),
            ("10", "artwork_crops"),
        ):
            with self.subTest(slide_id=slide_id):
                slide = {"id": slide_id, "renderer": renderer}
                self.assertEqual(
                    dependency_kind(slide),
                    "SHARED_ARTWORK_PIXELS",
                )
                self.assertTrue(consumes_pixels(slide))
                self.assertIs(select_accent(slide, first), first)
        for hostile_id in ("6", "7", "8", 6, None, object()):
            with self.subTest(hostile_id=repr(hostile_id)):
                slide = {"id": hostile_id, "renderer": "sizes_hmos"}
                self.assertEqual(
                    dependency_kind(slide),
                    "SHARED_ARTWORK_PIXELS",
                )
                self.assertTrue(consumes_pixels(slide))
                self.assertIs(select_accent(slide, first), first)

    def test_full_post_render_chain_uses_only_the_slide_scoped_accent(self) -> None:
        node = function_node("process_artwork")
        calls = {
            call.func.id: call
            for call in ast.walk(node)
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
        }
        glass = calls["adapt_glass_card_contrast"]
        self.assertIsInstance(glass.args[2], ast.Name)
        self.assertEqual(glass.args[2].id, "slide_accent_rgb")
        for name in (
            "apply_desktop_semantic_text_layers",
            "create_mobile_exports",
        ):
            keyword = next(
                item for item in calls[name].keywords if item.arg == "accent_rgb"
            )
            self.assertIsInstance(keyword.value, ast.Name)
            self.assertEqual(keyword.value.id, "slide_accent_rgb")

        glass_source = ast.get_source_segment(
            PROJECT_GENERATOR.read_text(encoding="utf-8-sig"),
            function_node("adapt_glass_card_contrast"),
        )
        self.assertIn(
            "accent_luma = 0.50 if accent_rgb is None",
            glass_source or "",
        )

    def test_process_and_fast_cache_artwork_access_are_lazy_by_source_channel(self) -> None:
        process_node = function_node("process_artwork")
        parents: dict[ast.AST, ast.AST] = {}
        for parent in ast.walk(process_node):
            for child in ast.iter_child_nodes(parent):
                parents[child] = parent

        def guarded_by_consumes_artwork_pixels(node: ast.AST) -> bool:
            current = parents.get(node)
            while current is not None:
                if isinstance(current, ast.If):
                    names = {
                        item.id
                        for item in ast.walk(current.test)
                        if isinstance(item, ast.Name)
                    }
                    if "consumes_artwork_pixels" in names:
                        return True
                current = parents.get(current)
            return False

        required_calls = {
            "load_rgb": False,
            "analyze_artwork_composition": False,
            "plan_raster_partition": False,
            "extract_artwork_accent": False,
        }
        for call in (item for item in ast.walk(process_node) if isinstance(item, ast.Call)):
            name = (
                call.func.id
                if isinstance(call.func, ast.Name)
                else call.func.attr
                if isinstance(call.func, ast.Attribute)
                else ""
            )
            if name == "load_rgb" and not (
                call.args
                and isinstance(call.args[0], ast.Name)
                and call.args[0].id == "art_path"
            ):
                continue
            if name in required_calls:
                required_calls[name] = True
                self.assertTrue(
                    guarded_by_consumes_artwork_pixels(call),
                    name,
                )
        self.assertTrue(all(required_calls.values()), required_calls)

        main_source = ast.get_source_segment(
            PROJECT_GENERATOR.read_text(encoding="utf-8-sig"),
            function_node("main"),
        ) or ""
        self.assertIn(
            "if _slide_consumes_artwork_pixels(slide) and artwork_sha256 is None:",
            main_source,
        )
        self.assertIn(
            "artwork_sha256 = _cached_dependency_sha256(art_path, fast_cache)",
            main_source,
        )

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
