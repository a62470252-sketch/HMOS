from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


REPOSITORY = Path(__file__).resolve().parents[2]
SOURCE = REPOSITORY / "pipeline" / "verify_mass_generator_completion_audit_v1.py"
AUDIT = REPOSITORY / "pipeline" / "hmos_mass_generator_completion_audit_v1.json"
SPEC = importlib.util.spec_from_file_location("completion_audit_v1", SOURCE)
assert SPEC is not None and SPEC.loader is not None
completion = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(completion)


class MassGeneratorCompletionAuditTests(unittest.TestCase):
    def test_exact_current_audit_is_blocked_and_path_free(self) -> None:
        summary = completion.verify_completion_audit(REPOSITORY)
        self.assertEqual(
            summary,
            {
                "status": "BLOCKED_OBJECTIVE_NOT_COMPLETE",
                "completed_requirements": 6,
                "blocked_requirements": 3,
                "ready_stages": 0,
                "required_stages": 3,
                "next_blocker": "SOURCE_SELECTION_PRIORITY",
                "objective_complete": False,
                "source_pixels_read": False,
                "decode_executed": False,
                "render_executed": False,
                "preview_executed": False,
                "wb_action_executed": False,
                "release_executed": False,
                "push_executed": False,
            },
        )
        serialized = repr(summary)
        self.assertNotIn("C:\\", serialized)
        self.assertNotIn("/Users/", serialized)

    def test_audit_states_match_the_full_goal_instead_of_claiming_completion(self) -> None:
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        states = {item["id"]: item["state"] for item in audit["requirements"]}
        self.assertEqual(states["APPROVED_LOCAL_SOURCES"], "COMPLETE_PREPARED")
        self.assertEqual(
            states["SOURCE_SELECTION_PRIORITY"],
            "BLOCKED_NINE_SOURCE_REBUILDS_REQUIRED",
        )
        self.assertEqual(states["SKU_AND_SHARED_GEOMETRY"], "COMPLETE_NO_RENDER")
        self.assertEqual(states["ACTIVE_SLIDE06_VISUAL_CORRECTION"], "COMPLETE_ACTIVE_NO_RENDER")
        self.assertEqual(states["PRODUCTION_REGISTRY"], "BLOCKED_MISSING_CORPORATE_IDENTITIES")
        self.assertEqual(
            states["COMPOSED_PILOT_VISUAL_QA"],
            "COMPLETE_CORRECTED_PREVIEW_WITH_LIMITS",
        )
        self.assertEqual(states["CONTROLLED_EXECUTION_1_5_15"], "BLOCKED_ZERO_OF_THREE")
        self.assertFalse(audit["summary"]["objective_complete"])

    def test_mutated_audit_fails_one_fixed_code(self) -> None:
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        audit["summary"]["objective_complete"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.json"
            path.write_text(json.dumps(audit), encoding="utf-8")
            with self.assertRaises(completion.CompletionAuditError) as raised:
                completion.verify_completion_audit(REPOSITORY, path)
        self.assertEqual(raised.exception.code, "MGA001_AUDIT_INVALID")

    def test_changed_evidence_hash_fails_fixed_without_value_leak(self) -> None:
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        audit["evidence"]["active_project"]["sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.json"
            path.write_text(json.dumps(audit), encoding="utf-8")
            with self.assertRaises(completion.CompletionAuditError) as raised:
                completion.verify_completion_audit(REPOSITORY, path)
        self.assertEqual(raised.exception.code, "MGA001_AUDIT_INVALID")

    def test_verifier_has_no_write_decode_render_network_or_process_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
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
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "run",
            "Popen",
            "urlopen",
            "load_rgb",
            "imread",
            "render",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
