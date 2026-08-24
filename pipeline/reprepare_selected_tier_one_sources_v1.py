"""One-shot deterministic preparation for nine user-authorized tier-one sources."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import stat
import sys
import warnings

from PIL import Image, ImageOps


VERSION = "1.0"
STATUS = "PASS_LOCAL_SOURCE_REPREPARATION_NO_CARD_RENDER"
OUTPUT_ROOT_NAME = "HMOS_CONTROLLED_TIER1_R2_20260822"
BASE_STAGE_SHA256 = "8abd75e2f5ddf6c318220aa1518be88310cecb8a5c768927dd8fc94b27d47291"
MAX_SOURCE_BYTES = 64 * 1024 * 1024
MAX_IMAGE_PIXELS = 50_000_000

SHARED_MARKER = ".hmos-controlled-shared-artwork-source-root"
SHARED_MARKER_TEXT = "HMOS CONTROLLED SHARED ARTWORK SOURCE ONLY\n"
SIZE_MARKER = ".hmos-controlled-per-size-source-root"
SIZE_MARKER_TEXT = "HMOS CONTROLLED PER-SIZE SOURCES ONLY\n"

SIZES = ((28, 35), (35, 44), (44, 55), (55, 70), (80, 100), (100, 120))


@dataclass(frozen=True, slots=True)
class SourceSpec:
    artwork_id: str
    full_key: str
    group_profile_id: str
    relative_path: tuple[str, ...]
    sha256: str


SOURCES = (
    SourceSpec("518", "КИ|RECT|518", "GP-CEREMONIAL-FIGURE-01", ("КИ прямоуг. 1 - 1000", "КИ прямоуг. 1 - 1000", "518.jpeg"), "2f3ca0784830b198e5689296a61d5a2af48b9e2e8f11398bd183b98640cdeae1"),
    SourceSpec("525", "КИ|RECT|525", "GP-CEREMONIAL-FIGURE-01", ("КИ прямоуг. 1 - 1000", "КИ прямоуг. 1 - 1000", "525.jpeg"), "8c751a6858fe9c22084ee6fbdc8c10c97e0b8432c565833165739d8c4b92fb7e"),
    SourceSpec("2008", "КИ|RECT|2008", "GP-LIGHT-LARGE-FLORAL-01", ("КИ прямоуг. 2000 - 3000", "КИ прямоуг. 2000 - 3000", "2008.jpg"), "5565e9ad0259ac1f9cd28670686047862fe9b38043e5f7cade29def1285b674d"),
    SourceSpec("396", "КИ|RECT|396", "GP-LIGHT-LARGE-FLORAL-01", ("КИ прямоуг. 1 - 1000", "КИ прямоуг. 1 - 1000", "396.png"), "767ec6877465f7dafb59a669d56060ec99a133ac92047f1eb1478032be2ac6a8"),
    SourceSpec("598", "КИ|RECT|598", "GP-LIGHT-LARGE-FLORAL-01", ("КИ прямоуг. 1 - 1000", "КИ прямоуг. 1 - 1000", "598.jpeg"), "a6710bfb3cac7b2743a5c0d4c1488be7862693e9d1ebf66ceb962d6b29da028d"),
    SourceSpec("1048", "КИ|RECT|1048", "GP-URBAN-REFLECTIONS-01", ("КИ прямоуг. 1000 - 2000", "КИ прямоуг. 1000 - 2000", "1048.jpeg"), "2c65c6ba54a123e9fee181464b7c77cc288c50e0de6382145ad489e2dcce19a2"),
    SourceSpec("1042", "КИ|RECT|1042", "GP-URBAN-REFLECTIONS-01", ("КИ прямоуг. 1000 - 2000", "КИ прямоуг. 1000 - 2000", "1042.png"), "2a64858025f722a1d25ebc24fe381d9b665ffa5c8ff28c014878f32813b08061"),
    SourceSpec("1050", "КИ|RECT|1050", "GP-URBAN-REFLECTIONS-01", ("КИ прямоуг. 1000 - 2000", "КИ прямоуг. 1000 - 2000", "1050.png"), "b0d841ce57de65a92ad9217a8034acf404bfd4db1571150e405052a5463aef4d"),
    SourceSpec("1043", "КИ|RECT|1043", "GP-URBAN-REFLECTIONS-01", ("КИ прямоуг. 1000 - 2000", "КИ прямоуг. 1000 - 2000", "1043.png"), "b2a102d6c76537901f6a21b4ec683cd0ede8058eb765cb523ac3d4d1e3b1f001"),
)


class SourceRepreparationError(RuntimeError):
    pass


def _fail(code: str) -> SourceRepreparationError:
    return SourceRepreparationError(code)


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_reparse(path: Path, status: os.stat_result | None = None) -> bool:
    value = status if status is not None else os.lstat(path)
    attributes = getattr(value, "st_file_attributes", 0)
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(value.st_mode) or bool(attributes & flag)


def _stable_source(path: Path, expected_sha256: str) -> tuple[bytes, tuple[int, ...]]:
    try:
        before = os.lstat(path)
        if (
            not stat.S_ISREG(before.st_mode)
            or _is_reparse(path, before)
            or before.st_size <= 0
            or before.st_size > MAX_SOURCE_BYTES
        ):
            raise _fail("TSR002_SOURCE_UNSAFE")
        identity = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            content = stream.read(MAX_SOURCE_BYTES + 1)
        after = os.lstat(path)
    except SourceRepreparationError:
        raise
    except Exception:
        raise _fail("TSR001_SOURCE_UNAVAILABLE") from None
    if (
        len(content) != before.st_size
        or len(content) > MAX_SOURCE_BYTES
        or (opened.st_dev, opened.st_ino, opened.st_size) != identity[:3]
        or (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) != identity
        or _is_reparse(path, after)
        or _sha256(content) != expected_sha256
    ):
        raise _fail("TSR003_SOURCE_CHANGED_OR_MISMATCHED")
    return content, identity


def maximum_centered_crop_box(
    extent: tuple[int, int], ratio: tuple[int, int]
) -> tuple[int, int, int, int]:
    width, height = extent
    ratio_width, ratio_height = ratio
    if min(width, height, ratio_width, ratio_height) <= 0:
        raise _fail("TSR004_GEOMETRY_INVALID")
    divisor = __import__("math").gcd(ratio_width, ratio_height)
    unit_width = ratio_width // divisor
    unit_height = ratio_height // divisor
    scale = min(width // unit_width, height // unit_height)
    if scale <= 0:
        raise _fail("TSR004_GEOMETRY_INVALID")
    crop_width = unit_width * scale
    crop_height = unit_height * scale
    left = (width - crop_width) // 2
    top = (height - crop_height) // 2
    return left, top, left + crop_width, top + crop_height


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _write_new(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)


def _save_png_new(image: Image.Image, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        image.save(stream, format="PNG", optimize=False, compress_level=9)
    return _sha256_file(path)


def _decode_source(content: bytes) -> tuple[Image.Image, dict[str, object]]:
    try:
        Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(content)) as opened:
                source_format = opened.format
                source_mode = opened.mode
                source_extent = [opened.width, opened.height]
                orientation = opened.getexif().get(274)
                oriented = ImageOps.exif_transpose(opened)
                oriented.load()
                rgb = oriented.convert("RGB")
    except Exception:
        raise _fail("TSR005_DECODE_FAILED") from None
    if rgb.width * rgb.height > MAX_IMAGE_PIXELS:
        raise _fail("TSR005_DECODE_FAILED")
    return rgb, {
        "source_format": source_format,
        "source_mode": source_mode,
        "encoded_extent_px": source_extent,
        "exif_orientation": orientation,
        "orientation_normalized": orientation not in (None, 1),
        "prepared_extent_px": [rgb.width, rgb.height],
        "prepared_mode": rgb.mode,
    }


def _prepare_one(
    spec: SourceSpec,
    *,
    content: bytes,
    building_root: Path,
    final_root: Path,
) -> dict[str, object]:
    image, decoded = _decode_source(content)
    artwork_root = building_root / "artworks" / spec.artwork_id
    final_artwork_root = final_root / "artworks" / spec.artwork_id
    shared_root = artwork_root / "shared"
    per_size_root = artwork_root / "per-size"
    bindings_root = artwork_root / "bindings"
    _write_new(shared_root / SHARED_MARKER, SHARED_MARKER_TEXT.encode("utf-8"))
    _write_new(per_size_root / SIZE_MARKER, SIZE_MARKER_TEXT.encode("utf-8"))

    shared_box = maximum_centered_crop_box(image.size, (4, 5))
    shared_image = image.crop(shared_box)
    shared_name = f"{spec.artwork_id}_shared_master.png"
    shared_path = shared_root / shared_name
    shared_sha = _save_png_new(shared_image, shared_path)
    shared_record = {
        "height_px": shared_image.height,
        "relative_path": shared_name,
        "role": "SIZE_INDEPENDENT_SHARED_SLIDE_ARTWORK_CONTENT",
        "sha256": shared_sha,
        "width_px": shared_image.width,
    }
    shared_locator = {
        "artwork_id": spec.artwork_id,
        "format_code": "VERTICAL",
        "record": shared_record,
        "source_root": str(final_artwork_root / "shared"),
        "version": "1.0",
    }
    shared_locator_path = bindings_root / "shared_artwork_source_locator.local.json"
    _write_new(shared_locator_path, _json_bytes(shared_locator))

    size_records: list[dict[str, object]] = []
    preparation_sizes: list[dict[str, object]] = []
    for width_cm, height_cm in SIZES:
        crop_box = maximum_centered_crop_box(image.size, (width_cm, height_cm))
        prepared = image.crop(crop_box)
        name = f"{spec.artwork_id}_{width_cm}x{height_cm}.png"
        digest = _save_png_new(prepared, per_size_root / name)
        size_records.append(
            {
                "height_px": prepared.height,
                "relative_path": name,
                "role": "FULL_CONTINUOUS_SOURCE_FOR_EXACT_PHYSICAL_SIZE",
                "sha256": digest,
                "size_cm": [width_cm, height_cm],
                "width_px": prepared.width,
            }
        )
        preparation_sizes.append(
            {
                "crop_box": list(crop_box),
                "extent_px": [prepared.width, prepared.height],
                "sha256": digest,
                "size_cm": [width_cm, height_cm],
            }
        )
    size_locator = {
        "artwork_id": spec.artwork_id,
        "records": size_records,
        "source_root": str(final_artwork_root / "per-size"),
        "version": "1.0",
    }
    size_locator_path = bindings_root / "source_geometry_locator.local.json"
    _write_new(size_locator_path, _json_bytes(size_locator))

    preparation = {
        "artwork_id": spec.artwork_id,
        "decode_executed": True,
        "full_key": spec.full_key,
        "group_profile_id": spec.group_profile_id,
        "per_size": preparation_sizes,
        "preview_execution_allowed": False,
        "push_allowed": False,
        "release_allowed": False,
        "render_execution_allowed": False,
        "shared_crop_box": list(shared_box),
        "shared_extent_px": [shared_image.width, shared_image.height],
        "shared_sha256": shared_sha,
        "source_content_reviewed": True,
        "source_provenance_approved": False,
        "source_relative_path": "/".join(spec.relative_path),
        "source_sha256": spec.sha256,
        "source_unchanged": True,
        "status": "PASS_LOCAL_SOURCE_REPREPARATION",
        "transform_executed": True,
        "version": VERSION,
        "wb_action_allowed": False,
        **decoded,
    }
    preparation_path = bindings_root / "source_preparation.local.json"
    _write_new(preparation_path, _json_bytes(preparation))
    return {
        **preparation,
        "shared_locator_sha256": _sha256_file(shared_locator_path),
        "size_locator_sha256": _sha256_file(size_locator_path),
        "source_preparation_sha256": _sha256_file(preparation_path),
    }


def _new_stage(
    *,
    base_stage_path: Path,
    building_root: Path,
    final_root: Path,
) -> tuple[str, str]:
    content = base_stage_path.read_bytes()
    if _sha256(content) != BASE_STAGE_SHA256:
        raise _fail("TSR006_BASE_STAGE_INVALID")
    try:
        stage = json.loads(content.decode("utf-8-sig"))
    except Exception:
        raise _fail("TSR006_BASE_STAGE_INVALID") from None
    selected = {spec.artwork_id for spec in SOURCES}
    entries = stage.get("entries")
    if type(entries) is not list or len(entries) != 15:
        raise _fail("TSR006_BASE_STAGE_INVALID")
    replaced = 0
    for entry in entries:
        if type(entry) is not dict or type(entry.get("artwork_id")) is not str:
            raise _fail("TSR006_BASE_STAGE_INVALID")
        artwork_id = entry["artwork_id"]
        if artwork_id in selected:
            final_bindings = final_root / "artworks" / artwork_id / "bindings"
            entry["shared_locator"] = str(final_bindings / "shared_artwork_source_locator.local.json")
            entry["per_size_locator"] = str(final_bindings / "source_geometry_locator.local.json")
            replaced += 1
    if replaced != 9:
        raise _fail("TSR006_BASE_STAGE_INVALID")
    stage_path = building_root / "stage15.local.json"
    _write_new(stage_path, _json_bytes(stage))
    return str(stage_path), _sha256_file(stage_path)


def run(*, photobank_root: Path, output_root: Path, base_stage_path: Path) -> dict[str, object]:
    try:
        bank = photobank_root.resolve(strict=True)
        base_stage = base_stage_path.resolve(strict=True)
        parent = output_root.parent.resolve(strict=True)
    except Exception:
        raise _fail("TSR007_ARGUMENT_INVALID") from None
    final_root = parent / output_root.name
    building_root = parent / f".{output_root.name}.building"
    if (
        bank.name != "фото банк"
        or parent != bank.parent
        or final_root.name != OUTPUT_ROOT_NAME
        or final_root.exists()
        or building_root.exists()
        or base_stage.name != "stage15.local.json"
        or _sha256_file(base_stage) != BASE_STAGE_SHA256
    ):
        raise _fail("TSR007_ARGUMENT_INVALID")

    snapshots: dict[str, tuple[Path, bytes, tuple[int, ...]]] = {}
    for spec in SOURCES:
        source_path = bank.joinpath(*spec.relative_path)
        try:
            resolved = source_path.resolve(strict=True)
            resolved.relative_to(bank)
        except Exception:
            raise _fail("TSR001_SOURCE_UNAVAILABLE") from None
        content, identity = _stable_source(resolved, spec.sha256)
        snapshots[spec.artwork_id] = (resolved, content, identity)

    building_root.mkdir()
    records: list[dict[str, object]] = []
    for spec in SOURCES:
        _path, content, _identity = snapshots[spec.artwork_id]
        records.append(
            _prepare_one(
                spec,
                content=content,
                building_root=building_root,
                final_root=final_root,
            )
        )
    _stage_path, stage_sha = _new_stage(
        base_stage_path=base_stage,
        building_root=building_root,
        final_root=final_root,
    )
    for spec in SOURCES:
        path, _content, identity = snapshots[spec.artwork_id]
        current, current_identity = _stable_source(path, spec.sha256)
        if current_identity != identity or _sha256(current) != spec.sha256:
            raise _fail("TSR003_SOURCE_CHANGED_OR_MISMATCHED")
    receipt = {
        "schema": "hmos.tier-one-nine-source-repreparation-local.v1",
        "status": STATUS,
        "version": VERSION,
        "date": "2026-08-22",
        "record_count": 9,
        "records": records,
        "stage_manifest_sha256": stage_sha,
        "scope": {
            "source_pixels_read": True,
            "decode_executed": True,
            "transform_executed": True,
            "source_files_modified": False,
            "source_files_deleted": False,
            "existing_controlled_roots_modified": False,
            "card_render_executed": False,
            "preview_executed": False,
            "fast_workers_executed": False,
            "wb_action_executed": False,
            "release_executed": False,
            "publication_executed": False,
            "push_executed": False,
        },
    }
    _write_new(building_root / "source_repreparation_receipt.local.json", _json_bytes(receipt))
    building_root.rename(final_root)
    result = {
        "status": STATUS,
        "record_count": 9,
        "shared_master_count": 9,
        "per_size_record_count": 54,
        "stage_manifest_sha256": stage_sha,
        "source_files_modified": False,
        "card_render_executed": False,
        "preview_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "push_executed": False,
    }
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--photobank-root", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--base-stage-index", required=True)
    args = parser.parse_args(argv)
    try:
        result = run(
            photobank_root=Path(args.photobank_root),
            output_root=Path(args.output_root),
            base_stage_path=Path(args.base_stage_index),
        )
    except SourceRepreparationError as error:
        print(json.dumps({"status": "BLOCKED", "code": str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
