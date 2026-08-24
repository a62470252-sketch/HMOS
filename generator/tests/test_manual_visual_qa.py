from __future__ import annotations

import ast
import sys
from pathlib import Path
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
SOURCE = RUNTIME / "manual_visual_qa.py"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import manual_visual_qa as visual_qa  # noqa: E402


class ManualVisualQaTests(unittest.TestCase):
    def test_pilot_pass_still_keeps_batch_visual_qa_blocked(self) -> None:
        plan = visual_qa.accepted_artwork_1042_visual_qa()
        self.assertIs(visual_qa.validate_manual_visual_qa_plan(plan), plan)
        summary = visual_qa.safe_manual_visual_qa_summary(plan)
        self.assertEqual(
            summary,
            {
                "status": "PILOT_PASS_BATCH_BLOCKED",
                "manual_status": "PILOT_PASS_BATCH_VISUAL_QA_INCOMPLETE",
                "artwork_id": "1042",
                "preview_receipt_sha256": (
                    "614ae688027d86b876fa354ed12c463b7752b5ecb907a5e1b8c5b78e117f6e69"
                ),
                "visual_qa_record_sha256": (
                    "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d"
                ),
                "reviewed_slides": 11,
                "required_slides": 11,
                "blocker_count": 1,
                "pilot_visual_ready": True,
                "batch_visual_qa_complete": False,
                "configuration_changes_applied": True,
                "new_preview_executed": True,
                "render_executed": True,
                "ocr_executed": False,
                "wb_action_executed": False,
                "release_executed": False,
                "push_executed": False,
            },
        )
        serialized = repr(summary)
        self.assertNotIn("C:\\", serialized)
        self.assertNotIn("/Users/", serialized)

    def test_mutated_observations_fail_with_one_fixed_code(self) -> None:
        mutations = {
            "status": "BLOCKED",
            "artwork_id": "1043",
            "preview_receipt_sha256": "0" * 64,
            "visual_qa_record_sha256": "0" * 64,
            "reviewed_slides": 10,
            "required_slides": True,
            "blocker_codes": ("VQ1042-R4-99_HOSTILE",),
            "pilot_visual_ready": False,
            "batch_visual_qa_complete": True,
            "configuration_changes_applied": False,
            "new_preview_executed": False,
            "render_executed": False,
            "ocr_executed": True,
            "wb_action_executed": True,
            "release_executed": True,
            "push_executed": True,
            "_commitment_sha256": "f" * 64,
        }
        for field, hostile in mutations.items():
            with self.subTest(field=field):
                plan = visual_qa.accepted_artwork_1042_visual_qa()
                object.__setattr__(plan, field, hostile)
                with self.assertRaises(visual_qa.ManualVisualQaError) as raised:
                    visual_qa.validate_manual_visual_qa_plan(plan)
                self.assertEqual(raised.exception.code, "MVQ001_PLAN_INVALID")

    def test_hostile_equality_and_deleted_slots_also_fail_fixed(self) -> None:
        class Hostile:
            def __eq__(self, _other):
                raise RuntimeError("hostile equality")

        plan = visual_qa.accepted_artwork_1042_visual_qa()
        object.__setattr__(plan, "status", Hostile())
        with self.assertRaises(visual_qa.ManualVisualQaError) as raised:
            visual_qa.validate_manual_visual_qa_plan(plan)
        self.assertEqual(raised.exception.code, "MVQ001_PLAN_INVALID")

        plan = visual_qa.accepted_artwork_1042_visual_qa()
        object.__delattr__(plan, "artwork_id")
        with self.assertRaises(visual_qa.ManualVisualQaError) as raised:
            visual_qa.validate_manual_visual_qa_plan(plan)
        self.assertEqual(raised.exception.code, "MVQ001_PLAN_INVALID")

    def test_module_has_no_file_network_process_decode_or_render_effects(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
        called_names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        called_attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "open",
            "read_text",
            "read_bytes",
            "write_text",
            "write_bytes",
            "unlink",
            "mkdir",
            "connect",
            "urlopen",
            "run",
            "Popen",
            "load_rgb",
            "imread",
            "render",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)

    def test_project_generator_uses_evidence_only_in_locked_stage_validation(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        self.assertIn("import manual_visual_qa", source)
        self.assertIn('if source_stage_mode == "validation":', source)
        self.assertIn("accepted_artwork_1042_visual_qa", source)
        self.assertNotIn("manual_visual_qa.safe_manual_visual_qa_summary(", source.split("if args.validate_config_only:", 1)[1].split("return", 1)[1])


if __name__ == "__main__":
    unittest.main()
