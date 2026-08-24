from __future__ import annotations

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))

import verify_mass_generator_completion_audit_v13 as verifier  # noqa: E402


class MassGeneratorCompletionAuditV13Tests(unittest.TestCase):
    def test_current_objective_is_complete(self) -> None:
        result = verifier.verify()
        self.assertEqual(
            result["status"],
            "PASS_OBJECTIVE_COMPLETE_CONTROLLED_GENERATOR_PREPARATION",
        )
        self.assertEqual(result["controlled_stages_complete"], 3)
        self.assertEqual(result["verified_stage_15_png"], 240)
        self.assertEqual(result["blocking_defects"], 0)
        self.assertEqual(result["forbidden_actions"], 0)


if __name__ == "__main__":
    unittest.main()
