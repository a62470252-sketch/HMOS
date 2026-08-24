from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
ENTRY = RUNTIME / "controlled_release_candidate_15.py"
sys.path.insert(0, str(RUNTIME))
import runtime_config  # noqa: E402


class ControlledReleaseCandidate15Tests(unittest.TestCase):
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

    def test_scope_is_exactly_fifteen_by_sixteen_without_watermark(self) -> None:
        self.assertEqual(len(runtime_config.LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS), 15)
        self.assertEqual(len(runtime_config.LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS), 16)
        self.assertEqual(
            runtime_config.LOCAL_RELEASE_CANDIDATE_15_MEDIA_MASTER_OUTPUT_COUNT,
            240,
        )
        self.assertEqual(runtime_config.LOCAL_RELEASE_CANDIDATE_15_MODE, "preview")

    def test_preexecution_binding_matches_current_code_and_unused_root(self) -> None:
        binding = json.loads(
            (
                ROOT
                / "pipeline"
                / "local_release_candidate_15_v3_preexecution_binding_v1.json"
            ).read_text(encoding="utf-8")
        )
        code = binding["code"]
        runtime_root = runtime_config.LOCAL_RELEASE_CANDIDATE_15_RUNTIME_ROOT
        if runtime_root.exists():
            marker = json.loads(
                (runtime_root / "authorization_state.json").read_text(
                    encoding="ascii"
                )
            )
            self.assertIn(
                marker["status"],
                {
                    "CONSUMED_BEFORE_RENDER",
                    "COMPLETED_LOCAL_RELEASE_CANDIDATE_15_V3_FRESH_COMPLETION",
                },
            )
            self.assertEqual(marker["project_generator_sha256"], code["project_generator_sha256"])
            self.assertEqual(marker["runtime_config_sha256"], code["runtime_config_sha256"])
            self.assertEqual(marker["executor_sha256"], code["executor_sha256"])
        else:
            self.assertEqual(
                hashlib.sha256((RUNTIME / "project_generator.py").read_bytes()).hexdigest(),
                code["project_generator_sha256"],
            )
            self.assertEqual(
                hashlib.sha256((RUNTIME / "runtime_config.py").read_bytes()).hexdigest(),
                code["runtime_config_sha256"],
            )
            self.assertEqual(
                hashlib.sha256(ENTRY.read_bytes()).hexdigest(),
                code["executor_sha256"],
            )

    def test_failed_v1_root_is_preserved_with_zero_candidate_png(self) -> None:
        failed = RUNTIME / ".runtime" / "local-release-candidate-15-v1"
        self.assertTrue(failed.is_dir())
        self.assertEqual(
            list((failed / "release_candidate_media_masters").rglob("*.png")),
            [],
        )

    def test_partial_v2_root_is_preserved_with_five_candidate_png(self) -> None:
        partial = RUNTIME / ".runtime" / "local-release-candidate-15-v2"
        self.assertTrue(partial.is_dir())
        self.assertEqual(
            len(list((partial / "release_candidate_media_masters").rglob("*.png"))),
            5,
        )

    def test_sources_are_read_only_after_exact_prechecks(self) -> None:
        main = self._function_source("main")
        binding = main.index("_verify_preexecution_binding")
        inputs = main.index("_verify_exact_inputs")
        stage = main.index("_load_source_stage_index")
        source = main.index("_load_and_reverify_sources")
        prepare = main.index("_prepare_runtime")
        execute = main.index("_execute(")
        self.assertLess(binding, inputs)
        self.assertLess(inputs, stage)
        self.assertLess(stage, source)
        self.assertLess(source, prepare)
        self.assertLess(prepare, execute)

    def test_authority_is_consumed_before_render(self) -> None:
        prepare = self._function_source("_prepare_runtime")
        self.assertIn('"status": "CONSUMED_BEFORE_RENDER"', prepare)
        self.assertIn("_exclusive_json(MARKER_PATH, marker)", prepare)
        self.assertIn(
            "authorized_local_release_candidate_15",
            (RUNTIME / "runtime_config.py").read_text(encoding="utf-8"),
        )

    def test_watermark_absence_requires_deterministic_roundtrip(self) -> None:
        verify = self._function_source("_verify_outputs")
        self.assertIn("apply_preview_watermark(candidate)", verify)
        self.assertIn("LRC15_WATERMARK_STILL_PRESENT", verify)
        self.assertIn("LRC15_WATERMARK_ABSENCE_NOT_PROVEN", verify)
        generator = (RUNTIME / "project_generator.py").read_text(encoding="utf-8")
        self.assertIn("local Release Candidate visual data gate blocked", generator)
        self.assertIn("requires_watermark = False", generator)

    def test_local_visual_gate_accepts_only_exact_publication_blockers(self) -> None:
        source = (RUNTIME / "project_generator.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        node = next(
            item
            for item in tree.body
            if isinstance(item, ast.FunctionDef)
            and item.name == "local_release_candidate_visual_data_readiness"
        )
        segment = ast.get_source_segment(source, node)
        self.assertIsNotNone(segment)
        assert segment is not None
        namespace = {
            "LOCAL_RELEASE_CANDIDATE_COMMON_RELEASE_BLOCKERS": (
                "category_approved",
                "collection_approved",
                "brand_safe_verified",
            ),
            "LOCAL_RELEASE_CANDIDATE_SIZE_RELEASE_BLOCKERS": (
                "category_approved",
                "collection_approved",
                "brand_safe_verified",
                "size_release_allowed",
            ),
        }
        exec(segment, namespace)
        visual_gate = namespace[
            "local_release_candidate_visual_data_readiness"
        ]
        common = {
            "status": "BLOCKED",
            "missing_fields": [
                {"field": field, "status": "MISSING"}
                for field in (
                    "category_approved",
                    "collection_approved",
                    "brand_safe_verified",
                )
            ],
        }
        accepted = visual_gate(
            common,
            output_id="01",
        )
        self.assertEqual(accepted["status"], "PASS")
        self.assertEqual(accepted["marketplace_release_readiness"], "BLOCKED")
        unexpected = json.loads(json.dumps(common))
        unexpected["missing_fields"].append(
            {"field": "material", "status": "MISSING"}
        )
        self.assertEqual(
            visual_gate(
                unexpected,
                output_id="01",
            )["status"],
            "BLOCKED",
        )

    def test_all_240_gates_run_before_artwork_processing(self) -> None:
        source = (RUNTIME / "project_generator.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        node = next(
            item
            for item in tree.body
            if isinstance(item, ast.FunctionDef) and item.name == "main"
        )
        main = ast.get_source_segment(source, node)
        self.assertIsNotNone(main)
        assert main is not None
        batch_gate = main.index(
            "validate_local_release_candidate_15_visual_data_readiness"
        )
        artwork_processing = main.index("process_artwork(")
        self.assertLess(batch_gate, artwork_processing)

    def test_per_slide_gate_uses_the_current_slide_id(self) -> None:
        source = (RUNTIME / "project_generator.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        node = next(
            item
            for item in tree.body
            if isinstance(item, ast.FunctionDef) and item.name == "process_artwork"
        )
        process = ast.get_source_segment(source, node)
        self.assertIsNotNone(process)
        assert process is not None
        self.assertIn(
            "data_readiness,\n                    output_id=slide_id,",
            process,
        )

    def test_only_media_master_png_and_no_external_action_surface(self) -> None:
        verify = self._function_source("_verify_outputs")
        for exact in (
            '"preview_watermark_present_count": 0',
            '"watermark_absence_verified_count": 240',
            '"fast_workers_used": False',
            '"ocr_actions": 0',
            '"desktop_jpg_output_count": 0',
            '"mobile_output_count": 0',
            '"wb_actions": 0',
            '"product_release_actions": 0',
            '"publication_actions": 0',
            '"network_upload_actions": 0',
            '"push_actions": 0',
        ):
            self.assertIn(exact, verify)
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


if __name__ == "__main__":
    unittest.main()
