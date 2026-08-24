from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
sys.path.insert(0, str(PIPELINE))

import verify_artwork_1042_mobile_hero_correction_application_v1 as verifier  # noqa: E402


class Artwork1042MobileHeroCorrectionTests(unittest.TestCase):
    def test_exact_current_correction_passes_without_render(self) -> None:
        self.assertEqual(
            verifier.verify_mobile_hero_correction(),
            {
                "status": "PASS_NO_RENDER",
                "artwork_id": "1042",
                "selected_size": "28×35",
                "slide_id": "01",
                "mobile_widths": [320, 375, 430],
                "feature_count": 4,
                "desktop_changed": False,
                "new_preview_required": True,
                "preview_executed": False,
                "render_executed": False,
                "push_executed": False,
            },
        )

    def test_changed_layout_fails_closed(self) -> None:
        record = json.loads(verifier.RECORD.read_text(encoding="utf-8"))
        record["correction"]["reference_rects"][0][1] = 400
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "pipeline"
            target.mkdir()
            (target / verifier.RECORD.name).write_text(
                json.dumps(record, ensure_ascii=False),
                encoding="utf-8",
            )
            with self.assertRaises(verifier.MobileHeroCorrectionError):
                verifier.verify_mobile_hero_correction(root)


if __name__ == "__main__":
    unittest.main()
