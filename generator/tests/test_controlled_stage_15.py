from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
ENTRY = RUNTIME / "controlled_stage_15.py"
sys.path.insert(0, str(RUNTIME))
import runtime_config  # noqa: E402


class ControlledStage15Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = ENTRY.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source)

    def _function_source(self, name: str) -> str:
        node = next(
            item
            for item in self.tree.body
            if isinstance(item, ast.FunctionDef) and item.name == name
        )
        segment = ast.get_source_segment(self.source, node)
        self.assertIsNotNone(segment)
        assert segment is not None
        return segment

    def test_scope_is_exactly_fifteen_by_sixteen(self) -> None:
        expected_artworks = (
            "518", "510", "525", "512", "966", "1101", "2008", "1136",
            "396", "598", "1048", "1042", "1047", "1050", "1043",
        )
        self.assertEqual(runtime_config.CONTROLLED_STAGE_15_ARTWORK_IDS, expected_artworks)
        self.assertEqual(len(runtime_config.CONTROLLED_STAGE_15_OUTPUT_IDS), 16)
        self.assertEqual(runtime_config.CONTROLLED_STAGE_15_MEDIA_MASTER_OUTPUT_COUNT, 240)

    def test_consumed_binding_is_historical_and_root_is_complete(self) -> None:
        binding_path = ROOT / "pipeline" / "matrix_prep_15_preexecution_binding_v1.json"
        binding = json.loads(binding_path.read_text(encoding="utf-8"))
        code = binding["code"]
        self.assertNotEqual(
            hashlib.sha256((RUNTIME / "project_generator.py").read_bytes()).hexdigest(),
            code["project_generator_sha256"],
        )
        self.assertNotEqual(
            hashlib.sha256((RUNTIME / "runtime_config.py").read_bytes()).hexdigest(),
            code["runtime_config_sha256"],
        )
        self.assertEqual(
            hashlib.sha256(ENTRY.read_bytes()).hexdigest(),
            code["executor_sha256"],
        )
        self.assertEqual(
            code["project_generator_sha256"],
            runtime_config.CONTROLLED_STAGE_15_PROJECT_GENERATOR_SHA256,
        )
        self.assertTrue(runtime_config.CONTROLLED_STAGE_15_RUNTIME_ROOT.exists())
        marker = json.loads(
            (
                runtime_config.CONTROLLED_STAGE_15_RUNTIME_ROOT
                / "authorization_state.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(marker["status"], "COMPLETED_CONTROLLED_STAGE_15")
        self.assertEqual(
            marker["receipt_sha256"],
            "65f7f63fb949a684206c8aaec2490660f019220ac7b0db0d2c2d2f36732e17fc",
        )

    def test_preexecution_binding_precedes_source_read(self) -> None:
        main = self._function_source("main")
        binding = main.index("_verify_preexecution_binding")
        inputs = main.index("_verify_bound_inputs")
        source = main.index("_load_and_reverify_sources")
        prepare = main.index("_prepare_runtime")
        execute = main.index("_execute_stage")
        self.assertLess(binding, inputs)
        self.assertLess(inputs, source)
        self.assertLess(source, prepare)
        self.assertLess(prepare, execute)

    def test_authority_is_consumed_before_render(self) -> None:
        prepare = self._function_source("_prepare_runtime")
        self.assertIn('"status": "CONSUMED_BEFORE_RENDER"', prepare)
        self.assertIn("_exclusive_json(MARKER_PATH, marker)", prepare)
        runtime_lock = (RUNTIME / "runtime_config.py").read_text(encoding="utf-8")
        self.assertIn("authorized_controlled_stage_15", runtime_lock)
        self.assertIn("controlled_stage_15_source_stage_active", runtime_lock)

    def test_output_verifier_accepts_only_240_rgb_media_master_png(self) -> None:
        verify = self._function_source("_verify_outputs")
        self.assertIn("len(master_files) != 16", verify)
        self.assertIn("len(records) != 240", verify)
        self.assertIn('image.size != (1200, 1600)', verify)
        self.assertIn('image.mode != "RGB"', verify)
        self.assertIn('path.suffix.lower() != ".png"', verify)
        self.assertIn('"desktop_jpg_output_count": 0', verify)
        self.assertIn('"mobile_output_count": 0', verify)
        self.assertIn('"contact_sheet_output_count": 0', verify)
        self.assertIn('"batch_report_output_count": 0', verify)
        self.assertIn('"cache_output_count": 0', verify)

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
        for exact in (
            '"fast_workers_used": False',
            '"wb_actions": 0',
            '"release_actions": 0',
            '"publication_actions": 0',
            '"network_upload_actions": 0',
            '"push_actions": 0',
            '"registry_mutations": 0',
            '"product_data_mutations": 0',
            '"source_file_mutations": 0',
        ):
            self.assertIn(exact, self.source)

    def test_execution_receipt_requires_separate_manual_visual_review(self) -> None:
        verify = self._function_source("_verify_outputs")
        self.assertIn(
            '"manual_visual_qa_status": "REQUIRED_SEPARATE_REVIEW"', verify
        )


if __name__ == "__main__":
    unittest.main()
