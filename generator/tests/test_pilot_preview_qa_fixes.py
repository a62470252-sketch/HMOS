from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import types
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
    required = {
        "load_font",
        "_preview_watermark_layout",
        "apply_preview_watermark",
    }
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


def _load_mobile_feature_overlay():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    tree = ast.parse(
        SOURCE_PATH.read_text(encoding="utf-8-sig"),
        filename=str(SOURCE_PATH),
    )
    required = {
        "load_font",
        "wrap_text",
        "fit_wrapped_text",
        "_mobile_reflow_profile",
        "_preview_watermark_layout",
        "apply_mobile_hero_feature_overlays",
    }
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
        "copy": copy,
        "np": np,
        "runtime_config": types.SimpleNamespace(ConfigurationError=ValueError),
    }
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), str(SOURCE_PATH), "exec"), namespace)
    return namespace["apply_mobile_hero_feature_overlays"]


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

    def test_mobile_hero_features_are_above_watermark_at_all_widths(self) -> None:
        import numpy as np

        apply_mobile_feature_overlay = _load_mobile_feature_overlay()
        profile = self.project["mobile_reflow_profiles"]["01"]
        self.assertEqual(
            profile["feature_layout"]["reference_rects"],
            [
                [8, 331, 156, 360],
                [164, 331, 312, 360],
                [8, 364, 156, 393],
                [164, 364, 312, 393],
            ],
        )
        product = {
            "canvas_feature": "Холст на подрамнике",
            "canvas_feature_verified": True,
            "stretch_feature": "Галерейная натяжка",
            "stretch_feature_verified": True,
            "print_feature": "Цифровая печать",
            "print_feature_verified": True,
            "mounting_feature": "Крепление в комплекте",
            "mounting_feature_verified": True,
        }
        slide = self.slides["01"]
        for width, height in ((320, 427), (375, 500), (430, 573)):
            with self.subTest(width=width):
                image = np.full((height, width, 3), 224, dtype=np.uint8)
                result, qa = apply_mobile_feature_overlay(
                    image,
                    slide,
                    product,
                    self.project,
                    preview_watermark=True,
                )
                self.assertEqual(qa["status"], "PASS")
                self.assertEqual(len(qa["rects"]), 4)
                self.assertEqual(len(qa["text_boxes"]), 4)
                self.assertGreaterEqual(
                    qa["minimum_watermark_clearance_px"],
                    round(6 * width / 320),
                )
                for rect, text_box in zip(qa["rects"], qa["text_boxes"]):
                    self.assertLessEqual(rect[3], qa["watermark_band_top"])
                    self.assertGreaterEqual(text_box[0], rect[0])
                    self.assertGreaterEqual(text_box[1], rect[1])
                    self.assertLessEqual(text_box[2], rect[2])
                    self.assertLessEqual(text_box[3], rect[3])
                self.assertFalse(np.array_equal(result, image))

    def test_mobile_hero_uses_source_before_desktop_feature_labels(self) -> None:
        source = _function_source("process_artwork")
        capture = source.index("mobile_feature_source = result.copy()")
        desktop_feature_draw = source.index(
            "result = apply_hero_feature_overlays", capture
        )
        self.assertLess(capture, desktop_feature_draw)
        self.assertIn(
            "create_mobile_exports(mobile_semantic_base",
            source,
        )


if __name__ == "__main__":
    unittest.main()
