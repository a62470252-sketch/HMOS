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

import verify_remaining_14_registry_create_result_v1 as verifier  # noqa: E402


class Remaining14RegistryCreateResultTests(unittest.TestCase):
    def _mutated(self, mutate) -> Path:
        result = json.loads(verifier.RESULT.read_text(encoding="utf-8"))
        mutate(result)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "result.json"
        path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        return path

    def test_exact_completed_result_passes(self) -> None:
        result = verifier.verify_result()
        self.assertEqual(result["status"], "PASS_OFFICIAL_REGISTRY_CREATE_COMPLETED")
        self.assertEqual(result["skus_created"], 84)
        self.assertEqual(result["registry_ready_artworks"], 15)
        self.assertEqual(result["registry_to_stage_bound_artworks"], 1)
        self.assertEqual(result["validation"], "14/14 PASS")
        self.assertFalse(result["artwork_preview_executed"])
        self.assertFalse(result["push_executed"])

    def test_changed_count_identity_or_scope_fails_closed(self) -> None:
        mutations = (
            lambda item: item["created"].update({"skus": 83}),
            lambda item: item["marketplace_identity_preservation"].update({"wb_identities_invented": 1}),
            lambda item: item["scope"].update({"push_executed": True}),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                with self.assertRaises(verifier.ResultError) as raised:
                    verifier.verify_result(self._mutated(mutate))
                self.assertEqual(raised.exception.code, "R14R001_REGISTRY_CREATE_RESULT_INVALID")

    def test_verifier_has_no_write_process_network_or_workbook_mutation_surface(self) -> None:
        tree = ast.parse(
            (PIPELINE / "verify_remaining_14_registry_create_result_v1.py").read_text(encoding="utf-8")
        )
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "write_text", "write_bytes", "unlink", "mkdir", "replace",
            "save", "run", "Popen", "urlopen", "connect",
        }
        self.assertFalse(called & forbidden)


if __name__ == "__main__":
    unittest.main()
