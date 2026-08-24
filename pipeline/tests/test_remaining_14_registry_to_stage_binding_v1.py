from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import verify_remaining_14_registry_to_stage_binding_v1 as verifier


class Remaining14RegistryToStageBindingTests(unittest.TestCase):
    def test_exact_binding_is_current_and_closed(self) -> None:
        result = verifier.verify()
        self.assertEqual(result["status"], "PASS_REMAINING_14_REGISTRY_TO_STAGE_BINDING")
        self.assertEqual(result["registry_to_stage_bound_artworks"], 15)
        self.assertEqual(result["bound_skus"], 90)
        self.assertFalse(result["approved_registry_changed"])
        self.assertFalse(result["non_registry_product_facts_changed"])
        self.assertFalse(result["execution_lock_opened"])
        for field in ("decode", "preview", "render", "wb", "release", "publication", "push"):
            self.assertFalse(result[field])


if __name__ == "__main__":
    unittest.main()
