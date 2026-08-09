from __future__ import annotations

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import project_generator  # noqa: E402
from stabilization_lock import block_tool_execution  # noqa: E402


def synthetic_control() -> np.ndarray:
    y, x = np.mgrid[0:160, 0:120]
    return np.stack(
        (
            (x * 7 + y * 3) % 256,
            (x * 2 + y * 5) % 256,
            (x * 11 + y) % 256,
        ),
        axis=-1,
    ).astype(np.uint8)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emit(path: Path) -> None:
    block_tool_execution()
    project_generator.save_srgb_rgb(path, synthetic_control(), quality=95)
    print(file_sha256(path))


def verify_format(temp_root: Path, extension: str) -> dict:
    outputs = [temp_root / f"run_{index}.{extension}" for index in (1, 2)]
    hashes = []
    for path in outputs:
        completed = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--emit", str(path)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        hashes.append(completed.stdout.strip().splitlines()[-1])

    with Image.open(outputs[0]) as image:
        profile = image.info.get("icc_profile")
    if not profile:
        raise AssertionError(f"{extension}: embedded sRGB profile is missing")
    parsed_profile = ImageCms.ImageCmsProfile(io.BytesIO(profile))
    profile_name = ImageCms.getProfileName(parsed_profile).strip()
    if "srgb" not in profile_name.casefold():
        raise AssertionError(f"{extension}: embedded profile is not readable sRGB: {profile_name!r}")
    fixed_date = tuple(int.from_bytes(profile[offset : offset + 2], "big") for offset in range(24, 36, 2))
    if fixed_date != (2000, 1, 1, 0, 0, 0):
        raise AssertionError(f"{extension}: ICC creation date is not canonical: {fixed_date}")
    if hashes[0] != hashes[1]:
        raise AssertionError(f"{extension}: identical exports differ: {hashes}")
    return {
        "format": extension.upper(),
        "sha256": hashes[0],
        "byte_identical_across_processes": True,
        "embedded_srgb": True,
        "profile_name": profile_name,
        "icc_header_date": list(fixed_date),
    }


def main() -> None:
    block_tool_execution()
    parser = argparse.ArgumentParser()
    parser.add_argument("--emit", type=Path)
    args = parser.parse_args()
    if args.emit is not None:
        emit(args.emit)
        return

    with tempfile.TemporaryDirectory(prefix="holstory_deterministic_exports_") as temp_dir:
        temp_root = Path(temp_dir)
        results = [verify_format(temp_root, extension) for extension in ("jpg", "webp")]
    print(json.dumps({"status": "PASS", "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
