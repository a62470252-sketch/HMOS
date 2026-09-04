from __future__ import annotations

import copy
import hashlib
import importlib.util
import sys
import tempfile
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


def global_preflight(applier, targets: set[str], sources: list[dict]):
    return applier._build_global_wb_join_preflight(
        [{"seller_article": article} for article in targets],
        sources,
    )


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

    def _synthetic_workbook_source(
        self,
        *,
        source_role="WB_CABINET_EXPORT",
        seller_header=None,
        wb_header=None,
        barcode_header=None,
        seller_instruction=None,
        data_row=5,
        wb_article=123456,
        barcode="0001234567890",
        owner_fields=False,
        missing_owner_header=None,
        duplicate_owner_header=None,
        owner_overrides=None,
        owner_header_overrides=None,
        owner_instruction_overrides=None,
        packed_weight_instructions=None,
    ):
        from io import BytesIO

        from openpyxl import Workbook

        stream = BytesIO()
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = self.applier.PRODUCT_SHEET_NAME
        worksheet.cell(
            self.applier.WORKBOOK_HEADER_ROW,
            1,
            seller_header or self.applier.SELLER_HEADER,
        )
        worksheet.cell(
            self.applier.WORKBOOK_HEADER_ROW,
            2,
            wb_header or self.applier.WB_HEADER,
        )
        worksheet.cell(
            self.applier.WORKBOOK_HEADER_ROW,
            3,
            barcode_header
            or (
                self.applier.BARCODE_HEADER
                if source_role == "WB_CABINET_EXPORT"
                else self.applier.BARCODES_HEADER
            ),
        )
        worksheet.cell(
            self.applier.WORKBOOK_INSTRUCTION_ROW,
            1,
            seller_instruction or self.applier.SELLER_INSTRUCTION,
        )
        worksheet.cell(
            self.applier.WORKBOOK_INSTRUCTION_ROW,
            2,
            self.applier.WB_INSTRUCTION,
        )
        if owner_fields:
            field_headers = (
                self.applier.UPLOAD_OWNER_REVIEW_HEADERS
                if source_role == "PRODUCT_UPLOAD_EXCEL"
                else self.applier.WB_OWNER_REVIEW_HEADERS
            )
            ordered_headers = [
                field
                for field in self.applier.OWNER_REVIEW_PRODUCT_FIELDS
                if field in field_headers
            ]
            default_values = {
                self.applier.SELLER_CATEGORY_HEADER: "Картины",
                self.applier.KIZ_HEADER: "Нет",
                self.applier.PRICE_HEADER: 1499,
                self.applier.PACKED_WEIGHT_HEADER: 0.5,
                self.applier.ITEM_HEIGHT_HEADER: 1,
                self.applier.PACKAGE_HEIGHT_HEADER: 2,
                self.applier.PACKAGE_LENGTH_HEADER: 36,
                self.applier.PACKAGE_WIDTH_HEADER: 29,
                self.applier.PICTURE_COUNT_HEADER: 1,
                self.applier.PACKAGE_CONTENTS_HEADER: "Картина — 1 шт.",
                self.applier.PICTURE_SIZE_HEADER: "28х35 см",
                self.applier.COUNTRY_HEADER: "Россия",
                self.applier.FRAGILITY_HEADER: "Хрупкое",
            }
            default_values.update(owner_overrides or {})
            header_overrides = owner_header_overrides or {}
            instruction_overrides = owner_instruction_overrides or {}
            column = 4
            for field in ordered_headers:
                if (
                    source_role == "PRODUCT_UPLOAD_EXCEL"
                    and field == self.applier.PACKED_WEIGHT_HEADER
                ):
                    instructions = (
                        (None, self.applier.PACKED_WEIGHT_INSTRUCTION)
                        if packed_weight_instructions is None
                        else packed_weight_instructions
                    )
                    for instruction in instructions:
                        worksheet.cell(
                            self.applier.WORKBOOK_HEADER_ROW,
                            column,
                            header_overrides.get(field, field),
                        )
                        worksheet.cell(data_row, column, default_values[field])
                        if instruction is not None:
                            worksheet.cell(
                                self.applier.WORKBOOK_INSTRUCTION_ROW,
                                column,
                                instruction,
                            )
                        column += 1
                    continue
                header_value = (
                    f"{field} изменён"
                    if field == missing_owner_header
                    else header_overrides.get(field, field)
                )
                worksheet.cell(self.applier.WORKBOOK_HEADER_ROW, column, header_value)
                worksheet.cell(data_row, column, default_values[field])
                instruction = instruction_overrides.get(
                    field,
                    self.applier.OWNER_REVIEW_INSTRUCTION_CONTRACT[field],
                )
                worksheet.cell(
                    self.applier.WORKBOOK_INSTRUCTION_ROW,
                    column,
                    instruction,
                )
                column += 1
            if duplicate_owner_header is not None:
                worksheet.cell(
                    self.applier.WORKBOOK_HEADER_ROW,
                    column,
                    duplicate_owner_header,
                )
                worksheet.cell(
                    data_row,
                    column,
                    default_values[duplicate_owner_header],
                )
        worksheet.cell(data_row, 1, "SYNTH 900001(20х30)")
        worksheet.cell(data_row, 2, wb_article)
        worksheet.cell(data_row, 3, barcode)
        workbook.save(stream)
        workbook.close()
        return self.applier.ImmutableWorkbookSource(
            name="synthetic.xlsx",
            content=stream.getvalue(),
        )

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

    def test_equivalence_changes_only_separators_and_x_variants(self) -> None:
        expected = "КИ1042(28х35)"
        for candidate in (
            "КИ1042 28x35",
            "КИ1042/28X35",
            "КИ1042-28×35",
            "КИ1042*28Х35",
        ):
            self.assertEqual(
                self.applier._seller_article_equivalence_key(candidate),
                self.applier._seller_article_equivalence_key(expected),
            )
        self.assertNotEqual(
            self.applier._seller_article_equivalence_key("ки1042(28х35)"),
            self.applier._seller_article_equivalence_key(expected),
        )
        self.assertNotEqual(
            self.applier._seller_article_equivalence_key("ＫИ1042(28х35)"),
            self.applier._seller_article_equivalence_key(expected),
        )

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

    def test_registered_wb_source_extends_but_never_replaces_baseline(self) -> None:
        baseline_article = "SYNTH 900001 10х20"
        new_article = "SYNTH 900001 20х30"
        baseline = {
            baseline_article: {
                "seller_article": baseline_article,
                "wb_article": "BASELINE-WB",
                "barcode": "BASELINE-BARCODE",
                "source_role": "ACCEPTED_MATRIX_WB_FACT",
                "source_locator": "accepted_matrix",
                "source_file": self.applier.ACCEPTED_MATRIX_FILENAME,
                "source_sha256": self.applier.ACCEPTED_MATRIX_SHA256,
                "matrix_artwork_index": 0,
                "matrix_record_index": 0,
            }
        }
        scanned = [
            {
                "seller_article": baseline_article,
                "wb_article": "BASELINE-WB",
                "barcode": "BASELINE-BARCODE",
                "source_file": "part-1.xlsx",
                "source_sheet": "Товары",
                "source_row": 5,
            },
            {
                "seller_article": new_article,
                "wb_article": "NEW-WB",
                "barcode": "NEW-BARCODE",
                "source_file": "part-2.xlsx",
                "source_sheet": "Товары",
                "source_row": 6,
            },
            {
                "seller_article": new_article.replace("х", "x"),
                "wb_article": "NEAR-WB",
                "barcode": "NEAR-BARCODE",
                "source_file": "part-3.xlsx",
                "source_sheet": "Товары",
                "source_row": 7,
            },
        ]
        merged = self.applier._merge_registered_wb_records(
            baseline,
            scanned,
            {baseline_article, new_article},
        )
        self.assertEqual(set(merged), {baseline_article, new_article})
        self.assertEqual(merged[baseline_article]["wb_article"], "BASELINE-WB")
        self.assertEqual(merged[new_article]["wb_article"], "NEW-WB")
        self.assertEqual(
            merged[new_article]["source_role"],
            self.applier.REGISTERED_WB_SOURCE_ROLE,
        )

    def test_registered_wb_unique_symbol_equivalent_fallback_is_explicit(self) -> None:
        target = "SYNTH 900001(20х30)"
        source = "SYNTH-900001 20×30"
        sources = [
            {
                "seller_article": source,
                "wb_article": "NEW-WB",
                "barcode": "NEW-BARCODE",
                "source_file": "part-1.xlsx",
                "source_sheet": "Товары",
                "source_row": 5,
            }
        ]
        merged = self.applier._merge_registered_wb_records(
            {},
            sources,
            {target},
            global_preflight=global_preflight(
                self.applier,
                {target},
                sources,
            ),
        )
        self.assertEqual(set(merged), {target})
        self.assertEqual(merged[target]["source_seller_article"], source)
        self.assertEqual(
            merged[target]["seller_article_match_method"],
            "UNIQUE_SYMBOL_EQUIVALENT",
        )

    def test_registered_wb_symbol_equivalence_ambiguity_fails_closed(self) -> None:
        target = "SYNTH 900001(20х30)"
        sources = [
            {
                "seller_article": "SYNTH-900001 20×30",
                "wb_article": "WB-1",
                "barcode": "BARCODE-1",
            },
            {
                "seller_article": "SYNTH/900001*20x30",
                "wb_article": "WB-2",
                "barcode": "BARCODE-2",
            },
        ]
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._merge_registered_wb_records(
                {},
                sources,
                {target},
                global_preflight=global_preflight(
                    self.applier,
                    {target},
                    sources,
                ),
            )
        self.assertEqual(
            caught.exception.code,
            "WB_SOURCE_SYMBOL_EQUIVALENCE_AMBIGUOUS",
        )

    def test_symbol_equivalence_requires_global_preflight(self) -> None:
        target = "SYNTH 900001(20х30)"
        source = {
            "seller_article": "SYNTH-900001 20×30",
            "wb_article": "WB-1",
            "barcode": "BARCODE-1",
        }
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._merge_registered_wb_records(
                {},
                [source],
                {target},
            )
        self.assertEqual(
            caught.exception.code,
            "WB_SOURCE_SYMBOL_EQUIVALENCE_PREFLIGHT_REQUIRED",
        )

    def test_fallback_binding_uses_non_exact_top_level_source_label(self) -> None:
        target = "SYNTH 900001(20х30)"
        source = {
            "seller_article": "SYNTH-900001 20×30",
            "wb_article": "WB-1",
            "barcode": "BARCODE-1",
            "source_file": "part-1.xlsx",
            "source_sheet": "Товары",
            "source_row": 5,
        }
        merged = self.applier._merge_registered_wb_records(
            {},
            [source],
            {target},
            global_preflight=global_preflight(
                self.applier,
                {target},
                [source],
            ),
        )
        rows = []
        for index, (width, height) in enumerate(
            ((10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70))
        ):
            article = f"SYNTH 900001({width}х{height})"
            rows.append(
                {
                    "artwork_id": 900001,
                    "format": "VERTICAL",
                    "width_cm": width,
                    "height_cm": height,
                    "display_size": f"{width}×{height}",
                    "source_size": f"{width}х{height}",
                    "seller_article": article,
                    "source_file": "upload.xlsx",
                    "matrix_artwork_index": 0,
                    "matrix_record_index": index,
                }
            )
        variants = self.applier._build_bindings(
            {
                "artworks": [
                    {
                        "artwork_id": 900001,
                        "group_profile_id": "SYNTH",
                    }
                ]
            },
            rows,
            merged,
        )[900001]["variants"]
        selected = next(item for item in variants if item["seller_article"] == target)
        self.assertEqual(
            selected["source"],
            "AUTHORITATIVE_UPLOAD_EXCEL_AND_UNIQUE_SYMBOL_EQUIVALENT_WB_JOIN",
        )

    def test_global_target_ambiguity_fails_closed(self) -> None:
        first = "SYNTH 900001(20х30)"
        second = "SYNTH-900001 20×30"
        source = {
            "seller_article": "SYNTH/900001*20x30",
            "wb_article": "WB-1",
            "barcode": "BARCODE-1",
        }
        preflight = global_preflight(
            self.applier,
            {first, second},
            [source],
        )
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._merge_registered_wb_records(
                {},
                [source],
                {first},
                global_preflight=preflight,
            )
        self.assertEqual(
            caught.exception.code,
            "WB_SOURCE_SYMBOL_EQUIVALENCE_AMBIGUOUS",
        )

    def test_global_wb_article_and_barcode_duplicates_fail_closed(self) -> None:
        base = [
            {
                "seller_article": "SYNTH 900001(20х30)",
                "wb_article": "WB-1",
                "barcode": "BARCODE-1",
            },
            {
                "seller_article": "SYNTH 900002(20х30)",
                "wb_article": "WB-2",
                "barcode": "BARCODE-2",
            },
        ]
        for field, code in (
            ("wb_article", "WB_SOURCE_WB_ARTICLE_DUPLICATE"),
            ("barcode", "WB_SOURCE_BARCODE_DUPLICATE"),
        ):
            with self.subTest(field=field):
                records = copy.deepcopy(base)
                records[1][field] = records[0][field]
                with self.assertRaises(
                    self.applier.binding_runtime.BindingSafetyError
                ) as caught:
                    global_preflight(
                        self.applier,
                        {item["seller_article"] for item in records},
                        records,
                    )
                self.assertEqual(caught.exception.code, code)

    def test_registered_wb_source_conflict_and_partial_pair_fail_closed(self) -> None:
        article = "SYNTH 900001 10х20"
        baseline = {
            article: {
                "seller_article": article,
                "wb_article": "BASELINE-WB",
                "barcode": "BASELINE-BARCODE",
                "source_role": "ACCEPTED_MATRIX_WB_FACT",
                "source_locator": "accepted_matrix",
                "source_file": self.applier.ACCEPTED_MATRIX_FILENAME,
                "source_sha256": self.applier.ACCEPTED_MATRIX_SHA256,
                "matrix_artwork_index": 0,
                "matrix_record_index": 0,
            }
        }
        with self.assertRaises(self.applier.binding_runtime.BindingSafetyError) as caught:
            self.applier._merge_registered_wb_records(
                baseline,
                [
                    {
                        "seller_article": article,
                        "wb_article": "DIFFERENT-WB",
                        "barcode": "BASELINE-BARCODE",
                    }
                ],
                {article},
            )
        self.assertEqual(caught.exception.code, "WB_SOURCE_ACCEPTED_IDENTITY_CONFLICT")

        with self.assertRaises(self.applier.binding_runtime.BindingSafetyError) as caught:
            self.applier._merge_registered_wb_records(
                {},
                [{"seller_article": article, "wb_article": "NEW-WB", "barcode": None}],
                {article},
            )
        self.assertEqual(caught.exception.code, "WB_SOURCE_PARTIAL_IDENTITY")

    def test_registered_wb_source_set_is_closed_and_hash_verified(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            first = root / "part-1.xlsx"
            second = root / "part-2.xlsx"
            first.write_bytes(b"FIRST")
            second.write_bytes(b"SECOND")
            manifest = {
                "wb_store_exports": {
                    "file_count": 2,
                    "file_set_closed": True,
                    "record_count": 2,
                    "sheet": self.applier.PRODUCT_SHEET_NAME,
                    "header_row": self.applier.WORKBOOK_HEADER_ROW,
                    "instruction_row": self.applier.WORKBOOK_INSTRUCTION_ROW,
                    "first_data_row": self.applier.WORKBOOK_FIRST_DATA_ROW,
                    "openpyxl_read_contract": (
                        "FULL_WORKBOOK_MODE_REQUIRED_STALE_DIMENSIONS_MUST_NOT_TRUNCATE_ROWS"
                    ),
                    "files": [
                        {
                            "name": first.name,
                            "bytes": first.stat().st_size,
                            "sha256": hashlib.sha256(first.read_bytes()).hexdigest(),
                            "record_count": 1,
                        },
                        {
                            "name": second.name,
                            "bytes": second.stat().st_size,
                            "sha256": hashlib.sha256(second.read_bytes()).hexdigest(),
                            "record_count": 1,
                        },
                    ],
                }
            }
            with patch.object(
                self.applier,
                "_load_registered_source_index",
                return_value=manifest,
            ):
                inputs = self.applier._registered_wb_export_inputs(root)
                self.assertEqual([item.name for item in inputs], [first.name, second.name])
                self.assertEqual([item.content for item in inputs], [b"FIRST", b"SECOND"])
                (root / "unexpected.xlsx").write_bytes(b"EXTRA")
                with self.assertRaises(
                    self.applier.binding_runtime.BindingSafetyError
                ) as caught:
                    self.applier._registered_wb_export_inputs(root)
            self.assertEqual(caught.exception.code, "WB_SOURCE_FILE_SET_MISMATCH")

    def test_registered_source_chain_v3_to_v2_to_v1_is_verified(self) -> None:
        current, base, root = self.applier._load_registered_source_chain(
            self.applier.REGISTERED_SOURCE_INDEX_PATH
        )
        self.assertEqual(
            {
                key: current[key]
                for key in self.applier.REGISTERED_SOURCE_INDEX_CONTRACT
            },
            self.applier.REGISTERED_SOURCE_INDEX_CONTRACT,
        )
        self.assertEqual(
            {
                key: base[key]
                for key in self.applier.REGISTERED_SOURCE_BASE_INDEX_CONTRACT
            },
            self.applier.REGISTERED_SOURCE_BASE_INDEX_CONTRACT,
        )
        self.assertEqual(
            {
                key: root[key]
                for key in self.applier.REGISTERED_SOURCE_ROOT_INDEX_CONTRACT
            },
            self.applier.REGISTERED_SOURCE_ROOT_INDEX_CONTRACT,
        )

    def test_registered_wb_scan_uses_verified_bytes_after_path_swap(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            workbook = root / "part-1.xlsx"
            original = b"ORIGINAL"
            replacement = b"MUTATED!"
            self.assertEqual(len(original), len(replacement))
            workbook.write_bytes(original)
            manifest = {
                "wb_store_exports": {
                    "file_count": 1,
                    "file_set_closed": True,
                    "record_count": 1,
                    "sheet": self.applier.PRODUCT_SHEET_NAME,
                    "header_row": self.applier.WORKBOOK_HEADER_ROW,
                    "instruction_row": self.applier.WORKBOOK_INSTRUCTION_ROW,
                    "first_data_row": self.applier.WORKBOOK_FIRST_DATA_ROW,
                    "openpyxl_read_contract": (
                        "FULL_WORKBOOK_MODE_REQUIRED_STALE_DIMENSIONS_MUST_NOT_TRUNCATE_ROWS"
                    ),
                    "files": [
                        {
                            "name": workbook.name,
                            "bytes": len(original),
                            "sha256": hashlib.sha256(original).hexdigest(),
                            "record_count": 1,
                        }
                    ],
                }
            }
            observed_workbook_bytes = []

            class SyntheticCell:
                def __init__(self, value, number_format="General"):
                    self.value = value
                    self.number_format = number_format

            class SyntheticWorksheet:
                title = self.applier.PRODUCT_SHEET_NAME
                rows = {
                    3: (
                        SyntheticCell(self.applier.SELLER_HEADER),
                        SyntheticCell(self.applier.WB_HEADER),
                        SyntheticCell(self.applier.BARCODE_HEADER),
                    ),
                    4: (
                        SyntheticCell(self.applier.SELLER_INSTRUCTION),
                        SyntheticCell(self.applier.WB_INSTRUCTION),
                        SyntheticCell(""),
                    ),
                    5: (
                        SyntheticCell("SYNTH 900002(20х30)"),
                        SyntheticCell(123456),
                        SyntheticCell("0001234567890"),
                    ),
                }

                def iter_rows(self, *, min_row=1, max_row=None, values_only=False):
                    final_row = max_row if max_row is not None else max(self.rows)
                    for row_number in range(min_row, final_row + 1):
                        yield self.rows.get(row_number, ())

            class SyntheticWorkbook:
                sheetnames = [self.applier.PRODUCT_SHEET_NAME]

                def __init__(self):
                    self.sheet = SyntheticWorksheet()

                def __getitem__(self, name):
                    self.assert_name = name
                    return self.sheet

                @staticmethod
                def close():
                    return None

            def load_workbook(stream, *, read_only, data_only):
                workbook.write_bytes(replacement)
                observed_workbook_bytes.append(stream.getvalue())
                self.assertFalse(read_only)
                self.assertTrue(data_only)
                return SyntheticWorkbook()

            fake_openpyxl = types.ModuleType("openpyxl")
            fake_openpyxl.load_workbook = load_workbook

            with patch.object(
                self.applier,
                "_load_registered_source_index",
                return_value=manifest,
            ), patch.dict(sys.modules, {"openpyxl": fake_openpyxl}):
                records = self.applier._scan_registered_wb_exports(
                    root,
                    {900001},
                )
            self.assertEqual(records, [])
            self.assertEqual(observed_workbook_bytes, [original])
            self.assertEqual(workbook.read_bytes(), replacement)

    def test_full_workbook_scan_is_not_truncated_by_stale_dimension(self) -> None:
        from io import BytesIO
        from zipfile import ZIP_DEFLATED, ZipFile

        from openpyxl import Workbook

        stream = BytesIO()
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Товары"
        worksheet.cell(3, 1, self.applier.SELLER_HEADER)
        worksheet.cell(3, 2, self.applier.WB_HEADER)
        worksheet.cell(3, 3, self.applier.BARCODE_HEADER)
        worksheet.cell(4, 1, self.applier.SELLER_INSTRUCTION)
        worksheet.cell(4, 2, self.applier.WB_INSTRUCTION)
        worksheet.cell(5, 1, "SYNTH 900002(20х30)")
        worksheet.cell(5, 2, 900002)
        worksheet.cell(5, 3, "0000000000002")
        worksheet.cell(1505, 1, "SYNTH 900001(20х30)")
        worksheet.cell(1505, 2, "SYNTHETIC-WB")
        worksheet.cell(1505, 3, "SYNTHETIC-BARCODE")
        workbook.save(stream)
        workbook.close()

        stale = BytesIO()
        with ZipFile(BytesIO(stream.getvalue()), "r") as source_zip, ZipFile(
            stale,
            "w",
            compression=ZIP_DEFLATED,
        ) as target_zip:
            for info in source_zip.infolist():
                content = source_zip.read(info.filename)
                if info.filename == "xl/worksheets/sheet1.xml":
                    content = content.replace(
                        b'<dimension ref="A1:C1505"/>',
                        b'<dimension ref="A1:C1000"/>',
                    )
                target_zip.writestr(info, content)

        records = self.applier._scan_workbook(
            self.applier.ImmutableWorkbookSource(
                name="stale-dimension.xlsx",
                content=stale.getvalue(),
            ),
            {900001},
            "WB_CABINET_EXPORT",
        )
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["source_row"], 1505)
        self.assertEqual(records[0]["wb_article"], "SYNTHETIC-WB")

    def test_instruction_row_is_validated_and_never_returned_as_product(self) -> None:
        records = self.applier._scan_workbook_identity_records(
            self._synthetic_workbook_source(),
            "WB_CABINET_EXPORT",
        )
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["source_row"], self.applier.WORKBOOK_FIRST_DATA_ROW)
        self.assertNotEqual(records[0]["seller_article"], self.applier.SELLER_INSTRUCTION)

        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                self._synthetic_workbook_source(
                    seller_instruction="SYNTHETIC WRONG INSTRUCTION"
                ),
                "WB_CABINET_EXPORT",
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_INSTRUCTION_ROW_INVALID")

    def test_exact_header_and_first_data_row_fail_closed(self) -> None:
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                self._synthetic_workbook_source(
                    seller_header="Артикул продавца изменён"
                ),
                "WB_CABINET_EXPORT",
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_HEADER_INVALID")

        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                self._synthetic_workbook_source(data_row=6),
                "WB_CABINET_EXPORT",
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_FIRST_DATA_ROW_INVALID")

    def test_identity_headers_reject_leading_and_trailing_spaces(self) -> None:
        cases = (
            (
                "seller_article",
                "WB_CABINET_EXPORT",
                "seller_header",
                self.applier.SELLER_HEADER,
            ),
            (
                "wb_article",
                "WB_CABINET_EXPORT",
                "wb_header",
                self.applier.WB_HEADER,
            ),
            (
                "wb_barcode",
                "WB_CABINET_EXPORT",
                "barcode_header",
                self.applier.BARCODE_HEADER,
            ),
            (
                "upload_barcodes",
                "PRODUCT_UPLOAD_EXCEL",
                "barcode_header",
                self.applier.BARCODES_HEADER,
            ),
        )
        for case, source_role, argument, exact_header in cases:
            for position, altered_header in (
                ("leading", f" {exact_header}"),
                ("trailing", f"{exact_header} "),
            ):
                source = self._synthetic_workbook_source(
                    source_role=source_role,
                    **{argument: altered_header},
                )
                with self.subTest(
                    case=case,
                    position=position,
                ), self.assertRaises(
                    self.applier.binding_runtime.BindingSafetyError
                ) as caught:
                    self.applier._scan_workbook_identity_records(
                        source,
                        source_role,
                    )
                self.assertEqual(
                    caught.exception.code,
                    "WORKBOOK_HEADER_NOT_EXACT",
                )

    def test_workbook_identifiers_preserve_text_and_reject_lossy_numeric_cells(self) -> None:
        records = self.applier._scan_workbook_identity_records(
            self._synthetic_workbook_source(
                wb_article=123456,
                barcode="0001234567890",
            ),
            "WB_CABINET_EXPORT",
        )
        self.assertEqual(records[0]["wb_article"], "123456")
        self.assertEqual(records[0]["barcode"], "0001234567890")

        for field_values in (
            {"wb_article": 123456.5},
            {"barcode": 1234567890},
        ):
            with self.subTest(field_values=field_values), self.assertRaises(
                self.applier.binding_runtime.BindingSafetyError
            ) as caught:
                self.applier._scan_workbook_identity_records(
                    self._synthetic_workbook_source(**field_values),
                    "WB_CABINET_EXPORT",
                )
            self.assertEqual(caught.exception.code, "WORKBOOK_IDENTIFIER_TYPE_UNSAFE")

        class FormattedNumericCell:
            value = 123
            number_format = "000000"

        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._workbook_identifier_text(
                FormattedNumericCell(),
                "wb_article",
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_IDENTIFIER_TYPE_UNSAFE")

    def test_sixteen_digit_numeric_wb_article_fails_closed(self) -> None:
        class SixteenDigitCell:
            value = 1_234_567_890_123_456
            number_format = "General"

        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._workbook_identifier_text(
                SixteenDigitCell(),
                "wb_article",
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_IDENTIFIER_TYPE_UNSAFE")

    def test_streaming_upload_scan_requires_and_checks_registered_row_count(self) -> None:
        source = self._synthetic_workbook_source(
            source_role="PRODUCT_UPLOAD_EXCEL",
            wb_article=None,
            barcode=None,
        )
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                source,
                "PRODUCT_UPLOAD_EXCEL",
                full_workbook_mode=False,
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_STREAMING_ROW_COUNT_REQUIRED")

        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                source,
                "PRODUCT_UPLOAD_EXCEL",
                full_workbook_mode=False,
                expected_data_rows=2,
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_SOURCE_ROW_COUNT_MISMATCH")

    def test_owner_review_fields_are_read_only_from_exact_header_row(self) -> None:
        source = self._synthetic_workbook_source(
            source_role="PRODUCT_UPLOAD_EXCEL",
            wb_article=None,
            barcode=None,
            owner_fields=True,
        )
        # openpyxl serializes a synthetic empty-string cell as a missing cell;
        # the registered upload workbooks themselves expose the exact "" value.
        with patch.dict(
            self.applier.OWNER_REVIEW_INSTRUCTION_CONTRACT,
            {self.applier.PRICE_HEADER: None},
        ):
            records = self.applier._scan_workbook_identity_records(
                source,
                "PRODUCT_UPLOAD_EXCEL",
                include_owner_review_fields=True,
            )
        self.assertEqual(len(records), 1)
        fields = records[0]["source_bound_fields"]
        self.assertEqual(set(fields), set(self.applier.UPLOAD_OWNER_REVIEW_HEADERS))
        self.assertEqual(
            fields[self.applier.ITEM_HEIGHT_HEADER],
            {"value": 1, "value_type": "integer"},
        )
        self.assertEqual(
            fields[self.applier.PACKAGE_HEIGHT_HEADER],
            {"value": 2, "value_type": "integer"},
        )

    def test_owner_review_missing_or_duplicate_header_fails_closed(self) -> None:
        for source, source_role, expected_code in (
            (
                self._synthetic_workbook_source(
                    source_role="PRODUCT_UPLOAD_EXCEL",
                    wb_article=None,
                    barcode=None,
                    owner_fields=True,
                    missing_owner_header=self.applier.PACKAGE_WIDTH_HEADER,
                ),
                "PRODUCT_UPLOAD_EXCEL",
                "WORKBOOK_SOURCE_FIELD_HEADER_MISSING",
            ),
            (
                self._synthetic_workbook_source(
                    owner_fields=True,
                    duplicate_owner_header=self.applier.PACKAGE_WIDTH_HEADER,
                ),
                "WB_CABINET_EXPORT",
                "WORKBOOK_HEADER_DUPLICATE",
            ),
        ):
            with self.subTest(expected_code=expected_code), self.assertRaises(
                self.applier.binding_runtime.BindingSafetyError
            ) as caught:
                self.applier._scan_workbook_identity_records(
                    source,
                    source_role,
                    include_owner_review_fields=True,
                )
            self.assertEqual(caught.exception.code, expected_code)

    def test_owner_review_rejects_unsupported_source_value_type(self) -> None:
        import datetime

        source = self._synthetic_workbook_source(
            owner_fields=True,
            owner_overrides={
                self.applier.PACKAGE_CONTENTS_HEADER: datetime.date(2026, 9, 4)
            },
        )
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._scan_workbook_identity_records(
                source,
                "WB_CABINET_EXPORT",
                include_owner_review_fields=True,
            )
        self.assertEqual(caught.exception.code, "WORKBOOK_SOURCE_FIELD_TYPE_UNSAFE")

    def test_owner_review_headers_require_exact_raw_strings(self) -> None:
        for field in self.applier.OWNER_REVIEW_PRODUCT_FIELDS:
            source = self._synthetic_workbook_source(
                source_role="PRODUCT_UPLOAD_EXCEL",
                wb_article=None,
                barcode=None,
                owner_fields=True,
                owner_header_overrides={field: f" {field}"},
            )
            with self.subTest(field=field), self.assertRaises(
                self.applier.binding_runtime.BindingSafetyError
            ) as caught:
                self.applier._scan_workbook_identity_records(
                    source,
                    "PRODUCT_UPLOAD_EXCEL",
                    include_owner_review_fields=True,
                )
            self.assertEqual(
                caught.exception.code,
                "WORKBOOK_SOURCE_FIELD_HEADER_NOT_EXACT",
            )

    def test_owner_review_instructions_follow_exact_closed_schema(self) -> None:
        cases = (
            (
                "PRODUCT_UPLOAD_EXCEL",
                self.applier.UPLOAD_OWNER_REVIEW_HEADERS
                - {self.applier.PACKED_WEIGHT_HEADER},
            ),
            (
                "WB_CABINET_EXPORT",
                self.applier.WB_OWNER_REVIEW_HEADERS,
            ),
        )
        for source_role, fields in cases:
            for field in fields:
                source = self._synthetic_workbook_source(
                    source_role=source_role,
                    wb_article=None
                    if source_role == "PRODUCT_UPLOAD_EXCEL"
                    else 123456,
                    barcode=None
                    if source_role == "PRODUCT_UPLOAD_EXCEL"
                    else "0001234567890",
                    owner_fields=True,
                    owner_instruction_overrides={field: "Посторонняя инструкция"},
                )
                contract_patch = (
                    {self.applier.PRICE_HEADER: None}
                    if source_role == "PRODUCT_UPLOAD_EXCEL"
                    else {}
                )
                with patch.dict(
                    self.applier.OWNER_REVIEW_INSTRUCTION_CONTRACT,
                    contract_patch,
                ), self.subTest(
                    source_role=source_role,
                    field=field,
                ), self.assertRaises(
                    self.applier.binding_runtime.BindingSafetyError
                ) as caught:
                    self.applier._scan_workbook_identity_records(
                        source,
                        source_role,
                        include_owner_review_fields=True,
                    )
                self.assertEqual(
                    caught.exception.code,
                    "WORKBOOK_SOURCE_FIELD_INSTRUCTION_INVALID",
                )

    def test_upload_packed_weight_marker_contract_fails_closed(self) -> None:
        cases = {
            "zero_markers": (None, None),
            "two_markers": (
                self.applier.PACKED_WEIGHT_INSTRUCTION,
                self.applier.PACKED_WEIGHT_INSTRUCTION,
            ),
            "three_duplicate_headers": (
                None,
                None,
                self.applier.PACKED_WEIGHT_INSTRUCTION,
            ),
            "foreign_instruction": (None, "Единица измерения: г"),
        }
        for case, instructions in cases.items():
            source = self._synthetic_workbook_source(
                source_role="PRODUCT_UPLOAD_EXCEL",
                wb_article=None,
                barcode=None,
                owner_fields=True,
                packed_weight_instructions=instructions,
            )
            with self.subTest(case=case), self.assertRaises(
                self.applier.binding_runtime.BindingSafetyError
            ) as caught:
                self.applier._scan_workbook_identity_records(
                    source,
                    "PRODUCT_UPLOAD_EXCEL",
                    include_owner_review_fields=True,
                )
            self.assertEqual(
                caught.exception.code,
                "WORKBOOK_SOURCE_FIELD_HEADER_AMBIGUOUS",
            )

    def test_registered_upload_catalog_scan_uses_streaming_mode(self) -> None:
        workbook_input = self.applier.ImmutableWorkbookSource(
            name="upload.xlsx",
            content=b"SYNTHETIC",
        )
        root_index = {
            "planned_upload_catalogs": {
                "files": [
                    {
                        "name": workbook_input.name,
                        "seller_article_rows": 1,
                    }
                ],
                "seller_article_rows": 1,
            }
        }
        observed_modes = []

        def scan_identity(
            source,
            source_role,
            *,
            full_workbook_mode=True,
            expected_data_rows=None,
        ):
            self.assertIs(source, workbook_input)
            self.assertEqual(source_role, "PRODUCT_UPLOAD_EXCEL")
            observed_modes.append(full_workbook_mode)
            self.assertEqual(expected_data_rows, 1)
            return [
                {
                    "seller_article": "КИ1042(28х35)",
                    "source_role": source_role,
                    "source_file": workbook_input.name,
                    "source_sheet": "Товары",
                    "source_row": 5,
                    "wb_article": None,
                    "barcode": None,
                }
            ]

        with patch.object(
            self.applier,
            "_registered_upload_catalog_inputs",
            return_value=(workbook_input,),
        ), patch.object(
            self.applier,
            "_scan_workbook_identity_records",
            side_effect=scan_identity,
        ):
            records = self.applier._scan_registered_upload_catalogs(
                Path("unused"),
                root_index,
            )

        self.assertEqual(observed_modes, [False])
        self.assertEqual([record["seller_article"] for record in records], ["КИ1042(28х35)"])

    def test_baseline_provenance_is_pinned_and_fail_closed(self) -> None:
        article = "SYNTH 900001 10х20"
        baseline = {
            article: {
                "seller_article": article,
                "wb_article": "BASELINE-WB",
                "barcode": "BASELINE-BARCODE",
                "source_role": "ACCEPTED_MATRIX_WB_FACT",
                "source_locator": "accepted_matrix",
                "source_file": self.applier.ACCEPTED_MATRIX_FILENAME,
                "source_sha256": self.applier.ACCEPTED_MATRIX_SHA256,
                "matrix_artwork_index": 0,
                "matrix_record_index": 0,
            }
        }
        for field, invalid_value in (
            ("source_locator", "wb_export_file"),
            ("source_sha256", "0" * 64),
            ("barcode", None),
        ):
            with self.subTest(field=field):
                invalid = copy.deepcopy(baseline)
                invalid[article][field] = invalid_value
                with self.assertRaises(
                    self.applier.binding_runtime.BindingSafetyError
                ) as caught:
                    self.applier._merge_registered_wb_records(
                        invalid,
                        [],
                        {article},
                    )
                self.assertEqual(
                    caught.exception.code,
                    "WB_BASELINE_PROVENANCE_INVALID",
                )


if __name__ == "__main__":
    unittest.main()
