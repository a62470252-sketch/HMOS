from __future__ import annotations

import ast
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "pipeline" / "verify_mass_generator_completion_audit_v3.py"
SPEC = importlib.util.spec_from_file_location("completion_audit_v3", SOURCE)
assert SPEC is not None and SPEC.loader is not None
subject = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(subject)


class CurrentCompletionAuditTests(unittest.TestCase):
    def test_current_audit_moves_to_registry_blocker(self) -> None:
        result = subject.verify_current_completion_audit(ROOT)
        self.assertEqual(result["completed_requirements"], 6)
        self.assertEqual(result["blocked_requirements"], 3)
        self.assertEqual(result["source_ready_artworks"], 15)
        self.assertEqual(result["source_use_authority_ready_artworks"], 15)
        self.assertEqual(result["next_blocker"], "PRODUCTION_REGISTRY")
        self.assertFalse(result["objective_complete"])
        self.assertFalse(result["render_executed"])
        self.assertFalse(result["preview_executed"])
        self.assertFalse(result["push_executed"])

    def test_verifier_has_no_write_decode_render_or_process_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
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
            "write_text",
            "write_bytes",
            "imread",
            "decode",
            "render",
            "run",
            "Popen",
        }
        self.assertFalse(forbidden & names)
        self.assertFalse(forbidden & attributes)


if __name__ == "__main__":
    unittest.main()
