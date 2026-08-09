from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw
from stabilization_lock import block_tool_execution


def main() -> None:
    block_tool_execution()
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", nargs="+", type=Path)
    args = parser.parse_args()

    tile_width, tile_height = 300, 430
    columns = min(3, len(args.inputs))
    rows = (len(args.inputs) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * tile_width, rows * tile_height), (35, 35, 35))
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(args.inputs):
        with Image.open(path) as source:
            source = source.convert("RGB")
            source.thumbnail((tile_width, tile_height - 30), Image.Resampling.LANCZOS)
            x = (index % columns) * tile_width + (tile_width - source.width) // 2
            y = (index // columns) * tile_height + 24
            sheet.paste(source, (x, y))
        draw.text(((index % columns) * tile_width + 8, (index // columns) * tile_height + 5), path.stem, fill=(255, 255, 255))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
