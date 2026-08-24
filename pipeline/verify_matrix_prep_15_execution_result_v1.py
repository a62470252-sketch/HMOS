from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_ROOT = (
    ROOT / "generator" / "runtime" / ".runtime" / "controlled-stage-15-all-v1"
)
OUTPUT_ROOT = RUNTIME_ROOT / "project_output_preview"
RECEIPT = RUNTIME_ROOT / "CONTROLLED_STAGE_15_RECEIPT.json"
MARKER = RUNTIME_ROOT / "authorization_state.json"
EXPECTED_RECEIPT_SHA256 = (
    "65f7f63fb949a684206c8aaec2490660f019220ac7b0db0d2c2d2f36732e17fc"
)
EXPECTED_ARTWORKS = (
    "518", "510", "525", "512", "966", "1101", "2008", "1136",
    "396", "598", "1048", "1042", "1047", "1050", "1043",
)
EXPECTED_OUTPUT_IDS = (
    "01", "02", "03", "04", "05",
    "06-28x35", "06-35x44", "06-44x55", "06-55x70",
    "06-80x100", "06-100x120", "07", "08", "09", "10", "11",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if type(value) is not dict:
        raise ValueError("JSON root is not an object")
    return value


def verify() -> dict[str, object]:
    if sha256_file(RECEIPT) != EXPECTED_RECEIPT_SHA256:
        raise ValueError("Stage 15 receipt changed")
    receipt = load_json(RECEIPT)
    marker = load_json(MARKER)
    if (
        receipt.get("schema")
        != "hmos.generator.controlled-stage-15-receipt.v1"
        or receipt.get("status") != "CONTROLLED_STAGE_15_COMPLETE"
        or receipt.get("stage") != "MATRIX_PREP_15"
        or receipt.get("artwork_ids") != list(EXPECTED_ARTWORKS)
        or receipt.get("selected_output_ids") != list(EXPECTED_OUTPUT_IDS)
        or receipt.get("media_master_output_count") != 240
        or receipt.get("common_slide_output_count") != 150
        or receipt.get("exact_size_slide06_output_count") != 90
        or receipt.get("point_of_use_source_reverified") is not True
        or receipt.get("source_pixels_decoded") is not True
        or receipt.get("controlled_render_executed") is not True
        or receipt.get("watermarked_media_master_required") is not True
        or receipt.get("fast_workers_used") is not False
        or receipt.get("desktop_jpg_output_count") != 0
        or receipt.get("mobile_output_count") != 0
        or receipt.get("contact_sheet_output_count") != 0
        or receipt.get("batch_report_output_count") != 0
        or receipt.get("cache_output_count") != 0
        or receipt.get("wb_actions") != 0
        or receipt.get("release_actions") != 0
        or receipt.get("publication_actions") != 0
        or receipt.get("network_upload_actions") != 0
        or receipt.get("push_actions") != 0
        or receipt.get("registry_mutations") != 0
        or receipt.get("product_data_mutations") != 0
        or receipt.get("source_file_mutations") != 0
        or receipt.get("manual_visual_qa_status")
        != "REQUIRED_SEPARATE_REVIEW"
        or marker.get("status") != "COMPLETED_CONTROLLED_STAGE_15"
        or marker.get("receipt_sha256") != EXPECTED_RECEIPT_SHA256
    ):
        raise ValueError("Stage 15 receipt or marker contract is invalid")
    records = receipt.get("outputs")
    if type(records) is not list or len(records) != 240:
        raise ValueError("Stage 15 receipt output records are invalid")
    actual_artworks = sorted(path.name for path in OUTPUT_ROOT.iterdir())
    if actual_artworks != sorted(EXPECTED_ARTWORKS):
        raise ValueError("Stage 15 Artwork output scope changed")
    record_map: dict[tuple[str, str], dict[str, object]] = {}
    aggregate = hashlib.sha256()
    total_bytes = 0
    for record in records:
        if type(record) is not dict:
            raise ValueError("Stage 15 output record is invalid")
        artwork_id = record.get("artwork_id")
        output_id = record.get("output_id")
        filename = record.get("filename")
        if (
            type(artwork_id) is not str
            or artwork_id not in EXPECTED_ARTWORKS
            or type(output_id) is not str
            or output_id not in EXPECTED_OUTPUT_IDS
            or type(filename) is not str
            or not filename.startswith(output_id + "_")
            or not filename.endswith(".png")
            or (artwork_id, output_id) in record_map
        ):
            raise ValueError("Stage 15 output identity is invalid")
        record_map[(artwork_id, output_id)] = record
    expected_pairs = {
        (artwork_id, output_id)
        for artwork_id in EXPECTED_ARTWORKS
        for output_id in EXPECTED_OUTPUT_IDS
    }
    if set(record_map) != expected_pairs:
        raise ValueError("Stage 15 output matrix is incomplete")
    for artwork_id in EXPECTED_ARTWORKS:
        art_root = OUTPUT_ROOT / artwork_id
        masters = art_root / "masters"
        if sorted(path.name for path in art_root.iterdir()) != ["masters"]:
            raise ValueError("Stage 15 Artwork output contains extra artifacts")
        actual_files = sorted(path for path in masters.iterdir() if path.is_file())
        if len(actual_files) != 16 or any(path.suffix.lower() != ".png" for path in actual_files):
            raise ValueError("Stage 15 Media Master file scope is invalid")
        for output_id in EXPECTED_OUTPUT_IDS:
            record = record_map[(artwork_id, output_id)]
            path = masters / str(record["filename"])
            if path not in actual_files:
                raise ValueError("Stage 15 receipt points outside exact files")
            digest = sha256_file(path)
            byte_count = path.stat().st_size
            if (
                digest != record.get("sha256")
                or byte_count != record.get("byte_count")
                or record.get("width_px") != 1200
                or record.get("height_px") != 1600
                or record.get("colour_mode") != "RGB"
                or record.get("format") != "PNG"
                or record.get("preview_watermark_present") is not True
            ):
                raise ValueError("Stage 15 output receipt does not match bytes")
            with Image.open(path) as image:
                image.load()
                if image.format != "PNG" or image.mode != "RGB" or image.size != (1200, 1600):
                    raise ValueError("Stage 15 PNG technical contract failed")
            aggregate.update(
                (
                    f"{artwork_id}|{output_id}|{path.name}|{digest}|{byte_count}\n"
                ).encode("utf-8")
            )
            total_bytes += byte_count
    return {
        "status": "PASS_INDEPENDENT_240_FILE_TECHNICAL_VERIFICATION",
        "artwork_count": 15,
        "media_master_count": 240,
        "verified_png_count": 240,
        "total_media_master_bytes": total_bytes,
        "output_manifest_digest": aggregate.hexdigest(),
        "receipt_sha256": EXPECTED_RECEIPT_SHA256,
        "manual_visual_qa_status": "REQUIRED_SEPARATE_REVIEW",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=True, sort_keys=True, separators=(",", ":")))
