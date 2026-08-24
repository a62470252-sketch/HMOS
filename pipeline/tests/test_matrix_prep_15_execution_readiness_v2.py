from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_matrix_prep_15_execution_readiness_v2 as verifier  # noqa: E402


class MatrixPrep15ExecutionReadinessTests(unittest.TestCase):
    def test_current_readiness_and_request_pass(self) -> None:
        result = verifier.verify_matrix_prep_15_execution_readiness()
        self.assertEqual(
            result["status"], "PASS_READY_TO_REQUEST_EXACT_STAGE_15_AUTHORITY"
        )
        self.assertEqual(result["artworks"], 15)
        self.assertEqual(result["planned_outputs"], 240)
        self.assertEqual(result["seller_article_bindings"], 90)
        self.assertEqual(result["individual_copy_artworks"], 15)
        self.assertEqual(result["current_outputs"], 0)
        self.assertEqual(result["estimated_output_bytes"], 445738905)
        self.assertTrue(result["free_space_check_passed"])
        self.assertFalse(result["execution_authority_present"])
        self.assertFalse(result["render_executed"])

    def test_missing_root_fails_closed(self) -> None:
        with self.assertRaises(verifier.MatrixPrep15ExecutionReadinessError):
            verifier.verify_matrix_prep_15_execution_readiness(ROOT / "missing")

    def test_request_cannot_pretend_authority_is_present(self) -> None:
        original_load = verifier._load

        def changed_load(path: Path) -> dict[str, object]:
            value = original_load(path)
            if path.name == "matrix_prep_15_controlled_execution_request_v1.json":
                value = deepcopy(value)
                value["status"] = "USER_CONFIRMED"
            return value

        with patch.object(verifier, "_load", side_effect=changed_load):
            with self.assertRaises(verifier.MatrixPrep15ExecutionReadinessError):
                verifier.verify_matrix_prep_15_execution_readiness()


if __name__ == "__main__":
    unittest.main()
