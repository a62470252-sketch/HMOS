from __future__ import annotations

import ast
import copy
import re
import sys
import unittest
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
DATA_AUTHORITY = RUNTIME / "data_authority.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402


def function_source(path: Path, name: str) -> str:
    source = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(path))
    node = next(
        item
        for item in tree.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == name
    )
    segment = ast.get_source_segment(source, node)
    if segment is None:
        raise AssertionError(f"source segment unavailable for {name}")
    return segment


def load_project_variant_merge():
    """Load only the stdlib-compatible variant helpers, not the render stack."""

    source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
    required = {
        "_verified_value",
        "_size_from_registry",
        "_first_registry_value",
        "_size_sort_key",
        "_normalize_size_variant",
        "_merge_size_variants",
    }
    functions = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in required
    ]
    if {node.name for node in functions} != required:
        raise AssertionError("required project variant helpers are unavailable")
    module = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    namespace = {
        "copy": copy,
        "data_authority": data_authority,
        "re": re,
    }
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["_merge_size_variants"]


class ExactSellerArticleTests(unittest.TestCase):
    def test_identity_preserves_whitespace_case_and_separator_codepoints(self) -> None:
        identities = (
            "  SYNTH(101)-20\u044530  ",
            "  SYNTH(101)-20x30  ",
            "  SYNTH(101)-20\u00d730  ",
            "  synth(101)-20x30  ",
        )
        self.assertEqual(
            tuple(data_authority.exact_seller_article(value) for value in identities),
            identities,
        )
        self.assertEqual(len(set(identities)), len(identities))

    def test_identity_rejects_whitespace_only_without_echoing_it(self) -> None:
        sentinel = " \t\u00a0 "
        with self.assertRaises(data_authority.DataAuthorityError) as caught:
            data_authority.exact_seller_article(sentinel)
        self.assertNotIn(sentinel, str(caught.exception))

    def test_header_alias_lookup_does_not_change_the_value(self) -> None:
        expected = " SYNTH(202)-30\u044540 "
        row = {"  Seller Article  ": expected}
        self.assertEqual(
            data_authority.first_exact_seller_article(row, ("seller article",)),
            expected,
        )

    def test_same_size_merge_rejects_near_match_identities(self) -> None:
        accepted = " SYNTH(303)-40\u044550 "
        near_matches = (
            accepted.strip(),
            accepted.replace("\u0445", "x"),
            accepted.replace("\u0445", "\u00d7"),
            accepted.casefold(),
        )
        for incoming in near_matches:
            with self.subTest(kind="exact_identity_conflict"):
                with self.assertRaises(data_authority.DataAuthorityError):
                    data_authority.merge_exact_seller_article(accepted, incoming)

    def test_same_size_merge_accepts_only_absent_or_identical_identity(self) -> None:
        identity = " SYNTH(404)-50x60 "
        self.assertEqual(
            data_authority.merge_exact_seller_article(identity, identity), identity
        )
        self.assertEqual(data_authority.merge_exact_seller_article(None, identity), identity)
        self.assertEqual(data_authority.merge_exact_seller_article(identity, None), identity)

    def test_exact_identity_function_contains_no_normalizer(self) -> None:
        source = function_source(DATA_AUTHORITY, "exact_seller_article")
        for forbidden in (".strip(", ".casefold(", ".lower(", ".replace(", "normalize("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)


class AuthorityIntegrationTests(unittest.TestCase):
    def test_product_catalog_schema_fails_closed_before_runtime(self) -> None:
        valid = {
            "default": {"available_sizes": [], "size_variants": []},
            "artworks": {},
        }
        self.assertIs(data_authority.validate_product_catalog(valid), valid)
        invalid_values = (
            [],
            {"default": []},
            {"artworks": []},
            {"artworks": {"SYNTH": []}},
            {"default": {"size_variants": {}}},
            {"default": {"available_sizes": {}}},
            {"default": {"size_variants": [123]}},
        )
        for value in invalid_values:
            with self.subTest(value_type=type(value).__name__):
                with self.assertRaises(data_authority.DataAuthorityError):
                    data_authority.validate_product_catalog(value)

    def test_product_json_duplicate_keys_fail_without_echoing_key(self) -> None:
        sentinel = "SYNTHETIC_DUPLICATE_KEY_VALUE"
        with self.assertRaises(data_authority.DataAuthorityError) as caught:
            data_authority.unique_json_object(
                [(sentinel, {"first": True}), (sentinel, {"second": True})]
            )
        self.assertNotIn(sentinel, str(caught.exception))

    def test_registry_overlay_rejects_synthetic_size_or_article_authority(self) -> None:
        allowed = {
            "product_id": "SYNTH-PRODUCT",
            "sku_id": "SYNTH-SKU",
            "registry_sync": {"matched": True},
        }
        data_authority.assert_registry_overlay_has_no_variant_authority(allowed)
        for forbidden in sorted(data_authority.REGISTRY_VARIANT_AUTHORITY_FIELDS):
            with self.subTest(field=forbidden):
                with self.assertRaises(data_authority.DataAuthorityError):
                    data_authority.assert_registry_overlay_has_no_variant_authority(
                        {**allowed, forbidden: "SYNTHETIC"}
                    )

    def test_project_merge_uses_fail_closed_exact_identity_guard(self) -> None:
        source = function_source(PROJECT_GENERATOR, "_merge_size_variants")
        self.assertIn("data_authority.merge_exact_seller_article", source)

    def test_project_merge_rejects_synthetic_same_size_identity_conflict(self) -> None:
        merge = load_project_variant_merge()
        accepted = " SYNTH(505)-60\u044570 "
        with self.assertRaises(data_authority.DataAuthorityError):
            merge(
                [{"size": "60x70", "seller_article": accepted}],
                [{"size": "60\u00d770", "seller_article": accepted.replace("\u0445", "x")}],
            )

    def test_project_merge_preserves_identical_exact_identity(self) -> None:
        merge = load_project_variant_merge()
        identity = " SYNTH(606)-70x80 "
        variants = merge(
            [{"size": "70x80", "seller_article": identity}],
            [{"size": "70\u00d780", "seller_article": identity, "wb_article": "SYNTH-WB"}],
        )
        self.assertEqual(len(variants), 1)
        self.assertEqual(variants[0]["seller_article"], identity)

    def test_project_merge_preserves_bound_physical_fields(self) -> None:
        merge = load_project_variant_merge()
        variants = merge(
            [
                {
                    "size": "20\u00d730",
                    "source_size": "20\u044530",
                    "width_cm": 20,
                    "height_cm": 30,
                    "format": "VERTICAL",
                    "seller_article": "SYNTHETIC-SELLER-20\u044530",
                }
            ]
        )
        self.assertEqual(len(variants), 1)
        self.assertEqual(variants[0]["source_size"], "20\u044530")
        self.assertEqual(variants[0]["width_cm"], 20)
        self.assertEqual(variants[0]["height_cm"], 30)
        self.assertEqual(variants[0]["format"], "VERTICAL")

    def test_registry_cannot_enter_variant_merge(self) -> None:
        overlay_source = function_source(PROJECT_GENERATOR, "registry_overlay_for_product")
        product_source = function_source(PROJECT_GENERATOR, "product_for_artwork")
        self.assertIn(
            "data_authority.assert_registry_overlay_has_no_variant_authority",
            overlay_source,
        )
        self.assertNotIn("registry_variants", overlay_source)
        self.assertNotIn('overlay["selected_size"]', overlay_source)
        self.assertNotIn("registry_variants", product_source)
        self.assertNotIn("adapter_variants", product_source)
        self.assertIn("legacy size adapter data is not authorized", product_source)
        self.assertIn('product["size_variants"] = manual_variants', product_source)

    def test_adapter_conflict_check_uses_exact_seller_identity(self) -> None:
        source = function_source(PROJECT_GENERATOR, "_size_variant_conflict_fields")
        self.assertIn("data_authority.merge_exact_seller_article", source)


if __name__ == "__main__":
    unittest.main()
