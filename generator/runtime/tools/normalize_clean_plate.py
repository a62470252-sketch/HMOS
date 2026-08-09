from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image
from stabilization_lock import block_tool_execution


def main() -> None:
    block_tool_execution()
    parser = argparse.ArgumentParser(
        description="Normalize a generated clean plate to an existing template's working canvas."
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--reference", required=True, type=Path)
    args = parser.parse_args()

    with Image.open(args.reference) as reference:
        target_size = reference.size
    with Image.open(args.source) as image:
        normalized = image.convert("RGB").resize(target_size, Image.Resampling.LANCZOS)
    args.target.parent.mkdir(parents=True, exist_ok=True)
    normalized.save(args.target, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
