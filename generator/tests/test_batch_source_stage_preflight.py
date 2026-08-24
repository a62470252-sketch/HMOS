from __future__ import annotations

import ast
from contextlib import redirect_stderr, redirect_stdout
from copy import copy
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import pickle
from types import SimpleNamespace
import sys
import tempfile
import unittest
from unittest.mock import patch


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PIPELINE = Path(__file__).resolve().parents[2] / "pipeline"
sys.path.insert(0, str(RUNTIME))

import batch_preparation_stages  # noqa: E402
import batch_source_stage_preflight as subject  # noqa: E402
import source_routing_preflight  # noqa: E402


def _write_json(path: Path, value: object) -> bytes:
    content = (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=False,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("utf-8")
    path.write_bytes(content)
    return content


def _prepared(artwork_id: str, physical_format_plan: object = None):
    routing_digest = sha256(f"routing:{artwork_id}".encode("ascii")).hexdigest()
    return source_routing_preflight.PreparedSourceRouting(
        artwork_id=artwork_id,
        physical_format_plan=physical_format_plan,
        shared_authority=None,
        shared_locator_plan=None,
        geometry_set=None,
        expanded_bindings=(),
        size_handoff=None,
        source_handoff=SimpleNamespace(plan_digest=routing_digest),
        shared_locator_source="explicit",
        size_locator_source="explicit",
    )


def _stage_fixture(root: Path):
    product_path = root / "product_data.local.json"
    product_value = {
        "artworks": {
            artwork_id: {"artwork_id": artwork_id}
            for artwork_id in sorted(batch_preparation_stages.MATRIX_ARTWORK_IDS)
        },
        "default": {},
    }
    product_content = _write_json(product_path, product_value)
    product_sha = sha256(product_content).hexdigest()
    entries = [
        {
            "artwork_id": artwork_id,
            "format_code": "VERTICAL",
            "group_profile_id": subject._expected_profile(artwork_id),
            "per_size_locator": str(root / f"{artwork_id}-size.local.json"),
            "preview_execution_allowed": False,
            "release_allowed": False,
            "selected_size_cm": [28, 35],
            "shared_locator": str(root / f"{artwork_id}-shared.local.json"),
            "wb_action_allowed": False,
        }
        for artwork_id in batch_preparation_stages.MATRIX_ARTWORK_IDS
    ]
    stage_value = {
        "artwork_ids": list(batch_preparation_stages.MATRIX_ARTWORK_IDS),
        "composed_visual_qa_passed": False,
        "entries": entries,
        "preview_execution_allowed": False,
        "product_data": str(product_path),
        "product_data_sha256": product_sha,
        "push_allowed": False,
        "release_allowed": False,
        "selected_size_cm": [28, 35],
        "source_content_reviewed": True,
        "source_provenance_approved": False,
        "stage": subject.LOCAL_STAGE_NAME,
        "status": subject.LOCAL_STAGE_STATUS,
        "version": "1.0",
        "wb_action_allowed": False,
    }
    stage_path = root / subject.LOCAL_STAGE_FILENAME
    stage_content = _write_json(stage_path, stage_value)
    stage_sha = sha256(stage_content).hexdigest()
    return stage_path, product_value, product_sha, stage_sha


class BatchSourceStagePreflightTests(unittest.TestCase):
    def test_tracked_receipt_is_exact_current_configuration_repin(self) -> None:
        content = subject.TRACKED_RECEIPT.read_bytes()
        value = json.loads(content.decode("utf-8"))
        self.assertEqual(subject.TRACKED_RECEIPT.name, "all_15_local_source_preparation_receipt_v3.json")
        self.assertEqual(sha256(content).hexdigest(), subject.TRACKED_RECEIPT_SHA256)
        self.assertEqual(
            subject._tracked_identities(),
            (
                "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
                "93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd",
                subject.SOURCE_AUTHORITY_RECEIPT_SHA256,
            ),
        )
        self.assertTrue(value["configuration_repin_user_authorized"])
        self.assertEqual(
            value["source_authority_receipt_sha256"],
            subject.SOURCE_AUTHORITY_RECEIPT_SHA256,
        )
        self.assertTrue(all(flag is False for flag in value["configuration_repin_scope"].values()))

    def _prepare(self, root: Path):
        stage_path, product_value, product_sha, stage_sha = _stage_fixture(root)

        def physical(_product: object, *, artwork_id: str):
            return SimpleNamespace(
                artwork_id=artwork_id,
                format_code="VERTICAL",
                group_profile_id=subject._expected_profile(artwork_id),
                selected_size_cm=(28, 35),
            )

        def prepared(**kwargs: object):
            artwork_id = str(kwargs["artwork_id"])
            return _prepared(
                artwork_id,
                physical(None, artwork_id=artwork_id),
            )

        patches = (
            patch.object(
                subject,
                "_tracked_identities",
                return_value=(product_sha, stage_sha, "5" * 64),
            ),
            patch.object(
                subject.data_authority,
                "validate_product_catalog",
                return_value=product_value,
            ),
            patch.object(
                subject.data_authority,
                "plan_physical_format",
                side_effect=physical,
            ),
            patch.object(
                subject.runtime_config,
                "load_json_object",
                return_value={"slides": []},
            ),
            patch.object(
                subject.source_routing_preflight,
                "prepare_source_routing_for_product",
                side_effect=prepared,
            ),
            patch.object(
                subject.source_routing_handoff,
                "safe_source_routing_summary",
                return_value={"output_count": 16},
            ),
        )
        for current in patches:
            current.start()
            self.addCleanup(current.stop)
        self._stage_path = stage_path
        self._product_value = product_value
        return subject.prepare_batch_source_stage(stage_path)

    def test_exact_stage_builds_path_free_closed_plan(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            plan = self._prepare(Path(raw))
            summary = subject.safe_batch_source_stage_summary(plan)
            rendered = json.dumps(summary, sort_keys=True)
            self.assertEqual(summary["status"], subject.STATUS)
            self.assertEqual(summary["source_preparation_receipt_sha256"], "5" * 64)
        self.assertEqual(summary["artwork_count"], 15)
        self.assertEqual(summary["output_count"], 240)
        self.assertEqual(summary["shared_artwork_output_count"], 105)
        self.assertEqual(summary["exact_size_evidence_output_count"], 90)
        self.assertEqual(summary["source_independent_output_count"], 45)
        self.assertTrue(summary["source_mapping_complete"])
        self.assertTrue(summary["source_content_reviewed"])
        self.assertFalse(summary["source_provenance_approved"])
        self.assertFalse(summary["composed_visual_qa_passed"])
        self.assertFalse(summary["process_artwork_boundary_connected"])
        self.assertFalse(summary["ordinary_entry_source_selection_connected"])
        self.assertFalse(summary["decode_execution_allowed"])
        self.assertFalse(summary["render_execution_allowed"])
        self.assertFalse(summary["preview_execution_allowed"])
        self.assertFalse(summary["wb_action_allowed"])
        self.assertFalse(summary["release_allowed"])
        self.assertFalse(summary["push_allowed"])
        self.assertRegex(summary["plan_digest"], r"^[0-9a-f]{64}$")
        self.assertNotIn(str(Path(raw)).casefold(), rendered.casefold())
        self.assertNotIn("1042", rendered)

    def test_plan_lookup_mutation_and_serialization_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            plan = self._prepare(Path(raw))
            selected = subject.prepared_routing_for_artwork(
                plan,
                artwork_id="1042",
            )
            self.assertEqual(selected.artwork_id, "1042")
            with self.assertRaises(subject.BatchSourceStagePreflightError) as missing:
                subject.prepared_routing_for_artwork(plan, artwork_id="9999")
            self.assertEqual(missing.exception.code, subject.ARTWORK_NOT_FOUND)
            with self.assertRaises(subject.BatchSourceStagePreflightError):
                copy(plan)
            with self.assertRaises(subject.BatchSourceStagePreflightError):
                pickle.dumps(plan)
            object.__setattr__(plan, "output_count", 239)
            with self.assertRaises(subject.BatchSourceStagePreflightError) as invalid:
                subject.safe_batch_source_stage_summary(plan)
            self.assertEqual(invalid.exception.code, subject.PLAN_INVALID)

    def test_exact_1_5_15_projections_are_path_free_and_execution_locked(self) -> None:
        expected = (
            (batch_preparation_stages.STAGE_SOURCE_PREP_1, 1),
            (batch_preparation_stages.STAGE_PROFILE_PREP_5, 5),
            (batch_preparation_stages.STAGE_MATRIX_PREP_15, 15),
        )
        with tempfile.TemporaryDirectory() as raw:
            plan = self._prepare(Path(raw))
            for stage, artwork_count in expected:
                with self.subTest(stage=stage):
                    selected = subject.prepared_routings_for_stage(
                        plan,
                        stage=stage,
                    )
                    stage_plan = batch_preparation_stages.plan_batch_preparation_stage(
                        stage
                    )
                    self.assertEqual(
                        tuple(item.artwork_id for item in selected),
                        stage_plan.artwork_ids,
                    )
                    summary = subject.safe_batch_source_stage_projection_summary(
                        plan,
                        stage=stage,
                    )
                    rendered = json.dumps(summary, sort_keys=True)
                    self.assertEqual(summary["status"], subject.STAGE_PROJECTION_STATUS)
                    self.assertEqual(summary["artwork_count"], artwork_count)
                    self.assertEqual(summary["output_count"], artwork_count * 16)
                    self.assertEqual(
                        summary["shared_artwork_output_count"], artwork_count * 7
                    )
                    self.assertEqual(
                        summary["exact_size_evidence_output_count"], artwork_count * 6
                    )
                    self.assertEqual(
                        summary["source_independent_output_count"], artwork_count * 3
                    )
                    self.assertRegex(summary["projection_digest"], r"^[0-9a-f]{64}$")
                    self.assertNotIn(str(Path(raw)).casefold(), rendered.casefold())
                    for key in (
                        "decode_execution_allowed",
                        "render_execution_allowed",
                        "preview_execution_allowed",
                        "wb_action_allowed",
                        "release_allowed",
                        "push_allowed",
                    ):
                        self.assertFalse(summary[key])
            with self.assertRaises(subject.BatchSourceStagePreflightError) as invalid:
                subject.prepared_routings_for_stage(plan, stage="PROFILE_PREP_6")
            self.assertEqual(invalid.exception.code, subject.STAGE_SELECTION_INVALID)

    def test_cli_emits_only_selected_path_free_projection(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            plan = self._prepare(Path(raw))
            output = StringIO()
            with patch.object(
                subject,
                "prepare_batch_source_stage",
                return_value=plan,
            ), redirect_stdout(output):
                code = subject.main(
                    [
                        "--stage-index",
                        str(self._stage_path),
                        "--scope",
                        batch_preparation_stages.STAGE_PROFILE_PREP_5,
                    ]
                )
            result = json.loads(output.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["stage"], "PROFILE_PREP_5")
            self.assertEqual(result["artwork_count"], 5)
            self.assertEqual(result["output_count"], 80)
            self.assertNotIn(str(Path(raw)).casefold(), output.getvalue().casefold())

    def test_tracked_actual_projection_records_exact_closed_stage_chain(self) -> None:
        value = json.loads(
            (PIPELINE / "all_15_batch_stage_projection_v2.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(value["status"], "PASS_NO_DECODE_NO_RENDER")
        self.assertEqual(
            value["parent_plan_digest"],
            "43a4db538acd032557d4019d632ca136346fe33d6a991cb3e0d4a4f8b9ff3b0e",
        )
        self.assertEqual(
            [item["stage"] for item in value["projections"]],
            ["SOURCE_PREP_1", "PROFILE_PREP_5", "MATRIX_PREP_15"],
        )
        self.assertEqual(
            [item["artwork_count"] for item in value["projections"]],
            [1, 5, 15],
        )
        self.assertEqual(
            [item["output_count"] for item in value["projections"]],
            [16, 80, 240],
        )
        for item in value["projections"]:
            self.assertRegex(item["projection_digest"], r"^[0-9a-f]{64}$")
        self.assertTrue(value["source_mapping_complete"])
        self.assertTrue(value["source_content_reviewed"])
        self.assertFalse(value["source_provenance_approved"])
        self.assertFalse(value["composed_visual_qa_passed"])
        for key in (
            "decode_execution_allowed",
            "render_execution_allowed",
            "preview_execution_allowed",
            "wb_action_allowed",
            "release_allowed",
            "push_allowed",
        ):
            self.assertFalse(value[key])

    def test_exact_product_is_reselected_from_unchanged_stage_only(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            plan = self._prepare(Path(raw))
            selected = subject.validated_product_for_artwork(
                plan,
                stage_index=self._stage_path,
                artwork_id="1042",
            )
            self.assertEqual(selected, self._product_value["artworks"]["1042"])
            selected["changed"] = True
            second = subject.validated_product_for_artwork(
                plan,
                stage_index=self._stage_path,
                artwork_id="1042",
            )
            self.assertNotIn("changed", second)
            self._stage_path.write_bytes(self._stage_path.read_bytes() + b" ")
            with self.assertRaises(subject.BatchSourceStagePreflightError) as changed:
                subject.validated_product_for_artwork(
                    plan,
                    stage_index=self._stage_path,
                    artwork_id="1042",
                )
            self.assertEqual(changed.exception.code, subject.STAGE_MANIFEST_INVALID)

    def test_changed_stage_and_cli_arguments_are_fixed_and_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            stage_path, _product, product_sha, stage_sha = _stage_fixture(root)
            stage_path.write_bytes(stage_path.read_bytes() + b" ")
            with patch.object(
                subject,
                "_tracked_identities",
                return_value=(product_sha, stage_sha, "5" * 64),
            ):
                with self.assertRaises(subject.BatchSourceStagePreflightError) as caught:
                    subject.prepare_batch_source_stage(stage_path)
            self.assertEqual(caught.exception.code, subject.STAGE_MANIFEST_INVALID)

        sentinel = "PRIVATE-LOCAL-PATH-SENTINEL"
        stderr = StringIO()
        with redirect_stderr(stderr):
            code = subject.main(["--unknown", sentinel])
        self.assertEqual(code, 2)
        self.assertIn(subject.ARGUMENTS_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())

    def test_runtime_surface_has_no_decode_render_network_or_core_import(self) -> None:
        tree = ast.parse(
            (RUNTIME / "batch_source_stage_preflight.py").read_text(
                encoding="utf-8"
            )
        )
        imports = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        attributes = {
            node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
        }
        self.assertTrue(
            imports.isdisjoint(
                {"cv2", "PIL", "numpy", "socket", "subprocess", "project_generator"}
            )
        )
        self.assertTrue(
            attributes.isdisjoint(
                {
                    "load_rgb",
                    "load_rgb_bytes",
                    "imdecode",
                    "render_flat_slide",
                    "process_artwork",
                    "Popen",
                    "run",
                    "connect",
                }
            )
        )
        core = (RUNTIME / "project_generator.py").read_text(encoding="utf-8")
        self.assertIn("import batch_source_stage_preflight", core)
        self.assertIn("prepare_batch_source_stage", core)
        self.assertIn("safe_batch_source_stage_summary", core)
        self.assertIn("import generator_source_integration", core)
        core_tree = ast.parse(core)
        main_node = next(
            node
            for node in core_tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "main"
        )
        main_source = ast.get_source_segment(core, main_node) or ""
        self.assertIn(
            "_validate_artwork_1042_source_stage_at_process_boundary",
            main_source,
        )
        worker_node = next(
            node
            for node in core_tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_fast_render_worker"
        )
        worker_source = ast.get_source_segment(core, worker_node) or ""
        self.assertNotIn("source_integration_plan", worker_source)


if __name__ == "__main__":
    unittest.main()
