from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from render_plan_engine_candidate_v0_1 import (
    DEFAULT_OUTPUT_FILENAME,
    EXPECTED_ARTWORK_IDS,
    ROLE_BY_SLIDE,
    SCHEMA_FILENAME,
    build_render_plan_bundle,
    write_render_plan_bundle,
)


BASE_DIR = Path(__file__).resolve().parent


class RenderPlanCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bundle = build_render_plan_bundle(BASE_DIR)
        cls.plans = cls.bundle["plans"]
        cls.by_artwork = {
            plan["artwork_id"]: plan
            for plan in cls.plans
        }

    def test_exact_immutable_artwork_order_and_966(self) -> None:
        self.assertEqual(
            [plan["artwork_id"] for plan in self.plans],
            EXPECTED_ARTWORK_IDS,
        )
        self.assertIn(966, self.by_artwork)
        self.assertNotIn(965, self.by_artwork)

    def test_exact_15_by_11_instruction_counts(self) -> None:
        self.assertEqual(len(self.plans), 15)
        self.assertTrue(all(len(plan["slides"]) == 11 for plan in self.plans))
        self.assertEqual(self.bundle["summary"]["slide_instruction_count"], 165)

    def test_every_plan_is_blocked_and_no_release_is_allowed(self) -> None:
        for plan in self.plans:
            self.assertEqual(plan["plan_status"], "BLOCKED_NO_RENDER")
            self.assertFalse(plan["release"]["media_master_generation_allowed"])
            self.assertFalse(plan["release"]["wb_package_generation_allowed"])
            self.assertFalse(plan["release"]["wb_upload_allowed"])

    def test_only_525_has_corporate_product_passport_sku_chain(self) -> None:
        present = [
            plan["artwork_id"]
            for plan in self.plans
            if plan["variant_binding"]["corporate_chain_present"]
        ]
        self.assertEqual(present, [525])
        self.assertEqual(
            self.by_artwork[525]["variant_binding"]["corporate_chain"],
            {
                "product_id": "PROD-000001",
                "passport_id": "PASS-000001",
                "sku_id": "SKU-000001",
            },
        )

    def test_missing_corporate_chain_is_never_invented(self) -> None:
        for artwork_id, plan in self.by_artwork.items():
            if artwork_id == 525:
                continue
            chain = plan["variant_binding"]["corporate_chain"]
            self.assertIsNone(chain["product_id"])
            self.assertIsNone(chain["passport_id"])
            self.assertIsNone(chain["sku_id"])
            self.assertEqual(
                plan["selector_sku_token_authority"],
                "OPERATIONAL_SELLER_ARTICLE_NOT_RELEASE_SKU",
            )

    def test_confirmed_selector_overrides_stale_candidate_vcc_labels(self) -> None:
        for plan in self.plans:
            self.assertTrue(plan["vcc_id"].startswith("VCC-"))
            self.assertNotIn(
                "VCC_CANDIDATE_NOT_CONFIRMED",
                plan["blockers"],
            )

    def test_profile_asset_packs_and_gates_remain_blockers(self) -> None:
        required = {
            "PROFILE_ASSET_PACK_MISSING",
            "GENERATION_DISABLED_BY_BINDING",
            "AUTHORITATIVE_REGISTRY_RECONCILIATION_REQUIRED",
            "ARTWORK_TO_PRODUCT_MAPPING_NOT_HASH_PINNED",
            "PRODUCT_SKU_GATE_NOT_PASSED",
            "RELEASE_GATE_NOT_PASSED",
            "VARIANT_COMPATIBILITY_NOT_APPROVED",
        }
        for plan in self.plans:
            self.assertTrue(required.issubset(set(plan["blockers"])))

    def test_canvas_and_artwork_ratios_are_not_conflated(self) -> None:
        for plan in self.plans:
            self.assertEqual(plan["canvas"]["ratio"], "3:4")
            self.assertEqual(
                (plan["canvas"]["width_px"], plan["canvas"]["height_px"]),
                (1200, 1600),
            )
            self.assertFalse(
                plan["artwork_geometry"]["is_universal_artwork_ratio"]
            )
            self.assertIn(
                "NO_FALSE_3_TO_4",
                plan["artwork_geometry"]["fit_policy"],
            )

    def test_slide_roles_and_three_commercial_layers_are_fixed(self) -> None:
        expected_roles = list(ROLE_BY_SLIDE.values())
        for plan in self.plans:
            self.assertEqual(
                [slide["role"] for slide in plan["slides"]],
                expected_roles,
            )
            layers = {
                slide["commercial_layer"]
                for slide in plan["slides"]
            }
            self.assertIn("PREMIUM_VISUAL_GALLERY", layers)
            self.assertIn("EMOTIONAL_ENGAGEMENT", layers)
            self.assertIn("PRACTICAL_PRODUCT_EVIDENCE", layers)
            self.assertIn("TRUST_AND_SUPPORT", layers)

    def test_runtime_has_no_network_secrets_fallback_or_render(self) -> None:
        policy = self.bundle["runtime_policy"]
        self.assertTrue(policy["local_only"])
        self.assertFalse(policy["network_used"])
        self.assertFalse(policy["external_api_called"])
        self.assertFalse(policy["secrets_embedded"])
        self.assertFalse(policy["profile_fallback_allowed"])
        self.assertFalse(policy["asset_fallback_allowed"])
        self.assertFalse(policy["aspect_ratio_substitution_allowed"])
        self.assertFalse(policy["image_rendering_performed"])
        self.assertEqual(policy["heavy_work_min_available_memory_gb"], 1.0)

    def test_build_is_deterministic(self) -> None:
        self.assertEqual(self.bundle, build_render_plan_bundle(BASE_DIR))

    def test_schema_contract_and_generated_artifact_match(self) -> None:
        schema = json.loads(
            (BASE_DIR / SCHEMA_FILENAME).read_text(encoding="utf-8")
        )
        self.assertEqual(
            schema["properties"]["summary"]["properties"][
                "slide_instruction_count"
            ]["const"],
            165,
        )
        generated = json.loads(
            (BASE_DIR / DEFAULT_OUTPUT_FILENAME).read_text(encoding="utf-8")
        )
        self.assertEqual(generated, self.bundle)

    def test_writer_can_target_an_isolated_temporary_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "render-plan.json"
            written, payload = write_render_plan_bundle(BASE_DIR, output)
            self.assertEqual(written, output.resolve())
            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8")),
                payload,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
