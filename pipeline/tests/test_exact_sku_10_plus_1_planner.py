from __future__ import annotations

import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest.mock import Mock, patch


MODULE_PATH = Path(__file__).resolve().parents[1] / "exact_sku_10_plus_1_planner_v1.py"


def load_planner():
    spec = importlib.util.spec_from_file_location("exact_sku_10_plus_1_planner_v1", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("planner module could not be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PLANNER = load_planner()


def digest(value: str | bytes) -> str:
    encoded = value.encode("utf-8") if isinstance(value, str) else value
    return hashlib.sha256(encoded).hexdigest()


def provenance(role: str, record_id: str) -> dict[str, str]:
    return {
        "source_role": role,
        "record_id": record_id,
        "source_sha256": digest(f"synthetic-provenance:{role}:{record_id}"),
    }


SYNTHETIC_SIZES_AND_ARTICLES = (
    ("SYNTH-SIZE-A-11x13", "SYNTH SKU A 11x13"),
    ("SYNTH-SIZE-B-12\u044514", "SYNTH SKU B 12\u044514"),
    ("SYNTH-SIZE-C-15\u00d717", "SYNTH SKU C 15\u00d717"),
    ("SYNTH-SIZE-D-18x20", " SYNTH SKU D 18x20"),
    ("SYNTH-SIZE-E-21\u044523", "SYNTH  SKU E 21\u044523"),
    ("SYNTH-SIZE-F-24\u00d726", "SYNTH SKU F 24\u00d726 "),
)


def make_valid_input(asset_root: Path, artwork_format: str = "VERTICAL") -> dict:
    media_assets: list[dict] = []
    sku_records: list[dict] = []
    relative_directory = f"masters/synthetic-{artwork_format.lower()}"
    local_directory = asset_root.joinpath(*PurePosixPath(relative_directory).parts)
    local_directory.mkdir(parents=True)

    for slide in PLANNER.SHARED_SLIDES:
        relative_path = f"{relative_directory}/{slide}-shared.png"
        content = f"synthetic:{artwork_format}:shared:{slide}".encode("utf-8")
        asset_root.joinpath(*PurePosixPath(relative_path).parts).write_bytes(content)
        media_assets.append(
            {
                "asset_id": f"SYNTH-ASSET-{artwork_format}-{slide}-SHARED",
                "artwork_id": "SYNTH-ARTWORK-ALPHA",
                "group_profile_id": "SYNTH-PROFILE-ONE",
                "format": artwork_format,
                "slide": slide,
                "size": None,
                "seller_article": None,
                "relative_path": relative_path,
                "sha256": digest(content),
                "provenance": [
                    provenance(
                        "MEDIA_MASTER_ASSET",
                        f"SYNTH-MASTER-{artwork_format}-{slide}-SHARED",
                    )
                ],
            }
        )

    for index, (size, seller_article) in enumerate(SYNTHETIC_SIZES_AND_ARTICLES, start=1):
        relative_path = f"{relative_directory}/06-size-{index}.png"
        content = f"synthetic:{artwork_format}:size:{index}".encode("utf-8")
        asset_root.joinpath(*PurePosixPath(relative_path).parts).write_bytes(content)
        media_assets.append(
            {
                "asset_id": f"SYNTH-ASSET-{artwork_format}-06-{index}",
                "artwork_id": "SYNTH-ARTWORK-ALPHA",
                "group_profile_id": "SYNTH-PROFILE-ONE",
                "format": artwork_format,
                "slide": "06",
                "size": size,
                "seller_article": seller_article,
                "relative_path": relative_path,
                "sha256": digest(content),
                "provenance": [
                    provenance(
                        "MEDIA_MASTER_ASSET",
                        f"SYNTH-MASTER-{artwork_format}-06-{index}",
                    )
                ],
            }
        )
        sku_records.append(
            {
                "sku_id": f"SYNTH-SKU-{artwork_format}-{index}",
                "artwork_id": "SYNTH-ARTWORK-ALPHA",
                "group_profile_id": "SYNTH-PROFILE-ONE",
                "format": artwork_format,
                "size": size,
                "seller_article": seller_article,
                "wb_article": f"SYNTH-WB-{artwork_format}-{index}",
                "barcode": f"SYNTH-BARCODE-{artwork_format}-{index}",
                "wb_assignment_status": "ASSIGNED_EXACT_MATCH",
                "output_directory": f"packages/synthetic-{artwork_format.lower()}-{index}",
                "provenance": [
                    provenance(
                        "WB_CABINET_EXPORT",
                        f"SYNTH-WB-ROW-{artwork_format}-{index}",
                    ),
                    provenance(
                        "PRODUCT_UPLOAD_EXCEL",
                        f"SYNTH-PRODUCT-ROW-{artwork_format}-{index}",
                    ),
                ],
            }
        )

    return {
        "schema_version": PLANNER.INPUT_SCHEMA_VERSION,
        "authority": dict(PLANNER.EXPECTED_AUTHORITY),
        "media_assets": media_assets,
        "sku_records": sku_records,
    }


def assert_error(test_case: unittest.TestCase, code: str, callback) -> None:
    with test_case.assertRaises(PLANNER.PlannerError) as captured:
        callback()
    test_case.assertEqual(captured.exception.code, code)


class ExactSkuTenPlusOnePlannerTests(unittest.TestCase):
    def test_vertical_square_and_horizontal_each_plan_exact_16_to_6_times_11(self) -> None:
        for artwork_format in ("VERTICAL", "SQUARE", "HORIZONTAL"):
            with self.subTest(artwork_format=artwork_format), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                payload = make_valid_input(root, artwork_format)
                plan = PLANNER.build_plan(payload, root)
                self.assertEqual(plan["counts"]["media_master_groups"], 1)
                self.assertEqual(plan["counts"]["media_master_assets"], 16)
                self.assertEqual(plan["counts"]["sku_plans"], 6)
                self.assertEqual(plan["counts"]["release_ready"], 6)
                self.assertEqual(plan["counts"]["release_blocked"], 0)
                for package in plan["packages"]:
                    self.assertEqual(package["format"], artwork_format)
                    self.assertEqual(package["package_asset_count"], 11)
                    self.assertEqual(
                        [asset["slide"] for asset in package["assets"]],
                        list(PLANNER.PACKAGE_SLIDES),
                    )
                    size_asset = package["assets"][5]
                    source_asset = next(
                        item
                        for item in payload["media_assets"]
                        if item["asset_id"] == size_asset["asset_id"]
                    )
                    self.assertEqual(source_asset["seller_article"], package["seller_article"])
                    self.assertEqual(source_asset["size"], package["size"])

    def test_current_six_size_rule_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"].pop()
            assert_error(
                self,
                "MEDIA_MASTER_MUST_HAVE_6_EXACT_SKUS",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_wrong_size_slide_number_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            size_asset = next(item for item in payload["media_assets"] if item["slide"] == "06")
            size_asset["slide"] = "11"
            assert_error(
                self,
                "SHARED_SLIDE_HAS_SIZE_IDENTITY",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_cross_format_join_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root, "VERTICAL")
            payload["sku_records"][0]["format"] = "HORIZONTAL"
            assert_error(
                self,
                "ASSET_SKU_GROUP_AUTHORITY_MISMATCH",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_cross_profile_join_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"][0]["group_profile_id"] = "SYNTH-PROFILE-TWO"
            assert_error(
                self,
                "ASSET_SKU_GROUP_AUTHORITY_MISMATCH",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_same_artwork_format_cannot_have_two_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = make_valid_input(root)
            second_root = root / "second-source"
            second_root.mkdir()
            second = make_valid_input(second_root)
            for asset in second["media_assets"]:
                old_path = second_root.joinpath(*PurePosixPath(asset["relative_path"]).parts)
                asset["relative_path"] = f'second-source/{asset["relative_path"]}'
                asset["asset_id"] = f'SECOND-{asset["asset_id"]}'
                asset["group_profile_id"] = "SYNTH-PROFILE-TWO"
                self.assertTrue(old_path.is_file())
            for sku in second["sku_records"]:
                sku["sku_id"] = f'SECOND-{sku["sku_id"]}'
                sku["group_profile_id"] = "SYNTH-PROFILE-TWO"
                sku["output_directory"] = f'second-{sku["output_directory"]}'
            first["media_assets"].extend(second["media_assets"])
            first["sku_records"].extend(second["sku_records"])
            assert_error(
                self,
                "ARTWORK_FORMAT_PROFILE_AMBIGUOUS",
                lambda: PLANNER.build_plan(first, root),
            )

    def test_duplicate_media_asset_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["media_assets"].append(copy.deepcopy(payload["media_assets"][0]))
            assert_error(
                self,
                "DUPLICATE_MEDIA_ASSET_ID",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_duplicate_source_path_alias_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            duplicate = copy.deepcopy(payload["media_assets"][0])
            duplicate["asset_id"] = "SYNTH-ASSET-DIFFERENT-ID"
            duplicate["slide"] = "02"
            payload["media_assets"].append(duplicate)
            assert_error(
                self,
                "DUPLICATE_OR_COLLIDING_ASSET_PATH",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_missing_hash_key_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            del payload["media_assets"][0]["sha256"]
            assert_error(
                self,
                "MEDIA_ASSET_SCHEMA_INVALID",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_missing_asset_file_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            relative = PurePosixPath(payload["media_assets"][0]["relative_path"])
            root.joinpath(*relative.parts).unlink()
            assert_error(
                self,
                "ASSET_PATH_NOT_CONTAINED_OR_MISSING",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_wrong_asset_hash_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["media_assets"][0]["sha256"] = "0" * 64
            assert_error(
                self,
                "ASSET_SHA256_MISMATCH",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_spaces_and_latin_cyrillic_multiplication_separators_stay_exact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            plan = PLANNER.build_plan(payload, root)
            planned_articles = {package["seller_article"] for package in plan["packages"]}
            expected_articles = {article for _, article in SYNTHETIC_SIZES_AND_ARTICLES}
            self.assertEqual(planned_articles, expected_articles)
            self.assertIn("SYNTH SKU A 11x13", planned_articles)
            self.assertIn("SYNTH SKU B 12\u044514", planned_articles)
            self.assertIn("SYNTH SKU C 15\u00d717", planned_articles)
            self.assertIn(" SYNTH SKU D 18x20", planned_articles)
            self.assertIn("SYNTH  SKU E 21\u044523", planned_articles)
            self.assertIn("SYNTH SKU F 24\u00d726 ", planned_articles)

            payload["sku_records"][0]["seller_article"] = "SYNTH SKU A 11\u044513"
            assert_error(
                self,
                "EXACT_SIZE_SELLER_JOIN_FAILED",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_unassigned_wb_remains_planned_but_release_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            sku = payload["sku_records"][0]
            sku["wb_article"] = None
            sku["barcode"] = None
            sku["wb_assignment_status"] = "UNASSIGNED"
            sku["provenance"] = [
                item for item in sku["provenance"] if item["source_role"] == "PRODUCT_UPLOAD_EXCEL"
            ]
            plan = PLANNER.build_plan(payload, root)
            self.assertEqual(plan["counts"]["sku_plans"], 6)
            self.assertEqual(plan["counts"]["release_ready"], 5)
            self.assertEqual(plan["counts"]["release_blocked"], 1)
            blocked = next(package for package in plan["packages"] if not package["release_allowed"])
            self.assertEqual(blocked["package_asset_count"], 11)
            self.assertEqual(
                blocked["release_blockers"],
                [
                    "WB_ASSIGNMENT_REQUIRED",
                    "WB_ARTICLE_REQUIRED",
                    "WB_BARCODE_REQUIRED",
                    "WB_PROVENANCE_REQUIRED",
                ],
            )

    def test_partial_assigned_wb_record_blocks_release_without_dropping_sku(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"][0]["barcode"] = None
            plan = PLANNER.build_plan(payload, root)
            self.assertEqual(plan["counts"]["sku_plans"], 6)
            self.assertEqual(plan["counts"]["release_blocked"], 1)
            blocked = next(package for package in plan["packages"] if not package["release_allowed"])
            self.assertEqual(blocked["release_blockers"], ["WB_BARCODE_REQUIRED"])

    def test_output_directory_collision_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"][1]["output_directory"] = payload["sku_records"][0][
                "output_directory"
            ].upper()
            assert_error(
                self,
                "OUTPUT_DIRECTORY_COLLISION",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_source_and_output_traversal_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["media_assets"][0]["relative_path"] = "../synthetic-escape.png"
            assert_error(
                self,
                "ASSET_PATH_INVALID",
                lambda: PLANNER.build_plan(payload, root),
            )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"][0]["output_directory"] = "packages/../synthetic-escape"
            assert_error(
                self,
                "OUTPUT_DIRECTORY_INVALID",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_windows_unsafe_output_component_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            payload["sku_records"][0]["output_directory"] = "packages/synthetic?unsafe"
            assert_error(
                self,
                "OUTPUT_DIRECTORY_INVALID",
                lambda: PLANNER.build_plan(payload, root),
            )

    def test_manifest_hash_is_canonical_across_input_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            first = PLANNER.build_plan(payload, root)
            reordered = copy.deepcopy(payload)
            reordered["media_assets"].reverse()
            reordered["sku_records"].reverse()
            for sku in reordered["sku_records"]:
                sku["provenance"].reverse()
            second = PLANNER.build_plan(reordered, root)
            self.assertEqual(first["manifest_sha256"], second["manifest_sha256"])
            self.assertEqual(first, second)

    def test_cli_summary_contains_counts_and_hash_but_no_identity_or_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = make_valid_input(root)
            input_path = root / "synthetic-input.json"
            input_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PLANNER.main(
                    [
                        "--input",
                        str(input_path),
                        "--asset-root",
                        str(root),
                        "--validate-plan-only",
                    ]
                )
            self.assertEqual(result, 0)
            self.assertEqual(stderr.getvalue(), "")
            summary = json.loads(stdout.getvalue())
            self.assertEqual(summary["status"], "VALIDATED_PLAN_ONLY_NO_WRITES")
            self.assertEqual(summary["media_master_assets"], 16)
            self.assertEqual(summary["sku_plans"], 6)
            self.assertRegex(summary["manifest_sha256"], r"^[0-9a-f]{64}$")
            for forbidden in (
                "SYNTH-ARTWORK-ALPHA",
                "SYNTH-PROFILE-ONE",
                "SYNTH SKU",
                "masters/",
                "packages/",
                str(root),
            ):
                self.assertNotIn(forbidden, stdout.getvalue())
            self.assertFalse(summary["identities_printed"])
            self.assertFalse(summary["paths_printed"])

    def test_mutation_lock_is_first_and_writer_is_never_called(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_root = root / "must-not-exist"
            writer = Mock()
            assert_error(
                self,
                "PACKAGE_MUTATION_LOCKED",
                lambda: PLANNER.copy_or_package_assets({}, output_root, writer=writer),
            )
            writer.assert_not_called()
            self.assertFalse(output_root.exists())

            source_tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
            function = next(
                node
                for node in source_tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "copy_or_package_assets"
            )
            first_statement = function.body[1] if ast.get_docstring(function) else function.body[0]
            self.assertIsInstance(first_statement, ast.Expr)
            self.assertIsInstance(first_statement.value, ast.Call)
            self.assertEqual(first_statement.value.func.id, "enforce_package_mutation_lock")

    def test_cli_mutation_lock_runs_before_input_or_asset_root_read(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PLANNER.main(
                    [
                        "--input",
                        str(root / "missing-input.json"),
                        "--asset-root",
                        str(root / "missing-asset-root"),
                        "--copy-packages",
                    ]
                )
            self.assertEqual(result, 2)
            self.assertEqual(stdout.getvalue(), "")
            error = json.loads(stderr.getvalue())
            self.assertEqual(error, {"error_code": "PACKAGE_MUTATION_LOCKED", "status": "BLOCKED"})
            self.assertNotIn(str(root), stderr.getvalue())

    def test_cli_unknown_option_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sentinel = "SYNTHETIC-UNKNOWN-OPTION-VALUE-MUST-NOT-LEAK"
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PLANNER.main(
                    [
                        "--input",
                        str(root / "synthetic-input.json"),
                        "--asset-root",
                        str(root),
                        "--validate-plan-only",
                        "--synthetic-unknown-option",
                        sentinel,
                    ]
                )
            self.assertEqual(result, 2)
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(
                json.loads(stderr.getvalue()),
                {"error_code": "CLI_ARGUMENTS_INVALID", "status": "BLOCKED"},
            )
            for forbidden in (sentinel, str(root), "usage:", "unrecognized arguments"):
                self.assertNotIn(forbidden, stderr.getvalue())

    def test_cli_invalid_utf8_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sentinel = "SYNTHETIC-INVALID-UTF8-MUST-NOT-LEAK"
            input_path = root / f"{sentinel}.json"
            input_path.write_bytes(b'{"synthetic":"\xff' + sentinel.encode("ascii") + b'"}')
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PLANNER.main(
                    [
                        "--input",
                        str(input_path),
                        "--asset-root",
                        str(root),
                        "--validate-plan-only",
                    ]
                )
            self.assertEqual(result, 2)
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(
                json.loads(stderr.getvalue()),
                {"error_code": "INPUT_JSON_INVALID", "status": "BLOCKED"},
            )
            for forbidden in (sentinel, str(root), "UnicodeDecodeError", "Traceback"):
                self.assertNotIn(forbidden, stderr.getvalue())

    def test_cli_unexpected_failure_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sentinel = "SYNTHETIC-UNEXPECTED-FAILURE-MUST-NOT-LEAK"
            stdout = io.StringIO()
            stderr = io.StringIO()
            with patch.object(PLANNER, "load_input", side_effect=RuntimeError(sentinel)):
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    result = PLANNER.main(
                        [
                            "--input",
                            str(root / "synthetic-input.json"),
                            "--asset-root",
                            str(root),
                            "--validate-plan-only",
                        ]
                    )
            self.assertEqual(result, 3)
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(
                json.loads(stderr.getvalue()),
                {"error_code": "UNEXPECTED_FAILURE", "status": "BLOCKED"},
            )
            for forbidden in (sentinel, str(root), "RuntimeError", "Traceback"):
                self.assertNotIn(forbidden, stderr.getvalue())

    def test_input_json_duplicate_key_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_path = root / "synthetic-duplicate-key.json"
            input_path.write_text(
                '{"schema_version":"first","schema_version":"second"}',
                encoding="utf-8",
            )
            assert_error(
                self,
                "INPUT_JSON_DUPLICATE_KEY",
                lambda: PLANNER.load_input(input_path),
            )

    def test_runtime_module_has_no_filesystem_write_calls(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        forbidden_methods = {
            "write_text",
            "write_bytes",
            "mkdir",
            "replace",
            "rename",
            "unlink",
            "rmdir",
            "touch",
            "copy",
            "copy2",
            "move",
            "rmtree",
        }
        calls = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertFalse(calls & forbidden_methods)


if __name__ == "__main__":
    unittest.main()
