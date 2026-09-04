from __future__ import annotations

import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"

import sys

sys.path.insert(0, str(PIPELINE))

import profile_size_wb_binding_applier_v1 as applier  # noqa: E402
import validate_catalog_grouping_v1 as catalog_validator  # noqa: E402


SIZES = ("35х28", "20х30", "30х40", "40х50", "50х60", "60х70")


def _matrix() -> dict:
    artworks = []
    for artwork_id in range(900001, 900016):
        artworks.append(
            {
                "artwork_id": artwork_id,
                "group_profile_id": "SYNTH-PROFILE",
                "seller_type": "КИ",
                "confirmed_formats": ["VERTICAL"],
                "format_count": 1,
                "media_master_assets": 16,
                "size_records": [
                    {
                        "size_cm": size,
                        "seller_article": f"КИ{artwork_id}({size})",
                        "source_file": "upload.xlsx",
                        "wb_article": None,
                        "barcode": None,
                        "wb_status": "WB_NOT_ASSIGNED_YET",
                    }
                    for size in SIZES
                ],
            }
        )
    return {
        **applier.ACCEPTED_MATRIX_CONTRACT,
        "summary": {
            "selected_artworks": 15,
            "planned_artwork_size_records": 90,
        },
        "artworks": artworks,
    }


def _source_records(matrix: dict, source_role: str, source_file: str) -> list[dict]:
    records = []
    for artwork in matrix["artworks"]:
        for item in artwork["size_records"]:
            index = len(records)
            records.append(
                {
                    "seller_article": item["seller_article"],
                    "source_role": source_role,
                    "source_file": source_file,
                    "source_sheet": applier.PRODUCT_SHEET_NAME,
                    "source_row": applier.WORKBOOK_FIRST_DATA_ROW + index,
                    "wb_article": f"WB-{index + 1:06d}"
                    if source_role == "WB_CABINET_EXPORT"
                    else None,
                    "barcode": f"4600000{index + 1:06d}"
                    if source_role == "WB_CABINET_EXPORT"
                    else None,
                }
            )
    return records


class CatalogSourceReceiptIntegrationTests(unittest.TestCase):
    def test_canonical_receipt_is_accepted_by_current_catalog_validator(self) -> None:
        receipt_path = PIPELINE / applier.CATALOG_SOURCE_RECEIPT_FILENAME
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt_id, receipt_sha256, sku_by_article = (
            catalog_validator._validate_receipt(receipt)
        )
        self.assertEqual(receipt_id, applier.CATALOG_SOURCE_RECEIPT_ID)
        self.assertEqual(receipt_sha256, receipt["receipt_sha256"])
        self.assertEqual(len(sku_by_article), 90)
        self.assertEqual(
            receipt["intended_source_pipeline_sha256"],
            applier.HISTORICAL_CATALOG_SOURCE_RECEIPT_PIPELINE_SHA256,
        )

    def _fixture(self, root: Path):
        upload_directory = root / "upload"
        wb_directory = root / "wb"
        upload_directory.mkdir()
        wb_directory.mkdir()
        upload_path = upload_directory / "upload.xlsx"
        wb_path = wb_directory / "wb.xlsx"
        upload_path.write_bytes(b"SYNTHETIC-UPLOAD-XLSX")
        wb_path.write_bytes(b"SYNTHETIC-WB-XLSX")

        matrix = _matrix()
        matrix_path = root / applier.ACCEPTED_MATRIX_FILENAME
        matrix_path.write_text(
            json.dumps(matrix, ensure_ascii=False),
            encoding="utf-8",
        )
        root_index = {
            "planned_upload_catalogs": {
                "file_count": 1,
                "seller_article_rows": 90,
                "files": [
                    {
                        "name": upload_path.name,
                        "bytes": upload_path.stat().st_size,
                        "sha256": hashlib.sha256(
                            upload_path.read_bytes()
                        ).hexdigest(),
                        "seller_article_rows": 90,
                    }
                ],
            }
        }
        current_index = {
            "wb_store_exports": {
                "file_count": 1,
                "file_set_closed": True,
                "record_count": 90,
                "sheet": applier.PRODUCT_SHEET_NAME,
                "header_row": applier.WORKBOOK_HEADER_ROW,
                "instruction_row": applier.WORKBOOK_INSTRUCTION_ROW,
                "first_data_row": applier.WORKBOOK_FIRST_DATA_ROW,
                "openpyxl_read_contract": (
                    "FULL_WORKBOOK_MODE_REQUIRED_STALE_DIMENSIONS_MUST_NOT_TRUNCATE_ROWS"
                ),
                "files": [
                    {
                        "name": wb_path.name,
                        "bytes": wb_path.stat().st_size,
                        "sha256": hashlib.sha256(wb_path.read_bytes()).hexdigest(),
                        "record_count": 90,
                    }
                ],
            }
        }
        upload_records = _source_records(
            matrix,
            "PRODUCT_UPLOAD_EXCEL",
            upload_path.name,
        )
        wb_records = _source_records(
            matrix,
            "WB_CABINET_EXPORT",
            wb_path.name,
        )
        return {
            "upload_directory": upload_directory,
            "wb_directory": wb_directory,
            "upload_path": upload_path,
            "wb_path": wb_path,
            "matrix_path": matrix_path,
            "matrix_sha256": hashlib.sha256(matrix_path.read_bytes()).hexdigest(),
            "root_index": root_index,
            "current_index": current_index,
            "upload_records": upload_records,
            "wb_records": wb_records,
        }

    def _build(self, fixture: dict, scanner):
        compatible_scanner_sha256 = hashlib.sha256(
            Path(applier.__file__).read_bytes()
        ).hexdigest()
        with patch.multiple(
            applier,
            ACCEPTED_MATRIX_PATH=fixture["matrix_path"],
            ACCEPTED_MATRIX_SHA256=fixture["matrix_sha256"],
            HISTORICAL_CATALOG_SOURCE_RECEIPT_PIPELINE_SHA256=(
                compatible_scanner_sha256
            ),
            _load_registered_source_chain=lambda _path: (
                fixture["current_index"],
                {},
                fixture["root_index"],
            ),
            _load_registered_source_index=lambda _path: fixture["current_index"],
        ):
            return applier.build_catalog_source_receipt_selected_90(
                fixture["upload_directory"],
                fixture["wb_directory"],
                identity_scanner=scanner,
            )

    def _review(self, fixture: dict, scanner, seller_article: str):
        with patch.multiple(
            applier,
            _load_registered_source_chain=lambda _path: (
                fixture["current_index"],
                {},
                fixture["root_index"],
            ),
            _load_registered_source_index=lambda _path: fixture["current_index"],
        ):
            return applier.build_owner_review_product_fields(
                fixture["upload_directory"],
                fixture["wb_directory"],
                seller_article,
                identity_scanner=scanner,
            )

    def test_compatible_receipt_builder_uses_full_exact_scan(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            fixture = self._fixture(Path(raw))
            observed = []
            observed_joins = []

            def scanner(
                source,
                source_role,
                *,
                full_workbook_mode,
                expected_data_rows,
            ):
                observed.append(
                    (source_role, full_workbook_mode, expected_data_rows)
                )
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    return fixture["upload_records"]
                return fixture["wb_records"]

            original_merge = applier._merge_registered_wb_records

            def capture_join(*args, **kwargs):
                joined = original_merge(*args, **kwargs)
                observed_joins.append(joined)
                return joined

            with patch.object(
                applier,
                "_merge_registered_wb_records",
                side_effect=capture_join,
            ):
                receipt = self._build(fixture, scanner)

        self.assertEqual(
            observed,
            [
                ("PRODUCT_UPLOAD_EXCEL", True, 90),
                ("WB_CABINET_EXPORT", True, 90),
            ],
        )
        self.assertEqual(receipt["reader_mode"], "full-workbook")
        self.assertEqual(receipt["file_count"], 2)
        self.assertEqual(len(receipt["eligible_skus"]), 90)
        self.assertEqual(len(observed_joins), 1)
        self.assertEqual(set(observed_joins[0]), {
            item["seller_article"]
            for artwork in _matrix()["artworks"]
            for item in artwork["size_records"]
        })
        self.assertTrue(
            all(
                record["seller_article_match_method"] == "EXACT"
                and record["seller_article"] == article
                and record["source_seller_article"] == article
                for article, record in observed_joins[0].items()
            )
        )
        self.assertEqual(receipt["eligible_skus"][0]["exact_size"], "35х28")
        self.assertEqual(receipt["eligible_skus"][0]["orientation"], "vertical")
        self.assertIn(
            "/confirmed_formats/0",
            receipt["eligible_skus"][0]["orientation_evidence_ref"],
        )
        self.assertEqual(
            receipt["intended_source_pipeline_sha256"],
            hashlib.sha256(Path(applier.__file__).read_bytes()).hexdigest(),
        )

    def test_current_receipt_builder_is_blocked_before_source_scan(self) -> None:
        def scanner(*_args, **_kwargs):
            raise AssertionError("receipt migration guard must run before source scan")

        with self.assertRaises(
            applier.binding_runtime.BindingSafetyError
        ) as caught:
            applier.build_catalog_source_receipt_selected_90(
                Path("unused-upload"),
                Path("unused-wb"),
                identity_scanner=scanner,
            )
        self.assertEqual(
            caught.exception.code,
            "CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED",
        )

    def test_receipt_cli_reports_migration_block_without_writer(self) -> None:
        output = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                str(applier.__file__),
                "--catalog-source-receipt-selected-90",
                "--upload-catalog-directory",
                "unused-upload",
                "--wb-export-directory",
                "unused-wb",
            ],
        ), patch.object(
            applier,
            "_write_catalog_source_receipt",
        ) as writer, patch.object(
            applier,
            "_scan_catalog_source_sets",
        ) as scanner, redirect_stdout(output):
            return_code = applier.main()
        payload = json.loads(output.getvalue())
        self.assertEqual(return_code, 2)
        self.assertEqual(payload["status"], "BLOCKED")
        self.assertEqual(
            payload["error_code"],
            "CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED",
        )
        self.assertFalse(payload["writes_performed"])
        writer.assert_not_called()
        scanner.assert_not_called()

    def test_owner_review_cli_never_calls_writer_or_apply(self) -> None:
        review = {
            "status": "READ_ONLY_OWNER_REVIEW",
            "seller_article": "КИ1487(28х35)",
            "fields": [],
            "controls": {"writes_performed": False},
        }
        output = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                str(applier.__file__),
                "--owner-review-product-fields",
                "--seller-article",
                "КИ1487(28х35)",
                "--upload-catalog-directory",
                "upload",
                "--wb-export-directory",
                "wb",
            ],
        ), patch.object(
            applier,
            "build_owner_review_product_fields",
            return_value=review,
        ) as build_review, patch.object(
            applier,
            "_write_catalog_source_receipt",
        ) as writer, patch.object(
            applier,
            "_apply_to_profile_workspaces",
        ) as apply_to_workspaces, redirect_stdout(output):
            return_code = applier.main()
        self.assertEqual(return_code, 0)
        self.assertEqual(json.loads(output.getvalue()), review)
        build_review.assert_called_once_with(
            Path("upload"),
            Path("wb"),
            "КИ1487(28х35)",
        )
        writer.assert_not_called()
        apply_to_workspaces.assert_not_called()

    def test_symbol_equivalent_wb_identity_is_forbidden_in_selected_90(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            fixture = self._fixture(Path(raw))
            fixture["wb_records"][0]["seller_article"] = "КИ900001 35×28"

            def scanner(
                source,
                source_role,
                *,
                full_workbook_mode,
                expected_data_rows,
            ):
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    return fixture["upload_records"]
                return fixture["wb_records"]

            with self.assertRaises(
                applier.binding_runtime.BindingSafetyError
            ) as caught:
                self._build(fixture, scanner)
        self.assertEqual(
            caught.exception.code,
            "CATALOG_RECEIPT_WB_SCOPE_SYMBOL_EQUIVALENT_FORBIDDEN",
        )

    def test_owner_review_uses_full_scan_and_preserves_field_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            fixture = self._fixture(Path(raw))
            upload_values = {
                applier.SELLER_CATEGORY_HEADER: "Картины",
                applier.KIZ_HEADER: "Нет",
                applier.PRICE_HEADER: 1499,
                applier.PACKED_WEIGHT_HEADER: 0.5,
                applier.ITEM_HEIGHT_HEADER: 1,
                applier.PACKAGE_HEIGHT_HEADER: 2,
                applier.PACKAGE_LENGTH_HEADER: 36,
                applier.PACKAGE_WIDTH_HEADER: 29,
                applier.PICTURE_COUNT_HEADER: 1,
                applier.PACKAGE_CONTENTS_HEADER: "Картина — 1 шт.",
                applier.PICTURE_SIZE_HEADER: "28х35 см",
                applier.COUNTRY_HEADER: "Россия",
                applier.FRAGILITY_HEADER: "Хрупкое",
            }
            wb_values = {
                field: value
                for field, value in upload_values.items()
                if field in applier.WB_OWNER_REVIEW_HEADERS
            }
            wb_values[applier.ITEM_HEIGHT_HEADER] = 44

            def typed(value):
                if type(value) is int:
                    value_type = "integer"
                elif type(value) is float:
                    value_type = "decimal"
                else:
                    value_type = "text"
                return {"value": value, "value_type": value_type}

            for record in fixture["upload_records"]:
                record["source_bound_fields"] = {
                    field: typed(value) for field, value in upload_values.items()
                }
            for record in fixture["wb_records"]:
                record["source_bound_fields"] = {
                    field: typed(value) for field, value in wb_values.items()
                }

            observed = []

            def scanner(
                source,
                source_role,
                *,
                full_workbook_mode,
                expected_data_rows,
                include_owner_review_fields,
            ):
                observed.append(
                    (
                        source_role,
                        full_workbook_mode,
                        expected_data_rows,
                        include_owner_review_fields,
                    )
                )
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    return copy.deepcopy(fixture["upload_records"])
                return copy.deepcopy(fixture["wb_records"])

            review = self._review(
                fixture,
                scanner,
                "КИ900001(35х28)",
            )

        self.assertEqual(
            observed,
            [
                ("PRODUCT_UPLOAD_EXCEL", True, 90, True),
                ("WB_CABINET_EXPORT", True, 90, True),
            ],
        )
        self.assertEqual(review["status"], "READ_ONLY_OWNER_REVIEW")
        self.assertEqual(review["field_count"], 13)
        by_field = {item["field"]: item for item in review["fields"]}
        self.assertEqual(by_field[applier.KIZ_HEADER]["value"], "Нет")
        self.assertEqual(by_field[applier.KIZ_HEADER]["authority"], "REGISTERED_UPLOAD_CATALOG")
        self.assertEqual(by_field[applier.SELLER_CATEGORY_HEADER]["authority"], "REGISTERED_WB_STORE_EXPORT")
        self.assertEqual(by_field[applier.ITEM_HEIGHT_HEADER]["value"], 1)
        self.assertEqual(
            by_field[applier.ITEM_HEIGHT_HEADER]["comparison_source"]["value"],
            44,
        )
        self.assertEqual(
            [warning["code"] for warning in review["warnings"]],
            ["KNOWN_LATE_WB_ITEM_HEIGHT_CONFLICT"],
        )
        self.assertTrue(review["controls"]["source_bytes_revalidated_after_read"])
        self.assertFalse(review["controls"]["writes_performed"])

    def test_source_change_during_scan_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            fixture = self._fixture(Path(raw))

            def scanner(
                source,
                source_role,
                *,
                full_workbook_mode,
                expected_data_rows,
            ):
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    fixture["upload_path"].write_bytes(b"CHANGED-DURING-SCAN")
                    return fixture["upload_records"]
                return fixture["wb_records"]

            with self.assertRaises(
                applier.binding_runtime.BindingSafetyError
            ) as caught:
                self._build(fixture, scanner)
        self.assertEqual(
            caught.exception.code,
            "CATALOG_RECEIPT_UPLOAD_SOURCE_FILE_CHANGED",
        )

    def test_receipt_output_never_overwrites_different_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            output = Path(raw) / applier.CATALOG_SOURCE_RECEIPT_FILENAME
            receipt = {"receipt_sha256": "a" * 64}
            with patch.object(applier, "CATALOG_SOURCE_RECEIPT_PATH", output):
                self.assertTrue(applier._write_catalog_source_receipt(receipt))
                self.assertFalse(applier._write_catalog_source_receipt(receipt))
                output.write_bytes(b"DIFFERENT")
                with self.assertRaises(
                    applier.binding_runtime.BindingSafetyError
                ) as caught:
                    applier._write_catalog_source_receipt(receipt)
            self.assertEqual(
                caught.exception.code,
                "CATALOG_RECEIPT_OUTPUT_CONFLICT",
            )


if __name__ == "__main__":
    unittest.main()
