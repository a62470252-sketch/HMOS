from __future__ import annotations

import ast
import json
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT = RUNTIME / "project.base.json"
SOURCE = RUNTIME / "project_generator.py"
DATA_AUTHORITY = RUNTIME / "data_authority.py"

sys.path.insert(0, str(RUNTIME))
import data_authority  # noqa: E402


def _load_claim_functions() -> dict[str, object]:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
    names = {
        "_verified_value",
        "_clean_registry_label",
        "_exact_registry_claims",
        "registry_overlay_for_product",
    }
    body = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    module = ast.Module(body=body, type_ignores=[])
    namespace: dict[str, object] = {"re": __import__("re"), "data_authority": data_authority}
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


def _guard_function() -> ast.FunctionDef:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "render_verified_fact_guard"
    )
    return function


class VerifiedFactGuardTests(unittest.TestCase):
    def test_slide_07_requires_every_exact_claim_fact(self) -> None:
        project = json.loads(PROJECT.read_text(encoding="utf-8-sig"))
        slide = next(item for item in project["slides"] if item["id"] == "07")
        self.assertEqual(
            slide["verification_fields"],
            [
                "material_claims_authorized",
                "materials_verified",
                "canvas_feature_verified",
                "stretch_feature_verified",
                "print_feature_verified",
            ],
        )
        self.assertNotIn("verification_field", slide)

    def test_guard_uses_exact_true_for_all_fields_and_keeps_legacy_support(self) -> None:
        function = _guard_function()
        source = ast.unparse(function)
        self.assertIn("type(raw_fields) is list", source)
        self.assertIn("product.get(field) is True", source)
        self.assertIn("all(", source)
        self.assertIn("slide.get('verification_field')", source)
        self.assertNotIn("bool(product.get", source)

    def test_guard_has_no_write_or_unlock_surface(self) -> None:
        forbidden = {
            "open",
            "write",
            "unlink",
            "remove",
            "rename",
            "replace",
            "system",
            "popen",
        }
        calls = {
            node.func.id
            for node in ast.walk(_guard_function())
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        self.assertTrue(forbidden.isdisjoint(calls))

    def test_text_qa_uses_the_same_all_fields_contract(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "expected_slide_texts"
        )
        source = ast.unparse(function)
        self.assertIn("type(raw_fields) is list", source)
        self.assertIn("product.get(field) is True", source)
        self.assertIn("not all(", source)

    def test_catalog_cannot_inject_protected_registry_claims(self) -> None:
        protected = (
            "materials_verified",
            "material_claims_authorized",
            "canvas_feature_verified",
            "stretch_feature_verified",
            "print_feature_verified",
            "registry_sync",
        )
        for field in protected:
            with self.subTest(field=field), self.assertRaises(
                data_authority.DataAuthorityError
            ):
                data_authority.validate_product_catalog(
                    {"default": {field: True}, "artworks": {}}
                )

    def test_registry_claims_require_exact_positive_phrases(self) -> None:
        module = _load_claim_functions()
        exact = module["_exact_registry_claims"](
            "Холст на подрамнике, галерейная натяжка, цифровая печать",
            "",
        )
        self.assertEqual(
            exact,
            {
                "canvas_feature_verified": True,
                "stretch_feature_verified": True,
                "print_feature_verified": True,
            },
        )
        for value in (
            "холст, печать, галерейный стиль",
            "без галерейной натяжки; холст на подрамнике; цифровая печать",
            "холст не на подрамнике; цифровая печать; галерейная натяжка",
            "холст на подрамнике; галерейная натяжка исключена; цифровая печать",
            "это холст на подрамнике; галерейная натяжка; цифровая печать",
            "холст на подрамнике; галерейная натяжка; исключена; цифровая печать",
            "холст на подрамнике; отсутствует; галерейная натяжка; цифровая печать",
            "холст на подрамнике; галерейная натяжка; цифровая печать; другое",
        ):
            with self.subTest(value=value):
                self.assertFalse(all(module["_exact_registry_claims"](value, "").values()))

    def test_registry_overlay_requires_verified_product_sku_and_passport(self) -> None:
        module = _load_claim_functions()
        verified = "verified"
        base = {
            "Products": [
                {"Product ID": "P-1", "Verification State": verified}
            ],
            "SKUs": [
                {
                    "Product ID": "P-1",
                    "SKU ID": "S-1",
                    "Verification State": verified,
                }
            ],
            "Product Passports": [
                {
                    "Product ID": "P-1",
                    "Verification Result": verified,
                    "Material": (
                        "Холст на подрамнике; галерейная натяжка; "
                        "цифровая печать"
                    ),
                }
            ],
        }
        product = {"product_id": "P-1", "sku_id": "S-1"}
        accepted = module["registry_overlay_for_product"](base, product, "1042")
        self.assertIs(accepted["material_claims_authorized"], True)
        for table, field in (
            ("Products", "Verification State"),
            ("SKUs", "Verification State"),
            ("Product Passports", "Verification Result"),
        ):
            hostile = json.loads(json.dumps(base, ensure_ascii=False))
            hostile[table][0][field] = "pending"
            with self.subTest(table=table):
                rejected = module["registry_overlay_for_product"](
                    hostile, product, "1042"
                )
                self.assertNotIn("material_claims_authorized", rejected)

        mismatched = json.loads(json.dumps(base, ensure_ascii=False))
        mismatched["SKUs"][0]["Product ID"] = "P-2"
        rejected = module["registry_overlay_for_product"](
            mismatched, product, "1042"
        )
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        for missing_field in ("sku_id", "product_id"):
            missing_product = dict(product)
            missing_product.pop(missing_field)
            rejected = module["registry_overlay_for_product"](
                base, missing_product, "no-match"
            )
            with self.subTest(missing_field=missing_field):
                self.assertNotIn("material_claims_authorized", rejected)

        missing_registry_ids = json.loads(json.dumps(base, ensure_ascii=False))
        missing_registry_ids["SKUs"][0].pop("SKU ID")
        rejected = module["registry_overlay_for_product"](
            missing_registry_ids, {"product_id": "P-1"}, "no-match"
        )
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        mismatched_type = json.loads(json.dumps(base, ensure_ascii=False))
        mismatched_type["SKUs"][0]["SKU ID"] = 1
        rejected = module["registry_overlay_for_product"](
            mismatched_type, {"product_id": "P-1", "sku_id": "1"}, "1042"
        )
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        numeric_identity = json.loads(json.dumps(base, ensure_ascii=False))
        numeric_identity["SKUs"][0]["SKU ID"] = 1
        rejected = module["registry_overlay_for_product"](
            numeric_identity, {"product_id": 0, "sku_id": 1}, "1042"
        )
        self.assertEqual(rejected["registry_sync"]["product_id"], 0)
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        for contradictory_prefix in (
            "Галерейная натяжка отсутствует — ",
            "Галерейная натяжка исключена - ",
        ):
            hostile = json.loads(json.dumps(base, ensure_ascii=False))
            hostile["Product Passports"][0]["Material"] = (
                contradictory_prefix
                + "Холст на подрамнике; Галерейная натяжка; Цифровая печать"
            )
            with self.subTest(contradictory_prefix=contradictory_prefix):
                rejected = module["registry_overlay_for_product"](
                    hostile, product, "1042"
                )
                self.assertNotIn("material_claims_authorized", rejected)

        for table in ("Products", "SKUs", "Product Passports"):
            duplicate = json.loads(json.dumps(base, ensure_ascii=False))
            duplicate[table].append(dict(duplicate[table][0]))
            with self.subTest(duplicate=table):
                rejected = module["registry_overlay_for_product"](
                    duplicate, product, "1042"
                )
                self.assertNotIn("material_claims_authorized", rejected)


if __name__ == "__main__":
    unittest.main()
