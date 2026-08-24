from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_matrix_prep_15_execution_result_v1 as verifier  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class MatrixPrep15ExecutionResultTests(unittest.TestCase):
    def test_exact_240_file_result_passes(self) -> None:
        verified = verifier.verify()
        self.assertEqual(
            verified["status"],
            "PASS_INDEPENDENT_240_FILE_TECHNICAL_VERIFICATION",
        )
        self.assertEqual(verified["media_master_count"], 240)
        self.assertEqual(verified["verified_png_count"], 240)
        self.assertEqual(verified["total_media_master_bytes"], 449435565)
        self.assertEqual(
            verified["output_manifest_digest"],
            "325d78dffbe996c780a7efb4bb80e7c3df96e8995bf6afadd41c641b6a5d0d84",
        )

    def test_durable_result_and_visual_qa_are_bound(self) -> None:
        result_path = PIPELINE / "matrix_prep_15_execution_result_v1.json"
        visual_path = PIPELINE / "matrix_prep_15_visual_qa_v1.json"
        result = json.loads(result_path.read_text(encoding="utf-8"))
        visual = json.loads(visual_path.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "COMPLETE_TECHNICALLY_VERIFIED")
        self.assertEqual(
            visual["status"],
            "PASS_WITH_NONBLOCKING_SOURCE_RESOLUTION_WARNINGS",
        )
        self.assertEqual(visual["review_scope"]["media_master_reviewed_count"], 240)
        self.assertEqual(
            visual["evidence"]["execution_result"]["sha256"],
            sha256_file(result_path),
        )


if __name__ == "__main__":
    unittest.main()
