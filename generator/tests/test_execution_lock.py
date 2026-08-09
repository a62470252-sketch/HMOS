from __future__ import annotations

import ast
import unittest
from pathlib import Path


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT = RUNTIME / "project_generator.py"
HERO = RUNTIME / "hero.py"
TOOLS = RUNTIME / "tools"


def function_source(path: Path, name: str) -> str:
    source = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(path))
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == name
    )
    segment = ast.get_source_segment(source, node)
    if segment is None:
        raise AssertionError(f"source segment unavailable for {name}")
    return segment


class ExecutionLockTests(unittest.TestCase):
    def test_project_lock_precedes_config_selection(self) -> None:
        source = function_source(PROJECT, "main")
        lock = source.index("enforce_stabilization_execution_lock")
        config = source.index("resolve_bundle")
        self.assertLess(lock, config)

    def test_standalone_hero_lock_precedes_runtime_or_config_selection(self) -> None:
        source = function_source(HERO, "main")
        lock = source.index("enforce_stabilization_execution_lock")
        runtime = source.index("select_runtime_root")
        config = source.index("load_config")
        self.assertLess(lock, runtime)
        self.assertLess(lock, config)

    def test_fast_worker_receives_selected_runtime_root(self) -> None:
        initializer = function_source(PROJECT, "_init_fast_worker")
        main = function_source(PROJECT, "main")
        self.assertIn('RUNTIME_ROOT = Path(context["runtime_root"]).resolve()', initializer)
        self.assertIn('"runtime_root": str(RUNTIME_ROOT)', main)

    def test_product_loader_invokes_authority_schema(self) -> None:
        source = function_source(PROJECT, "load_product_catalog")
        self.assertIn("data_authority.validate_product_catalog", source)
        self.assertIn("ConfigurationError", source)

    def test_configuration_entrypoints_use_redacted_cli_wrapper(self) -> None:
        for path in (
            PROJECT,
            HERO,
            RUNTIME / "hero_approval_editor.py",
            RUNTIME / "card_approval_editor.py",
        ):
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8-sig")
                self.assertIn("runtime_config.run_cli_safely(main)", source)

    def test_active_runtime_excludes_launchers_and_has_nested_quarantine_rule(self) -> None:
        self.assertEqual(list(RUNTIME.glob("*.bat")), [])
        instructions = (RUNTIME / "AGENTS.md").read_text(encoding="utf-8-sig")
        quarantine = (RUNTIME / "LEGACY_FILES_QUARANTINE.md").read_text(
            encoding="utf-8-sig"
        )
        for marker in (
            "README_HMOS_V*.md",
            "GEOMETRY_LOCKED.txt",
            "QUICK_START_RU.txt",
            "VERSION.json",
            "EVIDENCE_ONLY",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, instructions)
                self.assertIn(marker, quarantine)

    def test_mutating_cli_utilities_and_ocr_are_technically_locked(self) -> None:
        tool_names = (
            "make_template_contact_sheet.py",
            "make_wrap_closeup_sheet.py",
            "normalize_clean_plate.py",
            "verify_deterministic_exports.py",
            "verify_source_bleed_gallery_wrap.py",
        )
        for name in tool_names:
            with self.subTest(name=name):
                main_source = function_source(TOOLS / name, "main")
                main_node = ast.parse(main_source).body[0]
                first_statement = main_node.body[0]
                self.assertEqual(ast.unparse(first_statement), "block_tool_execution()")
        emit_source = function_source(TOOLS / "verify_deterministic_exports.py", "emit")
        emit_node = ast.parse(emit_source).body[0]
        self.assertEqual(ast.unparse(emit_node.body[0]), "block_tool_execution()")
        ocr_source = (RUNTIME / "windows_ocr.ps1").read_text(encoding="utf-8-sig")
        self.assertLess(
            ocr_source.index("Windows OCR execution is blocked"),
            ocr_source.index("Add-Type"),
        )


if __name__ == "__main__":
    unittest.main()
