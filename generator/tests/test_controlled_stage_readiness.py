from __future__ import annotations

import ast
from copy import copy
import json
from pathlib import Path
import pickle
import sys
import unittest
from unittest import mock


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
ROOT = RUNTIME.parents[1]
sys.path.insert(0, str(RUNTIME))

import batch_source_stage_preflight  # noqa: E402
import controlled_stage_readiness as subject  # noqa: E402
import manual_visual_qa  # noqa: E402
import source_use_authority  # noqa: E402


PLAN_DIGEST = "1" * 64
PROJECTION_DIGESTS = {
    "SOURCE_PREP_1": "2" * 64,
    "PROFILE_PREP_5": "3" * 64,
    "MATRIX_PREP_15": "4" * 64,
}


def _source_summary() -> dict[str, object]:
    return {
        "status": batch_source_stage_preflight.STATUS,
        "artwork_count": 15,
        "output_count": 240,
        "source_mapping_complete": True,
        "source_content_reviewed": True,
        "source_provenance_approved": False,
        "composed_visual_qa_passed": False,
        "point_of_use_reverification_required": True,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_allowed": False,
        "push_allowed": False,
        "plan_digest": PLAN_DIGEST,
        "source_preparation_receipt_sha256": (
            source_use_authority.PREPARATION_RECEIPT_SHA256
        ),
    }


def _registry_summary() -> dict[str, object]:
    return {
        "status": "READY",
        "registry_tables_present": True,
        "product_identity_present": True,
        "passport_identity_present": True,
        "size_variant_count": 6,
        "declared_sku_identity_count": 6,
        "declared_variant_code_count": 6,
        "validated_sku_binding_count": 6,
        "product_row_verified": True,
        "passport_row_verified": True,
        "verified_sku_row_count": 6,
        "verified_passport_link_count": 6,
        "shared_package_contents_verified": True,
        "required_size_variant_count": 6,
        "required_sku_row_count": 6,
        "required_passport_link_count": 6,
        "blockers": [],
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }


class ControlledStageReadinessTests(unittest.TestCase):
    def _plan(
        self,
        *,
        source_summary: dict[str, object] | None = None,
        registry_summary: dict[str, object] | None = None,
        source_authority_plan: object | None = None,
    ) -> subject.ControlledStageReadinessPlan:
        source = _source_summary() if source_summary is None else source_summary

        def projection(_plan: object, *, stage: str) -> dict[str, object]:
            return {"projection_digest": PROJECTION_DIGESTS[stage]}

        with (
            mock.patch.object(
                subject.batch_source_stage_preflight,
                "safe_batch_source_stage_summary",
                return_value=source,
            ),
            mock.patch.object(
                subject.batch_source_stage_preflight,
                "safe_batch_source_stage_projection_summary",
                side_effect=projection,
            ),
        ):
            return subject.plan_controlled_stage_readiness(
                object(),
                source_use_authority_plan=(
                    source_use_authority.accepted_all_15_source_use_authority()
                    if source_authority_plan is None
                    else source_authority_plan
                ),
                registry_readiness=(
                    _registry_summary()
                    if registry_summary is None
                    else registry_summary
                ),
                manual_visual_plan=(
                    manual_visual_qa.accepted_artwork_1042_visual_qa()
                ),
            )

    def test_pilot_visual_pass_does_not_unlock_batch_stages(self) -> None:
        plan = self._plan()
        self.assertIs(subject.validate_controlled_stage_readiness(plan), plan)
        self.assertEqual(tuple(item.artwork_count for item in plan.stages), (1, 5, 15))
        self.assertEqual(tuple(item.output_count for item in plan.stages), (16, 80, 240))
        self.assertEqual(
            tuple(item.projection_digest for item in plan.stages),
            tuple(PROJECTION_DIGESTS[item.stage] for item in plan.stages),
        )
        self.assertTrue(all(item.source_ready_count == item.artwork_count for item in plan.stages))
        self.assertTrue(
            all(
                item.source_use_authority_ready_count == item.artwork_count
                for item in plan.stages
            )
        )
        self.assertTrue(
            all(item.technical_signature_verified_count == 0 for item in plan.stages)
        )
        self.assertTrue(
            all(
                item.registry_observed_count == item.artwork_count
                for item in plan.stages
            )
        )
        self.assertTrue(all(item.manual_visual_reviewed_count == 1 for item in plan.stages))
        self.assertEqual(plan.stages[0].blockers, subject.PILOT_BLOCKERS)
        self.assertTrue(
            all(
                item.blockers == subject.BATCH_BLOCKERS
                for item in plan.stages[1:]
            )
        )
        self.assertTrue(
            all(item.registry_ready_count == item.artwork_count for item in plan.stages)
        )
        self.assertTrue(all(item.manual_visual_ready_count == 1 for item in plan.stages))
        self.assertTrue(all(item.stage_ready is False for item in plan.stages))

    def test_safe_summary_is_path_free_and_grants_no_action(self) -> None:
        summary = subject.safe_controlled_stage_readiness_summary(self._plan())
        self.assertEqual(
            summary,
            {
                "status": "BLOCKED",
                "ready_stage_count": 0,
                "required_stage_count": 3,
                "source_ready_artwork_count": 15,
                "required_artwork_count": 15,
                "source_use_authority_ready_artwork_count": 15,
                "technical_signature_verified_artwork_count": 0,
                "registry_ready_artwork_count": 15,
                "manual_visual_ready_artwork_count": 1,
                "stage_artwork_counts": [1, 5, 15],
                "stage_output_counts": [16, 80, 240],
                "decode_execution_allowed": False,
                "render_execution_allowed": False,
                "preview_execution_allowed": False,
                "wb_action_allowed": False,
                "release_execution_allowed": False,
                "push_allowed": False,
            },
        )
        rendered = repr(summary)
        self.assertNotIn("\\", rendered)
        self.assertNotIn("C:/", rendered)

    def test_tracked_v13_receipt_matches_current_runtime_counts(self) -> None:
        receipt = json.loads(
            (ROOT / "pipeline" / "controlled_1_5_15_readiness_v13.json").read_text(
                encoding="utf-8-sig"
            )
        )
        summary = subject.safe_controlled_stage_readiness_summary(self._plan())
        for key in (
            "ready_stage_count",
            "source_ready_artwork_count",
            "required_artwork_count",
            "source_use_authority_ready_artwork_count",
            "technical_signature_verified_artwork_count",
            "registry_ready_artwork_count",
            "manual_visual_ready_artwork_count",
        ):
            self.assertEqual(summary[key], receipt[key])
        self.assertEqual(receipt["schema"], "hmos.controlled-1-5-15-readiness.v13")
        self.assertIs(receipt["runtime_readiness_integration_current"], True)
        self.assertIs(receipt["pilot_visual_ready"], True)
        self.assertIs(receipt["batch_visual_qa_complete"], False)
        self.assertTrue(all(value is False for value in receipt["scope"].values()))
        self.assertNotIn(
            "CONTROLLED_RUNTIME_READINESS_INTEGRATION_STALE",
            receipt["blockers"],
        )

    def test_ready_or_mutated_evidence_fails_with_fixed_code(self) -> None:
        hostile_inputs: list[tuple[dict[str, object], dict[str, object]]] = []
        for key, value in (
            ("source_provenance_approved", True),
            ("preview_execution_allowed", True),
            ("source_mapping_complete", False),
            ("source_preparation_receipt_sha256", "9" * 64),
        ):
            changed = _source_summary()
            changed[key] = value
            hostile_inputs.append((changed, _registry_summary()))
        changed_registry = _registry_summary()
        changed_registry["product_row_verified"] = False
        hostile_inputs.append((_source_summary(), changed_registry))
        changed_registry = _registry_summary()
        changed_registry["blockers"] = ["PRODUCT_ROW_NOT_VERIFIED"]
        hostile_inputs.append((_source_summary(), changed_registry))
        for source, registry in hostile_inputs:
            with self.subTest(source=source, registry=registry):
                with self.assertRaisesRegex(
                    subject.ControlledStageReadinessError,
                    "^CSR001_READINESS_INVALID$",
                ):
                    self._plan(source_summary=source, registry_summary=registry)

    def test_plan_mutation_copy_pickle_and_deleted_slot_fail_closed(self) -> None:
        plan = self._plan()
        for operation in (
            lambda: copy(plan),
            lambda: pickle.dumps(plan),
        ):
            with self.assertRaises(subject.ControlledStageReadinessError):
                operation()
        object.__setattr__(plan, "ready_stage_count", 1)
        with self.assertRaisesRegex(
            subject.ControlledStageReadinessError,
            "^CSR001_READINESS_INVALID$",
        ):
            subject.validate_controlled_stage_readiness(plan)
        plan = self._plan()
        object.__delattr__(plan, "status")
        with self.assertRaisesRegex(
            subject.ControlledStageReadinessError,
            "^CSR001_READINESS_INVALID$",
        ):
            subject.validate_controlled_stage_readiness(plan)

    def test_mutated_source_use_authority_cannot_enter_readiness(self) -> None:
        authority = source_use_authority.accepted_all_15_source_use_authority()
        object.__setattr__(authority, "artwork_count", 1)
        with self.assertRaisesRegex(
            subject.ControlledStageReadinessError,
            "^CSR001_READINESS_INVALID$",
        ):
            self._plan(source_authority_plan=authority)

    def test_registry_to_stage_binding_digest_drift_fails_closed(self) -> None:
        with mock.patch.object(
            subject.batch_source_stage_preflight,
            "REGISTRY_TO_STAGE_BINDING_RESULT_SHA256",
            "0" * 64,
        ):
            with self.assertRaisesRegex(
                subject.ControlledStageReadinessError,
                "^CSR001_READINESS_INVALID$",
            ):
                self._plan()

    def test_module_has_no_file_decode_render_network_or_process_calls(self) -> None:
        tree = ast.parse((RUNTIME / "controlled_stage_readiness.py").read_text(encoding="utf-8"))
        names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "open",
            "read_bytes",
            "write_bytes",
            "read_text",
            "write_text",
            "load_rgb",
            "read_verified_source_bytes",
            "render_flat_slide",
            "run",
            "Popen",
            "urlopen",
            "socket",
        }
        self.assertFalse((names | attributes) & forbidden)


if __name__ == "__main__":
    unittest.main()
