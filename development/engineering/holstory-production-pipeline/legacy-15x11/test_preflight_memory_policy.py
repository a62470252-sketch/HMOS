from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ENGINE_PATH = ROOT / "profile_aware_preflight_engine_candidate_v0_1.py"
POLICY_PATH = ROOT / "profile_aware_generation_policy_candidate_v0.1.json"


def load_engine():
    spec = importlib.util.spec_from_file_location("legacy_profile_preflight", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load legacy preflight candidate")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MemoryTelemetryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = load_engine()
        cls.policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))

    def test_policy_uses_non_gate_marker(self) -> None:
        result = self.engine._validate_policy(self.policy)
        self.assertTrue(result["hard_blocks_present"])
        self.assertTrue(
            self.policy["hard_blocks"]["available_memory_is_not_a_gate"]
        )

    def test_low_memory_is_telemetry_not_a_blocker(self) -> None:
        result = self.engine._memory_telemetry(0)
        self.assertEqual(result["available_memory_mb"], 0.0)
        self.assertEqual(result["status"], "NOT_A_GATE")
        self.assertIsNone(result["minimum_required_mb"])
        self.assertEqual(result["retired_threshold_mb"], 1024)
        self.assertFalse(result["is_generation_gate"])

    def test_unavailable_memory_is_telemetry_only(self) -> None:
        original = self.engine.detect_available_memory_mb
        self.engine.detect_available_memory_mb = lambda: None
        try:
            result = self.engine._memory_telemetry(None)
        finally:
            self.engine.detect_available_memory_mb = original
        self.assertEqual(result["status"], "NOT_A_GATE")
        self.assertEqual(result["telemetry_status"], "UNAVAILABLE")

    def test_negative_memory_is_rejected(self) -> None:
        with self.assertRaises(self.engine.PreflightError):
            self.engine._memory_telemetry(-1)

    def test_retired_memory_blocker_is_absent_from_active_copy(self) -> None:
        source = ENGINE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("MEMORY_BELOW_1_GB_OR_UNAVAILABLE", source)
        self.assertNotIn("memory_below_1_gb_for_image_or_heavy_work", source)


if __name__ == "__main__":
    unittest.main()
