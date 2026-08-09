from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from stabilization_lock import block_tool_execution


CROPS = (
    ("Horizontal / 01 Hero", "Horizontal/01_Hero.jpg", (0.06, 0.26, 0.73, 0.69)),
    ("Square / 01 Hero", "Square/01_Hero.jpg", (0.06, 0.21, 0.75, 0.70)),
    ("Vertical / 01 Hero", "Vertical/01_Hero.jpg", (0.03, 0.01, 0.76, 0.79)),
    ("Horizontal / 04 Palette", "Horizontal/04_Palette.jpg", (0.07, 0.58, 0.72, 0.97)),
    ("Square / 04 Palette", "Square/04_Palette.jpg", (0.08, 0.52, 0.70, 0.96)),
    ("Vertical / 04 Palette", "Vertical/04_Palette.jpg", (0.08, 0.36, 0.70, 0.97)),
)


def fitted_crop(path: Path, box: tuple[float, float, float, float], size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as source:
        image = source.convert("RGB")
    width, height = image.size
    x0, y0, x1, y1 = box
    crop = image.crop(
        (
            int(round(x0 * width)),
            int(round(y0 * height)),
            int(round(x1 * width)),
            int(round(y1 * height)),
        )
    )
    crop.thumbnail(size, Image.Resampling.LANCZOS)
    tile = Image.new("RGB", size, (244, 241, 235))
    tile.paste(crop, ((size[0] - crop.width) // 2, (size[1] - crop.height) // 2))
    return tile


def main() -> None:
    block_tool_execution()
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    tile_size = (700, 700)
    label_height = 42
    gutter = 12
    sheet = Image.new(
        "RGB",
        (tile_size[0] * 3 + gutter * 4, (tile_size[1] + label_height) * 2 + gutter * 3),
        (28, 28, 28),
    )
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=22)
    for index, (label, relative_path, crop_box) in enumerate(CROPS):
        row, column = divmod(index, 3)
        x = gutter + column * (tile_size[0] + gutter)
        y = gutter + row * (tile_size[1] + label_height + gutter)
        tile = fitted_crop(args.root / relative_path, crop_box, tile_size)
        sheet.paste(tile, (x, y + label_height))
        draw.text((x + 8, y + 8), label, fill=(245, 245, 245), font=font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
