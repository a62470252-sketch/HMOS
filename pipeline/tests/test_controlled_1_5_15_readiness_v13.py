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

import verify_controlled_1_5_15_readiness_v13 as verifier  # noqa: E402


class ControlledReadinessV13Tests(unittest.TestCase):
    def test_current_receipt_passes_without_unlocking_execution(self) -> None:
        result = verifier.verify_readiness()
        self.assertEqual(result["registry_ready_artworks"], 15)
        self.assertEqual(result["manual_visual_ready_artworks"], 1)
        self.assertEqual(result["ready_stages"], 0)
        self.assertFalse(result["batch_visual_qa_complete"])
        self.assertFalse(result["execution_authority_present"])
        self.assertFalse(result["outputs_written"])

    def test_changed_count_or_scope_fails_closed(self) -> None:
        original = json.loads(verifier.RECEIPT.read_text(encoding="utf-8"))
        for mutation in ("count", "scope"):
            with self.subTest(mutation=mutation):
                changed = json.loads(json.dumps(original))
                if mutation == "count":
                    changed["registry_ready_artwork_count"] = 14
                else:
                    changed["scope"]["render_executed"] = True
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "readiness.json"
                    path.write_text(json.dumps(changed), encoding="utf-8")
                    with self.assertRaises(verifier.ReadinessReceiptError):
                        verifier.verify_readiness(receipt_path=path)

    def test_verifier_has_no_write_process_network_or_render_surface(self) -> None:
        tree = ast.parse(
            (PIPELINE / "verify_controlled_1_5_15_readiness_v13.py").read_text(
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
            "render",
            "imread",
        }
        self.assertFalse(called & forbidden)


if __name__ == "__main__":
    unittest.main()
