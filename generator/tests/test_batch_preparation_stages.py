import ast
import json
import sys
import unittest
from pathlib import Path


RUNTIME_ROOT = Path(__file__).resolve().parents[1] / "runtime"
PIPELINE_ROOT = Path(__file__).resolve().parents[2] / "pipeline"
sys.path.insert(0, str(RUNTIME_ROOT))

import batch_preparation_stages as stages


class BatchPreparationStageTests(unittest.TestCase):
    def test_exact_stage_chain_and_counts(self):
        chain = stages.preparation_stage_chain()
        self.assertEqual(
            tuple(item.stage for item in chain),
            ("SOURCE_PREP_1", "PROFILE_PREP_5", "MATRIX_PREP_15"),
        )
        self.assertEqual(tuple(item.artwork_count for item in chain), (1, 5, 15))
        self.assertEqual(tuple(item.size_record_count for item in chain), (6, 30, 90))
        self.assertEqual(
            tuple(item.media_master_asset_count for item in chain), (16, 80, 240)
        )
        self.assertEqual(tuple(item.sku_package_count for item in chain), (6, 30, 90))
        self.assertEqual(
            tuple(item.sku_package_card_count for item in chain), (66, 330, 990)
        )
        self.assertLessEqual(set(chain[0].artwork_ids), set(chain[1].artwork_ids))
        self.assertLessEqual(set(chain[1].artwork_ids), set(chain[2].artwork_ids))

    def test_all_operational_flags_remain_false(self):
        for item in stages.preparation_stage_chain():
            self.assertTrue(item.source_preflight_required)
            self.assertTrue(item.routing_preflight_required)
            self.assertTrue(item.composed_visual_qa_required)
            self.assertFalse(item.preview_execution_allowed)
            self.assertFalse(item.wb_action_allowed)
            self.assertFalse(item.release_allowed)
            self.assertFalse(item.push_allowed)

    def test_invalid_stage_is_fixed_fail(self):
        for hostile in (None, 1, True, "source_prep_1", "", object()):
            with self.assertRaisesRegex(
                stages.BatchPreparationStageError, "^BPS001_STAGE_INVALID$"
            ):
                stages.plan_batch_preparation_stage(hostile)

    def test_receipt_matches_full_stage_and_accepted_matrix(self):
        receipt_path = PIPELINE_ROOT / "all_15_local_source_preparation_receipt_v1.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        full = stages.plan_batch_preparation_stage(stages.STAGE_MATRIX_PREP_15)
        records = receipt["records"]
        self.assertEqual(receipt["status"], "PASS_LOCAL_NO_RENDER")
        self.assertEqual(tuple(item["artwork_id"] for item in records), full.artwork_ids)
        self.assertEqual(len(records), 15)
        self.assertEqual(sum(item["per_size_count"] for item in records), 90)
        self.assertEqual(receipt["checks"]["preflight_pass_count"], 45)
        self.assertTrue(receipt["local_source_preparation_user_authorized"])
        self.assertFalse(receipt["usage_rights_all_15_confirmed"])
        self.assertTrue(receipt["source_content_reviewed"])
        self.assertFalse(receipt["source_provenance_approved"])
        for key in (
            "preview_execution_allowed",
            "wb_action_allowed",
            "release_allowed",
            "push_allowed",
        ):
            self.assertFalse(receipt[key])
        for record in records:
            for key in (
                "source_sha256",
                "shared_sha256",
                "shared_locator_sha256",
                "size_locator_sha256",
            ):
                self.assertRegex(record[key], r"^[0-9a-f]{64}$")

    def test_module_has_no_io_process_network_or_render_surface(self):
        source = (RUNTIME_ROOT / "batch_preparation_stages.py").read_text(
            encoding="utf-8"
        )
        tree = ast.parse(source)
        imports = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        )
        self.assertTrue(imports.isdisjoint({"os", "pathlib", "socket", "subprocess"}))
        called_names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        self.assertTrue(
            called_names.isdisjoint(
                {"open", "exec", "eval", "compile", "render", "decode", "imwrite"}
            )
        )


if __name__ == "__main__":
    unittest.main()
