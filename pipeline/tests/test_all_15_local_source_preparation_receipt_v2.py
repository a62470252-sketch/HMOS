from __future__ import annotations

import ast
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "pipeline" / "verify_all_15_local_source_preparation_receipt_v2.py"
SPEC = importlib.util.spec_from_file_location("source_preparation_v2", SOURCE)
assert SPEC is not None and SPEC.loader is not None
subject = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(subject)


class CurrentSourcePreparationReceiptTests(unittest.TestCase):
    def test_current_exact_receipt_passes(self) -> None:
        self.assertEqual(
            subject.verify_current_source_preparation(ROOT),
            {
                "status": "PASS_LOCAL_NO_CARD_RENDER",
                "artworks": 15,
                "tier_one_reprepared": 9,
                "historical_tier_one_matches": 6,
                "shared_masters": 15,
                "size_records": 90,
                "preflight_passes": 45,
                "source_use_authority_rebind_complete": True,
                "card_render_executed": False,
                "preview_executed": False,
                "push_executed": False,
            },
        )

    def test_verifier_has_no_decode_write_render_or_process_calls(self) -> None:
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
        forbidden = {"open", "write_text", "write_bytes", "imread", "decode", "render", "run", "Popen"}
        self.assertFalse(forbidden & names)
        self.assertFalse(forbidden & attributes)


if __name__ == "__main__":
    unittest.main()
