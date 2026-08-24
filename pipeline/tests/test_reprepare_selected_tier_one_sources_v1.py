from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "pipeline" / "reprepare_selected_tier_one_sources_v1.py"
SPEC = importlib.util.spec_from_file_location("tier_one_reprepare", PATH)
assert SPEC is not None and SPEC.loader is not None
subject = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = subject
SPEC.loader.exec_module(subject)


class TierOneRepreparationTests(unittest.TestCase):
    def test_exact_authorized_identity_set(self) -> None:
        self.assertEqual(
            tuple(item.artwork_id for item in subject.SOURCES),
            ("518", "525", "2008", "396", "598", "1048", "1042", "1050", "1043"),
        )
        self.assertEqual(len({item.sha256 for item in subject.SOURCES}), 9)

    def test_historical_crop_geometry_is_reproduced(self) -> None:
        self.assertEqual(subject.maximum_centered_crop_box((2000, 2500), (28, 35)), (0, 0, 2000, 2500))
        self.assertEqual(subject.maximum_centered_crop_box((2000, 2500), (35, 44)), (20, 18, 1980, 2482))
        self.assertEqual(subject.maximum_centered_crop_box((2000, 2500), (55, 70)), (21, 4, 1979, 2496))
        self.assertEqual(subject.maximum_centered_crop_box((2000, 2500), (100, 120)), (0, 50, 2000, 2450))

    def test_all_six_crops_are_exact_aspect_and_contained(self) -> None:
        for extent in ((768, 960), (1024, 1280), (2000, 2500), (4000, 5000)):
            for ratio in subject.SIZES:
                left, top, right, bottom = subject.maximum_centered_crop_box(extent, ratio)
                self.assertGreater(right, left)
                self.assertGreater(bottom, top)
                self.assertGreaterEqual(left, 0)
                self.assertGreaterEqual(top, 0)
                self.assertLessEqual(right, extent[0])
                self.assertLessEqual(bottom, extent[1])
                self.assertEqual((right - left) * ratio[1], (bottom - top) * ratio[0])

    def test_every_execution_or_external_effect_stays_false_in_source(self) -> None:
        source = PATH.read_text(encoding="utf-8")
        for field in (
            '"card_render_executed": False',
            '"preview_executed": False',
            '"fast_workers_executed": False',
            '"wb_action_executed": False',
            '"release_executed": False',
            '"publication_executed": False',
            '"push_executed": False',
        ):
            self.assertIn(field, source)


if __name__ == "__main__":
    unittest.main()
