from __future__ import annotations

import ast
from contextlib import redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
MODULE_PATH = RUNTIME / "source_locator_preflight.py"
GITIGNORE_PATH = GENERATOR.parent / ".gitignore"
RUNTIME_INSTRUCTIONS = RUNTIME / "AGENTS.md"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import source_geometry_authority  # noqa: E402
import source_locator_preflight as preflight  # noqa: E402
import source_locator_runtime as locator  # noqa: E402
from test_source_locator_runtime import build_fixture  # noqa: E402


ARTWORK_ID = "SYNTHETIC-ARTWORK"
SIZES = (
    (10, 20),
    (20, 30),
    (30, 40),
    (35, 44),
    (40, 50),
    (50, 60),
)


def valid_product(artwork_id: str = ARTWORK_ID) -> dict[str, object]:
    variants: list[dict[str, object]] = []
    for index, (width_cm, height_cm) in enumerate(SIZES, start=1):
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": "VERTICAL",
                "seller_article": f" SYNTHETIC-SELLER-{index} ",
                "wb_article": None,
                "barcode": None,
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
        )
    selected = variants[0]
    return {
        "artwork_id": artwork_id,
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
        "wb_article": None,
        "barcode": None,
    }


def valid_catalog(artwork_id: str = ARTWORK_ID) -> dict[str, object]:
    return {
        "default": {"available_sizes": [], "size_variants": []},
        "artworks": {artwork_id: valid_product(artwork_id)},
    }


def write_product_data(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def tree_fingerprint(root: Path) -> dict[str, tuple[int, int, str]]:
    return {
        str(path.relative_to(root)): (
            path.stat().st_size,
            path.stat().st_mtime_ns,
            hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


class SourceLocatorPreflightTests(unittest.TestCase):
    class AlwaysEqual:
        def __eq__(self, _other: object) -> bool:
            return True

    def test_catalog_selects_exact_locator_identity_without_normalization(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(
                root,
                artwork_id=ARTWORK_ID,
                sizes=SIZES,
            )
            selection = locator.select_source_locator_path(locator_path)
            plan = locator.validate_source_locator_against_product_catalog(
                selection,
                product_catalog=valid_catalog(),
                repository_root=preflight.REPOSITORY_ROOT,
            )
            self.assertEqual(plan.sizes_cm, SIZES)
            self.assertFalse(plan.render_execution_allowed)
            self.assertFalse(plan.release_execution_allowed)

            near_id = f" {ARTWORK_ID} "
            with self.assertRaises(locator.SourceLocatorError) as caught:
                locator.validate_source_locator_against_product_catalog(
                    selection,
                    product_catalog=valid_catalog(near_id),
                    repository_root=preflight.REPOSITORY_ROOT,
                )
            self.assertEqual(caught.exception.code, locator.PRODUCT_RECORD_UNAVAILABLE)

    def test_preflight_is_aggregate_only_and_performs_no_writes(self) -> None:
        sentinel = "SYNTHETIC-PRIVATE-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(
                root,
                artwork_id=sentinel,
                sizes=SIZES,
            )
            product_path = root / "product_data.local.json"
            write_product_data(product_path, valid_catalog(sentinel))
            before = tree_fingerprint(root)
            result = preflight.run_source_locator_preflight(
                product_data=product_path,
                source_locator=locator_path,
            )
            after = tree_fingerprint(root)
        self.assertEqual(before, after)
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        self.assertEqual(result["source_count"], 6)
        self.assertEqual(result["distinct_source_digest_count"], 6)
        self.assertTrue(result["exact_artwork_identity_matched"])
        self.assertTrue(result["source_locator_validated"])
        self.assertFalse(result["source_content_reviewed"])
        self.assertFalse(result["source_provenance_approved"])
        self.assertFalse(result["visual_qa_passed"])
        self.assertFalse(result["render_execution_allowed"])
        self.assertFalse(result["release_execution_allowed"])
        rendered = json.dumps(result, sort_keys=True)
        self.assertNotIn(sentinel, rendered)
        self.assertNotIn("source_sha256", rendered)
        self.assertNotIn("source_root", rendered)
        self.assertNotIn("path", rendered)

    def test_named_environment_paths_work_without_enumeration(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root, sizes=SIZES)
            product_path = root / "product_data.local.json"
            write_product_data(product_path, valid_catalog())
            with patch.dict(
                os.environ,
                {
                    preflight.runtime_config.PRODUCT_DATA_ENV: str(product_path),
                    locator.LOCATOR_ENV: str(locator_path),
                },
                clear=False,
            ):
                result = preflight.run_source_locator_preflight(
                    product_data=None,
                    source_locator=None,
                )
        self.assertEqual(result["product_data_source"], "environment")
        self.assertEqual(result["source_locator_source"], "environment")

    def test_real_cli_process_returns_only_safe_aggregate_json(self) -> None:
        sentinel = "SYNTHETIC-SUBPROCESS-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(
                root,
                artwork_id=sentinel,
                sizes=SIZES,
            )
            product_path = root / "product_data.local.json"
            write_product_data(product_path, valid_catalog(sentinel))
            before = tree_fingerprint(root)
            completed = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(MODULE_PATH),
                    "--product-data",
                    str(product_path),
                    "--source-locator",
                    str(locator_path),
                ],
                cwd=GENERATOR.parent,
                check=False,
                capture_output=True,
                text=True,
                timeout=30,
            )
            after = tree_fingerprint(root)
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(completed.stderr, "")
        self.assertEqual(before, after)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], preflight.PREFLIGHT_STATUS)
        self.assertEqual(payload["source_count"], 6)
        self.assertNotIn(sentinel, completed.stdout)
        self.assertNotIn(str(root), completed.stdout)
        self.assertNotIn("sha256", completed.stdout.casefold())

    def test_invalid_catalog_and_missing_exact_record_are_fixed_codes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root, sizes=SIZES)
            selection = locator.select_source_locator_path(locator_path)
            cases = (
                ([], locator.PRODUCT_CATALOG_INVALID),
                (
                    {
                        "default": {
                            "available_sizes": [],
                            "size_variants": [],
                        },
                        "artworks": {ARTWORK_ID: self.AlwaysEqual()},
                    },
                    locator.PRODUCT_CATALOG_INVALID,
                ),
                (
                    {"default": {"available_sizes": [], "size_variants": []}, "artworks": {}},
                    locator.PRODUCT_RECORD_UNAVAILABLE,
                ),
            )
            for catalog, code in cases:
                with self.subTest(code=code):
                    with self.assertRaises(locator.SourceLocatorError) as caught:
                        locator.validate_source_locator_against_product_catalog(
                            selection,
                            product_catalog=catalog,
                            repository_root=preflight.REPOSITORY_ROOT,
                        )
                    self.assertEqual(caught.exception.code, code)
                    self.assertEqual(str(caught.exception), code)

    def test_whitespace_only_artwork_identity_is_rejected_without_trimming(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(
                root,
                artwork_id="   ",
                sizes=SIZES,
            )
            selection = locator.select_source_locator_path(locator_path)
            with self.assertRaises(locator.SourceLocatorError) as caught:
                locator.validate_source_locator_against_product_catalog(
                    selection,
                    product_catalog=valid_catalog("   "),
                    repository_root=preflight.REPOSITORY_ROOT,
                )
        self.assertEqual(caught.exception.code, locator.PRODUCT_CATALOG_INVALID)

    def test_cli_errors_redact_unknown_values_invalid_utf8_and_tracebacks(self) -> None:
        sentinel = "SYNTHETIC-CLI-SENTINEL"
        stderr = StringIO()
        with redirect_stderr(stderr):
            return_code = preflight.main([f"--{sentinel}"])
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.ARGUMENTS_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        with tempfile.TemporaryDirectory() as raw:
            product_path = Path(raw) / f"{sentinel}-product_data.local.json"
            product_path.write_bytes(b"\xff\xfe\x00")
            stderr = StringIO()
            with redirect_stderr(stderr):
                return_code = preflight.main(
                    ["--product-data", str(product_path)]
                )
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.PRODUCT_DATA_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn("UnicodeDecodeError", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        stderr = StringIO()
        with patch.object(
            preflight,
            "run_source_locator_preflight",
            side_effect=RuntimeError(sentinel),
        ), redirect_stderr(stderr):
            return_code = preflight.main([])
        self.assertEqual(return_code, 3)
        self.assertIn(preflight.UNEXPECTED_FAILURE, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn("RuntimeError", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_module_is_stdlib_no_render_and_has_no_write_surface(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imports = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertTrue(
            {"cv2", "numpy", "PIL", "hero", "project_generator"}.isdisjoint(
                imports
            )
        )
        forbidden_calls = {
            "mkdir",
            "open",
            "remove",
            "rename",
            "replace",
            "rmdir",
            "touch",
            "unlink",
            "write_bytes",
            "write_text",
        }
        called_attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(forbidden_calls.isdisjoint(called_attributes))
        self.assertNotIn("subprocess", source)
        self.assertNotIn("socket", source)
        self.assertNotIn("requests", source)

    def test_exact_local_locator_filename_is_protected_by_gitignore(self) -> None:
        lines = GITIGNORE_PATH.read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(lines.count("**/source_geometry_locator.local.json"), 1)
        self.assertNotIn("**/source_geometry_locator*.json", lines)
        self.assertNotIn("**/source_geometry_locator.example.json", lines)

    def test_runtime_rules_allow_only_the_narrow_no_write_preflight(self) -> None:
        rules = RUNTIME_INSTRUCTIONS.read_text(encoding="utf-8-sig")
        self.assertIn("`source_locator_preflight.py` integrity check", rules)
        self.assertIn("may not decode, transform, render, copy, or write", rules)
        self.assertIn("content,\n  provenance, visual QA, render, or Release approval", rules)
        self.assertIn("Do not render, run Preview or Release", rules)


if __name__ == "__main__":
    unittest.main()
