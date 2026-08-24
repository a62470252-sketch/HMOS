from __future__ import annotations

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_mass_generator_completion_audit_v6 as verifier  # noqa: E402


class MassGeneratorCompletionAuditV6Tests(unittest.TestCase):
    def test_historical_audit_rejects_current_changed_components(self) -> None:
        with self.assertRaises(verifier.CurrentCompletionAuditError):
            verifier.verify_current_completion_audit()

    def test_missing_root_fails_closed(self) -> None:
        with self.assertRaises(verifier.CurrentCompletionAuditError):
            verifier.verify_current_completion_audit(ROOT / "missing")


if __name__ == "__main__":
    unittest.main()
