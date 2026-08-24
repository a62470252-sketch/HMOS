from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / "pipeline" / "artwork_1042_six_size_slide06_visual_qa_v1.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Artwork1042SixSizeSlide06VisualQaV1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.payload = json.loads(RESULT.read_text(encoding="utf-8"))

    def test_exact_six_size_article_results_pass(self) -> None:
        expected = {
            "06-28x35": ("28×35", "КИ1042(28х35)"),
            "06-35x44": ("35×44", "КИ1042(35х44)"),
            "06-44x55": ("44×55", "КИ1042(44х55)"),
            "06-55x70": ("55×70", "КИ1042(55х70)"),
            "06-80x100": ("80×100", "КИ1042(80х100)"),
            "06-100x120": ("100×120", "КИ1042(100х120)"),
        }
        actual = {
            item["output_id"]: (item["size"], item["seller_article"])
            for item in self.payload["outputs"]
            if item["visual_status"] == "PASS"
        }
        self.assertEqual(self.payload["status"], "PASS_PREVIEW_VISUAL_QA")
        self.assertEqual(actual, expected)
        self.assertEqual(self.payload["review_scope"]["reviewed_output_count"], 6)

    def test_authority_hashes_match_current_exact_inputs(self) -> None:
        authority = self.payload["authority"]
        expected = {
            "active_decision_sha256": ROOT / authority["active_decision_path"],
            "executed_decision_snapshot_sha256": ROOT / authority["executed_decision_snapshot_path"],
            "template_sha256": ROOT / "generator" / "runtime" / "layered_templates" / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png",
            "product_data_sha256": ROOT / "generator" / "runtime" / "product_data.local.json",
            "approved_registry_sha256": ROOT / "HOLSTORY_AI_KNOWLEDGE" / "08_PRODUCT_DATA" / "Approved" / "HMOS_Product_Master_Registry_v1.1.xlsx",
            "marketplace_approval_sha256": ROOT / "pipeline" / "artwork_1042_marketplace_copy_approval_v1.json",
            "size_article_approval_sha256": ROOT / "pipeline" / "artwork_1042_five_size_slide_seller_articles_approval_v1.json",
        }
        self.assertEqual(
            {key: authority[key] for key in expected},
            {key: _sha256(path) for key, path in expected.items()},
        )
        self.assertEqual(
            authority["execution_receipt_decision_sha256"],
            authority["executed_decision_snapshot_sha256"],
        )

    def test_failed_attempt_and_external_action_boundaries_are_explicit(self) -> None:
        first, second = self.payload["attempts"]
        self.assertEqual(first["status"], "FAILED_BEFORE_TEMPLATE_DECODE_AND_OUTPUT")
        self.assertEqual(first["output_count"], 0)
        self.assertEqual(second["status"], "COMPLETE")
        self.assertEqual(second["output_count"], 6)
        scope = self.payload["scope"]
        self.assertEqual(scope["artwork_or_photobank_file_access_count"], 0)
        self.assertTrue(scope["template_pixels_read"])
        for key in (
            "artwork_pixels_read",
            "fast_workers_executed",
            "wb_action_executed",
            "release_executed",
            "publication_executed",
            "push_executed",
        ):
            self.assertFalse(scope[key])
        self.assertEqual(self.payload["release_status"], "BLOCKED_NOT_AUTHORIZED")


if __name__ == "__main__":
    unittest.main()
