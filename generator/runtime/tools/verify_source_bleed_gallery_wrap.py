from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import hero  # noqa: E402
import project_generator  # noqa: E402
from stabilization_lock import block_tool_execution  # noqa: E402


CONTROL_CASES = {
    "6": "square",
    "1622": "horizontal",
    "1084": "vertical",
    "368": "vertical",
}
CONTROL_SLIDES = (
    "01_Hero.jpg",
    "02_Atmosphere.jpg",
    "04_Palette.jpg",
    "09_Gift.jpg",
    "10_Closing.jpg",
)


def source_path(stem: str) -> Path:
    matches = sorted(path for path in (ROOT / "input").iterdir() if path.is_file() and path.stem == stem)
    if len(matches) != 1:
        raise AssertionError(f"Expected one input for {stem}, found {len(matches)}")
    return matches[0]


def hero_config(format_key: str) -> dict:
    cfg = hero.load_config()
    if format_key == "vertical":
        return cfg
    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
    slide = next(item for item in project["slides"] if str(item.get("id")).zfill(2) == "01")
    cfg.update(slide["format_variants"][format_key]["visual_config"])
    return cfg


def bleed_bounds(width: int, height: int, fraction: float) -> tuple[int, int, int, int]:
    max_x = width - 1
    max_y = height - 1
    x0 = max(2, min(width // 4, int(round(max_x * fraction))))
    x1 = min(width - 3, max(x0 + 2, int(round(max_x * (1.0 - fraction)))))
    y0 = max(2, min(height // 4, int(round(max_y * fraction))))
    y1 = min(height - 3, max(y0 + 2, int(round(max_y * (1.0 - fraction)))))
    return x0, y0, x1, y1


def verify_case(stem: str, format_key: str) -> dict:
    art_path = source_path(stem)
    artwork = hero.load_rgb(art_path)
    cfg = hero_config(format_key)
    if cfg.get("wrap_mode") != "source_bleed_gallery_wrap":
        raise AssertionError(f"Unexpected wrap mode: {cfg.get('wrap_mode')}")

    fraction = float(np.clip(float(cfg.get("wrap_bleed_fraction", 0.028)), 0.002, 0.12))
    x0, y0, x1, y1 = bleed_bounds(artwork.shape[1], artwork.shape[0], fraction)
    central_source = artwork[y0 : y1 + 1, x0 : x1 + 1]

    atlas, fold_x, fold_y, _ = hero.prepare_shared_texture(art_path, cfg)
    front_width = int(cfg["working_front_width_px"])
    source_ratio = artwork.shape[1] / artwork.shape[0]
    front_height = max(1, int(round(front_width / source_ratio)))
    interpolation = cv2.INTER_AREA if front_width < artwork.shape[1] else cv2.INTER_CUBIC
    expected_front = cv2.resize(central_source, (front_width, front_height), interpolation=interpolation)
    actual_front = atlas[fold_y : fold_y + front_height, fold_x : fold_x + front_width]
    if actual_front.shape != expected_front.shape or not np.array_equal(actual_front, expected_front):
        raise AssertionError(f"Hero front is not the exact central source region for {stem}")

    dummy_placement = {
        "wrap_mode": "source_bleed_gallery_wrap",
        "wrap_bleed_fraction": fraction,
        "right_side_quad": [[0, 0], [1, 0], [1, 1], [0, 1]],
        "top_side_quad": [[0, 0], [1, 0], [1, 1], [0, 1]],
        "bottom_side_quad": [[0, 0], [1, 0], [1, 1], [0, 1]],
    }
    project_atlas, uv = project_generator.prepare_gallery_wrap_texture(artwork, dummy_placement)
    if project_atlas.shape != artwork.shape or not np.array_equal(project_atlas, artwork):
        raise AssertionError(f"Project atlas modified the supplied source for {stem}")
    if tuple(uv["front_bounds"]) != (x0, y0, x1, y1):
        raise AssertionError(f"Project front bounds differ from the bleed allocation for {stem}")
    if not np.array_equal(uv["front_source"], np.array(
        [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], dtype=np.float32
    )):
        raise AssertionError(f"Project front UV is not the central source region for {stem}")
    if float(uv["right_source"][0, 0]) != float(x1):
        raise AssertionError(f"Right return does not begin at the shared fold for {stem}")

    output_dir = ROOT / "project_output_preview" / stem
    output_checks = []
    for filename in CONTROL_SLIDES:
        path = output_dir / filename
        with Image.open(path) as image:
            output_checks.append(
                {
                    "file": filename,
                    "size": list(image.size),
                    "format": image.format,
                    "valid": image.size == (1200, 1600) and image.format == "JPEG",
                }
            )
    if not all(item["valid"] for item in output_checks):
        raise AssertionError(f"Invalid card output for {stem}")

    return {
        "artwork": art_path.name,
        "format": format_key,
        "bleed_fraction": round(fraction, 4),
        "hero_front_exact_central_source": True,
        "project_uv_uses_source_once": True,
        "source_atlas_unchanged": True,
        "cards_1200x1600_jpeg": True,
        "slide_count": len(output_checks),
    }


def main() -> None:
    block_tool_execution()
    results = [verify_case(stem, format_key) for stem, format_key in CONTROL_CASES.items()]
    print(json.dumps({"status": "PASS", "cases": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
