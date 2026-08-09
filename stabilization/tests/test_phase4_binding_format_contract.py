from __future__ import annotations

import copy
import importlib.util
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
PIPELINE_ROOT = REPOSITORY_ROOT / "pipeline"
GENERATOR_RUNTIME = REPOSITORY_ROOT / "generator" / "runtime"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("synthetic contract module could not be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class Phase4BindingFormatContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        sys.path.insert(0, str(PIPELINE_ROOT))
        cls.applier = _load_module(
            "phase4_profile_binding_applier",
            PIPELINE_ROOT / "profile_size_wb_binding_applier_v1.py",
        )
        cls.authority = _load_module(
            "phase4_generator_data_authority",
            GENERATOR_RUNTIME / "data_authority.py",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        if sys.path and sys.path[0] == str(PIPELINE_ROOT):
            sys.path.pop(0)
        sys.modules.pop("phase4_profile_binding_applier", None)
        sys.modules.pop("phase4_generator_data_authority", None)

    @staticmethod
    def _synthetic_binding() -> dict:
        dimensions = ((20, 30), (25, 35), (30, 40), (35, 44), (40, 50), (45, 60))
        identities = (
            " SYNTH-х ",
            "SYNTH-x",
            "SYNTH-×",
            "synth-case",
            "SYNTH-case",
            "SYNTH-tail ",
        )
        variants = []
        for index, ((width_cm, height_cm), seller_article) in enumerate(
            zip(dimensions, identities, strict=True)
        ):
            assigned = index == 0
            variants.append(
                {
                    "size": f"{width_cm}×{height_cm}",
                    "source_size": f"{width_cm}х{height_cm}",
                    "width_cm": width_cm,
                    "height_cm": height_cm,
                    "format": "VERTICAL",
                    "seller_article": seller_article,
                    "wb_article": "SYNTH-WB" if assigned else None,
                    "barcode": "SYNTH-BARCODE" if assigned else None,
                    "verified": True,
                    "wb_verified": assigned,
                    "source": "AUTHORITATIVE_UPLOAD_EXCEL_AND_EXACT_WB_JOIN",
                    "lifecycle": "published" if assigned else "future",
                    "release_allowed": False,
                    "release_blocker": "SYNTHETIC_RELEASE_BLOCK",
                    "source_records": [],
                }
            )
        return {
            "artwork_id": 7,
            "profile_id": "SYNTH-PROFILE-A",
            "format": "VERTICAL",
            "orientation": "Portrait",
            "variants": variants,
        }

    def test_pipeline_record_is_accepted_by_generator_without_identity_changes(self) -> None:
        binding = self._synthetic_binding()
        existing = {
            "artwork_id": "7",
            "seller_article": " SYNTH-х ",
            "registry_sync": {},
            "size_variants": [],
        }
        binding_before = copy.deepcopy(binding)
        existing_before = copy.deepcopy(existing)

        product = self.applier._build_bound_product_record(
            existing,
            binding,
            catalog_key="7",
        )
        plan = self.authority.plan_physical_format(product, artwork_id="7")

        self.assertEqual(binding, binding_before)
        self.assertEqual(existing, existing_before)
        self.assertEqual(product["artwork_id"], "7")
        self.assertEqual(product["seller_article"], " SYNTH-х ")
        self.assertEqual(plan.artwork_id, "7")
        self.assertEqual(plan.group_profile_id, "SYNTH-PROFILE-A")
        self.assertEqual(plan.format_code, "VERTICAL")
        self.assertEqual(plan.scene_key, "vertical")
        self.assertEqual(plan.selected_size_cm, (20, 30))
        self.assertFalse(plan.release_execution_allowed)
        self.assertEqual(
            dict(product["binding_contract"]),
            dict(self.authority.EXPECTED_BINDING_CONTRACT),
        )

    def test_catalog_identity_near_match_fails_before_generator_handoff(self) -> None:
        with self.assertRaises(
            self.applier.binding_runtime.BindingSafetyError
        ) as caught:
            self.applier._build_bound_product_record(
                {
                    "artwork_id": "7",
                    "seller_article": " SYNTH-х ",
                    "registry_sync": {},
                    "size_variants": [],
                },
                self._synthetic_binding(),
                catalog_key="7 ",
            )
        self.assertNotIn("SYNTH", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
