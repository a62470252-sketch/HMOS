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

import verify_mass_generator_completion_audit_v7 as verifier  # noqa: E402


class CompletionAuditV7Tests(unittest.TestCase):
    def test_historical_audit_rejects_current_changed_components(self) -> None:
        with self.assertRaises(verifier.CurrentCompletionAuditError):
            verifier.verify_current_completion_audit(ROOT)

    def test_changed_visual_evidence_binding_fails_closed(self) -> None:
        audit = json.loads(
            (PIPELINE / "hmos_mass_generator_completion_audit_v7.json").read_text(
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
