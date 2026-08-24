from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_remaining_14_marketplace_copy_application_v1 as verifier  # noqa: E402


class Remaining14MarketplaceCopyApplicationTests(unittest.TestCase):
    def test_current_application_passes(self) -> None:
        result = verifier.verify_remaining_14_marketplace_copy_application()
        self.assertEqual(result["status"], "PASS_NO_RENDER_APPLICATION_VERIFIED")
        self.assertEqual(result["newly_authorized_artworks"], 14)
        self.assertEqual(result["individual_marketplace_copy_artworks"], 15)
        self.assertEqual(result["seller_articles"], 84)
        self.assertEqual(result["marketplace_names"], 84)
        self.assertFalse(result["outputs_written"])
        self.assertFalse(result["execution_unlocked"])

    def test_missing_root_fails_closed(self) -> None:
        with self.assertRaises(verifier.Remaining14MarketplaceCopyApplicationError):
            verifier.verify_remaining_14_marketplace_copy_application(
                ROOT / "missing"
            )

    def test_changed_category_fails_closed(self) -> None:
        original_read_json = verifier._read_json

        def changed_read_json(path: Path) -> dict[str, object]:
            value = original_read_json(path)
            if path.name == "remaining_14_marketplace_copy_application_v1.json":
                value = deepcopy(value)
                value["applied_artworks"][0]["category"] = "Люди"
            return value

        with patch.object(verifier, "_read_json", side_effect=changed_read_json):
            with self.assertRaises(
                verifier.Remaining14MarketplaceCopyApplicationError
            ):
                verifier.verify_remaining_14_marketplace_copy_application()


if __name__ == "__main__":
    unittest.main()
