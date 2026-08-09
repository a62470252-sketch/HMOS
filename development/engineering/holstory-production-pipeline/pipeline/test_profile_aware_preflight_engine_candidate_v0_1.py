"""Focused tests for the profile-aware preflight candidate.

These tests are defined for the next explicit validation run. This file does
not perform image generation, network access, or release actions.
"""

from __future__ import annotations

from pathlib import Path
import unittest

from profile_aware_preflight_engine_candidate_v0_1 import build_preflight_report


BASE_DIR = Path(__file__).resolve().parent


class ProfileAwarePreflightCurrentStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = build_preflight_report(BASE_DIR, available_memory_mb=883)
        cls.items = {
            item["artwork_id"]: item for item in cls.report["work_items"]
        }

    def test_exact_three_profiles_and_fifteen_artworks(self) -> None:
        self.assertEqual(self.report["scope"]["profile_count"], 3)
        self.assertEqual(self.report["scope"]["artwork_count"], 15)
        self.assertEqual(len(self.items), 15)

    def test_966_is_present_and_965_is_absent(self) -> None:
        self.assertIn(966, self.items)
        self.assertNotIn(965, self.items)

    def test_finished_card_canvas_is_3_to_4_not_product_ratio(self) -> None:
        policy = self.report["policy"]
        self.assertEqual(policy["card_canvas"], {"width_px": 1200, "height_px": 1600, "ratio": "3:4"})
        self.assertFalse(policy["card_canvas_is_product_ratio"])

    def test_exact_165_slide_work_items_are_structurally_present(self) -> None:
        self.assertEqual(self.report["summary"]["slide_work_item_count"], 165)
        self.assertEqual(self.report["summary"]["render_plan_structure_ready_count"], 15)

    def test_only_525_mapping_is_confirmed(self) -> None:
        self.assertEqual(self.report["summary"]["confirmed_mapping_count"], 1)
        self.assertEqual(self.items[525]["mapping_gate"], "PASS_CONFIRMED")
        self.assertEqual(self.items[525]["mapping"]["sku_id"], "SKU-000001")

    def test_other_fourteen_mappings_remain_blocked(self) -> None:
        blocked = [item for item in self.items.values() if item["mapping_gate"] == "BLOCKED_MISSING"]
        self.assertEqual(len(blocked), 14)
        self.assertTrue(all("PRODUCT_PASSPORT_SKU_MAPPING_NOT_CONFIRMED" in item["blockers"] for item in blocked))

    def test_all_three_asset_packs_remain_incomplete(self) -> None:
        self.assertEqual(self.report["summary"]["ready_asset_pack_count"], 0)
        self.assertEqual(self.report["summary"]["blocked_asset_pack_count"], 3)
        self.assertTrue(all(item["asset_pack_gate"]["missing_slot_count"] == 17 for item in self.items.values()))

    def test_low_memory_blocks_every_artwork(self) -> None:
        self.assertEqual(self.report["memory_gate"]["status"], "BLOCKED")
        self.assertTrue(all("MEMORY_BELOW_1_GB_OR_UNAVAILABLE" in item["blockers"] for item in self.items.values()))

    def test_no_generation_job_is_emitted_while_blocked(self) -> None:
        self.assertEqual(self.report["generation_jobs"], [])
        self.assertEqual(self.report["summary"]["generation_ready_artwork_count"], 0)
        self.assertEqual(self.report["summary"]["blocked_artwork_count"], 15)

    def test_no_wb_package_is_ready(self) -> None:
        self.assertEqual(self.report["summary"]["wb_ready_artwork_count"], 0)
        self.assertFalse(self.report["runtime_safety"]["wb_package_created"])

    def test_registry_authority_is_confirmed_but_not_bound(self) -> None:
        gate = self.report["registry_gate"]
        self.assertTrue(gate["corporate_authority_confirmed"])
        self.assertFalse(gate["reconciled_registry_accepted_and_generator_bound"])
        self.assertEqual(gate["gate_status"], "BLOCKED_NOT_ACCEPTED_OR_BOUND")

    def test_gallery_wrap_visual_continuity_is_not_claimed(self) -> None:
        self.assertTrue(all(not item["render_plan_gate"]["gallery_wrap_source_continuity_verified"] for item in self.items.values()))

    def test_runtime_is_local_without_fallback_or_images(self) -> None:
        safety = self.report["runtime_safety"]
        self.assertTrue(safety["local_only"])
        self.assertFalse(safety["network_used"])
        self.assertFalse(safety["image_generation_performed"])
        self.assertFalse(safety["heavy_process_performed"])
        self.assertFalse(safety["fallback_used"])
        self.assertFalse(safety["invented_product_data_used"])
        self.assertFalse(safety["secrets_embedded"])


if __name__ == "__main__":
    unittest.main()
