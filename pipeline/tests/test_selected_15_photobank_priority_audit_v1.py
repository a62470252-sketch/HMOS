from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


REPOSITORY = Path(__file__).resolve().parents[2]
SOURCE = REPOSITORY / "pipeline" / "verify_selected_15_photobank_priority_audit_v1.py"
AUDIT = REPOSITORY / "pipeline" / "selected_15_photobank_priority_audit_v1.json"
SPEC = importlib.util.spec_from_file_location("photobank_priority_audit_v1", SOURCE)
assert SPEC is not None and SPEC.loader is not None
verification = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verification)


class Selected15PhotobankPriorityAuditTests(unittest.TestCase):
    def test_exact_audit_is_blocked_for_nine_rebuilds(self):
        self.assertEqual(
            verification.verify_photobank_priority_audit(REPOSITORY),
            {
                "status": "BLOCKED_SOURCE_REBUILD_REQUIRED_NO_DECODE",
                "selected_artworks": 15,
                "frozen_selected": 0,
                "historical_sources_matching_primary": 6,
                "source_rebuild_required": 9,
                "decode_executed": False,
                "render_executed": False,
            },
        )

    def test_every_selected_identity_uses_the_full_key(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        self.assertEqual(len({item["full_key"] for item in audit["records"]}), 15)
        self.assertTrue(
            all(item["full_key"] == f"КИ|RECT|{item['artwork_number']}" for item in audit["records"])
        )
        self.assertFalse(any(item["frozen"] for item in audit["records"]))

    def test_changed_result_fails_one_fixed_code(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        audit["records"][0]["historical_source_matches_primary"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.json"
            path.write_text(json.dumps(audit, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(verification.PhotobankPriorityAuditError) as raised:
                verification.verify_photobank_priority_audit(REPOSITORY, path)
        self.assertEqual(raised.exception.code, "PPA001_AUDIT_INVALID")

    def test_verifier_has_no_write_decode_render_network_or_process_calls(self):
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
            "open", "write_text", "write_bytes", "mkdir", "unlink", "run",
            "Popen", "urlopen", "load_rgb", "imread", "render", "decode",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
