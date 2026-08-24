from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
ENTRY = RUNTIME / "controlled_stage_5.py"
PROJECT = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))
import runtime_config  # noqa: E402


class ControlledStage5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = ENTRY.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source)

    def test_scope_is_exactly_five_by_sixteen(self) -> None:
        self.assertEqual(
            runtime_config.CONTROLLED_STAGE_5_ARTWORK_IDS,
            ("1048", "1042", "1047", "1050", "1043"),
        )
        self.assertEqual(len(runtime_config.CONTROLLED_STAGE_5_OUTPUT_IDS), 16)
        self.assertEqual(
            runtime_config.CONTROLLED_STAGE_5_MEDIA_MASTER_OUTPUT_COUNT, 80
        )

    def test_consumed_stage_5_pins_are_closed_after_active_code_changes(self) -> None:
        self.assertNotEqual(
            hashlib.sha256(PROJECT.read_bytes()).hexdigest(),
            runtime_config.CONTROLLED_STAGE_5_PROJECT_GENERATOR_SHA256,
        )
        self.assertNotEqual(
            hashlib.sha256((RUNTIME / "runtime_config.py").read_bytes()).hexdigest(),
            "203f6d6ac87496528d03902c773e25f84515a0a241e171f59695471d25a29877",
        )
        self.assertEqual(
            hashlib.sha256(ENTRY.read_bytes()).hexdigest(),
            "2ca3eba3835928c9618b2029285f67516b36a292b2ef098839c2cc2ad44a657a",
        )

    def test_authority_is_consumed_before_render(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        self.assertLess(segment.index("_prepare_runtime"), segment.index("_execute_stage"))
        prepare = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_prepare_runtime"
        )
        prepare_source = ast.get_source_segment(self.source, prepare)
        self.assertIn('"status": "CONSUMED_BEFORE_RENDER"', prepare_source)

    def test_output_verifier_accepts_only_80_rgb_media_master_png(self) -> None:
        verify = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_verify_outputs"
        )
        segment = ast.get_source_segment(self.source, verify)
        self.assertIsNotNone(segment)
        assert segment is not None
        self.assertIn("len(master_files) != 16", segment)
        self.assertIn("len(records) != 80", segment)
        self.assertIn('image.size != (1200, 1600)', segment)
        self.assertIn('image.mode != "RGB"', segment)
        self.assertIn('path.suffix.lower() != ".png"', segment)
        self.assertIn('"mobile_output_count": 0', segment)
        self.assertIn('"desktop_jpg_output_count": 0', segment)

    def test_no_fast_worker_network_wb_release_publication_or_push_surface(self) -> None:
        imports = {
            alias.name.split(".", 1)[0]
            for node in ast.walk(self.tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        self.assertTrue(
            imports.isdisjoint(
                {"socket", "urllib", "requests", "httpx", "subprocess", "winreg"}
            )
        )
        self.assertIn('"fast_workers_used": False', self.source)
        self.assertIn('"wb_actions": 0', self.source)
        self.assertIn('"release_actions": 0', self.source)
        self.assertIn('"publication_actions": 0', self.source)
        self.assertIn('"push_actions": 0', self.source)


if __name__ == "__main__":
    unittest.main()
