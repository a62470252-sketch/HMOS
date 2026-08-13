from __future__ import annotations

import ast
import copy
import inspect
import re
import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "data_authority.py"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402


ARTWORK_ID = "SYNTHETIC-ARTWORK"
PROFILE_ID = "SYNTHETIC-PROFILE"


def dimensions_for(format_code: str) -> list[tuple[int, int]]:
    if format_code == "VERTICAL":
        return [(10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70)]
    if format_code == "SQUARE":
        return [(10, 10), (20, 20), (30, 30), (40, 40), (50, 50), (60, 60)]
    if format_code == "HORIZONTAL":
        return [(20, 10), (30, 20), (40, 30), (50, 40), (60, 50), (70, 60)]
    raise AssertionError("unsupported synthetic format")


def valid_product(format_code: str = "VERTICAL") -> dict:
    _, orientation = data_authority.FORMAT_CONTRACT[format_code]
    variants = []
    for index, (width_cm, height_cm) in enumerate(dimensions_for(format_code), start=1):
        seller_article = f" SYNTHETIC-SELLER-{index}-{width_cm}\u0445{height_cm} "
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": format_code,
                "seller_article": seller_article,
                "wb_article": f"SYNTHETIC-WB-{index}" if index == 1 else None,
                "barcode": f"SYNTHETIC-BARCODE-{index}" if index == 1 else None,
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
        )
    selected = variants[2]
    return {
        "artwork_id": ARTWORK_ID,
        "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
        "binding_verified": True,
        "group_profile_id": PROFILE_ID,
        "format": format_code,
        "artwork_format": format_code,
        "orientation": orientation,
        "release_execution_allowed": False,
        "size_variants": variants,
        "available_sizes": [item["size"] for item in variants],
        "selected_size": selected["size"],
        "seller_article": selected["seller_article"],
    }


def assert_blocked(test_case: unittest.TestCase, product: dict) -> None:
    with test_case.assertRaises(data_authority.DataAuthorityError):
        data_authority.plan_physical_format(product, artwork_id=ARTWORK_ID)


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def load_product_builder():
    source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
    required = {
        "_verified_value",
        "_clean_registry_label",
        "_exact_registry_claims",
        "_exact_registry_package_contents",
        "_exact_registry_verified",
        "_registry_identity",
        "_same_registry_identity",
        "_bound_variant_sku_bindings",
        "_exact_shared_package_contents",
        "_size_from_registry",
        "_first_registry_value",
        "_size_sort_key",
        "_normalize_size_variant",
        "_merge_size_variants",
        "registry_overlay_for_product",
        "product_for_artwork",
    }
    functions = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in required
    ]
    if {node.name for node in functions} != required:
        raise AssertionError("required product builder helpers are unavailable")
    module = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    namespace = {
        "copy": copy,
        "data_authority": data_authority,
        "re": re,
        "unicodedata": __import__("unicodedata"),
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["product_for_artwork"]


class PhysicalFormatAuthorityTests(unittest.TestCase):
    def test_transported_plan_requires_exact_storage_types(self) -> None:
        plan = data_authority.plan_physical_format(
            valid_product(),
            artwork_id=ARTWORK_ID,
        )
        self.assertIs(data_authority.validate_physical_format_plan(plan), plan)
        for field in ("version", "scene_key", "artwork_id"):
            with self.subTest(field=field):
                forged = replace(plan, **{field: AlwaysEqual()})
                self.assertEqual(plan, forged)
                with self.assertRaises(data_authority.DataAuthorityError):
                    data_authority.validate_physical_format_plan(forged)

    def test_all_three_exact_formats_produce_frozen_no_release_plans(self) -> None:
        for format_code, (scene_key, orientation) in data_authority.FORMAT_CONTRACT.items():
            with self.subTest(format_code=format_code):
                product = valid_product(format_code)
                before = copy.deepcopy(product)
                plan = data_authority.plan_physical_format(
                    product,
                    artwork_id=ARTWORK_ID,
                )
                self.assertEqual(product, before)
                self.assertEqual(plan.format_code, format_code)
                self.assertEqual(plan.scene_key, scene_key)
                self.assertEqual(plan.orientation, orientation)
                self.assertEqual(len(plan.sizes_cm), 6)
                self.assertFalse(plan.release_execution_allowed)
                with self.assertRaises(FrozenInstanceError):
                    plan.scene_key = "synthetic-change"  # type: ignore[misc]

    def test_empty_example_catalog_remains_valid(self) -> None:
        catalog = {
            "default": {"available_sizes": [], "size_variants": []},
            "artworks": {},
        }
        self.assertIs(data_authority.validate_product_catalog(catalog), catalog)

    def test_nonempty_catalog_requires_the_complete_binding(self) -> None:
        product = valid_product()
        catalog = {"default": {}, "artworks": {ARTWORK_ID: product}}
        self.assertIs(data_authority.validate_product_catalog(catalog), catalog)
        incomplete = {"default": {}, "artworks": {ARTWORK_ID: {"artwork_id": ARTWORK_ID}}}
        with self.assertRaises(data_authority.DataAuthorityError):
            data_authority.validate_product_catalog(incomplete)

    def test_product_builder_preserves_bound_source_before_runtime(self) -> None:
        product = valid_product()
        catalog = {
            "default": {},
            "artworks": {ARTWORK_ID: product},
        }
        registry = {
            "Products": [],
            "Product Passports": [],
            "SKUs": [],
            "_size_adapter": {
                "status": "DISABLED_CURRENT_AUTHORITY",
                "sources": [],
                "artworks": {},
                "conflicts": [],
                "global_errors": [],
            },
        }
        built = load_product_builder()(catalog, ARTWORK_ID, registry)
        plan = data_authority.plan_physical_format(built, artwork_id=ARTWORK_ID)
        self.assertEqual(plan.format_code, "VERTICAL")
        self.assertTrue(
            all(
                item["source"] == data_authority.BOUND_VARIANT_SOURCE
                for item in built["size_variants"]
            )
        )

    def test_nonempty_legacy_size_adapter_is_blocked_without_merging(self) -> None:
        catalog = {
            "default": {},
            "artworks": {ARTWORK_ID: valid_product()},
        }
        registry = {
            "Products": [],
            "Product Passports": [],
            "SKUs": [],
            "_size_adapter": {
                "status": "SYNTHETIC",
                "sources": [{"id": "SYNTHETIC-LEGACY"}],
                "artworks": {},
                "conflicts": [],
                "global_errors": [],
            },
        }
        with self.assertRaises(data_authority.DataAuthorityError):
            load_product_builder()(catalog, ARTWORK_ID, registry)

    def test_artwork_and_binding_markers_are_exact(self) -> None:
        with self.assertRaises(TypeError):
            data_authority.EXPECTED_BINDING_CONTRACT["status"] = "SYNTHETIC"  # type: ignore[index]
        with self.assertRaises(TypeError):
            data_authority.FORMAT_CONTRACT["VERTICAL"] = ("square", "Square")  # type: ignore[index]
        mutations = []
        product = valid_product()
        product["artwork_id"] = "SYNTHETIC-NEAR-MATCH"
        mutations.append(product)
        product = valid_product()
        product["binding_verified"] = 1
        mutations.append(product)
        product = valid_product()
        product["group_profile_id"] = ""
        mutations.append(product)
        for field in data_authority.EXPECTED_BINDING_CONTRACT:
            product = valid_product()
            product["binding_contract"][field] = "SYNTHETIC-INVALID"
            mutations.append(product)
        product = valid_product()
        product["binding_contract"]["release_execution_allowed"] = 0
        mutations.append(product)
        product = valid_product()
        product["binding_contract"]["extra"] = "SYNTHETIC-EXTRA"
        mutations.append(product)
        for product in mutations:
            with self.subTest(mutation_count=len(mutations)):
                assert_blocked(self, product)

    def test_format_orientation_and_every_variant_geometry_must_agree(self) -> None:
        defects = []
        product = valid_product()
        product["artwork_format"] = "vertical"
        defects.append(product)
        product = valid_product()
        product["artwork_format"] = ["VERTICAL"]
        defects.append(product)
        product = valid_product()
        product["format"] = "HORIZONTAL"
        defects.append(product)
        product = valid_product()
        product["orientation"] = "Landscape"
        defects.append(product)
        product = valid_product()
        product["release_execution_allowed"] = True
        defects.append(product)
        product = valid_product()
        product["size_variants"][0]["format"] = "HORIZONTAL"
        defects.append(product)
        product = valid_product()
        product["size_variants"][0]["width_cm"] = 30
        product["size_variants"][0]["height_cm"] = 10
        product["size_variants"][0]["size"] = "30\u00d710"
        product["size_variants"][0]["source_size"] = "30\u044510"
        defects.append(product)
        for product in defects:
            assert_blocked(self, product)

    def test_six_sizes_are_exact_unique_positive_integer_records(self) -> None:
        defects = []
        product = valid_product()
        product["size_variants"].pop()
        defects.append(product)
        product = valid_product()
        product["size_variants"][0] = "SYNTHETIC-NOT-AN-OBJECT"
        defects.append(product)
        product = valid_product()
        product["size_variants"][1] = copy.deepcopy(product["size_variants"][0])
        defects.append(product)
        product = valid_product()
        product["available_sizes"] = list(reversed(product["available_sizes"]))
        defects.append(product)
        for invalid_dimension in (0, -1, True, 1.5, "10"):
            product = valid_product()
            product["size_variants"][0]["width_cm"] = invalid_dimension
            defects.append(product)
        for product in defects:
            assert_blocked(self, product)

    def test_variant_canonical_fields_provenance_and_release_lock_are_exact(self) -> None:
        changes = {
            "size": "10x20",
            "source_size": "10x20",
            "source": "SYNTHETIC-UNAPPROVED-SOURCE",
            "verified": 1,
            "release_allowed": True,
        }
        for field, replacement in changes.items():
            with self.subTest(field=field):
                product = valid_product()
                product["size_variants"][0][field] = replacement
                assert_blocked(self, product)

    def test_selected_size_and_seller_identity_are_exact_without_fallback(self) -> None:
        product = valid_product()
        product["selected_size"] = "30x40"
        assert_blocked(self, product)

        product = valid_product()
        product["seller_article"] = product["seller_article"].strip()
        assert_blocked(self, product)

        product = valid_product()
        product["size_variants"][1]["seller_article"] = product["size_variants"][0][
            "seller_article"
        ]
        assert_blocked(self, product)

    def test_wb_article_and_barcode_are_optional_only_as_a_pair(self) -> None:
        product = valid_product()
        plan = data_authority.plan_physical_format(product, artwork_id=ARTWORK_ID)
        self.assertFalse(plan.release_execution_allowed)
        for missing_field in ("wb_article", "barcode"):
            with self.subTest(missing_field=missing_field):
                product = valid_product()
                product["size_variants"][0][missing_field] = None
                assert_blocked(self, product)

        product = valid_product()
        selected = product["size_variants"][0]
        product["selected_size"] = selected["size"]
        product["seller_article"] = selected["seller_article"]
        product["wb_article"] = selected["wb_article"]
        product["barcode"] = selected["barcode"]
        data_authority.plan_physical_format(product, artwork_id=ARTWORK_ID)
        product["barcode"] = None
        assert_blocked(self, product)

    def test_errors_never_echo_input_values(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-INPUT-SENTINEL"
        product = valid_product()
        product["orientation"] = sentinel
        with self.assertRaises(data_authority.DataAuthorityError) as caught:
            data_authority.plan_physical_format(product, artwork_id=ARTWORK_ID)
        self.assertNotIn(sentinel, str(caught.exception))

    def test_adapter_has_no_image_path_environment_or_io_surface(self) -> None:
        signature = inspect.signature(data_authority.plan_physical_format)
        self.assertEqual(tuple(signature.parameters), ("product", "artwork_id"))
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertTrue(imported.isdisjoint({"cv2", "numpy", "PIL", "os", "pathlib"}))
        function_source = inspect.getsource(data_authority.plan_physical_format)
        for forbidden in ("open(", "Path(", "getenv(", "aspect_ratio", "source_width", "source_height"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, function_source)


if __name__ == "__main__":
    unittest.main()
