"""Path-redacted provenance observation for the accepted 15 source files."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import zlib

import batch_preparation_stages
import data_authority


VERSION = "1.0"
STATUS = "SOURCE_PROVENANCE_OBSERVED_NO_APPROVAL"
RECEIPT_SCHEMA = "hmos.all-15-local-source-preparation-receipt.v1"
EXPECTED_RECEIPT_STATUS = "PASS_LOCAL_NO_RENDER"
SUPPORTED_SUFFIXES = frozenset({".jpg", ".jpeg", ".png"})
MAX_BANK_FILE_COUNT = 50_000
MAX_SOURCE_BYTES = 268_435_456
MAX_RECEIPT_BYTES = 1_048_576
OBSERVATION_SCHEMA = "hmos.all-15-source-provenance-observation.v1"
OBSERVATION_FILENAME = "all_15_source_provenance_observation_v1.json"

ARGUMENTS_INVALID = "SPP001_ARGUMENTS_INVALID"
SOURCE_BANK_INVALID = "SPP002_SOURCE_BANK_INVALID"
RECEIPT_INVALID = "SPP003_RECEIPT_INVALID"
SOURCE_SET_INVALID = "SPP004_SOURCE_SET_INVALID"
SOURCE_BYTES_INVALID = "SPP005_SOURCE_BYTES_INVALID"
UNEXPECTED_FAILURE = "SPP006_UNEXPECTED_FAILURE"


class SourceProvenancePreflightError(ValueError):
    """Fixed, value-free provenance observation failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SourceProvenancePreflightError(ARGUMENTS_INVALID)


def _error(code: str) -> SourceProvenancePreflightError:
    return SourceProvenancePreflightError(code)


def _valid_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _path_text(value: object, *, code: str) -> Path:
    if not isinstance(value, (str, os.PathLike)):
        raise _error(code)
    text = str(value)
    if (
        not text
        or text != text.strip()
        or any(ord(character) < 32 for character in text)
        or text.startswith(("\\\\", "//", "\\\\?\\", "\\\\.\\"))
    ):
        raise _error(code)
    path = Path(text)
    if not path.is_absolute():
        raise _error(code)
    try:
        return path.resolve(strict=True)
    except (OSError, RuntimeError):
        raise _error(code) from None


def _is_reparse_or_link(path: Path) -> bool:
    try:
        metadata = path.lstat()
    except OSError:
        return True
    attributes = getattr(metadata, "st_file_attributes", 0)
    return stat.S_ISLNK(metadata.st_mode) or bool(attributes & 0x400)


def _regular_local_file(path: Path, *, code: str) -> None:
    try:
        metadata = path.stat()
    except OSError:
        raise _error(code) from None
    if (
        not stat.S_ISREG(metadata.st_mode)
        or metadata.st_size <= 0
        or metadata.st_size > MAX_SOURCE_BYTES
        or _is_reparse_or_link(path)
    ):
        raise _error(code)


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _load_receipt(path: Path) -> tuple[dict[str, object], ...]:
    if path.name != "all_15_local_source_preparation_receipt_v1.json":
        raise _error(RECEIPT_INVALID)
    _regular_local_file(path, code=RECEIPT_INVALID)
    try:
        if path.stat().st_size > MAX_RECEIPT_BYTES:
            raise _error(RECEIPT_INVALID)
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=data_authority.unique_json_object,
        )
    except SourceProvenancePreflightError:
        raise
    except Exception:
        raise _error(RECEIPT_INVALID) from None
    expected_top = {
        "schema",
        "status",
        "date",
        "accepted_matrix_sha256",
        "local_source_preparation_user_authorized",
        "usage_rights_all_15_confirmed",
        "source_content_reviewed",
        "source_provenance_approved",
        "preview_execution_allowed",
        "wb_action_allowed",
        "release_allowed",
        "push_allowed",
        "local_combined_binding",
        "stages",
        "checks",
        "records",
    }
    if (
        type(value) is not dict
        or set(value) != expected_top
        or value.get("schema") != RECEIPT_SCHEMA
        or value.get("status") != EXPECTED_RECEIPT_STATUS
        or value.get("date") != "2026-08-21"
        or value.get("local_source_preparation_user_authorized") is not True
        or value.get("source_content_reviewed") is not True
        or value.get("usage_rights_all_15_confirmed") is not False
        or value.get("source_provenance_approved") is not False
        or value.get("preview_execution_allowed") is not False
        or value.get("wb_action_allowed") is not False
        or value.get("release_allowed") is not False
        or value.get("push_allowed") is not False
    ):
        raise _error(RECEIPT_INVALID)
    records = value.get("records")
    expected_ids = batch_preparation_stages.MATRIX_ARTWORK_IDS
    if type(records) is not list or len(records) != len(expected_ids):
        raise _error(RECEIPT_INVALID)
    result: list[dict[str, object]] = []
    for expected_id, record in zip(expected_ids, records, strict=True):
        if (
            type(record) is not dict
            or set(record)
            != {
                "artwork_id",
                "group_profile_id",
                "source_extent_px",
                "source_sha256",
                "shared_sha256",
                "shared_locator_sha256",
                "size_locator_sha256",
                "per_size_count",
            }
            or record.get("artwork_id") != expected_id
            or not _valid_sha256(record.get("source_sha256"))
            or record.get("per_size_count") != 6
        ):
            raise _error(RECEIPT_INVALID)
        result.append(record)
    return tuple(result)


def _png_observation(content: bytes) -> dict[str, object]:
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise _error(SOURCE_BYTES_INVALID)
    offset = 8
    chunks: list[tuple[bytes, bytes]] = []
    while offset < len(content):
        if offset + 12 > len(content):
            raise _error(SOURCE_BYTES_INVALID)
        length = struct.unpack(">I", content[offset : offset + 4])[0]
        kind = content[offset + 4 : offset + 8]
        end = offset + 12 + length
        if end > len(content):
            raise _error(SOURCE_BYTES_INVALID)
        payload = content[offset + 8 : offset + 8 + length]
        expected_crc = struct.unpack(">I", content[offset + 8 + length : end])[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != expected_crc:
            raise _error(SOURCE_BYTES_INVALID)
        chunks.append((kind, payload))
        offset = end
        if kind == b"IEND":
            break
    if (
        offset != len(content)
        or not chunks
        or chunks[0][0] != b"IHDR"
        or chunks[-1][0] != b"IEND"
        or len(chunks[0][1]) != 13
        or not any(kind == b"IDAT" for kind, _payload in chunks)
    ):
        raise _error(SOURCE_BYTES_INVALID)
    manifest_payload = b"".join(
        payload for kind, payload in chunks if kind in {b"caBX", b"c2pa"}
    )
    return {
        "source_container": "PNG",
        "embedded_manifest_container_count": sum(
            kind in {b"caBX", b"c2pa"} for kind, _payload in chunks
        ),
        "manifest_payload": manifest_payload,
    }


def _jpeg_observation(content: bytes) -> dict[str, object]:
    if len(content) < 4 or content[:2] != b"\xff\xd8" or content[-2:] != b"\xff\xd9":
        raise _error(SOURCE_BYTES_INVALID)
    offset = 2
    app11_payloads: list[bytes] = []
    while offset + 1 < len(content):
        if content[offset] != 0xFF:
            raise _error(SOURCE_BYTES_INVALID)
        while offset < len(content) and content[offset] == 0xFF:
            offset += 1
        if offset >= len(content):
            raise _error(SOURCE_BYTES_INVALID)
        marker = content[offset]
        offset += 1
        if marker in {0xD8, 0xD9}:
            if marker == 0xD9:
                break
            continue
        if marker == 0xDA:
            break
        if marker in {0x01, *range(0xD0, 0xD8)}:
            continue
        if offset + 2 > len(content):
            raise _error(SOURCE_BYTES_INVALID)
        segment_length = struct.unpack(">H", content[offset : offset + 2])[0]
        if segment_length < 2 or offset + segment_length > len(content):
            raise _error(SOURCE_BYTES_INVALID)
        payload = content[offset + 2 : offset + segment_length]
        if marker == 0xEB:
            app11_payloads.append(payload)
        offset += segment_length
    manifest_payload = b"".join(
        payload
        for payload in app11_payloads
        if b"jumb" in payload.lower() or b"c2pa" in payload.lower()
    )
    return {
        "source_container": "JPEG",
        "embedded_manifest_container_count": len(
            [
                payload
                for payload in app11_payloads
                if b"jumb" in payload.lower() or b"c2pa" in payload.lower()
            ]
        ),
        "manifest_payload": manifest_payload,
    }


def _observe_source(content: bytes, suffix: str) -> dict[str, object]:
    if not content or len(content) > MAX_SOURCE_BYTES:
        raise _error(SOURCE_BYTES_INVALID)
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        observed = _png_observation(content)
        extension_matches_container = suffix == ".png"
    elif content.startswith(b"\xff\xd8"):
        observed = _jpeg_observation(content)
        extension_matches_container = suffix in {".jpg", ".jpeg"}
    else:
        raise _error(SOURCE_BYTES_INVALID)
    manifest_payload = observed.pop("manifest_payload")
    searchable = manifest_payload.lower()
    return {
        **observed,
        "filename_extension_matches_container": extension_matches_container,
        "embedded_manifest_present": bool(manifest_payload),
        "openai_marker_present": b"openai" in searchable,
        "c2pa_created_marker_present": b"c2pa.created" in searchable,
        "trained_algorithmic_media_marker_present": (
            b"trainedalgorithmicmedia" in searchable
        ),
    }


def _candidate_pattern(artwork_id: str) -> re.Pattern[str]:
    return re.compile(rf"(^|[^0-9]){re.escape(artwork_id)}([^0-9]|$)")


def run_source_provenance_preflight(
    *,
    source_bank: str | Path,
    preparation_receipt: str | Path,
) -> dict[str, object]:
    bank = _path_text(source_bank, code=SOURCE_BANK_INVALID)
    receipt_path = _path_text(preparation_receipt, code=RECEIPT_INVALID)
    if not bank.is_dir() or _is_reparse_or_link(bank):
        raise _error(SOURCE_BANK_INVALID)
    records = _load_receipt(receipt_path)
    by_id = {str(record["artwork_id"]): record for record in records}
    patterns = {
        artwork_id: _candidate_pattern(artwork_id) for artwork_id in by_id
    }
    candidates: dict[str, list[Path]] = {artwork_id: [] for artwork_id in by_id}
    file_count = 0
    try:
        for path in bank.rglob("*"):
            if not path.is_file():
                continue
            file_count += 1
            if file_count > MAX_BANK_FILE_COUNT:
                raise _error(SOURCE_BANK_INVALID)
            suffix = path.suffix.casefold()
            if suffix not in SUPPORTED_SUFFIXES:
                continue
            for artwork_id, pattern in patterns.items():
                if pattern.search(path.stem):
                    candidates[artwork_id].append(path)
    except SourceProvenancePreflightError:
        raise
    except (OSError, RuntimeError):
        raise _error(SOURCE_BANK_INVALID) from None

    observations: list[dict[str, object]] = []
    for artwork_id in batch_preparation_stages.MATRIX_ARTWORK_IDS:
        expected = by_id[artwork_id]
        exact_matches: list[tuple[Path, bytes]] = []
        for path in candidates[artwork_id]:
            _regular_local_file(path, code=SOURCE_SET_INVALID)
            try:
                content = path.read_bytes()
            except OSError:
                raise _error(SOURCE_SET_INVALID) from None
            if _sha256(content) == expected["source_sha256"]:
                exact_matches.append((path, content))
        if not exact_matches:
            raise _error(SOURCE_SET_INVALID)
        first_path, first_content = exact_matches[0]
        if any(content != first_content for _path, content in exact_matches[1:]):
            raise _error(SOURCE_SET_INVALID)
        observed = _observe_source(first_content, first_path.suffix.casefold())
        if any(
            _observe_source(content, path.suffix.casefold()) != observed
            for path, content in exact_matches[1:]
        ):
            raise _error(SOURCE_SET_INVALID)
        observations.append(
            {
                "artwork_id": artwork_id,
                "source_sha256": expected["source_sha256"],
                "byte_count": len(first_content),
                "exact_local_copy_count": len(exact_matches),
                **observed,
            }
        )

    embedded_count = sum(
        item["embedded_manifest_present"] is True for item in observations
    )
    return {
        "version": VERSION,
        "status": STATUS,
        "artwork_count": len(observations),
        "exact_hash_match_count": len(observations),
        "embedded_manifest_artwork_count": embedded_count,
        "signature_validation_performed": False,
        "technical_provenance_observed": True,
        "source_provenance_approved": False,
        "source_content_reviewed": True,
        "composed_visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_allowed": False,
        "push_allowed": False,
        "records": observations,
    }


def validate_recorded_observation(
    result: object,
    *,
    observation_path: str | Path,
    preparation_receipt: str | Path,
) -> dict[str, object]:
    path = _path_text(observation_path, code=RECEIPT_INVALID)
    receipt_path = _path_text(preparation_receipt, code=RECEIPT_INVALID)
    if path.name != OBSERVATION_FILENAME:
        raise _error(RECEIPT_INVALID)
    _regular_local_file(path, code=RECEIPT_INVALID)
    _regular_local_file(receipt_path, code=RECEIPT_INVALID)
    try:
        observation = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=data_authority.unique_json_object,
        )
        receipt_sha256 = _sha256(receipt_path.read_bytes())
    except Exception:
        raise _error(RECEIPT_INVALID) from None
    expected_top = {
        "schema",
        "status",
        "date",
        "preparation_receipt_sha256",
        "artwork_count",
        "exact_hash_match_count",
        "embedded_manifest_artwork_count",
        "signature_validation_performed",
        "technical_provenance_observed",
        "source_provenance_approved",
        "source_content_reviewed",
        "composed_visual_qa_passed",
        "records",
        "decode_execution_allowed",
        "render_execution_allowed",
        "preview_execution_allowed",
        "wb_action_allowed",
        "release_allowed",
        "push_allowed",
    }
    if (
        type(result) is not dict
        or type(observation) is not dict
        or set(observation) != expected_top
        or observation.get("schema") != OBSERVATION_SCHEMA
        or observation.get("status") != result.get("status")
        or observation.get("date") != "2026-08-21"
        or observation.get("preparation_receipt_sha256") != receipt_sha256
    ):
        raise _error(RECEIPT_INVALID)
    for key in (
        "artwork_count",
        "exact_hash_match_count",
        "embedded_manifest_artwork_count",
        "signature_validation_performed",
        "technical_provenance_observed",
        "source_provenance_approved",
        "source_content_reviewed",
        "composed_visual_qa_passed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "preview_execution_allowed",
        "wb_action_allowed",
        "release_allowed",
        "push_allowed",
    ):
        if observation.get(key) != result.get(key):
            raise _error(RECEIPT_INVALID)
    actual_records = result.get("records")
    recorded_records = observation.get("records")
    record_keys = {
        "artwork_id",
        "source_sha256",
        "source_container",
        "byte_count",
        "exact_local_copy_count",
        "filename_extension_matches_container",
        "embedded_manifest_container_count",
        "embedded_manifest_present",
    }
    if (
        type(actual_records) is not list
        or type(recorded_records) is not list
        or len(actual_records) != 15
        or len(recorded_records) != 15
        or any(type(item) is not dict or set(item) != record_keys for item in recorded_records)
        or [
            {key: item[key] for key in record_keys}
            for item in actual_records
        ]
        != recorded_records
    ):
        raise _error(RECEIPT_INVALID)
    return observation


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description="Observe embedded provenance without decoding or rendering",
        allow_abbrev=False,
    )
    parser.add_argument("--source-bank", required=True, type=Path)
    parser.add_argument("--preparation-receipt", required=True, type=Path)
    parser.add_argument("--expected-observation", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        result = run_source_provenance_preflight(
            source_bank=args.source_bank,
            preparation_receipt=args.preparation_receipt,
        )
        if args.expected_observation is not None:
            validate_recorded_observation(
                result,
                observation_path=args.expected_observation,
                preparation_receipt=args.preparation_receipt,
            )
        print(
            json.dumps(
                result,
                ensure_ascii=True,
                sort_keys=True,
                separators=(",", ":"),
            )
        )
        return 0
    except SourceProvenancePreflightError as error:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": UNEXPECTED_FAILURE},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
