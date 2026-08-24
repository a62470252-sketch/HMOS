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

import verify_remaining_14_registry_transaction_projection_v1 as verifier  # noqa: E402


class Remaining14RegistryTransactionProjectionTests(unittest.TestCase):
    def _mutated(self, mutate) -> Path:
        projection = json.loads(verifier.PROJECTION.read_text(encoding="utf-8"))
        mutate(projection)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "projection.json"
        path.write_text(json.dumps(projection, ensure_ascii=False), encoding="utf-8")
        return path

    def test_exact_projection_passes_without_registry_write(self) -> None:
        result = verifier.verify_projection()
        self.assertEqual(
            result["status"],
            "PASS_LOCKED_TRANSACTION_PROJECTION_NO_WRITE",
        )
        self.assertEqual(result["artworks"], 14)
        self.assertEqual(result["projected_skus"], 90)
        self.assertEqual(result["projected_ledger_rows"], 122)
        self.assertEqual(result["projected_change_history_rows"], 138)
        self.assertFalse(result["registry_changed"])
        self.assertFalse(result["write_authority"])

    def test_changed_range_or_count_fails_closed(self) -> None:
        mutations = (
            lambda item: item["append_ranges"].update({"SKUs": "A11:P95"}),
            lambda item: item["transaction_delta"].update({"skus": 85}),
            lambda item: item["event_model"]["change_events"].update({"total": 125}),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                with self.assertRaises(verifier.ProjectionError) as raised:
                    verifier.verify_projection(self._mutated(mutate))
                self.assertEqual(
                    raised.exception.code,
                    "R14T001_TRANSACTION_PROJECTION_INVALID",
                )

    def test_changed_authority_or_scope_fails_closed(self) -> None:
        mutations = (
            lambda item: item["transaction_contract"].update(
                {"approved_registry_write_authority": True}
            ),
            lambda item: item["transaction_contract"].update(
                {"partial_commit_allowed": True}
            ),
            lambda item: item["scope"].update({"approved_registry_changed": True}),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                with self.assertRaises(verifier.ProjectionError):
                    verifier.verify_projection(self._mutated(mutate))

    def test_verifier_has_no_write_process_or_network_surface(self) -> None:
        tree = ast.parse(
            (
                PIPELINE
                / "verify_remaining_14_registry_transaction_projection_v1.py"
            ).read_text(encoding="utf-8")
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
