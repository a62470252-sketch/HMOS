from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import verify_mass_generator_completion_audit_v8 as verifier  # noqa: E402


class CompletionAuditV8Tests(unittest.TestCase):
    def test_current_audit_passes_without_claiming_completion(self) -> None:
        result = verifier.verify_current_completion_audit(ROOT)
        self.assertEqual(result["completed_requirements"], 9)
        self.assertEqual(result["blocked_requirements"], 1)
        self.assertEqual(result["manual_visual_ready_artworks"], 1)
        self.assertEqual(result["failed_slides"], [])
        self.assertFalse(result["objective_complete"])
        self.assertFalse(result["audit_render_executed"])
        self.assertFalse(result["audit_preview_executed"])
        self.assertFalse(result["push_executed"])

    def test_changed_visual_evidence_binding_fails_closed(self) -> None:
        audit = json.loads(
            (PIPELINE / "hmos_mass_generator_completion_audit_v8.json").read_text(
                encoding="utf-8"
            )
        )
        audit["evidence"]["current_pilot_visual_qa"]["sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "audit.json"
            changed.write_text(json.dumps(audit), encoding="utf-8")
            with self.assertRaises(verifier.CurrentCompletionAuditError) as raised:
                verifier.verify_current_completion_audit(ROOT, changed)
        self.assertEqual(raised.exception.code, verifier.ERROR)


if __name__ == "__main__":
    unittest.main()
