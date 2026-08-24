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

import verify_mass_generator_completion_audit_v11 as verifier


class MassGeneratorCompletionAuditV11Tests(unittest.TestCase):
    def _mutated(self, mutate) -> Path:
        audit = json.loads(verifier.AUDIT.read_text(encoding="utf-8"))
        mutate(audit)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "audit.json"
        path.write_text(json.dumps(audit, ensure_ascii=False), encoding="utf-8")
        return path

    def test_current_audit_passes_and_remains_execution_blocked(self) -> None:
        result = verifier.verify_audit()
        self.assertTrue(result["standard_no_render_preflight_current"])
        self.assertTrue(result["frozen_runtime_bundle_validation_current"])
        self.assertEqual(result["generator_tests_passed"], 674)
        self.assertEqual(result["generator_tests_total"], 674)
        self.assertEqual(result["registry_ready_artworks"], 15)
        self.assertEqual(result["runtime_registry_ready_artworks"], 1)
        self.assertEqual(result["manual_visual_ready_artworks"], 1)
        self.assertEqual(result["runtime_manual_visual_ready_artworks"], 0)
        self.assertEqual(result["ready_stages"], 0)
        self.assertFalse(result["execution_authority_present"])
        self.assertFalse(result["push_executed"])

    def test_changed_reconstruction_or_unlock_fails_closed(self) -> None:
        mutations = (
            lambda item: item["requirements"][11]["proof"].update(
                {"historical_snapshot_reconstructed": False}
            ),
            lambda item: item["requirements"][12].update({"state": "COMPLETE"}),
            lambda item: item["scope"].update({"push_executed": True}),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                with self.assertRaises(verifier.AuditError):
                    verifier.verify_audit(self._mutated(mutate))

    def test_verifier_has_no_write_process_or_network_surface(self) -> None:
        tree = ast.parse(
            (PIPELINE / "verify_mass_generator_completion_audit_v11.py").read_text(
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
            "save",
            "run",
            "Popen",
            "urlopen",
            "connect",
        }
        self.assertFalse(called & forbidden)


if __name__ == "__main__":
    unittest.main()
