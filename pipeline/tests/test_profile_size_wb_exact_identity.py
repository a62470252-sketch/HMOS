from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).resolve().parents[1] / "profile_size_wb_binding_applier_v1.py"
sys.path.insert(0, str(MODULE_PATH.parent))


def load_applier():
    fake_openpyxl = types.ModuleType("openpyxl")
    fake_openpyxl.load_workbook = lambda *args, **kwargs: None
    spec = importlib.util.spec_from_file_location("profile_size_wb_binding_applier", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load binding applier")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"openpyxl": fake_openpyxl}):
        spec.loader.exec_module(module)
    return module


class ExactSellerArticleIdentityTests(unittest.TestCase):
    def test_apply_is_locked_but_read_only_validation_is_allowed(self) -> None:
        self.applier._enforce_apply_lock(validate_only=True)
        with self.assertRaises(RuntimeError):
            self.applier._enforce_apply_lock(validate_only=False)
        with self.assertRaises(RuntimeError):
            self.applier._apply_to_profile_workspaces(Path("."), {})
        main_source = MODULE_PATH.read_text(encoding="utf-8-sig")
        lock_call = main_source.index(
            "_enforce_apply_lock(validate_only=args.validate_only)"
        )
        locator_read = main_source.index(
            "selection = binding_runtime.select_locator_path(args.locator)"
        )
        self.assertLess(lock_call, locator_read)

    @classmethod
    def setUpClass(cls) -> None:
        cls.applier = load_applier()

    def test_parse_preserves_leading_and_trailing_spaces(self) -> None:
        article = "  SYNTH 900001 30х40  "
        parsed = self.applier._parse_article(article, {900001})
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["seller_article"], article)

    def test_similar_separator_codepoints_remain_distinct(self) -> None:
        values = {
            "SYNTH 900001 30х40",
            "SYNTH 900001 30x40",
            "SYNTH 900001 30×40",
        }
        identities = {self.applier._seller_article_identity(value) for value in values}
        self.assertEqual(identities, values)
        self.assertEqual(len(identities), 3)

    def test_wb_near_match_does_not_join(self) -> None:
        sizes = [(10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70)]
        rows = []
        for width, height in sizes:
            article = f"SYNTH 900001 {width}х{height}"
            rows.append(
                {
                    "artwork_id": 900001,
                    "format": "VERTICAL",
                    "width_cm": width,
                    "height_cm": height,
                    "display_size": f"{width}×{height}",
                    "source_size": f"{width}х{height}",
                    "seller_article": article,
                    "source_file": "synthetic-upload.xlsx",
                    "matrix_artwork_index": 0,
                    "matrix_record_index": len(rows),
                }
            )
        exact = rows[1]["seller_article"]
        near_match = exact.replace("х", "x")
        bindings = self.applier._build_bindings(
            {"artworks": [{"artwork_id": 900001, "group_profile_id": "SYNTH"}]},
            rows,
            {
                near_match: {
                    "wb_article": "SYNTHETIC_WB",
                    "barcode": "SYNTHETIC_BARCODE",
                    "matrix_artwork_index": 0,
                    "matrix_record_index": 1,
                }
            },
        )
        variants = bindings[900001]["variants"]
        selected = next(item for item in variants if item["seller_article"] == exact)
        self.assertIsNone(selected["wb_article"])
        self.assertIsNone(selected["barcode"])

    def test_persisted_variant_lookup_and_selection_are_exact(self) -> None:
        product = {
            "seller_article": " SYNTH 900001 30х40",
            "size_variants": [
                {"seller_article": "SYNTH 900001 30х40", "sku_id": "TRIMMED"},
                {"seller_article": " SYNTH 900001 30х40", "sku_id": "EXACT"},
            ],
        }
        index = self.applier._index_existing_variants(product)
        self.assertEqual(len(index), 2)
        selected = self.applier._select_existing_variant(
            product,
            [
                {"seller_article": "SYNTH 900001 30х40"},
                {"seller_article": " SYNTH 900001 30х40"},
            ],
        )
        self.assertEqual(selected["seller_article"], product["seller_article"])

    def test_existing_near_match_fails_closed(self) -> None:
        product = {"seller_article": " SYNTH 900001 30х40"}
        variants = [{"seller_article": "SYNTH 900001 30х40"}]
        with self.assertRaises(self.applier.binding_runtime.BindingSafetyError) as caught:
            self.applier._select_existing_variant(product, variants)
        self.assertEqual(caught.exception.code, "PROFILE_SELECTED_ARTICLE_MISMATCH")

    def test_missing_selected_identity_never_falls_back_to_first_variant(self) -> None:
        with self.assertRaises(self.applier.binding_runtime.BindingSafetyError) as caught:
            self.applier._select_existing_variant(
                {"seller_article": None},
                [{"seller_article": "SYNTH 900001 30\u044540"}],
            )
        self.assertEqual(caught.exception.code, "PROFILE_SELECTED_ARTICLE_MISSING")

    def test_duplicate_existing_exact_identity_is_blocked(self) -> None:
        identity = " SYNTH 900001 30\u044540 "
        with self.assertRaises(self.applier.binding_runtime.BindingSafetyError) as caught:
            self.applier._index_existing_variants(
                {
                    "size_variants": [
                        {"seller_article": identity},
                        {"seller_article": identity},
                    ]
                }
            )
        self.assertEqual(caught.exception.code, "PROFILE_SELLER_ARTICLE_DUPLICATE")


if __name__ == "__main__":
    unittest.main()
