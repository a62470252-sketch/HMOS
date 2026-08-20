from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import struct
import zlib

import data_authority
import shared_artwork_source_authority as authority
import shared_artwork_source_locator as locator


ARTWORK_ID = "SYNTHETIC-SHARED-ARTWORK"
SIZES = (
    (10, 20),
    (20, 30),
    (30, 40),
    (35, 44),
    (40, 50),
    (50, 60),
)


def physical_plan(
    *,
    artwork_id: str = ARTWORK_ID,
) -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id=artwork_id,
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=SIZES,
        selected_size_cm=SIZES[0],
        release_execution_allowed=False,
    )


def valid_product(artwork_id: str = ARTWORK_ID) -> dict[str, object]:
    variants: list[dict[str, object]] = []
    for index, (width_cm, height_cm) in enumerate(SIZES, start=1):
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": "VERTICAL",
                "seller_article": f"SYNTHETIC-SELLER-{index}",
                "wb_article": None,
                "barcode": None,
                "verified": True,
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "release_allowed": False,
            }
        )
    selected = variants[0]
    return {
        "artwork_id": artwork_id,
        "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
        "binding_verified": True,
        "group_profile_id": "SYNTHETIC-PROFILE",
        "format": "VERTICAL",
        "artwork_format": "VERTICAL",
        "orientation": "Portrait",
        "release_execution_allowed": False,
        "size_variants": variants,
        "available_sizes": [item["size"] for item in variants],
        "selected_size": selected["size"],
        "seller_article": selected["seller_article"],
        "wb_article": None,
        "barcode": None,
    }


def valid_catalog(artwork_id: str = ARTWORK_ID) -> dict[str, object]:
    return {
        "default": {"available_sizes": [], "size_variants": []},
        "artworks": {artwork_id: valid_product(artwork_id)},
    }


def png_chunk(name: bytes, content: bytes) -> bytes:
    crc = zlib.crc32(name)
    crc = zlib.crc32(content, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(content)) + name + content + struct.pack(">I", crc)


def png_bytes(width: int = 17, height: int = 23, seed: int = 7) -> bytes:
    pixel = bytes((seed % 251, (seed * 3) % 251, (seed * 7) % 251, 255))
    rows = b"".join(b"\x00" + pixel * width for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(rows))
        + png_chunk(b"IEND", b"")
    )


def write_json(path: Path, value: object) -> None:
    path.write_bytes(
        json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")
    )


def build_fixture(
    root: Path,
    *,
    artwork_id: str = ARTWORK_ID,
    width: int = 17,
    height: int = 23,
    filename: str = "shared-artwork.png",
) -> tuple[Path, Path, Path, dict[str, object], bytes]:
    repository = Path(__file__).resolve().parents[2]
    sources = root / "controlled-shared-artwork"
    local_config = root / "local-config"
    sources.mkdir()
    local_config.mkdir()
    (sources / locator.CONTROLLED_ROOT_MARKER).write_bytes(
        locator.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8")
    )
    content = png_bytes(width, height)
    (sources / filename).write_bytes(content)
    payload: dict[str, object] = {
        "version": locator.LOCATOR_VERSION,
        "artwork_id": artwork_id,
        "format_code": "VERTICAL",
        "source_root": str(sources.resolve()),
        "record": {
            "relative_path": filename,
            "sha256": sha256(content).hexdigest(),
            "width_px": width,
            "height_px": height,
            "role": authority.SOURCE_ROLE,
        },
    }
    locator_path = local_config / locator.LOCAL_LOCATOR_FILENAME
    write_json(locator_path, payload)
    return repository, sources, locator_path, payload, content


def tree_fingerprint(root: Path) -> dict[str, tuple[int, int, str]]:
    return {
        str(path.relative_to(root)): (
            path.stat().st_size,
            path.stat().st_mtime_ns,
            sha256(path.read_bytes()).hexdigest(),
        )
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }
