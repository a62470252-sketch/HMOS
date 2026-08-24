from __future__ import annotations

import ast
import copy
from hashlib import sha256
import json
from pathlib import Path
import pickle
import sys
import tempfile
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
PROJECT_GENERATOR_PATH = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import generator_source_integration as subject  # noqa: E402
import shared_artwork_source_authority  # noqa: E402
import shared_artwork_source_locator  # noqa: E402
import source_routing_handoff  # noqa: E402

from generator.tests.shared_artwork_source_test_support import (  # noqa: E402
    build_fixture as build_shared_fixture,
)
from generator.tests.test_size_slide_source_handoff import (  # noqa: E402
    build_handoff,
)


def project() -> dict[str, object]:
    return json.loads(PROJECT_PATH.read_text(encoding="utf-8"))


def build_integration(root: Path):
    artwork_id = "SYNTHETIC-GENERATOR-INTEGRATION"
    size_root = root / "size"
    shared_root = root / "shared"
    size_root.mkdir()
    shared_root.mkdir()
    physical, _, geometry, expanded, size_handoff = build_handoff(
        size_root,
        artwork_id=artwork_id,
    )
    repository, sources, locator_path, _, content = build_shared_fixture(
        shared_root,
        artwork_id=artwork_id,
    )
    authority = shared_artwork_source_authority.plan_shared_artwork_identity(
        physical
    )
    selection = shared_artwork_source_locator.select_shared_artwork_source_locator(
        locator_path
    )
    shared_plan = shared_artwork_source_locator.validate_shared_artwork_source_locator(
        selection,
        authority=authority,
        physical_format_plan=physical,
        repository_root=repository,
    )
    routed = source_routing_handoff.bind_source_routing_handoff(
        project=project(),
        physical_format_plan=physical,
        shared_authority=authority,
        shared_locator_plan=shared_plan,
        size_handoff=size_handoff,
        geometry_set=geometry,
        expanded_bindings=expanded,
    )
    fingerprints = {
        entry.output_id: sha256(
            f"policy:{entry.output_id}".encode("ascii")
        ).hexdigest()
        for entry in routed.entries
    }
    integration = subject.bind_generator_source_integration(
        routed,
        project=project(),
        physical_format_plan=physical,
        geometry_set=geometry,
        expanded_bindings=expanded,
        geometry_policy_fingerprints=fingerprints,
    )
    return (
        physical,
        geometry,
        expanded,
        fingerprints,
        integration,
        sources,
        content,
    )


def assert_code(test_case: unittest.TestCase, code: str, callback: object) -> None:
    with test_case.assertRaises(subject.GeneratorSourceIntegrationError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class GeneratorSourceIntegrationTests(unittest.TestCase):
    def test_exact_sixteen_output_boundary_is_path_free_and_locked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            (
                physical,
                geometry,
                expanded,
                fingerprints,
                integration,
                _sources,
                _content,
            ) = build_integration(Path(raw))
            self.assertIs(
                subject.validate_generator_source_integration(
                    integration,
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=fingerprints,
                ),
                integration,
            )
        self.assertEqual(integration.output_count, 16)
        self.assertEqual(integration.shared_artwork_output_count, 7)
        self.assertEqual(integration.exact_size_evidence_output_count, 6)
        self.assertEqual(integration.source_independent_output_count, 3)
        self.assertTrue(integration.source_mapping_complete)
        self.assertTrue(integration.geometry_policy_fingerprints_transport_bound)
        self.assertTrue(integration.geometry_policy_validation_required)
        self.assertTrue(integration.point_of_use_reader_prepared)
        self.assertFalse(integration.process_artwork_boundary_connected)
        self.assertFalse(integration.ordinary_entry_source_selection_connected)
        self.assertFalse(integration.decode_execution_allowed)
        self.assertFalse(integration.render_execution_allowed)
        self.assertFalse(integration.release_execution_allowed)
        rendered = repr(integration) + json.dumps(
            subject.safe_generator_source_summary(integration),
            sort_keys=True,
        )
        self.assertNotIn("controlled-shared-artwork", rendered)
        self.assertNotIn("synthetic-generator-integration", rendered.casefold())

    def test_shared_payload_is_reverified_once_and_nonshared_output_rejects(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            (
                physical,
                geometry,
                expanded,
                fingerprints,
                integration,
                _sources,
                content,
            ) = build_integration(Path(raw))
            payload = subject.read_verified_shared_artwork_payload(
                integration,
                output_id="01",
                project=project(),
                physical_format_plan=physical,
                geometry_set=geometry,
                expanded_bindings=expanded,
                geometry_policy_fingerprints=fingerprints,
            )
            self.assertEqual(payload.content, content)
            self.assertTrue(payload.point_of_use_bytes_verified)
            self.assertFalse(payload.decode_execution_allowed)
            assert_code(
                self,
                subject.SHARED_OUTPUT_REQUIRED,
                lambda: subject.read_verified_shared_artwork_payload(
                    integration,
                    output_id="06-35x44",
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=fingerprints,
                ),
            )

    def test_changed_source_fails_before_payload_return(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            (
                physical,
                geometry,
                expanded,
                fingerprints,
                integration,
                sources,
                _content,
            ) = build_integration(Path(raw))
            source = next(
                path
                for path in sources.glob("*.png")
                if path.name != shared_artwork_source_locator.CONTROLLED_ROOT_MARKER
            )
            source.write_bytes(source.read_bytes() + b"changed")
            assert_code(
                self,
                subject.SHARED_PAYLOAD_INVALID,
                lambda: subject.read_verified_shared_artwork_payload(
                    integration,
                    output_id="01",
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=fingerprints,
                ),
            )

    def test_policy_mutation_plan_mutation_and_output_lookup_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            (
                physical,
                geometry,
                expanded,
                fingerprints,
                integration,
                _sources,
                _content,
            ) = build_integration(Path(raw))
            changed = dict(fingerprints)
            changed["01"] = "0" * 64
            assert_code(
                self,
                subject.INTEGRATION_PLAN_INVALID,
                lambda: subject.validate_generator_source_integration(
                    integration,
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=changed,
                ),
            )
            object.__setattr__(integration, "plan_digest", "0" * 64)
            assert_code(
                self,
                subject.INTEGRATION_PLAN_INVALID,
                lambda: subject.validate_generator_source_integration(
                    integration,
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=fingerprints,
                ),
            )
            assert_code(
                self,
                subject.INTEGRATION_PLAN_INVALID,
                lambda: subject.safe_generator_source_summary(integration),
            )

        for field, hostile in (
            ("version", object()),
            ("status", object()),
            ("output_count", True),
            ("geometry_policy_validation_required", False),
            ("point_of_use_reader_prepared", False),
            ("process_artwork_boundary_connected", True),
            ("decode_execution_allowed", True),
            ("render_execution_allowed", True),
            ("release_execution_allowed", True),
        ):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as raw:
                *_, integration, _sources, _content = build_integration(Path(raw))
                object.__setattr__(integration, field, hostile)
                assert_code(
                    self,
                    subject.INTEGRATION_PLAN_INVALID,
                    lambda integration=integration: (
                        subject.safe_generator_source_summary(integration)
                    ),
                )

        with tempfile.TemporaryDirectory() as raw:
            (
                physical,
                geometry,
                expanded,
                fingerprints,
                integration,
                _sources,
                _content,
            ) = build_integration(Path(raw))
            assert_code(
                self,
                subject.OUTPUT_NOT_FOUND,
                lambda: subject.binding_for_output(
                    integration,
                    output_id="06",
                    project=project(),
                    physical_format_plan=physical,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                    geometry_policy_fingerprints=fingerprints,
                ),
            )

    def test_opaque_plan_cannot_cross_process_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            *_, integration, _sources, _content = build_integration(Path(raw))
            for operation in (
                lambda: copy.copy(integration),
                lambda: pickle.dumps(integration),
            ):
                assert_code(self, subject.INTEGRATION_PLAN_INVALID, operation)

    def test_core_payload_read_is_only_inside_exact_one_shot_capability(self) -> None:
        integration_source = (
            RUNTIME / "generator_source_integration.py"
        ).read_text(encoding="utf-8")
        integration_tree = ast.parse(integration_source)
        imported = {
            alias.name
            for node in ast.walk(integration_tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imported.update(
            node.module
            for node in ast.walk(integration_tree)
            if isinstance(node, ast.ImportFrom) and node.module
        )
        self.assertNotIn("project_generator", imported)
        self.assertTrue(
            imported.isdisjoint({"cv2", "PIL", "socket", "subprocess"})
        )
        core_source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8")
        self.assertIn("batch_source_stage_preflight", core_source)
        self.assertIn("import generator_source_integration", core_source)
        core_tree = ast.parse(core_source)
        process = next(
            node
            for node in core_tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "process_artwork"
        )
        worker = next(
            node
            for node in core_tree.body
            if isinstance(node, ast.FunctionDef) and node.name == "_fast_render_worker"
        )
        process_source = ast.get_source_segment(core_source, process) or ""
        worker_source = ast.get_source_segment(core_source, worker) or ""
        self.assertIn("_validate_runtime_generator_source_integration", process_source)
        lock = process_source.index("validate_config_only=False")
        one_shot = process_source.index(
            "one_local_preview_source_stage_active"
        )
        controlled_stage = process_source.index(
            "controlled_stage_1_source_stage_active"
        )
        payload_read = process_source.index(
            "read_verified_shared_artwork_payload"
        )
        payload_decode = process_source.index("hero.load_rgb_bytes")
        self.assertLess(lock, one_shot)
        self.assertLess(one_shot, controlled_stage)
        self.assertLess(controlled_stage, payload_read)
        self.assertLess(one_shot, payload_read)
        self.assertLess(payload_read, payload_decode)
        self.assertIn(
            '"source-stage payload decoding is outside an exact one-shot capability"',
            process_source,
        )
        self.assertNotIn("source_integration_plan", worker_source)


if __name__ == "__main__":
    unittest.main()
