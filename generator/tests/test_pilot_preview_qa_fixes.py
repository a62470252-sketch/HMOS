from __future__ import annotations

import ast
import json
from pathlib import Path
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
SOURCE_PATH = RUNTIME / "project_generator.py"


def _function_source(name: str) -> str:
    tree = ast.parse(
        SOURCE_PATH.read_text(encoding="utf-8-sig"),
        filename=str(SOURCE_PATH),
    )
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == name
    )
    return ast.unparse(node)


def _load_preview_watermark():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    tree = ast.parse(
        SOURCE_PATH.read_text(encoding="utf-8-sig"),
        filename=str(SOURCE_PATH),
    )
    required = {"load_font", "apply_preview_watermark"}
    nodes = [
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name in required
    ]
    namespace = {
        "Path": Path,
        "Image": Image,
        "ImageDraw": ImageDraw,
        "ImageFont": ImageFont,
        "np": np,
    }
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), str(SOURCE_PATH), "exec"), namespace)
    return namespace["apply_preview_watermark"]


class PilotPreviewQaFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.project = json.loads(PROJECT_PATH.read_text(encoding="utf-8-sig"))
        cls.slides = {slide["id"]: slide for slide in cls.project["slides"]}

    def test_always_draw_overlay_uses_nonempty_default_when_field_is_absent(self) -> None:
        source = _function_source("apply_product_text_overlays")
        self.assertIn("field in product", source)
        self.assertIn(
            "overlay.get('always_draw', False) and overlay.get('default_text')",
            source,
        )
        self.assertIn("value = str(overlay['default_text'])", source)

    def test_preserved_mobile_render_does_not_report_undrawn_zone_overlap(self) -> None:
        source = _function_source("mobile_reflow_artwork_overlap")
        preserve_guard = source.index("profile.get('preserve_rendered') is True")
        zone_guard = source.index("not profile.get('zones')")
        self.assertLess(preserve_guard, zone_guard)
        self.assertIn("'reason': 'semantic_reflow_not_drawn'", source)

    def test_reports_are_scoped_to_the_selected_outputs(self) -> None:
        source = _function_source("process_artwork")
        self.assertIn("report_slides =", source)
        self.assertIn(
            "selected_ids is None or _slide_output_id(slide) in selected_ids",
            source,
        )
        self.assertIn("create_contact_sheet_and_report(art_output, report_slides", source)

    def test_slide_05_text_stays_inside_the_safe_left_column(self) -> None:
        mobile = self.project["mobile_reflow_profiles"]["05"]
        desktop = self.project["desktop_semantic_profiles"]["05"]
        main_artwork_x0 = int(self.slides["05"]["placements"][0]["rect"][0])
        self.assertEqual(mobile["zones"][0]["rect"], [45, 20, 420, 365])
        self.assertEqual(desktop["zones"][0]["rect"], [45, 20, 420, 365])
        self.assertEqual(desktop["clean_regions"][0]["rect"], [5, 5, 420, 410])
        self.assertLess(mobile["zones"][0]["rect"][2], main_artwork_x0)
        expected = {
            "320": ([45, 20, 420, 380], 0.94),
            "375": ([45, 20, 420, 375], 0.98),
            "430": ([45, 20, 420, 370], 1.0),
        }
        for width, (rect, scale) in expected.items():
            with self.subTest(width=width):
                override = mobile["width_overrides"][width]
                self.assertEqual(override["zone_rects"], [rect])
                self.assertEqual(override["role_font_scales"]["heading"], scale)
                self.assertLess(rect[2], main_artwork_x0)

    def test_slide_10_title_zone_is_below_the_artwork_aperture(self) -> None:
        mobile_rect = self.project["mobile_reflow_profiles"]["10"]["zones"][0]["rect"]
        desktop_rect = self.project["desktop_semantic_profiles"]["10"]["zones"][0]["rect"]
        artwork_y1 = int(self.slides["10"]["placements"][0]["rect"][3])
        self.assertEqual(mobile_rect, [55, 1270, 430, 1420])
        self.assertEqual(desktop_rect, mobile_rect)
        self.assertGreater(mobile_rect[1], artwork_y1)

    def test_preview_watermark_text_is_not_clipped_on_mobile_or_desktop(self) -> None:
        import numpy as np

        apply_preview_watermark = _load_preview_watermark()
        for width, height in ((320, 427), (1200, 1600)):
            with self.subTest(width=width):
                image = np.zeros((height, width, 3), dtype=np.uint8)
                watermarked = apply_preview_watermark(image)
                self.assertEqual(watermarked.shape, image.shape)
                self.assertEqual(watermarked.dtype, np.uint8)
                lower_band = watermarked[-max(64, height // 20) :, :, :]
                light_text = np.all(lower_band >= 190, axis=2)
                _ys, xs = np.nonzero(light_text)
                self.assertGreater(xs.size, 0)
                margin = max(8, int(round(width * 0.025)))
                self.assertGreaterEqual(int(xs.min()), margin - 1)
                self.assertLessEqual(int(xs.max()), width - margin)


if __name__ == "__main__":
    unittest.main()
