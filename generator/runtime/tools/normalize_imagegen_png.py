from __future__ import annotations

import argparse
import hashlib
import io
import struct
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
TARGET_SIZE = (1086, 1448)
ALLOWED_SOURCE_SIZES = frozenset(
    {
        (1085, 1449),
        (1085, 1450),
        (1086, 1449),
        (1086, 1450),
    }
)
REQUIRED_CABX_MARKERS = (
    b"OpenAI",
    b"trainedAlgorithmicMedia",
    b"c2pa.created",
)


class NormalizationError(ValueError):
    pass


@dataclass(frozen=True)
class PngChunk:
    chunk_type: bytes
    body: bytes
    raw: bytes


def _parse_png(data: bytes) -> tuple[PngChunk, ...]:
    if type(data) is not bytes or not data.startswith(PNG_SIGNATURE):
        raise NormalizationError("NIP001_INVALID_PNG")
    chunks: list[PngChunk] = []
    offset = len(PNG_SIGNATURE)
    while offset < len(data):
        if offset + 12 > len(data):
            raise NormalizationError("NIP001_INVALID_PNG")
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        body_start = offset + 8
        body_end = body_start + length
        end = body_end + 4
        if end > len(data):
            raise NormalizationError("NIP001_INVALID_PNG")
        chunk_type = data[offset + 4 : offset + 8]
        body = data[body_start:body_end]
        stored_crc = struct.unpack(">I", data[body_end:end])[0]
        expected_crc = zlib.crc32(chunk_type + body) & 0xFFFFFFFF
        if stored_crc != expected_crc:
            raise NormalizationError("NIP002_INVALID_CRC")
        chunks.append(PngChunk(chunk_type, body, data[offset:end]))
        offset = end
        if chunk_type == b"IEND":
            break
    if offset != len(data):
        raise NormalizationError("NIP001_INVALID_PNG")
    types = tuple(chunk.chunk_type for chunk in chunks)
    if (
        not chunks
        or types[0] != b"IHDR"
        or types[-1] != b"IEND"
        or types.count(b"IHDR") != 1
        or types.count(b"caBX") != 1
        or types.count(b"IEND") != 1
        or b"IDAT" not in types
        or any(value not in {b"IHDR", b"caBX", b"IDAT", b"IEND"} for value in types)
        or types.index(b"caBX") != 1
        or any(value != b"IDAT" for value in types[2:-1])
    ):
        raise NormalizationError("NIP003_UNEXPECTED_CHUNKS")
    return tuple(chunks)


def _decode_rgb(data: bytes) -> Image.Image:
    try:
        with Image.open(io.BytesIO(data)) as opened:
            opened.load()
            if opened.mode != "RGB" or opened.size not in ALLOWED_SOURCE_SIZES:
                raise NormalizationError("NIP004_UNEXPECTED_IMAGE")
            if opened.info.get("interlace") not in (None, 0):
                raise NormalizationError("NIP004_UNEXPECTED_IMAGE")
            return opened.copy()
    except NormalizationError:
        raise
    except Exception as exc:
        raise NormalizationError("NIP001_INVALID_PNG") from exc


def _insert_exact_cabx(encoded: bytes, cabx: PngChunk) -> bytes:
    chunks = _parse_png_without_shape_contract(encoded)
    if not chunks or chunks[0].chunk_type != b"IHDR":
        raise NormalizationError("NIP005_ENCODER_FAILURE")
    return PNG_SIGNATURE + chunks[0].raw + cabx.raw + b"".join(
        chunk.raw for chunk in chunks[1:]
    )


def _parse_png_without_shape_contract(data: bytes) -> tuple[PngChunk, ...]:
    if type(data) is not bytes or not data.startswith(PNG_SIGNATURE):
        raise NormalizationError("NIP005_ENCODER_FAILURE")
    chunks: list[PngChunk] = []
    offset = len(PNG_SIGNATURE)
    while offset < len(data):
        if offset + 12 > len(data):
            raise NormalizationError("NIP005_ENCODER_FAILURE")
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        end = offset + 12 + length
        if end > len(data):
            raise NormalizationError("NIP005_ENCODER_FAILURE")
        chunk_type = data[offset + 4 : offset + 8]
        body = data[offset + 8 : offset + 8 + length]
        stored_crc = struct.unpack(">I", data[offset + 8 + length : end])[0]
        if stored_crc != zlib.crc32(chunk_type + body) & 0xFFFFFFFF:
            raise NormalizationError("NIP005_ENCODER_FAILURE")
        chunks.append(PngChunk(chunk_type, body, data[offset:end]))
        offset = end
        if chunk_type == b"IEND":
            break
    if offset != len(data):
        raise NormalizationError("NIP005_ENCODER_FAILURE")
    return tuple(chunks)


def normalize_imagegen_png_bytes(source: bytes) -> bytes:
    source_chunks = _parse_png(source)
    cabx = next(chunk for chunk in source_chunks if chunk.chunk_type == b"caBX")
    if any(marker not in cabx.body for marker in REQUIRED_CABX_MARKERS):
        raise NormalizationError("NIP006_CABX_MARKERS_MISSING")

    source_image = _decode_rgb(source)
    source_width, _ = source_image.size
    normalized = Image.new("RGB", TARGET_SIZE)
    normalized.paste(source_image.crop((0, 0, source_width, TARGET_SIZE[1])), (0, 0))
    if source_width == TARGET_SIZE[0] - 1:
        last_column = source_image.crop(
            (source_width - 1, 0, source_width, TARGET_SIZE[1])
        )
        normalized.paste(last_column, (source_width, 0))

    encoded_buffer = io.BytesIO()
    normalized.save(encoded_buffer, format="PNG", optimize=False, compress_level=9)
    result = _insert_exact_cabx(encoded_buffer.getvalue(), cabx)
    _verify_result(source_image, source_chunks, result)
    return result


def _verify_result(
    source_image: Image.Image,
    source_chunks: tuple[PngChunk, ...],
    result: bytes,
) -> None:
    result_chunks = _parse_png(result)
    source_cabx = next(c.raw for c in source_chunks if c.chunk_type == b"caBX")
    result_cabx = next(c.raw for c in result_chunks if c.chunk_type == b"caBX")
    if source_cabx != result_cabx:
        raise NormalizationError("NIP007_CABX_CHANGED")
    try:
        with Image.open(io.BytesIO(result)) as opened:
            opened.load()
            if opened.mode != "RGB" or opened.size != TARGET_SIZE:
                raise NormalizationError("NIP008_RESULT_MISMATCH")
            result_image = opened.copy()
    except NormalizationError:
        raise
    except Exception as exc:
        raise NormalizationError("NIP008_RESULT_MISMATCH") from exc

    source_width, _ = source_image.size
    expected_source = source_image.crop((0, 0, source_width, TARGET_SIZE[1]))
    actual_source = result_image.crop((0, 0, source_width, TARGET_SIZE[1]))
    if expected_source.tobytes() != actual_source.tobytes():
        raise NormalizationError("NIP008_RESULT_MISMATCH")
    if source_width == TARGET_SIZE[0] - 1:
        source_last = source_image.crop(
            (source_width - 1, 0, source_width, TARGET_SIZE[1])
        )
        result_last = result_image.crop(
            (source_width, 0, source_width + 1, TARGET_SIZE[1])
        )
        if source_last.tobytes() != result_last.tobytes():
            raise NormalizationError("NIP008_RESULT_MISMATCH")


def normalize_file(source_path: Path, output_path: Path) -> tuple[int, str]:
    if output_path.exists():
        raise NormalizationError("NIP009_OUTPUT_EXISTS")
    try:
        source = source_path.read_bytes()
    except Exception as exc:
        raise NormalizationError("NIP010_SOURCE_READ_FAILED") from exc
    result = normalize_imagegen_png_bytes(source)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("xb") as stream:
            stream.write(result)
    except FileExistsError as exc:
        raise NormalizationError("NIP009_OUTPUT_EXISTS") from exc
    except Exception as exc:
        raise NormalizationError("NIP011_OUTPUT_WRITE_FAILED") from exc
    return len(result), hashlib.sha256(result).hexdigest()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Normalize an exact ImageGen PNG to 1086x1448 without resampling "
            "and retain its exact caBX chunk."
        )
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        size, digest = normalize_file(args.source, args.output)
    except NormalizationError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"PASS_NORMALIZED bytes={size} sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
