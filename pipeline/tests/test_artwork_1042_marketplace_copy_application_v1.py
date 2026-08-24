from __future__ import annotations

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_artwork_1042_marketplace_copy_application_v1 as verifier  # noqa: E402


class Artwork1042MarketplaceCopyApplicationTests(unittest.TestCase):
    def test_original_application_is_fail_closed_after_mobile_correction(self) -> None:
        with self.assertRaises(verifier.MarketplaceCopyApplicationError):
            verifier.verify_marketplace_copy_application()

    def test_changed_record_fails_closed(self) -> None:
        with self.assertRaises(verifier.MarketplaceCopyApplicationError):
            verifier.verify_marketplace_copy_application(ROOT / "missing")


if __name__ == "__main__":
    unittest.main()
