from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


GENERATOR = Path(__file__).resolve().parents[1]
ROOT = GENERATOR.parent
RUNTIME = GENERATOR / "runtime"
ENTRY = RUNTIME / "controlled_stage_1_1042.py"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import runtime_config


def marker_payload(source_stage_sha256: str) -> dict[str, object]:
    return {
        "schema": runtime_config.CONTROLLED_STAGE_1_SCHEMA,
        "status": runtime_config.CONTROLLED_STAGE_1_STATUS,
        "decision_sha256": runtime_config.CONTROLLED_STAGE_1_DECISION_SHA256,
        "artwork_id": runtime_config.CONTROLLED_STAGE_1_ARTWORK_ID,
        "mode": runtime_config.CONTROLLED_STAGE_1_MODE,
        "selected_output_ids": list(
            runtime_config.CONTROLLED_STAGE_1_OUTPUT_IDS
        ),
        "shared_source_sha256": (
            runtime_config.CONTROLLED_STAGE_1_SHARED_SOURCE_SHA256
        ),
        "source_stage_index_sha256": source_stage_sha256,
        "product_data_sha256": (
            runtime_config.CONTROLLED_STAGE_1_PRODUCT_DATA_SHA256
        ),
        "runtime_binding_sha256": "1" * 64,
        "project_base_sha256": (
            runtime_config.CONTROLLED_STAGE_1_PROJECT_BASE_SHA256
        ),
        "project_generator_sha256": (
            runtime_config.CONTROLLED_STAGE_1_PROJECT_GENERATOR_SHA256
        ),
        "runtime_config_sha256": hashlib.sha256(
            Path(runtime_config.__file__).read_bytes()
        ).hexdigest(),
        "executor_sha256": hashlib.sha256(ENTRY.read_bytes()).hexdigest(),
        "slide06_template_sha256": (
            runtime_config.CONTROLLED_STAGE_1_SLIDE06_TEMPLATE_SHA256
        ),
        "slide06_activation_sha256": (
            runtime_config.CONTROLLED_STAGE_1_SLIDE06_ACTIVATION_SHA256
        ),
        "source_preparation_receipt_sha256": (
            runtime_config.CONTROLLED_STAGE_1_SOURCE_PREPARATION_SHA256
        ),
        "source_use_authority_sha256": (
            runtime_config.CONTROLLED_STAGE_1_SOURCE_USE_AUTHORITY_SHA256
        ),
        "registry_stage_binding_sha256": (
            runtime_config.CONTROLLED_STAGE_1_REGISTRY_STAGE_BINDING_SHA256
        ),
        "readiness_sha256": runtime_config.CONTROLLED_STAGE_1_READINESS_SHA256,
        "approved_registry_sha256": (
            runtime_config.CONTROLLED_STAGE_1_APPROVED_REGISTRY_SHA256
        ),
        "created_at": "2026-08-23T00:00:00+00:00",
    }


class ControlledStage1LockTests(unittest.TestCase):
    def test_exact_consumed_marker_grants_only_scoped_context(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "authorization_state.json"
            stage = Path(directory) / "stage15.local.json"
            stage.write_text('{"stage":"synthetic"}', encoding="utf-8")
            stage_sha256 = hashlib.sha256(stage.read_bytes()).hexdigest()
            marker.write_text(
                json.dumps(
                    marker_payload(stage_sha256),
                    sort_keys=True,
                    separators=(",", ":"),
                ),
                encoding="utf-8",
            )
            argv = [
                str(PROJECT_GENERATOR),
                *runtime_config.controlled_stage_1_arguments(stage),
            ]
            with (
                mock.patch.object(
                    runtime_config, "CONTROLLED_STAGE_1_MARKER", marker
                ),
                mock.patch.object(
                    runtime_config,
                    "CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256",
                    stage_sha256,
                ),
                mock.patch.object(
                    runtime_config,
                    "_validate_controlled_stage_1_bound_files",
                    lambda _payload: None,
                ),
                mock.patch.object(sys, "argv", argv),
            ):
                with runtime_config.authorized_controlled_stage_1(
                    marker,
                    source_stage_index=stage,
                ):
                    self.assertTrue(
                        runtime_config.controlled_stage_1_source_stage_active(
                            stage
                        )
                    )
                    runtime_config.enforce_stabilization_execution_lock(
                        validate_config_only=False
                    )
                with self.assertRaises(runtime_config.ConfigurationError):
                    runtime_config.enforce_stabilization_execution_lock(
                        validate_config_only=False
                    )

    def test_marker_mutation_revokes_the_capability(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "authorization_state.json"
            stage = Path(directory) / "stage15.local.json"
            stage.write_text('{"stage":"synthetic"}', encoding="utf-8")
            stage_sha256 = hashlib.sha256(stage.read_bytes()).hexdigest()
            original = marker_payload(stage_sha256)
            marker.write_text(
                json.dumps(original, sort_keys=True, separators=(",", ":")),
                encoding="utf-8",
            )
            argv = [
                str(PROJECT_GENERATOR),
                *runtime_config.controlled_stage_1_arguments(stage),
            ]
            with (
                mock.patch.object(
                    runtime_config, "CONTROLLED_STAGE_1_MARKER", marker
                ),
                mock.patch.object(
                    runtime_config,
                    "CONTROLLED_STAGE_1_SOURCE_STAGE_SHA256",
                    stage_sha256,
                ),
                mock.patch.object(
                    runtime_config,
                    "_validate_controlled_stage_1_bound_files",
                    lambda _payload: None,
                ),
                mock.patch.object(sys, "argv", argv),
                runtime_config.authorized_controlled_stage_1(
                    marker,
                    source_stage_index=stage,
                ),
            ):
                changed = dict(original)
                changed["status"] = "COMPLETED_CONTROLLED_STAGE_1"
                marker.write_text(
                    json.dumps(changed, sort_keys=True, separators=(",", ":")),
                    encoding="utf-8",
                )
                self.assertFalse(
                    runtime_config.controlled_stage_1_source_stage_active(stage)
                )
                with self.assertRaises(runtime_config.ConfigurationError):
                    runtime_config.enforce_stabilization_execution_lock(
                        validate_config_only=False
                    )


class ControlledStage1EntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = ENTRY.read_text(encoding="utf-8-sig")
        cls.tree = ast.parse(cls.source, filename=str(ENTRY))
        cls.project_source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")

    def test_scope_is_exactly_one_artwork_and_sixteen_media_masters(self) -> None:
        expected_ids = (
            "01",
            "02",
            "03",
            "04",
            "05",
            "06-28x35",
            "06-35x44",
            "06-44x55",
            "06-55x70",
            "06-80x100",
            "06-100x120",
            "07",
            "08",
            "09",
            "10",
            "11",
        )
        self.assertEqual(
            runtime_config.CONTROLLED_STAGE_1_OUTPUT_IDS,
            expected_ids,
        )
        self.assertEqual(runtime_config.CONTROLLED_STAGE_1_ARTWORK_ID, "1042")
        self.assertEqual(len(expected_ids), 16)
        self.assertEqual(
            runtime_config.CONTROLLED_STAGE_1_ARGUMENT_PREFIX[-2:],
            ("--artworks", "1042"),
        )
        self.assertNotIn("--fast-bulk", runtime_config.CONTROLLED_STAGE_1_ARGUMENT_PREFIX)
        self.assertNotIn("--workers", runtime_config.CONTROLLED_STAGE_1_ARGUMENT_PREFIX)

    def test_authority_is_consumed_before_render_and_finalized_after(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        prepare = segment.index("_prepare_or_resume_runtime")
        execute = segment.index("_execute_stage")
        verify = segment.index("_verify_outputs", execute)
        finalize = segment.index("_finalize_marker", verify)
        self.assertLess(prepare, execute)
        self.assertLess(execute, verify)
        self.assertLess(verify, finalize)

    def test_completed_outputs_are_finalized_without_second_render(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        recovery = segment.index("if OUTPUT_ROOT.exists()")
        prepare = segment.index("_prepare_or_resume_runtime")
        recovery_block = segment[recovery:prepare]
        self.assertIn("_verify_outputs", recovery_block)
        self.assertIn("_finalize_marker", recovery_block)
        self.assertNotIn("_execute_stage", recovery_block)

    def test_output_verifier_rejects_every_extra_artifact_class(self) -> None:
        verify = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_verify_outputs"
        )
        segment = ast.get_source_segment(self.source, verify)
        self.assertIsNotNone(segment)
        assert segment is not None
        self.assertIn("len(master_files) != 16", segment)
        self.assertIn('path.suffix.lower() != ".png"', segment)
        self.assertIn('sorted(path.name for path in art_output.iterdir()) != ["masters"]', segment)
        self.assertIn('image.size != (1200, 1600)', segment)
        self.assertIn('"desktop_jpg_output_count": 0', segment)
        self.assertIn('"mobile_output_count": 0', segment)
        self.assertIn('"contact_sheet_output_count": 0', segment)
        self.assertIn('"cache_output_count": 0', segment)

    def test_generator_suppresses_reports_cache_and_non_master_outputs(self) -> None:
        self.assertIn("media_master_only=source_stage_mode", self.project_source)
        self.assertIn("write_reports=source_stage_mode", self.project_source)
        self.assertIn("write_report=source_stage_mode", self.project_source)
        self.assertIn('if source_stage_mode in {', self.project_source)
        self.assertIn('"controlled-stage-1"', self.project_source)
        self.assertIn('"controlled-stage-5"', self.project_source)
        self.assertIn('"controlled-stage-15"', self.project_source)
        self.assertIn("if not media_master_only:", self.project_source)

    def test_no_network_process_or_external_action_surface(self) -> None:
        imports = {
            alias.name.split(".", 1)[0]
            for node in ast.walk(self.tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module.split(".", 1)[0]
            for node in ast.walk(self.tree)
            if isinstance(node, ast.ImportFrom) and node.module
        )
        self.assertTrue(
            imports.isdisjoint(
                {
                    "socket",
                    "urllib",
                    "requests",
                    "httpx",
                    "subprocess",
                    "winreg",
                }
            )
        )
        self.assertNotIn("os.system", self.source)
        self.assertNotIn("Popen", self.source)
        self.assertIn('"fast_workers_used": False', self.source)
        self.assertIn('"wb_actions": 0', self.source)
        self.assertIn('"release_actions": 0', self.source)
        self.assertIn('"publication_actions": 0', self.source)
        self.assertIn('"push_actions": 0', self.source)

    def test_consumed_stage_1_pin_is_closed_after_active_code_changes(self) -> None:
        self.assertNotEqual(
            hashlib.sha256(
                runtime_config.CONTROLLED_STAGE_1_PROJECT_GENERATOR.read_bytes()
            ).hexdigest(),
            runtime_config.CONTROLLED_STAGE_1_PROJECT_GENERATOR_SHA256,
        )
        expected = (
            (
                runtime_config.CONTROLLED_STAGE_1_PROJECT_BASE,
                runtime_config.CONTROLLED_STAGE_1_PROJECT_BASE_SHA256,
            ),
            (
                runtime_config.CONTROLLED_STAGE_1_SLIDE06_TEMPLATE,
                runtime_config.CONTROLLED_STAGE_1_SLIDE06_TEMPLATE_SHA256,
            ),
            (
                runtime_config.CONTROLLED_STAGE_1_READINESS,
                runtime_config.CONTROLLED_STAGE_1_READINESS_SHA256,
            ),
            (
                runtime_config.CONTROLLED_STAGE_1_APPROVED_REGISTRY,
                runtime_config.CONTROLLED_STAGE_1_APPROVED_REGISTRY_SHA256,
            ),
        )
        for path, expected_sha256 in expected:
            self.assertEqual(
                hashlib.sha256(path.read_bytes()).hexdigest(),
                expected_sha256,
            )


if __name__ == "__main__":
    unittest.main()
