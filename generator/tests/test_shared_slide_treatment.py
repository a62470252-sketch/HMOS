from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError, fields, replace
import inspect
import json
from pathlib import Path
import sys
from types import MappingProxyType
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "shared_slide_treatment.py"
sys.path.insert(0, str(RUNTIME))

import shared_slide_treatment as subject  # noqa: E402


EXPECTED_FINGERPRINT = (
    "04c8fe6cce0a5b30486c589b18685588d8a5d208034166b85f92ec86e5b3bece"
)
EXPECTED_TREATMENTS = {
    "01": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "02": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "03": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "04": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "05": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "06": subject.RETAIN_EXACT_SIZE_SLIDE_06,
    "07": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "08": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "09": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "10": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
    "11": subject.RETAIN_PINNED_GEOMETRY_NEUTRAL,
}
EXPECTED_EVIDENCE = {
    "01": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "02": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "03": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "04": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "05": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "06": subject.EXISTING_STRICT_EXACT_SIZE_HANDOFF,
    "07": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "08": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "09": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "10": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    "11": subject.EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
}


class AlwaysEqual:
    def __eq__(self, _other: object) -> bool:
        return True


class SharedSlideTreatmentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = subject.plan_vertical_shared_slide_treatments()

    def test_accepted_10_plus_1_contract_is_unchanged(self) -> None:
        self.assertEqual(subject.ACCEPTED_COMPOSITION, "10_SHARED_PLUS_1_EXACT_SIZE_06")
        self.assertEqual(len(subject.ACCEPTED_SHARED_SLIDE_IDS), 10)
        self.assertEqual(subject.EXACT_SIZE_SLIDE_ID, "06")
        self.assertEqual(len(subject.ACCEPTED_SLIDE_IDS), 11)
        self.assertEqual(subject.MEDIA_MASTER_ASSET_COUNT, 16)
        self.assertEqual(subject.SKU_PACKAGE_CARD_COUNT, 11)
        self.assertEqual(subject.EXACT_SIZE_VARIANT_COUNT, 6)
        self.assertEqual(
            set(subject.ACCEPTED_SHARED_SLIDE_IDS) | {subject.EXACT_SIZE_SLIDE_ID},
            set(subject.ACCEPTED_SLIDE_IDS),
        )

    def test_exact_treatment_matrix_is_fixed(self) -> None:
        self.assertIsInstance(subject.TREATMENT_BY_SLIDE, MappingProxyType)
        self.assertEqual(dict(subject.TREATMENT_BY_SLIDE), EXPECTED_TREATMENTS)
        self.assertEqual(
            {record.slide_id: record.treatment for record in self.plan.treatments},
            EXPECTED_TREATMENTS,
        )
        self.assertEqual(
            subject.REDESIGN_REQUIRED_SLIDE_IDS,
            frozenset(),
        )
        self.assertEqual(
            subject.PINNED_NEUTRAL_SLIDE_IDS,
            frozenset(subject.ACCEPTED_SHARED_SLIDE_IDS),
        )

    def test_current_evidence_matrix_is_fixed(self) -> None:
        self.assertIsInstance(subject.CURRENT_EVIDENCE_BY_SLIDE, MappingProxyType)
        self.assertEqual(dict(subject.CURRENT_EVIDENCE_BY_SLIDE), EXPECTED_EVIDENCE)
        self.assertEqual(
            {
                record.slide_id: record.current_evidence
                for record in self.plan.treatments
            },
            EXPECTED_EVIDENCE,
        )

    def test_roles_preserve_shared_and_exact_size_boundaries(self) -> None:
        by_id = {record.slide_id: record for record in self.plan.treatments}
        self.assertEqual(
            by_id["06"].accepted_role,
            subject.ROLE_EXACT_SIZE_MEDIA_MASTER,
        )
        for slide_id in subject.ACCEPTED_SHARED_SLIDE_IDS:
            with self.subTest(slide_id=slide_id):
                self.assertEqual(
                    by_id[slide_id].accepted_role,
                    subject.ROLE_SHARED_MEDIA_MASTER,
                )
                self.assertNotEqual(
                    by_id[slide_id].treatment,
                    subject.RETAIN_EXACT_SIZE_SLIDE_06,
                )

    def test_changed_bytes_or_config_always_require_separate_review_and_pin(self) -> None:
        for record in self.plan.treatments:
            with self.subTest(slide_id=record.slide_id):
                self.assertEqual(
                    record.changed_material_disposition,
                    subject.SEPARATE_REVIEW_AND_PIN_REQUIRED,
                )
        record_fields = {field.name for field in fields(subject.SlideTreatment)}
        self.assertFalse(
            record_fields.intersection(
                {
                    "candidate_config_digest",
                    "candidate_asset_digest",
                    "caller_approved",
                    "reviewed",
                    "self_certified",
                }
            )
        )

    def test_planner_has_no_caller_override_surface(self) -> None:
        self.assertEqual(
            tuple(inspect.signature(subject.plan_vertical_shared_slide_treatments).parameters),
            (),
        )
        self.assertEqual(
            tuple(
                inspect.signature(
                    subject.validate_vertical_shared_slide_treatment_plan
                ).parameters
            ),
            ("plan",),
        )
        self.assertEqual(
            tuple(
                inspect.signature(
                    subject.aggregate_vertical_shared_slide_treatment_status
                ).parameters
            ),
            ("plan",),
        )

    def test_plan_is_frozen_and_maps_are_read_only(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            self.plan.status = "SYNTHETIC"  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            self.plan.treatments[0].treatment = "SYNTHETIC"  # type: ignore[misc]
        with self.assertRaises(TypeError):
            subject.TREATMENT_BY_SLIDE["01"] = "SYNTHETIC"  # type: ignore[index]
        with self.assertRaises(TypeError):
            subject.CURRENT_EVIDENCE_BY_SLIDE["01"] = "SYNTHETIC"  # type: ignore[index]

    def test_plan_fingerprint_is_exact_and_deterministic(self) -> None:
        repeated = subject.plan_vertical_shared_slide_treatments()
        self.assertEqual(self.plan.treatment_plan_fingerprint, EXPECTED_FINGERPRINT)
        self.assertEqual(repeated.treatment_plan_fingerprint, EXPECTED_FINGERPRINT)
        self.assertEqual(self.plan, repeated)

    def test_validator_accepts_only_the_exact_plan(self) -> None:
        self.assertIs(
            subject.validate_vertical_shared_slide_treatment_plan(self.plan),
            self.plan,
        )
        first = self.plan.treatments[0]
        changed = replace(
            self.plan,
            treatments=(
                replace(
                    first,
                    treatment=subject.REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
                ),
                *self.plan.treatments[1:],
            ),
        )
        with self.assertRaises(subject.SharedSlideTreatmentError) as caught:
            subject.validate_vertical_shared_slide_treatment_plan(changed)
        self.assertEqual(caught.exception.code, subject.ERROR_CONTRACT_INVALID)

    def test_validator_rejects_forged_unlocks_and_comparable_values(self) -> None:
        forged_plans = (
            replace(self.plan, render_execution_allowed=True),
            replace(self.plan, release_execution_allowed=True),
            replace(self.plan, mutation_allowed=True),
            replace(self.plan, caller_self_certification_allowed=True),
            replace(self.plan, status=AlwaysEqual()),
            replace(self.plan, redesign_required_count=True),
        )
        for forged in forged_plans:
            with self.subTest(forged=type(forged.status).__name__):
                with self.assertRaises(subject.SharedSlideTreatmentError):
                    subject.validate_vertical_shared_slide_treatment_plan(forged)
        with self.assertRaises(subject.SharedSlideTreatmentError) as caught:
            subject.validate_vertical_shared_slide_treatment_plan(AlwaysEqual())
        self.assertEqual(caught.exception.code, subject.ERROR_INPUT_INVALID)

    def test_aggregate_result_is_value_free_and_locked(self) -> None:
        result = subject.aggregate_vertical_shared_slide_treatment_status(self.plan)
        self.assertEqual(
            result,
            {
                "status": subject.PLAN_STATUS,
                "accepted_slide_count": 11,
                "shared_slide_count": 10,
                "pinned_neutral_count": 10,
                "exact_size_count": 1,
                "exact_size_variant_count": 6,
                "redesign_required_count": 0,
                "mutation_allowed": False,
                "caller_self_certification_allowed": False,
                "render_execution_allowed": False,
                "release_execution_allowed": False,
            },
        )
        forbidden_keys = {
            "slide_id",
            "path",
            "template",
            "asset",
            "digest",
            "sha256",
            "content",
            "renderer",
        }
        self.assertTrue(forbidden_keys.isdisjoint(result))

    def test_errors_are_fixed_and_do_not_echo_values(self) -> None:
        sentinel = "PHASE20-SYNTHETIC-SENTINEL"
        forged = replace(self.plan, status=sentinel)
        with self.assertRaises(subject.SharedSlideTreatmentError) as caught:
            subject.validate_vertical_shared_slide_treatment_plan(forged)
        self.assertEqual(caught.exception.code, subject.ERROR_CONTRACT_INVALID)
        self.assertEqual(str(caught.exception), subject.ERROR_CONTRACT_INVALID)
        self.assertNotIn(sentinel, str(caught.exception))

    def test_module_ast_is_standard_library_no_io_and_no_execution_surface(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        allowed_import_roots = {
            "__future__",
            "dataclasses",
            "hashlib",
            "json",
            "types",
        }
        imported_roots: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported_roots.add((node.module or "").split(".", 1)[0])
        self.assertTrue(imported_roots.issubset(allowed_import_roots))

        forbidden_call_names = {
            "open",
            "exec",
            "eval",
            "compile",
            "input",
            "print",
            "system",
            "run",
            "Popen",
        }
        forbidden_attributes = {
            "open",
            "read_bytes",
            "read_text",
            "write_bytes",
            "write_text",
            "mkdir",
            "unlink",
            "rename",
            "replace",
            "connect",
            "request",
        }
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, forbidden_call_names)
            elif isinstance(node.func, ast.Attribute):
                self.assertNotIn(node.func.attr, forbidden_attributes)

    def test_source_has_no_renderer_network_git_ocr_or_release_import(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        names = {
            node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Name)
        }
        attributes = {
            node.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute)
        }
        forbidden = {
            "cv2",
            "PIL",
            "requests",
            "socket",
            "subprocess",
            "pathlib",
            "renderer",
            "render",
            "ocr",
            "git",
            "wb",
            "release",
        }
        self.assertTrue(forbidden.isdisjoint(names | attributes))

    def test_aggregate_json_contains_no_per_slide_material(self) -> None:
        result = subject.aggregate_vertical_shared_slide_treatment_status(self.plan)
        rendered = json.dumps(result, ensure_ascii=True, sort_keys=True)
        for token in (
            "template",
            "artwork",
            "sha256",
            "digest",
            "renderer",
            "source",
            "path",
        ):
            self.assertNotIn(token, rendered.casefold())


if __name__ == "__main__":
    unittest.main()
