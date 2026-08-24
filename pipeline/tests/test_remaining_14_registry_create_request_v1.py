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

import verify_remaining_14_registry_create_request_v1 as verifier  # noqa: E402


class Remaining14RegistryCreateRequestTests(unittest.TestCase):
    def _mutated(self, mutate) -> Path:
        request = json.loads(verifier.REQUEST.read_text(encoding="utf-8"))
        mutate(request)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "request.json"
        path.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
        return path

    def test_exact_request_passes_without_reserving_or_writing(self) -> None:
        result = verifier.verify_request()
        self.assertEqual(result["status"], "PASS_NO_REGISTRY_WRITE_NO_RESERVATION")
        self.assertEqual(result["artworks"], 14)
        self.assertEqual(result["skus"], 84)
        self.assertEqual(result["candidate_product_range"], ["PROD-000003", "PROD-000016"])
        self.assertEqual(result["candidate_sku_range"], ["SKU-000007", "SKU-000090"])
        self.assertFalse(result["identifiers_reserved"])
        self.assertFalse(result["registry_changed"])

    def test_changed_candidate_allocation_fails_closed(self) -> None:
        path = self._mutated(
            lambda request: request["candidate_allocations"][0].update(
                {"product_id": "PROD-999999"}
            )
        )
        with self.assertRaises(verifier.RequestError) as raised:
            verifier.verify_request(path)
        self.assertEqual(raised.exception.code, "R14C001_REQUEST_INVALID")

    def test_changed_evidence_or_scope_fails_closed(self) -> None:
        mutations = (
            lambda request: request["bound_evidence"]["approved_registry"].update(
                {"sha256": "0" * 64}
            ),
            lambda request: request["scope"].update({"identifiers_reserved": True}),
            lambda request: request["minimal_user_confirmation_required"].update(
                {"registry_create_scope_confirmed": True}
            ),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                with self.assertRaises(verifier.RequestError):
                    verifier.verify_request(self._mutated(mutate))

    def test_verifier_has_no_write_process_network_or_workbook_mutation_surface(self) -> None:
        tree = ast.parse(
            (PIPELINE / "verify_remaining_14_registry_create_request_v1.py").read_text(
                encoding="utf-8"
            )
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
