from __future__ import annotations

import ast
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
MODULE_PATH = RUNTIME / "shared_artwork_source_preflight.py"
sys.path.insert(0, str(RUNTIME))

import runtime_config  # noqa: E402
import shared_artwork_source_locator as locator  # noqa: E402
import shared_artwork_source_preflight as preflight  # noqa: E402
from shared_artwork_source_test_support import (  # noqa: E402
    ARTWORK_ID,
    build_fixture,
    tree_fingerprint,
    valid_catalog,
    write_json,
)


class SharedArtworkSourcePreflightTests(unittest.TestCase):
    def test_success_is_aggregate_only_no_write_and_all_gates_false(self) -> None:
        sentinel = "SYNTHETIC-PRIVATE-PREFLIGHT-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, sources, locator_path, _, _ = build_fixture(
                root,
                artwork_id=sentinel,
            )
            product_path = root / "product_data.local.json"
            write_json(product_path, valid_catalog(sentinel))
            before = tree_fingerprint(root)
            result = preflight.run_shared_artwork_source_preflight(
                product_data=product_path,
                source_locator=locator_path,
            )
            after = tree_fingerprint(root)
            rendered = json.dumps(result, sort_keys=True)
        self.assertEqual(before, after)
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        self.assertEqual(result["source_count"], 1)
        self.assertTrue(result["exact_artwork_format_identity_matched"])
        self.assertTrue(result["source_locator_validated"])
        self.assertFalse(result["source_content_reviewed"])
        self.assertFalse(result["source_provenance_approved"])
        self.assertFalse(result["visual_qa_passed"])
        self.assertFalse(result["decode_execution_allowed"])
        self.assertFalse(result["render_execution_allowed"])
        self.assertFalse(result["release_execution_allowed"])
        for secret in (sentinel, str(sources), "sha256", "width_px", "height_px"):
            self.assertNotIn(secret, rendered)

    def test_named_environment_selection_has_no_default_locator_or_product(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _ = build_fixture(root)
            product_path = root / "product_data.local.json"
            write_json(product_path, valid_catalog())
            with patch.dict(
                os.environ,
                {
                    runtime_config.PRODUCT_DATA_ENV: str(product_path),
                    locator.LOCATOR_ENV: str(locator_path),
                },
                clear=False,
            ):
                result = preflight.run_shared_artwork_source_preflight(
                    product_data=None,
                    source_locator=None,
                )
            self.assertEqual(result["product_data_source"], "environment")
            self.assertEqual(result["source_locator_source"], "environment")
        with patch.dict(
            os.environ,
            {
                runtime_config.PRODUCT_DATA_ENV: "",
                locator.LOCATOR_ENV: "",
            },
            clear=False,
        ):
            with self.assertRaises(preflight.SharedArtworkSourcePreflightError) as caught:
                preflight.run_shared_artwork_source_preflight(
                    product_data=None,
                    source_locator=None,
                )
            self.assertEqual(
                caught.exception.code,
                preflight.PRODUCT_DATA_SELECTION_INVALID,
            )

    def test_invalid_product_and_locator_are_fixed_value_free_failures(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-PATH-OR-ID"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, payload, _ = build_fixture(
                root,
                artwork_id=sentinel,
            )
            product_path = root / "product_data.local.json"
            write_json(product_path, {"default": "not-an-object"})
            with self.assertRaises(preflight.SharedArtworkSourcePreflightError) as caught:
                preflight.run_shared_artwork_source_preflight(
                    product_data=product_path,
                    source_locator=locator_path,
                )
            self.assertEqual(caught.exception.code, preflight.PRODUCT_DATA_INVALID)
            self.assertNotIn(sentinel, str(caught.exception))

            write_json(product_path, valid_catalog(sentinel))
            payload["record"]["sha256"] = "0" * 64
            write_json(locator_path, payload)
            with self.assertRaises(preflight.SharedArtworkSourcePreflightError) as caught:
                preflight.run_shared_artwork_source_preflight(
                    product_data=product_path,
                    source_locator=locator_path,
                )
            self.assertEqual(caught.exception.code, preflight.SOURCE_LOCATOR_INVALID)
            self.assertNotIn(sentinel, str(caught.exception))
            self.assertNotIn(str(locator_path), str(caught.exception))

    def test_product_data_symlink_is_rejected_before_read(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _ = build_fixture(root)
            product_path = root / "product_data.local.json"
            write_json(product_path, valid_catalog())
            link_path = root / "product-link.local.json"
            try:
                link_path.symlink_to(product_path)
            except OSError:
                real_lstat = preflight.os.lstat
                status = real_lstat(product_path)

                class ReparseStatus:
                    st_mode = status.st_mode
                    st_file_attributes = 0x400

                with patch.object(
                    preflight.os,
                    "lstat",
                    return_value=ReparseStatus(),
                ), self.assertRaises(
                    preflight.SharedArtworkSourcePreflightError
                ) as caught:
                    preflight.run_shared_artwork_source_preflight(
                        product_data=product_path,
                        source_locator=locator_path,
                    )
            else:
                with self.assertRaises(
                    preflight.SharedArtworkSourcePreflightError
                ) as caught:
                    preflight.run_shared_artwork_source_preflight(
                        product_data=link_path,
                        source_locator=locator_path,
                    )
            self.assertEqual(
                caught.exception.code,
                preflight.PRODUCT_DATA_SELECTION_INVALID,
            )
            real_reparse_check = locator._is_reparse_point

            def reports_parent_reparse(path: Path, status: object = None) -> bool:
                if Path(path) == product_path.parent:
                    return True
                return real_reparse_check(path, status)  # type: ignore[arg-type]

            with patch.object(
                locator,
                "_is_reparse_point",
                side_effect=reports_parent_reparse,
            ), self.assertRaises(
                preflight.SharedArtworkSourcePreflightError
            ) as caught:
                preflight._product_data_selection(product_path)
            self.assertEqual(
                caught.exception.code,
                preflight.PRODUCT_DATA_SELECTION_INVALID,
            )

    def test_nonlocal_product_path_is_rejected_before_filesystem_access(self) -> None:
        for value in (
            r"\\server\share\product_data.local.json",
            r"\\?\C:\private\product_data.local.json",
        ):
            with self.subTest(value=value), patch.object(
                preflight.os,
                "lstat",
                side_effect=AssertionError("filesystem access forbidden"),
            ):
                with self.assertRaises(
                    preflight.SharedArtworkSourcePreflightError
                ) as caught:
                    preflight._product_data_selection(value)
                self.assertEqual(
                    caught.exception.code,
                    preflight.PRODUCT_DATA_SELECTION_INVALID,
                )
        with patch.object(
            locator,
            "_windows_drive_type",
            return_value=4,
        ), patch.object(
            preflight.os,
            "lstat",
            side_effect=AssertionError("filesystem access forbidden"),
        ):
            with self.assertRaises(
                preflight.SharedArtworkSourcePreflightError
            ) as caught:
                preflight._product_data_selection(
                    r"Z:\private\product_data.local.json"
                )
            self.assertEqual(
                caught.exception.code,
                preflight.PRODUCT_DATA_SELECTION_INVALID,
            )

    def test_main_success_prints_only_safe_json(self) -> None:
        sentinel = "SYNTHETIC-CLI-PRIVATE-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, sources, locator_path, _, _ = build_fixture(
                root,
                artwork_id=sentinel,
            )
            product_path = root / "product_data.local.json"
            write_json(product_path, valid_catalog(sentinel))
            stdout = StringIO()
            stderr = StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = preflight.main(
                    [
                        "--product-data",
                        str(product_path),
                        "--source-locator",
                        str(locator_path),
                    ]
                )
        self.assertEqual(code, 0)
        self.assertEqual(stderr.getvalue(), "")
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        rendered = stdout.getvalue()
        self.assertNotIn(sentinel, rendered)
        self.assertNotIn(str(sources), rendered)
        self.assertNotIn("source_sha256", rendered)

    def test_main_argument_and_unexpected_errors_are_redacted(self) -> None:
        stderr = StringIO()
        with redirect_stderr(stderr):
            code = preflight.main(["--unknown", "SYNTHETIC-SECRET"])
        self.assertEqual(code, 2)
        self.assertEqual(
            json.loads(stderr.getvalue()),
            {"status": "BLOCKED", "code": preflight.ARGUMENTS_INVALID},
        )
        stderr = StringIO()
        with patch.object(
            preflight,
            "_main",
            side_effect=RuntimeError("SYNTHETIC-SECRET"),
        ), redirect_stderr(stderr):
            code = preflight.main([])
        self.assertEqual(code, 3)
        self.assertEqual(
            json.loads(stderr.getvalue()),
            {"status": "BLOCKED", "code": preflight.UNEXPECTED_FAILURE},
        )
        self.assertNotIn("SYNTHETIC-SECRET", stderr.getvalue())

    def test_real_subprocess_is_no_write_and_outputs_safe_json(self) -> None:
        sentinel = "SYNTHETIC-SUBPROCESS-PRIVATE"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            code_root = root / "code"
            copied_runtime = code_root / "generator" / "runtime"
            copied_runtime.mkdir(parents=True)
            for name in (
                "data_authority.py",
                "runtime_config.py",
                "shared_artwork_source_authority.py",
                "shared_artwork_source_locator.py",
                "shared_artwork_source_preflight.py",
            ):
                shutil.copyfile(RUNTIME / name, copied_runtime / name)
            fixture_root = root / "fixture"
            fixture_root.mkdir()
            _, sources, locator_path, _, _ = build_fixture(
                fixture_root,
                artwork_id=sentinel,
            )
            product_path = fixture_root / "product_data.local.json"
            write_json(product_path, valid_catalog(sentinel))
            before = tree_fingerprint(root)
            environment = os.environ.copy()
            environment.pop("PYTHONDONTWRITEBYTECODE", None)
            environment.pop("PYTHONPYCACHEPREFIX", None)
            completed = subprocess.run(
                [
                    sys.executable,
                    str(copied_runtime / MODULE_PATH.name),
                    "--product-data",
                    str(product_path),
                    "--source-locator",
                    str(locator_path),
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=environment,
            )
            after = tree_fingerprint(root)
            bytecode_residue = tuple(code_root.rglob("__pycache__"))
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(before, after)
        self.assertEqual(bytecode_residue, ())
        result = json.loads(completed.stdout)
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        combined = completed.stdout + completed.stderr
        self.assertNotIn(sentinel, combined)
        self.assertNotIn(str(sources), combined)

    def test_preflight_ast_has_no_decoder_renderer_network_or_write_path(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        attributes: set[str] = set()
        called_names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
            elif isinstance(node, ast.Attribute):
                attributes.add(node.attr)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                called_names.add(node.func.id)
        self.assertTrue(
            {
                "PIL",
                "cv2",
                "numpy",
                "requests",
                "socket",
                "project_generator",
                "subprocess",
            }.isdisjoint(imported)
        )
        self.assertTrue(
            {
                "write_bytes",
                "write_text",
                "mkdir",
                "unlink",
                "rename",
                "replace",
                "rmdir",
            }.isdisjoint(attributes)
        )
        self.assertNotIn("open", called_names)
        source = MODULE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("read_verified_shared_artwork_source_bytes", source)


if __name__ == "__main__":
    unittest.main()
