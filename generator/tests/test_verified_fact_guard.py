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
        "_exact_registry_package_contents",
        "_exact_registry_verified",
        "_registry_identity",
        "_same_registry_identity",
        "_variant_code_identity",
        "_bound_variant_sku_bindings",
        "_exact_shared_package_contents",
        "_exact_artwork_1042_registry_claims",
        "safe_production_registry_readiness",
        "registry_overlay_for_product",
        "hmos_preflight",
    }
    body = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    module = ast.Module(body=body, type_ignores=[])
    namespace: dict[str, object] = {
        "re": __import__("re"),
        "unicodedata": __import__("unicodedata"),
        "data_authority": data_authority,
        "ARTWORK_1042_REGISTRY_SHA256": (
            "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
        ),
        "ARTWORK_1042_PACKAGE_CONTENTS": (
            "Картина на подрамнике; комплект для крепления; защитная упаковка"
        ),
    }
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


def _source_function(name: str) -> ast.FunctionDef:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == name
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

    def test_slide_08_requires_registry_authority_and_dynamic_contents(self) -> None:
        project = json.loads(PROJECT.read_text(encoding="utf-8-sig"))
        slide = next(item for item in project["slides"] if item["id"] == "08")
        self.assertEqual(
            slide["verification_fields"],
            ["package_contents_authorized", "package_contents_verified"],
        )
        self.assertEqual(slide["verified_value_fields"], ["package_contents"])
        self.assertEqual(
            slide["text_overlays"],
            [
                {
                    "field": "package_contents",
                    "rect": [150, 650, 936, 1260],
                    "font": "arial.ttf",
                    "font_size": 48,
                    "min_font_size": 28,
                    "line_spacing": 12,
                    "color": [73, 68, 63],
                    "min_contrast_ratio": 4.5,
                    "clean_plate": True,
                    "always_draw": True,
                }
            ],
        )
        self.assertNotIn("verification_field", slide)

    def test_guard_uses_exact_true_for_all_fields_and_keeps_legacy_support(self) -> None:
        function = _source_function("verified_fact_guard_passes")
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
            for node in ast.walk(_source_function("render_verified_fact_guard"))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        self.assertTrue(forbidden.isdisjoint(calls))
        rendered_source = ast.unparse(
            _source_function("render_verified_fact_guard")
        )
        self.assertIn("verified_fact_guard_passes", rendered_source)
        self.assertIn("apply_product_text_overlays", rendered_source)

    def test_text_qa_uses_the_same_all_fields_contract(self) -> None:
        function = _source_function("expected_slide_texts")
        source = ast.unparse(function)
        self.assertIn("verified_fact_guard_passes", source)
        self.assertIn("if not guard_passed", source)

    def test_catalog_cannot_inject_protected_registry_claims(self) -> None:
        protected = (
            "materials_verified",
            "material_claims_authorized",
            "package_contents",
            "package_contents_authorized",
            "package_contents_verified",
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
            with self.subTest(artwork_field=field), self.assertRaises(
                data_authority.DataAuthorityError
            ):
                data_authority.validate_product_catalog(
                    {
                        "default": {},
                        "artworks": {
                            "SYNTH": {
                                "binding_contract": dict(
                                    data_authority.EXPECTED_BINDING_CONTRACT
                                ),
                                "binding_verified": True,
                                "group_profile_id": "SYNTH",
                                "format": "VERTICAL",
                                "artwork_format": "VERTICAL",
                                "orientation": "Portrait",
                                "release_execution_allowed": False,
                                "size_variants": [],
                                field: True,
                            }
                        },
                    }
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

    def test_package_contents_and_identities_are_exact_and_non_filler(self) -> None:
        module = _load_claim_functions()
        exact = "Картина; инструкция; защитная упаковка"
        self.assertEqual(module["_exact_registry_package_contents"](exact), exact)
        for value in (
            None,
            "",
            " ",
            f" {exact}",
            f"{exact} ",
            1,
            1.5,
            True,
            "x" * 301,
            "строка\rперенос",
            "строка\nперенос",
            "строка\tтаб",
            "строка\x00ноль",
            "строка\u202eсправа",
            "-",
            "—",
            "none",
            "null",
            "не указано",
            "уточняется",
            "...",
            "картина;;инструкция",
            ";".join(f"пункт {index}" for index in range(13)),
        ):
            with self.subTest(contents=repr(value)):
                self.assertIsNone(module["_exact_registry_package_contents"](value))
        for value, kind in (
            ("PROD-000001", "product"),
            ("PASS-000001", "passport"),
            ("SKU-000001", "sku"),
        ):
            self.assertEqual(module["_registry_identity"](value, kind), value)
        for value in (
            None,
            "",
            "P-1",
            " PROD-000001",
            "PROD-000001 ",
            "PROD-０００００１",
            "prod-000001",
            "PROD-00001",
            "PROD-0000001",
            "PROD-000\n01",
            True,
            1,
            0,
            -1,
        ):
            with self.subTest(identity=repr(value)):
                self.assertIsNone(
                    module["_registry_identity"](value, "product")
                )
        self.assertFalse(
            module["_same_registry_identity"](
                "PROD-000001", "SKU-000001", "product"
            )
        )

    def test_registry_overlay_requires_verified_product_sku_and_passport(self) -> None:
        module = _load_claim_functions()
        verified = "verified"
        base = {
            "Products": [
                {"Product ID": "PROD-000001", "Verification State": verified}
            ],
            "SKUs": [
                {
                    "Product ID": "PROD-000001",
                    "SKU ID": "SKU-000001",
                    "SKU Status": verified,
                    "Verification State": verified,
                }
            ],
            "Product Passports": [
                {
                    "Product ID": "PROD-000001",
                    "Passport Status": verified,
                    "Verification Result": verified,
                    "Material": (
                        "Холст на подрамнике; галерейная натяжка; "
                        "цифровая печать"
                    ),
                }
            ],
        }
        product = {"product_id": "PROD-000001", "sku_id": "SKU-000001"}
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
        mismatched["SKUs"][0]["Product ID"] = "PROD-000002"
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

        conflicting_aliases = {
            **product,
            "registry_product_id": "PROD-000002",
            "registry_sku_id": "SKU-000002",
        }
        rejected = module["registry_overlay_for_product"](
            base, conflicting_aliases, "1042"
        )
        self.assertNotIn("material_claims_authorized", rejected)

        missing_registry_ids = json.loads(json.dumps(base, ensure_ascii=False))
        missing_registry_ids["SKUs"][0].pop("SKU ID")
        rejected = module["registry_overlay_for_product"](
            missing_registry_ids, {"product_id": "PROD-000001"}, "no-match"
        )
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        mismatched_type = json.loads(json.dumps(base, ensure_ascii=False))
        mismatched_type["SKUs"][0]["SKU ID"] = 1
        rejected = module["registry_overlay_for_product"](
            mismatched_type,
            {"product_id": "PROD-000001", "sku_id": "1"},
            "1042",
        )
        self.assertIs(rejected["registry_sync"]["sku_verified"], False)
        self.assertNotIn("material_claims_authorized", rejected)

        numeric_identity = json.loads(json.dumps(base, ensure_ascii=False))
        numeric_identity["SKUs"][0]["SKU ID"] = 1
        rejected = module["registry_overlay_for_product"](
            numeric_identity, {"product_id": 0, "sku_id": 1}, "1042"
        )
        self.assertIsNone(rejected["registry_sync"]["product_id"])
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

    def test_package_contents_require_all_six_exact_linked_skus(self) -> None:
        module = _load_claim_functions()
        sizes = [(28, 35), (35, 44), (44, 55), (55, 70), (80, 100), (100, 120)]
        variants = [
            {
                "size": f"{width}\u00d7{height}",
                "source_size": f"{width}\u0445{height}",
                "width_cm": width,
                "height_cm": height,
                "format": "VERTICAL",
                "seller_article": f"SYNTH-SELLER-{index}",
                "wb_article": None,
                "barcode": None,
                "sku_id": f"SKU-{index:06d}",
                "variant_code": f"VAR-{index:04d}",
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
            for index, (width, height) in enumerate(sizes, start=1)
        ]
        product = {
            "artwork_id": "SYNTH-ART",
            "product_id": "PROD-000001",
            "passport_id": "PASS-000001",
            "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
            "binding_verified": True,
            "group_profile_id": "SYNTH-PROFILE",
            "format": "VERTICAL",
            "artwork_format": "VERTICAL",
            "orientation": "Portrait",
            "release_execution_allowed": False,
            "size_variants": variants,
            "available_sizes": [item["size"] for item in variants],
            "selected_size": variants[0]["size"],
            "seller_article": variants[0]["seller_article"],
        }
        contents = "Картина; инструкция; защитная упаковка"
        registry = {
            "Products": [
                {"Product ID": "PROD-000001", "Verification State": "verified"}
            ],
            "SKUs": [
                {
                    "Product ID": "PROD-000001",
                    "SKU ID": f"SKU-{index:06d}",
                    "Passport ID": "PASS-000001",
                    "Variant Code": f"VAR-{index:04d}",
                    "Size": f"{sizes[index - 1][0]} × {sizes[index - 1][1]} см",
                    "Engineering Alias": variants[index - 1]["seller_article"],
                    "SKU Status": "verified",
                    "Verification State": "verified",
                }
                for index in range(1, 7)
            ],
            "Product Passports": [
                {
                    "Product ID": "PROD-000001",
                    "Passport ID": "PASS-000001",
                    "Passport Status": "verified",
                    "Verification Result": "verified",
                    "Package Contents": contents,
                }
                for index in range(1, 2)
            ],
        }
        accepted = module["registry_overlay_for_product"](
            registry, product, "SYNTH-ART"
        )
        self.assertEqual(
            {
                key: accepted[key]
                for key in (
                    "package_contents",
                    "package_contents_verified",
                    "package_contents_authorized",
                )
            },
            {
                "package_contents": contents,
                "package_contents_verified": True,
                "package_contents_authorized": True,
            },
        )

        hostile_cases: list[tuple[str, dict, dict]] = []
        duplicate_product = json.loads(json.dumps(registry, ensure_ascii=False))
        pending_product = dict(duplicate_product["Products"][0])
        pending_product["Verification State"] = "pending"
        duplicate_product["Products"].append(pending_product)
        hostile_cases.append(("duplicate_product", duplicate_product, product))
        for field, value in (
            ("SKU Status", "blocked"),
            ("SKU Status", None),
            ("Verification State", None),
        ):
            hostile = json.loads(json.dumps(registry, ensure_ascii=False))
            if value is None:
                hostile["SKUs"][0].pop(field)
            else:
                hostile["SKUs"][0][field] = value
            hostile_cases.append((f"sku_{field}_{value}", hostile, product))
        for field, value in (
            ("Passport Status", "blocked"),
            ("Passport Status", None),
            ("Verification Result", None),
        ):
            hostile = json.loads(json.dumps(registry, ensure_ascii=False))
            if value is None:
                hostile["Product Passports"][0].pop(field)
            else:
                hostile["Product Passports"][0][field] = value
            hostile_cases.append(
                (f"passport_{field}_{value}", hostile, product)
            )
        missing_sku = json.loads(json.dumps(registry, ensure_ascii=False))
        missing_sku["SKUs"].pop()
        hostile_cases.append(("missing_sku", missing_sku, product))
        duplicate_sku = json.loads(json.dumps(registry, ensure_ascii=False))
        duplicate_sku["SKUs"].append(dict(duplicate_sku["SKUs"][0]))
        hostile_cases.append(("duplicate_sku", duplicate_sku, product))
        wrong_product = json.loads(json.dumps(registry, ensure_ascii=False))
        wrong_product["SKUs"][2]["Product ID"] = "PROD-000002"
        hostile_cases.append(("wrong_product", wrong_product, product))
        unverified = json.loads(json.dumps(registry, ensure_ascii=False))
        unverified["SKUs"][4]["Verification State"] = "pending"
        hostile_cases.append(("unverified", unverified, product))
        differing = json.loads(json.dumps(registry, ensure_ascii=False))
        differing["SKUs"][5]["Package Contents"] = "Другой комплект"
        hostile_cases.append(("differing", differing, product))
        empty_sku_override = json.loads(json.dumps(registry, ensure_ascii=False))
        empty_sku_override["SKUs"][0]["Package Contents"] = ""
        hostile_cases.append(
            ("empty_sku_override", empty_sku_override, product)
        )
        duplicate_passport = json.loads(json.dumps(registry, ensure_ascii=False))
        duplicate_passport["Product Passports"].append(
            dict(duplicate_passport["Product Passports"][0])
        )
        hostile_cases.append(("duplicate_passport", duplicate_passport, product))
        cross_product_duplicate_passport = json.loads(
            json.dumps(registry, ensure_ascii=False)
        )
        cross_product_passport = dict(
            cross_product_duplicate_passport["Product Passports"][0]
        )
        cross_product_passport["Product ID"] = "PROD-000002"
        cross_product_duplicate_passport["Product Passports"].append(
            cross_product_passport
        )
        hostile_cases.append(
            (
                "cross_product_duplicate_passport",
                cross_product_duplicate_passport,
                product,
            )
        )
        non_string = json.loads(json.dumps(registry, ensure_ascii=False))
        non_string["Product Passports"][0]["Package Contents"] = 1
        hostile_cases.append(("non_string", non_string, product))
        padded = json.loads(json.dumps(registry, ensure_ascii=False))
        padded["Product Passports"][0]["Package Contents"] = f" {contents}"
        hostile_cases.append(("padded", padded, product))
        wrong_passport = json.loads(json.dumps(registry, ensure_ascii=False))
        wrong_passport["SKUs"][0]["Passport ID"] = "PASS-999999"
        hostile_cases.append(("wrong_passport", wrong_passport, product))
        missing_passport = json.loads(json.dumps(registry, ensure_ascii=False))
        missing_passport["SKUs"][0].pop("Passport ID")
        hostile_cases.append(("missing_passport", missing_passport, product))
        wrong_size = json.loads(json.dumps(registry, ensure_ascii=False))
        wrong_size["SKUs"][0]["Size"] = "35 × 44 см"
        hostile_cases.append(("wrong_size", wrong_size, product))
        padded_verification = json.loads(json.dumps(registry, ensure_ascii=False))
        padded_verification["SKUs"][0]["Verification State"] = " verified"
        hostile_cases.append(
            ("padded_verification", padded_verification, product)
        )
        pending_duplicate = json.loads(json.dumps(registry, ensure_ascii=False))
        pending_copy = dict(pending_duplicate["SKUs"][0])
        pending_copy["Verification State"] = "pending"
        pending_duplicate["SKUs"].append(pending_copy)
        hostile_cases.append(("pending_duplicate", pending_duplicate, product))
        pending_passport_duplicate = json.loads(
            json.dumps(registry, ensure_ascii=False)
        )
        pending_passport_copy = dict(
            pending_passport_duplicate["Product Passports"][0]
        )
        pending_passport_copy["Verification Result"] = "pending"
        pending_passport_duplicate["Product Passports"].append(
            pending_passport_copy
        )
        hostile_cases.append(
            (
                "pending_passport_duplicate",
                pending_passport_duplicate,
                product,
            )
        )
        changed_binding = json.loads(json.dumps(product, ensure_ascii=False))
        changed_binding["size_variants"][0]["verified"] = False
        hostile_cases.append(("unbound_variant", registry, changed_binding))
        missing_product_identity = json.loads(json.dumps(product, ensure_ascii=False))
        missing_product_identity.pop("product_id")
        hostile_cases.append(
            ("missing_product_identity", registry, missing_product_identity)
        )
        for name, candidate_registry, candidate_product in hostile_cases:
            with self.subTest(name=name):
                rejected = module["registry_overlay_for_product"](
                    candidate_registry,
                    candidate_product,
                    "no-fuzzy-match",
                )
                self.assertNotIn("package_contents_authorized", rejected)
                self.assertNotIn("package_contents_verified", rejected)
                self.assertNotIn("package_contents", rejected)

    def test_production_registry_readiness_is_path_free_and_fail_closed(self) -> None:
        module = _load_claim_functions()
        dimensions = [(28, 35), (35, 44), (44, 55), (55, 70), (80, 100), (100, 120)]
        sizes = [f"{width}×{height}" for width, height in dimensions]
        contents = "Картина; инструкция; защитная упаковка"
        variants = [
            {
                "size": f"{width}×{height}",
                "source_size": f"{width}х{height}",
                "width_cm": width,
                "height_cm": height,
                "format": "VERTICAL",
                "seller_article": f"SYNTH-SELLER-{index}",
                "wb_article": None,
                "barcode": None,
                "sku_id": f"SKU-{index:06d}",
                "variant_code": f"VAR-{index:04d}",
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "verified": True,
                "release_allowed": False,
            }
            for index, (width, height) in enumerate(dimensions, start=1)
        ]
        product = {
            "artwork_id": "SYNTH-ART",
            "product_id": "PROD-000001",
            "passport_id": "PASS-000001",
            "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
            "binding_verified": True,
            "group_profile_id": "SYNTH-PROFILE",
            "format": "VERTICAL",
            "artwork_format": "VERTICAL",
            "orientation": "Portrait",
            "release_execution_allowed": False,
            "size_variants": variants,
            "available_sizes": sizes,
            "selected_size": sizes[0],
            "seller_article": variants[0]["seller_article"],
        }
        registry = {
            "Products": [
                {"Product ID": "PROD-000001", "Verification State": "PASS"}
            ],
            "SKUs": [
                {
                    "SKU ID": f"SKU-{index:06d}",
                    "Product ID": "PROD-000001",
                    "Passport ID": "PASS-000001",
                    "Variant Code": f"VAR-{index:04d}",
                    "Size": f"{dimensions[index - 1][0]} × {dimensions[index - 1][1]} см",
                    "Engineering Alias": variants[index - 1]["seller_article"],
                    "SKU Status": "verified",
                    "Verification State": "verified",
                }
                for index, size in enumerate(sizes, start=1)
            ],
            "Product Passports": [
                {
                    "Passport ID": "PASS-000001",
                    "Product ID": "PROD-000001",
                    "Passport Status": "verified",
                    "Verification Result": "verified",
                    "Package Contents": contents,
                }
                for index in range(1, 2)
            ],
        }
        ready = module["safe_production_registry_readiness"](
            registry,
            product,
        )
        self.assertEqual(ready["status"], "READY")
        self.assertEqual(ready["size_variant_count"], 6)
        self.assertEqual(ready["declared_sku_identity_count"], 6)
        self.assertEqual(ready["declared_variant_code_count"], 6)
        self.assertEqual(ready["validated_sku_binding_count"], 6)
        self.assertEqual(ready["verified_sku_row_count"], 6)
        self.assertEqual(ready["verified_passport_link_count"], 6)
        self.assertIs(ready["shared_package_contents_verified"], True)
        self.assertEqual(ready["blockers"], [])
        for field in (
            "decode_execution_allowed",
            "render_execution_allowed",
            "preview_execution_allowed",
            "wb_action_allowed",
            "release_execution_allowed",
            "push_allowed",
        ):
            self.assertIs(ready[field], False)
        self.assertNotIn("path", json.dumps(ready, ensure_ascii=False).casefold())

        current_like = module["safe_production_registry_readiness"](
            {
                "Products": registry["Products"],
                "SKUs": [],
                "Product Passports": registry["Product Passports"],
            },
            {
                **product,
                "product_id": None,
                "passport_id": None,
                "size_variants": [
                    {
                        key: value
                        for key, value in variant.items()
                        if key not in {"sku_id", "variant_code"}
                    }
                    for variant in variants
                ],
            },
        )
        self.assertEqual(current_like["status"], "BLOCKED")
        self.assertIs(current_like["registry_tables_present"], True)
        self.assertIs(current_like["product_identity_present"], False)
        self.assertIs(current_like["passport_identity_present"], False)
        self.assertEqual(current_like["size_variant_count"], 6)
        self.assertEqual(current_like["declared_sku_identity_count"], 0)
        self.assertEqual(current_like["declared_variant_code_count"], 0)
        self.assertEqual(current_like["verified_sku_row_count"], 0)
        self.assertEqual(current_like["verified_passport_link_count"], 0)
        self.assertIn("PRODUCT_ID_MISSING_OR_INVALID", current_like["blockers"])
        self.assertIn("PASSPORT_ID_MISSING_OR_INVALID", current_like["blockers"])
        self.assertIn("SIX_SKU_IDS_MISSING_OR_INVALID", current_like["blockers"])
        self.assertIn("SIX_VARIANT_CODES_MISSING_OR_INVALID", current_like["blockers"])

        duplicate_product = json.loads(json.dumps(registry, ensure_ascii=False))
        duplicate_product["Products"].append(
            dict(duplicate_product["Products"][0])
        )
        rejected = module["safe_production_registry_readiness"](
            duplicate_product,
            product,
        )
        self.assertEqual(rejected["status"], "BLOCKED")
        self.assertIs(rejected["product_row_verified"], False)
        self.assertIn("PRODUCT_ROW_NOT_VERIFIED", rejected["blockers"])

        malformed = module["safe_production_registry_readiness"](
            object(),
            object(),
        )
        self.assertEqual(malformed["status"], "BLOCKED")
        self.assertIs(malformed["registry_tables_present"], False)

    def test_hmos_preflight_uses_the_same_exact_identity_and_status_contract(self) -> None:
        module = _load_claim_functions()
        product = {
            "product_id": "PROD-000001",
            "sku_id": "SKU-000001",
            "category": "Картины",
            "orientation": "Portrait",
            "collection_approved": True,
            "available_sizes": ["28×35"],
            "size_variants": [
                {"size": "28×35", "seller_article": "SYNTHETIC"}
            ],
            "brand_safe_verified": True,
        }
        project = {
            "category": "Картины",
            "orientation": "Portrait",
            "active_controls": [],
        }
        registry = {
            "Products": [
                {
                    "Product ID": "PROD-000001",
                    "Verification State": "verified",
                }
            ],
            "SKUs": [
                {
                    "SKU ID": "SKU-000001",
                    "Product ID": "PROD-000001",
                    "SKU Status": "verified",
                    "Verification State": "verified",
                }
            ],
        }
        self.assertEqual(
            module["hmos_preflight"](product, registry, project)["status"],
            "PASS",
        )
        hostile_cases = (
            ({**product, "product_id": 1}, registry),
            ({**product, "sku_id": " SKU-000001"}, registry),
            (
                product,
                {
                    **registry,
                    "SKUs": [
                        {
                            **registry["SKUs"][0],
                            "SKU Status": "blocked",
                        }
                    ],
                },
            ),
            (
                product,
                {
                    **registry,
                    "Products": [
                        registry["Products"][0],
                        dict(registry["Products"][0]),
                    ],
                },
            ),
            (
                product,
                {
                    **registry,
                    "SKUs": [
                        {
                            **registry["SKUs"][0],
                            "Product ID": "PROD-000002",
                        }
                    ],
                },
            ),
            (
                product,
                {
                    **registry,
                    "Products": [
                        {
                            **registry["Products"][0],
                            "Verification State": " verified",
                        }
                    ],
                },
            ),
        )
        for hostile_product, hostile_registry in hostile_cases:
            with self.subTest(
                product_id=repr(hostile_product.get("product_id")),
                sku_id=repr(hostile_product.get("sku_id")),
            ):
                self.assertEqual(
                    module["hmos_preflight"](
                        hostile_product, hostile_registry, project
                    )["status"],
                    "BLOCKED",
                )

    def test_guard_helpers_execute_exact_bool_and_text_contract(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
        names = {
            "_exact_registry_package_contents",
            "verified_fact_guard_passes",
            "expected_slide_texts",
        }
        functions = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name in names
        ]
        namespace: dict[str, object] = {
            "re": __import__("re"),
            "unicodedata": __import__("unicodedata"),
        }
        exec(
            compile(
                ast.fix_missing_locations(ast.Module(functions, type_ignores=[])),
                str(SOURCE),
                "exec",
            ),
            namespace,
        )
        guard = namespace["verified_fact_guard_passes"]
        expected = namespace["expected_slide_texts"]
        slide = {
            "renderer": "verified_fact_guard",
            "verification_fields": ["a", "b"],
            "verified_value_fields": ["package_contents"],
            "text_overlays": [{"field": "package_contents"}],
            "placeholder_title": "PLACEHOLDER",
        }
        product = {"a": True, "b": True, "package_contents": "ТОЧНО"}
        self.assertIs(guard(slide, product), True)
        self.assertEqual(expected(slide, product), ["ТОЧНО"])
        for hostile in (
            {"a": 1, "b": True, "package_contents": "ТОЧНО"},
            {"a": "true", "b": True, "package_contents": "ТОЧНО"},
            {"a": True, "b": [], "package_contents": "ТОЧНО"},
            {"a": True, "package_contents": "ТОЧНО"},
        ):
            self.assertIs(guard(slide, hostile), False)
            self.assertNotIn("ТОЧНО", expected(slide, hostile))
        for missing_value in (
            None,
            "",
            " ",
            1,
            "-",
            "уточняется",
            "x" * 301,
        ):
            hostile = {"a": True, "b": True, "package_contents": missing_value}
            self.assertIs(guard(slide, hostile), False)
            self.assertNotIn(str(missing_value), expected(slide, hostile))
        for fields in ([], ["a", "a"], ["a", ""], ["a", 1]):
            candidate = dict(slide)
            candidate["verification_fields"] = fields
            self.assertIs(guard(candidate, product), False)



if __name__ == "__main__":
    unittest.main()
