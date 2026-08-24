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
ENTRY = RUNTIME / "one_local_preview_1042.py"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import runtime_config


def marker_payload(source_stage_sha256: str = "2" * 64) -> dict[str, object]:
    return {
        "schema": runtime_config.ONE_LOCAL_PREVIEW_SCHEMA,
        "status": runtime_config.ONE_LOCAL_PREVIEW_STATUS,
        "attempt": runtime_config.ONE_LOCAL_PREVIEW_ATTEMPT,
        "decision_sha256": runtime_config.ONE_LOCAL_PREVIEW_DECISION_SHA256,
        "artwork_id": runtime_config.ONE_LOCAL_PREVIEW_ARTWORK_ID,
        "size_cm": list(runtime_config.ONE_LOCAL_PREVIEW_SIZE_CM),
        "mode": runtime_config.ONE_LOCAL_PREVIEW_MODE,
        "selected_output_ids": list(
            runtime_config.ONE_LOCAL_PREVIEW_OUTPUT_IDS
        ),
        "shared_source_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_SHARED_SOURCE_SHA256
        ),
        "source_routing_status": (
            "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"
        ),
        "source_stage_index_sha256": source_stage_sha256,
        "product_data_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_PRODUCT_DATA_SHA256
        ),
        "runtime_binding_sha256": "1" * 64,
        "project_base_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256
        ),
        "project_generator_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256
        ),
        "slide06_template_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256
        ),
        "slide06_activation_sha256": (
            hashlib.sha256(
                runtime_config.ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION.read_bytes()
            ).hexdigest()
        ),
        "source_preparation_receipt_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_SOURCE_PREPARATION_SHA256
        ),
        "marketplace_copy_approval_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL_SHA256
        ),
        "marketplace_copy_application_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION_SHA256
        ),
        "mobile_hero_correction_application_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION_SHA256
        ),
        "approved_registry_sha256": (
            runtime_config.ONE_LOCAL_PREVIEW_APPROVED_REGISTRY_SHA256
        ),
        "created_at": "2026-08-21T00:00:00+00:00",
    }


class OneLocalPreviewLockTests(unittest.TestCase):
    def test_default_execution_remains_locked(self) -> None:
        runtime_config.enforce_stabilization_execution_lock(
            validate_config_only=True
        )
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.enforce_stabilization_execution_lock(
                validate_config_only=False
            )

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
                *runtime_config.one_local_preview_arguments(stage),
            ]
            with (
                mock.patch.object(
                    runtime_config,
                    "ONE_LOCAL_PREVIEW_MARKER",
                    marker,
                ),
                mock.patch.object(sys, "argv", argv),
                mock.patch.object(
                    runtime_config,
                    "_validate_one_local_preview_bound_files",
                    lambda _payload: None,
                ),
            ):
                with runtime_config.authorized_one_local_preview(
                    marker,
                    source_stage_index=stage,
                ):
                    self.assertTrue(
                        runtime_config.one_local_preview_source_stage_active(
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

    def test_argument_or_marker_mutation_fails_closed(self) -> None:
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
            with (
                mock.patch.object(
                    runtime_config,
                    "ONE_LOCAL_PREVIEW_MARKER",
                    marker,
                ),
                mock.patch.object(
                    runtime_config,
                    "_validate_one_local_preview_bound_files",
                    lambda _payload: None,
                ),
            ):
                with mock.patch.object(
                    sys,
                    "argv",
                    [str(PROJECT_GENERATOR), "--mode", "preview"],
                ):
                    with self.assertRaises(runtime_config.ConfigurationError):
                        with runtime_config.authorized_one_local_preview(
                            marker,
                            source_stage_index=stage,
                        ):
                            pass

                argv = [
                    str(PROJECT_GENERATOR),
                    *runtime_config.one_local_preview_arguments(stage),
                ]
                with mock.patch.object(sys, "argv", argv):
                    with runtime_config.authorized_one_local_preview(
                        marker,
                        source_stage_index=stage,
                    ):
                        changed = marker_payload(stage_sha256)
                        changed["status"] = "COMPLETED_ONE_LOCAL_PREVIEW"
                        marker.write_text(
                            json.dumps(changed, sort_keys=True),
                            encoding="utf-8",
                        )
                        with self.assertRaises(runtime_config.ConfigurationError):
                            runtime_config.enforce_stabilization_execution_lock(
                                validate_config_only=False
                            )

    def test_source_stage_mutation_revokes_decoder_connection(self) -> None:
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
                *runtime_config.one_local_preview_arguments(stage),
            ]
            with (
                mock.patch.object(runtime_config, "ONE_LOCAL_PREVIEW_MARKER", marker),
                mock.patch.object(sys, "argv", argv),
                mock.patch.object(
                    runtime_config,
                    "_validate_one_local_preview_bound_files",
                    lambda _payload: None,
                ),
                runtime_config.authorized_one_local_preview(
                    marker,
                    source_stage_index=stage,
                ),
            ):
                stage.write_text('{"stage":"changed"}', encoding="utf-8")
                self.assertFalse(
                    runtime_config.one_local_preview_source_stage_active(stage)
                )


class OneLocalPreviewEntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = ENTRY.read_text(encoding="utf-8-sig")
        cls.tree = ast.parse(cls.source, filename=str(ENTRY))

    def test_entry_is_exact_one_artwork_one_size_and_ten_plus_one(self) -> None:
        self.assertIn('EXPECTED_SHARED_SHA256 = (', self.source)
        self.assertIn('"one-local-preview-1042-28x35-r7"', self.source)
        self.assertNotIn('"one-local-preview-1042-28x35-r6"', self.source)
        self.assertEqual(
            runtime_config.ONE_LOCAL_PREVIEW_DECISION.name,
            "2026-08-23-artwork-1042-mobile-hero-correction-and-local-preview.md",
        )
        self.assertIn('"06-28x35"', self.source)
        self.assertEqual(
            runtime_config.ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX[-2:],
            ("--artworks", "1042"),
        )
        self.assertIn("--mode", runtime_config.ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX)
        self.assertIn("preview", runtime_config.ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX)
        self.assertIn("one_local_preview_source_stage.local.json", self.source)
        self.assertIn("EXPECTED_PRODUCT_ARTWORK_IDS", self.source)
        self.assertNotIn('"--mode",\n            "release"', self.source)

    def test_authority_is_consumed_before_render_and_finalized_after(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        prepare = segment.index("_prepare_or_resume_one_shot_runtime")
        execute = segment.index("_execute_preview")
        verify = segment.index("_verify_outputs", execute)
        finalize = segment.index("_finalize_marker", verify)
        self.assertLess(prepare, execute)
        self.assertLess(execute, verify)
        self.assertLess(verify, finalize)

    def test_corrected_slide06_bytes_are_bound_before_render(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        bind = segment.index("_verify_active_corrected_slide06")
        execute = segment.index("_execute_preview")
        self.assertLess(bind, execute)
        self.assertIn("EXPECTED_PROJECT_BASE_SHA256", self.source)
        self.assertIn("EXPECTED_PROJECT_GENERATOR_SHA256", self.source)
        self.assertIn("EXPECTED_SLIDE06_TEMPLATE_SHA256", self.source)
        self.assertIn("SLIDE06_ACTIVATION", self.source)
        self.assertIn('"ACTIVE_NO_RENDER_VERIFIED"', self.source)

    def test_consumed_preview_bindings_match_active_bytes(self) -> None:
        self.assertIn(
            "RECONSTRUCTED_BYTE_IDENTICAL",
            runtime_config.ONE_LOCAL_PREVIEW_PROJECT_GENERATOR.name,
        )
        self.assertIn("registry_create_remaining_14", str(runtime_config.ONE_LOCAL_PREVIEW_APPROVED_REGISTRY))
        self.assertIn("before_remaining14_5d10b6efa1ef", runtime_config.ONE_LOCAL_PREVIEW_APPROVED_REGISTRY.name)
        reconstruction_receipt = (
            ROOT / "pipeline" / "reconstructed_preview_7_generator_binding_v1.json"
        )
        reconstruction_content = reconstruction_receipt.read_bytes()
        self.assertEqual(
            hashlib.sha256(reconstruction_content).hexdigest(),
            "98cbdd195b1ccd29a51ae7c851bd58f3ffc3e0aaba86d39bae29f1106cea98e5",
        )
        reconstruction = json.loads(reconstruction_content.decode("utf-8"))
        self.assertEqual(
            reconstruction["status"],
            "RECONSTRUCTED_BYTE_IDENTICAL_SHA256_VERIFIED",
        )
        self.assertFalse(
            reconstruction["classification"]["historical_original_found"]
        )
        self.assertTrue(
            reconstruction["classification"]["reconstructed_after_event"]
        )
        expected = (
            (
                runtime_config.ONE_LOCAL_PREVIEW_PROJECT_BASE,
                runtime_config.ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256,
            ),
            (
                runtime_config.ONE_LOCAL_PREVIEW_PROJECT_GENERATOR,
                runtime_config.ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256,
            ),
            (
                runtime_config.ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE,
                runtime_config.ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256,
            ),
        )
        for path, expected_sha256 in expected:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(actual, expected_sha256)
        copy_expected = (
            (
                runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL,
                runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPROVAL_SHA256,
            ),
            (
                runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION,
                runtime_config.ONE_LOCAL_PREVIEW_MARKETPLACE_APPLICATION_SHA256,
            ),
            (
                runtime_config.ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION,
                runtime_config.ONE_LOCAL_PREVIEW_MOBILE_HERO_CORRECTION_SHA256,
            ),
            (
                runtime_config.ONE_LOCAL_PREVIEW_APPROVED_REGISTRY,
                runtime_config.ONE_LOCAL_PREVIEW_APPROVED_REGISTRY_SHA256,
            ),
        )
        for path, expected_sha256 in copy_expected:
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected_sha256)

    def test_no_network_process_or_wb_release_write_surface(self) -> None:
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
        self.assertIn('"wb_actions": 0', self.source)
        self.assertIn('"release_actions": 0', self.source)
        self.assertIn('"publication_actions": 0', self.source)
        self.assertIn('"push_actions": 0', self.source)

    def test_entry_requires_isolated_frozen_runtime_and_exact_sources(self) -> None:
        self.assertIn("_assert_isolated_interpreter", self.source)
        self.assertIn("verify_binding", self.source)
        self.assertIn("_assert_distribution", self.source)
        self.assertIn("prepare_source_routing_for_product", self.source)
        self.assertIn("safe_source_routing_summary", self.source)
        self.assertIn("read_verified_shared_artwork_source_bytes", self.source)
        self.assertIn("validate_verified_shared_artwork_source_payload", self.source)
        self.assertIn("authorized_one_local_preview", self.source)
        self.assertIn("one_local_preview_arguments", self.source)

    def test_resume_requires_consumed_state_without_any_output(self) -> None:
        resume = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "_prepare_or_resume_one_shot_runtime"
        )
        segment = ast.get_source_segment(self.source, resume)
        self.assertIsNotNone(segment)
        assert segment is not None
        self.assertIn("OUTPUT_ROOT.exists()", segment)
        self.assertIn("RELEASE_ROOT.exists()", segment)
        self.assertIn("RECEIPT_PATH.exists()", segment)
        self.assertIn("_load_consumed_marker()", segment)
        self.assertIn("_sha256_file(STAGED_SOURCE)", segment)

    def test_completed_render_is_finalized_without_a_second_render(self) -> None:
        main = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        segment = ast.get_source_segment(self.source, main)
        self.assertIsNotNone(segment)
        assert segment is not None
        recovery = segment.index("if OUTPUT_ROOT.exists()")
        prepare = segment.index("_prepare_or_resume_one_shot_runtime")
        execute = segment.index("_execute_preview")
        self.assertLess(recovery, prepare)
        self.assertLess(recovery, execute)
        recovery_block = segment[recovery:prepare]
        self.assertIn("_verify_outputs", recovery_block)
        self.assertIn("_finalize_marker", recovery_block)
        self.assertNotIn("_execute_preview", recovery_block)

    def test_contact_sheet_is_not_counted_as_a_card(self) -> None:
        verify = next(
            node
            for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_verify_outputs"
        )
        segment = ast.get_source_segment(self.source, verify)
        self.assertIsNotNone(segment)
        assert segment is not None
        self.assertIn('"00_CONTACT_SHEET.jpg"', segment)
        self.assertIn("all_desktop_jpegs", segment)
        self.assertIn("len(desktop) != 11", segment)


if __name__ == "__main__":
    unittest.main()
