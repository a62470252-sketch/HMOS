from __future__ import annotations

import ast
import json
from pathlib import Path
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError, replace


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "source_routing_handoff.py"
PROJECT_PATH = RUNTIME / "project.base.json"
sys.path.insert(0, str(RUNTIME))

import shared_artwork_source_authority  # noqa: E402
import shared_artwork_source_locator  # noqa: E402
import size_slide_source_handoff  # noqa: E402
import slide_source_routing  # noqa: E402
import source_routing_handoff as subject  # noqa: E402

from generator.tests.shared_artwork_source_test_support import (  # noqa: E402
    build_fixture as build_shared_fixture,
)
from generator.tests.test_size_slide_source_handoff import (  # noqa: E402
    build_handoff,
)


def project() -> dict[str, object]:
    return json.loads(PROJECT_PATH.read_text(encoding="utf-8"))


def build_combined(root: Path):
    artwork_id = "SYNTHETIC-COMBINED-ARTWORK"
    (root / "size").mkdir()
    (root / "shared").mkdir()
    physical, _, geometry, expanded, size_handoff = build_handoff(
        root / "size",
        artwork_id=artwork_id,
    )
    repository, _, locator_path, _, _ = build_shared_fixture(
        root / "shared",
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
    handoff = subject.bind_source_routing_handoff(
        project=project(),
        physical_format_plan=physical,
        shared_authority=authority,
        shared_locator_plan=shared_plan,
        size_handoff=size_handoff,
        geometry_set=geometry,
        expanded_bindings=expanded,
    )
    return physical, authority, geometry, expanded, handoff


def assert_code(test_case: unittest.TestCase, code: str, callback: object) -> None:
    with test_case.assertRaises(subject.SourceRoutingHandoffError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SourceRoutingHandoffTests(unittest.TestCase):
    def test_exact_sixteen_output_partition_is_bound_without_execution(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            physical, authority, geometry, expanded, handoff = build_combined(
                Path(raw)
            )
            self.assertIs(
                subject.validate_source_routing_handoff(
                    handoff,
                    project=project(),
                    physical_format_plan=physical,
                    shared_authority=authority,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                ),
                handoff,
            )
        self.assertEqual(len(handoff.entries), 16)
        self.assertEqual(handoff.shared_artwork_output_count, 7)
        self.assertEqual(handoff.exact_size_evidence_output_count, 6)
        self.assertEqual(handoff.source_independent_output_count, 3)
        self.assertTrue(handoff.source_mapping_complete)
        self.assertTrue(handoff.geometry_policy_validation_required)
        self.assertFalse(handoff.source_content_reviewed)
        self.assertFalse(handoff.source_provenance_approved)
        self.assertFalse(handoff.visual_qa_passed)
        self.assertFalse(handoff.decode_execution_allowed)
        self.assertFalse(handoff.render_execution_allowed)
        self.assertFalse(handoff.release_execution_allowed)

    def test_shared_size_and_independent_outputs_get_exact_semantics(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, _, _, handoff = build_combined(Path(raw))
        shared = tuple(
            entry
            for entry in handoff.entries
            if entry.source_kind == slide_source_routing.SHARED_ARTWORK_PIXELS
        )
        size = tuple(
            entry
            for entry in handoff.entries
            if entry.source_kind
            == slide_source_routing.EXACT_SIZE_GEOMETRY_EVIDENCE
        )
        independent = tuple(
            entry
            for entry in handoff.entries
            if entry.source_kind == slide_source_routing.SOURCE_INDEPENDENT
        )
        self.assertEqual(tuple(entry.output_id for entry in shared), (
            "01", "02", "03", "04", "05", "09", "10"
        ))
        self.assertEqual(len({entry.source_fingerprint_sha256 for entry in shared}), 1)
        self.assertTrue(all(entry.source_pixels_required for entry in shared))
        self.assertEqual(
            tuple(entry.output_id for entry in size),
            (
                "06-10x20", "06-20x30", "06-30x40",
                "06-35x44", "06-40x50", "06-50x60",
            ),
        )
        self.assertTrue(
            all(entry.exact_size_geometry_evidence_required for entry in size)
        )
        self.assertTrue(all(not entry.source_pixels_required for entry in size))
        self.assertEqual(
            tuple(entry.output_id for entry in independent),
            ("07", "08", "11"),
        )
        self.assertTrue(all(entry.source_independent for entry in independent))
        self.assertTrue(
            all(not entry.point_of_use_reverification_required for entry in independent)
        )

    def test_output_selector_is_exact_and_path_free(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            physical, authority, geometry, expanded, handoff = build_combined(
                Path(raw)
            )
            selected = subject.binding_for_output(
                handoff,
                output_id="06-35x44",
                project=project(),
                physical_format_plan=physical,
                shared_authority=authority,
                geometry_set=geometry,
                expanded_bindings=expanded,
            )
            self.assertEqual(selected.size_cm, (35, 44))
            assert_code(
                self,
                subject.OUTPUT_NOT_FOUND,
                lambda: subject.binding_for_output(
                    handoff,
                    output_id="06",
                    project=project(),
                    physical_format_plan=physical,
                    shared_authority=authority,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                ),
            )
        rendered = repr(handoff) + json.dumps(subject.safe_source_routing_summary(handoff))
        self.assertNotIn("controlled", rendered.casefold())
        self.assertNotIn("synthetic-combined-artwork", rendered.casefold())

    def test_mutation_and_project_drift_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            physical, authority, geometry, expanded, handoff = build_combined(
                Path(raw)
            )
            object.__setattr__(handoff, "plan_digest", "0" * 64)
            assert_code(
                self,
                subject.HANDOFF_INVALID,
                lambda: subject.validate_source_routing_handoff(
                    handoff,
                    project=project(),
                    physical_format_plan=physical,
                    shared_authority=authority,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                ),
            )

        for field, hostile in (
            ("version", object()),
            ("status", object()),
            ("output_count", True),
            ("shared_artwork_output_count", 8),
            ("source_mapping_complete", False),
            ("geometry_policy_validation_required", False),
            ("decode_execution_allowed", True),
        ):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as raw:
                physical, authority, geometry, expanded, handoff = build_combined(
                    Path(raw)
                )
                object.__setattr__(handoff, field, hostile)
                assert_code(
                    self,
                    subject.HANDOFF_INVALID,
                    lambda handoff=handoff: subject.validate_source_routing_handoff(
                        handoff,
                        project=project(),
                        physical_format_plan=physical,
                        shared_authority=authority,
                        geometry_set=geometry,
                        expanded_bindings=expanded,
                    ),
                )
                assert_code(
                    self,
                    subject.HANDOFF_INVALID,
                    lambda handoff=handoff: subject.safe_source_routing_summary(
                        handoff
                    ),
                )

        with tempfile.TemporaryDirectory() as raw:
            physical, authority, geometry, expanded, handoff = build_combined(
                Path(raw)
            )
            changed_entry = replace(
                handoff.entries[0],
                source_fingerprint_sha256="0" * 64,
            )
            object.__setattr__(
                handoff,
                "entries",
                (changed_entry,) + handoff.entries[1:],
            )
            assert_code(
                self,
                subject.HANDOFF_INVALID,
                lambda: subject.validate_source_routing_handoff(
                    handoff,
                    project=project(),
                    physical_format_plan=physical,
                    shared_authority=authority,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            physical, authority, geometry, expanded, handoff = build_combined(
                Path(raw)
            )
            changed = project()
            by_id = {slide["id"]: slide for slide in changed["slides"]}
            by_id["02"]["renderer"] = "artwork_quads"
            assert_code(
                self,
                subject.ROUTING_INVALID,
                lambda: subject.validate_source_routing_handoff(
                    handoff,
                    project=changed,
                    physical_format_plan=physical,
                    shared_authority=authority,
                    geometry_set=geometry,
                    expanded_bindings=expanded,
                ),
            )

    def test_entries_are_immutable_and_module_has_no_effect_surface(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, _, _, handoff = build_combined(Path(raw))
        with self.assertRaises(FrozenInstanceError):
            handoff.render_execution_allowed = True  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            handoff.entries[0].source_kind = "hostile"  # type: ignore[misc]

        text = MODULE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(text)
        imported = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertTrue(
            imported.isdisjoint(
                {"os", "pathlib", "socket", "subprocess", "urllib", "PIL", "cv2", "numpy"}
            )
        )
        attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(
            attributes.isdisjoint(
                {
                    "open", "read_bytes", "write_bytes", "write_text", "mkdir",
                    "read_verified_source_bytes", "read_verified_shared_artwork_source_bytes",
                    "load_rgb", "render", "run", "Popen",
                }
            )
        )


if __name__ == "__main__":
    unittest.main()
