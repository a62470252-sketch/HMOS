from __future__ import annotations

import ast
import copy
import dataclasses
import pickle
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "size_slide_source_handoff.py"
SIZE_QA_PATH = (
    RUNTIME.parents[1]
    / "HOLSTORY_AI_KNOWLEDGE"
    / "06_HOLSTORY_QA"
    / "Approved"
    / "HOLSTORY_Size_Layout_QA_Checklist_v1.3.md"
)
sys.path.insert(0, str(RUNTIME))

import geometry_authority  # noqa: E402
import data_authority  # noqa: E402
import size_slide_geometry  # noqa: E402
import size_slide_source_handoff as subject  # noqa: E402
import source_locator_runtime  # noqa: E402

from generator.tests.test_source_locator_runtime import (  # noqa: E402
    DEFAULT_SIZES,
    build_fixture,
    physical_plan,
)


def variant(size: tuple[int, int], index: int) -> dict[str, object]:
    width_cm, height_cm = size
    return {
        "size": f"{width_cm}\u00d7{height_cm}",
        "source_size": f"{width_cm}\u0445{height_cm}",
        "width_cm": width_cm,
        "height_cm": height_cm,
        "format": "VERTICAL",
        "seller_article": f"SYNTHETIC-SELLER-{index}",
        "wb_article": None,
        "barcode": None,
        "verified": True,
        "source": data_authority.BOUND_VARIANT_SOURCE,
        "release_allowed": False,
    }


def expected_variants() -> list[dict[str, object]]:
    return [variant(size, index) for index, size in enumerate(DEFAULT_SIZES, 1)]


def expanded_project() -> dict[str, object]:
    slides: list[dict[str, object]] = []
    for index, size in enumerate(DEFAULT_SIZES, 1):
        width_cm, height_cm = size
        slides.append(
            {
                "id": "06",
                "render_id": f"06-{width_cm}x{height_cm}",
                "name": "Size",
                "renderer": "sizes_hmos",
                "geometry_class": "EXACT_SKU_GEOMETRY",
                "current_size_variant": variant(size, index),
                "enabled": True,
            }
        )
    return {"slides": slides}


def build_handoff(root: Path, *, artwork_id: str = "SYNTHETIC-ARTWORK"):
    repository, _, locator_path, _ = build_fixture(
        root,
        artwork_id=artwork_id,
    )
    physical = physical_plan(artwork_id=artwork_id)
    locator_plan = source_locator_runtime.validate_per_size_source_locator(
        source_locator_runtime.select_source_locator_path(locator_path),
        physical_format_plan=physical,
        repository_root=repository,
    )
    geometry_set = size_slide_geometry.plan_size_slide_geometry_set(
        physical,
        provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
    )
    bindings = size_slide_geometry.bind_expanded_size_slides(
        expanded_project(),
        geometry_set,
        expected_variants=expected_variants(),
    )
    handoff = subject.bind_size_slide_sources(
        locator_plan,
        geometry_set,
        bindings,
    )
    return physical, locator_plan, geometry_set, bindings, handoff


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(subject.SizeSlideSourceHandoffError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SizeSlideSourceHandoffTests(unittest.TestCase):
    def test_binds_exactly_six_sources_without_io_or_execution_permission(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            physical, locator, geometry, bindings, handoff = build_handoff(
                Path(raw)
            )
            self.assertIs(
                subject.validate_size_slide_source_handoff(
                    handoff,
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
                handoff,
            )
            self.assertEqual(len(handoff.entries), 6)
            self.assertEqual(
                tuple(entry.size_cm for entry in handoff.entries),
                physical.sizes_cm,
            )
            self.assertEqual(
                tuple(entry.source_handle for entry in handoff.entries),
                locator.handles,
            )
            self.assertFalse(handoff.source_content_reviewed)
            self.assertFalse(handoff.source_provenance_approved)
            self.assertFalse(handoff.visual_qa_passed)
            self.assertFalse(handoff.source_pixels_consumed)
            self.assertFalse(handoff.decode_execution_allowed)
            self.assertFalse(handoff.render_execution_allowed)
            self.assertFalse(handoff.release_execution_allowed)
            for entry in handoff.entries:
                self.assertFalse(entry.decode_execution_allowed)
                self.assertFalse(entry.render_execution_allowed)
                self.assertFalse(entry.release_execution_allowed)
                self.assertEqual(
                    entry.source_usage_mode,
                    subject.SOURCE_USAGE_MODE,
                )

    def test_selects_only_one_exact_output_and_returns_path_free_material(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            selected = subject.source_binding_for_output(
                handoff,
                output_id="06-35x44",
                geometry_set=geometry,
                expanded_bindings=bindings,
            )
            self.assertEqual(selected.size_cm, (35, 44))
            material = subject.source_fingerprint_material(selected)
            self.assertEqual(
                material["kind"],
                "EXACT_SIZE_GEOMETRY_EVIDENCE",
            )
            self.assertEqual(
                material["source_usage_mode"],
                subject.SOURCE_USAGE_MODE,
            )
            self.assertEqual(material["output_id"], "06-35x44")
            self.assertNotIn("path", material)
            self.assertNotIn("content", material)
            self.assertNotIn("artwork", material)

    def test_approved_size_qa_forbids_decoding_sources_into_slide_06(self) -> None:
        authority = SIZE_QA_PATH.read_text(encoding="utf-8")
        qa_12 = next(line for line in authority.splitlines() if "QA-SIZE-12" in line)
        qa_24 = next(line for line in authority.splitlines() if "QA-SIZE-24" in line)
        for line in (qa_12, qa_24):
            self.assertIn("Artwork", line)
            self.assertIn("отсутств", line.casefold())
        with tempfile.TemporaryDirectory() as raw:
            _, _, _, _, handoff = build_handoff(Path(raw))
            self.assertFalse(handoff.source_pixels_consumed)
            self.assertTrue(
                all(
                    entry.source_usage_mode
                    == "EXACT_SIZE_GEOMETRY_EVIDENCE_ONLY"
                    for entry in handoff.entries
                )
            )

    def test_shared_outputs_have_no_size_source_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            for output_id in ("01", "05", "07", "11"):
                assert_code(
                    self,
                    subject.SIZE_SOURCE_SHARED_SLIDE_FORBIDDEN,
                    lambda output_id=output_id: subject.source_binding_for_output(
                        handoff,
                        output_id=output_id,
                        geometry_set=geometry,
                        expanded_bindings=bindings,
                    ),
                )
            assert_code(
                self,
                subject.OUTPUT_NOT_FOUND,
                lambda: subject.source_binding_for_output(
                    handoff,
                    output_id="06-35x45",
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
            )

    def test_rejects_reordered_missing_and_duplicate_expanded_bindings(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, locator, geometry, bindings, _ = build_handoff(Path(raw))
            hostile = (
                tuple(reversed(bindings)),
                bindings[:-1],
                bindings[:-1] + (bindings[0],),
            )
            for candidate in hostile:
                assert_code(
                    self,
                    subject.EXPANDED_BINDINGS_INVALID,
                    lambda candidate=candidate: subject.bind_size_slide_sources(
                        locator,
                        geometry,
                        candidate,
                    ),
                )

    def test_rejects_cross_artwork_locator_rebinding(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, locator, _, _, _ = build_handoff(Path(raw))
            foreign_physical = physical_plan(
                artwork_id="SYNTHETIC-FOREIGN-ARTWORK"
            )
            foreign_geometry = size_slide_geometry.plan_size_slide_geometry_set(
                foreign_physical,
                provenance=dict(
                    geometry_authority.EXPECTED_GEOMETRY_PROVENANCE
                ),
            )
            foreign_bindings = size_slide_geometry.bind_expanded_size_slides(
                expanded_project(),
                foreign_geometry,
                expected_variants=expected_variants(),
            )
            assert_code(
                self,
                subject.LOCATOR_PLAN_INVALID,
                lambda: subject.bind_size_slide_sources(
                    locator,
                    foreign_geometry,
                    foreign_bindings,
                ),
            )

    def test_rejects_cross_artwork_handle_tuple_substitution(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            first_root = root / "first"
            second_root = root / "second"
            first_root.mkdir()
            second_root.mkdir()
            first_physical, first_locator, first_geometry, first_bindings, _ = (
                build_handoff(
                    first_root,
                    artwork_id="SYNTHETIC-ARTWORK-A",
                )
            )
            _, second_locator, _, _, _ = build_handoff(
                second_root,
                artwork_id="SYNTHETIC-ARTWORK-B",
            )
            object.__setattr__(
                first_locator,
                "handles",
                second_locator.handles,
            )
            with self.assertRaises(
                source_locator_runtime.SourceLocatorError
            ) as direct:
                source_locator_runtime.validate_source_locator_plan(
                    first_locator,
                    physical_format_plan=first_physical,
                )
            self.assertEqual(
                direct.exception.code,
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            self.assertEqual(
                str(direct.exception),
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            assert_code(
                self,
                subject.LOCATOR_PLAN_INVALID,
                lambda: subject.bind_size_slide_sources(
                    first_locator,
                    first_geometry,
                    first_bindings,
                ),
            )

    def test_rejects_mixed_handles_from_two_valid_locator_roots(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            first_root = root / "first"
            second_root = root / "second"
            first_root.mkdir()
            second_root.mkdir()
            first_physical, first_locator, first_geometry, first_bindings, _ = (
                build_handoff(first_root)
            )
            _, second_locator, _, _, _ = build_handoff(second_root)
            object.__setattr__(
                first_locator,
                "handles",
                (first_locator.handles[0],) + second_locator.handles[1:],
            )
            with self.assertRaises(
                source_locator_runtime.SourceLocatorError
            ) as direct:
                source_locator_runtime.validate_source_locator_plan(
                    first_locator,
                    physical_format_plan=first_physical,
                )
            self.assertEqual(
                direct.exception.code,
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            self.assertEqual(
                str(direct.exception),
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            assert_code(
                self,
                subject.LOCATOR_PLAN_INVALID,
                lambda: subject.bind_size_slide_sources(
                    first_locator,
                    first_geometry,
                    first_bindings,
                ),
            )

    def test_plan_commitment_rejects_same_root_handle_substitution(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            physical, locator, geometry, bindings, _ = build_handoff(
                Path(raw)
            )
            original = locator.handles[0]
            substituted = source_locator_runtime._new_handle(
                artwork_identity_sha256=original._artwork_identity_sha256,
                size_cm=original.size_cm,
                source_sha256=original.source_sha256,
                source_extent_px=original.source_extent_px,
                source_role=original.source_role,
                path=original._path.with_name("substituted.png"),
                source_root=original._source_root,
                repository_root=original._repository_root,
            )
            object.__setattr__(
                locator,
                "handles",
                (substituted,) + locator.handles[1:],
            )
            with self.assertRaises(
                source_locator_runtime.SourceLocatorError
            ) as direct:
                source_locator_runtime.validate_source_locator_plan(
                    locator,
                    physical_format_plan=physical,
                )
            self.assertEqual(
                direct.exception.code,
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            self.assertEqual(
                str(direct.exception),
                source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
            assert_code(
                self,
                subject.LOCATOR_PLAN_INVALID,
                lambda: subject.bind_size_slide_sources(
                    locator,
                    geometry,
                    bindings,
                ),
            )

    def test_forged_or_mutated_transported_geometry_is_never_consumed(self) -> None:
        class ComparableGeometryPlan:
            def __ne__(self, _other: object) -> bool:
                return False

        with tempfile.TemporaryDirectory() as raw:
            _, locator, geometry, bindings, _ = build_handoff(Path(raw))
            object.__setattr__(
                locator,
                "source_geometry_plan",
                ComparableGeometryPlan(),
            )
            assert_code(
                self,
                subject.LOCATOR_PLAN_INVALID,
                lambda: subject.bind_size_slide_sources(
                    locator,
                    geometry,
                    bindings,
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            _, locator, geometry, bindings, _ = build_handoff(Path(raw))
            object.__setattr__(
                locator.source_geometry_plan.entries[0],
                "raster_partition_payload_sha256",
                "0" * 64,
            )
            handoff = subject.bind_size_slide_sources(
                locator,
                geometry,
                bindings,
            )
            self.assertNotEqual(
                handoff.entries[0].raster_partition_payload_sha256,
                "0" * 64,
            )

    def test_rejects_mutated_handoff_and_binding(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            object.__setattr__(handoff.entries[0], "source_sha256", "0" * 64)
            assert_code(
                self,
                subject.HANDOFF_INVALID,
                lambda: subject.validate_size_slide_source_handoff(
                    handoff,
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
            )
            assert_code(
                self,
                subject.BINDING_INVALID,
                lambda: subject.source_fingerprint_material(handoff.entries[0]),
            )

    def test_mutated_locator_shape_is_reduced_to_a_fixed_handoff_code(self) -> None:
        for field in ("_path", "_source_root", "_repository_root"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as raw:
                _, locator, geometry, bindings, handoff = build_handoff(Path(raw))
                object.__setattr__(locator.handles[0], field, object())
                assert_code(
                    self,
                    subject.LOCATOR_PLAN_INVALID,
                    lambda: subject.validate_size_slide_source_handoff(
                        handoff,
                        geometry_set=geometry,
                        expanded_bindings=bindings,
                    ),
                )

        with tempfile.TemporaryDirectory() as raw:
            _, locator, _, _, handoff = build_handoff(Path(raw))
            entry = handoff.entries[0]
            object.__setattr__(
                entry.source_handle,
                "_source_root",
                entry.source_handle._repository_root,
            )
            assert_code(
                self,
                subject.BINDING_INVALID,
                lambda: subject.source_fingerprint_material(entry),
            )

    def test_hostile_handoff_values_are_reduced_to_a_fixed_code(self) -> None:
        class Boom:
            def __ne__(self, _other: object) -> bool:
                raise RuntimeError("must not escape")

        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            object.__setattr__(handoff, "version", Boom())
            assert_code(
                self,
                subject.HANDOFF_INVALID,
                lambda: subject.validate_size_slide_source_handoff(
                    handoff,
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
            )

    def test_deleted_geometry_and_binding_slots_have_fixed_codes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            object.__delattr__(geometry, "version")
            assert_code(
                self,
                subject.GEOMETRY_SET_INVALID,
                lambda: subject.validate_size_slide_source_handoff(
                    handoff,
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            _, _, geometry, bindings, handoff = build_handoff(Path(raw))
            object.__delattr__(bindings[0], "output_id")
            assert_code(
                self,
                subject.EXPANDED_BINDINGS_INVALID,
                lambda: subject.validate_size_slide_source_handoff(
                    handoff,
                    geometry_set=geometry,
                    expanded_bindings=bindings,
                ),
            )

    def test_hostile_handle_metadata_cannot_satisfy_fingerprint_checks(self) -> None:
        class AlwaysEqual:
            def __eq__(self, _other: object) -> bool:
                return True

        with tempfile.TemporaryDirectory() as raw:
            _, _, _, _, handoff = build_handoff(Path(raw))
            entry = handoff.entries[0]
            object.__setattr__(
                entry.source_handle,
                "source_sha256",
                AlwaysEqual(),
            )
            assert_code(
                self,
                subject.BINDING_INVALID,
                lambda: subject.source_fingerprint_material(entry),
            )

    def test_rejects_forged_capabilities(self) -> None:
        forged_handoff = object.__new__(subject.SizeSlideSourceHandoff)
        forged_binding = object.__new__(subject.SizeSlideSourceBinding)
        assert_code(
            self,
            subject.HANDOFF_INVALID,
            lambda: subject.validate_size_slide_source_handoff(
                forged_handoff,
                geometry_set=object(),  # type: ignore[arg-type]
                expanded_bindings=(),
            ),
        )
        assert_code(
            self,
            subject.BINDING_INVALID,
            lambda: subject.source_fingerprint_material(forged_binding),
        )

    def test_repr_and_serialization_do_not_expose_locator_identity(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, locator, _, _, handoff = build_handoff(
                root,
                artwork_id=sentinel,
            )
            rendered = repr(handoff) + " ".join(map(repr, handoff.entries))
            self.assertNotIn(str(root), rendered)
            self.assertNotIn(sentinel, rendered)
            self.assertNotIn(locator.handles[0].source_sha256, rendered)
            self.assertNotIn(handoff.plan_digest, rendered)
            with self.assertRaises(FrozenInstanceError):
                handoff.render_execution_allowed = True  # type: ignore[misc]
            with self.assertRaises(TypeError):
                copy.copy(handoff)
            self.assertIs(copy.deepcopy(handoff), handoff)
            with self.assertRaises(TypeError):
                pickle.dumps(handoff)
            with self.assertRaises(TypeError):
                dataclasses.asdict(handoff)  # type: ignore[arg-type]

    def test_source_fingerprints_are_one_to_one_for_six_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            _, _, _, _, handoff = build_handoff(Path(raw))
            output_ids = {entry.output_id for entry in handoff.entries}
            source_digests = {entry.source_sha256 for entry in handoff.entries}
            materials = [
                subject.source_fingerprint_material(entry)
                for entry in handoff.entries
            ]
            self.assertEqual(len(output_ids), 6)
            self.assertEqual(len(source_digests), 6)
            self.assertEqual(
                {item["output_id"] for item in materials},
                output_ids,
            )

    def test_module_ast_has_no_file_decode_render_network_or_process_effects(self) -> None:
        text = MODULE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(text)
        imported_roots = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertTrue(
            imported_roots.isdisjoint(
                {
                    "cv2",
                    "PIL",
                    "pathlib",
                    "os",
                    "socket",
                    "subprocess",
                    "urllib",
                }
            )
        )
        calls = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attribute_calls = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(
            (calls | attribute_calls).isdisjoint(
                {
                    "open",
                    "read_verified_source_bytes",
                    "select_source_locator_path",
                    "load_rgb",
                    "render",
                    "read_bytes",
                    "write_bytes",
                    "write_text",
                    "mkdir",
                }
            )
        )
        self.assertNotIn("project_generator", text)


if __name__ == "__main__":
    unittest.main()
