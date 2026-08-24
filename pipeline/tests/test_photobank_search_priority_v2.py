from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[2]
RUNTIME = REPOSITORY / "generator" / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import photobank_identity_policy as policy


class PhotobankSearchPriorityV2Tests(unittest.TestCase):
    def test_record_matches_active_runtime_policy(self):
        record = json.loads(
            (REPOSITORY / "pipeline" / "photobank_search_priority_v2.json")
            .read_text(encoding="utf-8")
        )
        tiers = tuple(
            tuple(item["folders"])
            for item in record["search_priority"]
        )
        self.assertEqual(tiers, policy.photobank_search_priority())
        self.assertEqual(
            tiers,
            (("РЕДАКТИРОВАННЫЕ",), ("НЕРЕДАКТИРОВАННЫЕ",)),
        )
        active = {folder for tier in tiers for folder in tier}
        self.assertTrue(active.isdisjoint(record["excluded_from_active_search"]))


if __name__ == "__main__":
    unittest.main()
