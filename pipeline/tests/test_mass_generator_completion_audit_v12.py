from __future__ import annotations

import ast
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import verify_mass_generator_completion_audit_v12 as verifier  # noqa: E402


class MassGeneratorCompletionAuditV12Tests(unittest.TestCase):
    def test_current_audit_passes_and_remains_blocked(self) -> None:
        result = verifier.verify_audit()
        self.assertEqual(result["completed_requirements"], 13)
        self.assertEqual(result["registry_ready_artworks"], 15)
        self.assertEqual(result["manual_visual_ready_artworks"], 1)
        self.assertEqual(result["ready_stages"], 0)
        self.assertTrue(result["runtime_readiness_integration_current"])
        self.assertFalse(result["objective_complete"])
        self.assertFalse(result["execution_authority_present"])
        self.assertFalse(result["push_executed"])

    def test_changed_readiness_or_unlock_fails_closed(self) -> None:
        audit = json.loads(verifier.AUDIT.read_text(encoding="utf-8"))
        for mutation in ("count", "scope"):
            with self.subTest(mutation=mutation):
                changed = json.loads(json.dumps(audit))
                if mutation == "count":
                    changed["requirements"][12]["proof"][
                        "runtime_registry_ready_artworks"
                    ] = 14
                else:
                    changed["scope"]["render_executed"] = True
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "audit.json"
                    path.write_text(json.dumps(changed), encoding="utf-8")
                    with self.assertRaises(verifier.AuditError):
                        verifier.verify_audit(path)

    def test_verifier_has_no_write_process_or_network_surface(self) -> None:
        tree = ast.parse(
            (PIPELINE / "verify_mass_generator_completion_audit_v12.py").read_text(
                encoding="utf-8"
            )
        )
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "write_text",
            "write_bytes",
            "unlink",
            "mkdir",
            "replace",
            "run",
            "Popen",
            "urlopen",
            "connect",
        }
        self.assertFalse(called & forbidden)


if __name__ == "__main__":
    unittest.main()
