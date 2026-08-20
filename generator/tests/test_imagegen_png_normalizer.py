from __future__ import annotations

import io
import hashlib
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

from PIL import Image


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PREPARATION_MANIFEST = (
    RUNTIME / "layered_templates" / "geometry-neutral-ai-r1-preparation.json"
)
sys.path.insert(0, str(RUNTIME / "tools"))

import normalize_imagegen_png as normalizer  # noqa: E402


def chunk(chunk_type: bytes, body: bytes) -> bytes:
    return (
        struct.pack(">I", len(body))
        + chunk_type
        + body
        + struct.pack(">I", zlib.crc32(chunk_type + body) & 0xFFFFFFFF)
    )


def fixture(width: int, height: int) -> tuple[bytes, Image.Image, bytes]:
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    for y in range(height):
        for x in range(width):
            pixels[x, y] = (x % 251, y % 241, (x + y) % 239)
    encoded = io.BytesIO()
    image.save(encoded, format="PNG", optimize=False, compress_level=1)
    data = encoded.getvalue()
    ihdr_end = 8 + 12 + 13
    cabx = chunk(
        b"caBX",
        b"OpenAI\x00trainedAlgorithmicMedia\x00c2pa.created\x00synthetic",
    )
    return data[:ihdr_end] + cabx + data[ihdr_end:], image, cabx


class ImagegenPngNormalizerTests(unittest.TestCase):
    def test_prepared_assets_match_closed_unpinned_manifest(self) -> None:
        manifest = json.loads(PREPARATION_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            set(manifest),
            {
                "schema",
                "status",
                "target",
                "artifacts",
                "geometry_certified",
                "content_qa_approved",
                "visual_qa_approved",
                "render_execution_allowed",
                "release_execution_allowed",
            },
        )
        self.assertEqual(manifest["status"], "PREPARED_UNPINNED_NO_RENDER")
        self.assertEqual(manifest["target"]["resampling"], False)
        self.assertEqual(manifest["target"]["cabx_retained_byte_exact"], True)
        self.assertEqual(
            {
                "geometry_certified": manifest["geometry_certified"],
                "content_qa_approved": manifest["content_qa_approved"],
                "visual_qa_approved": manifest["visual_qa_approved"],
                "render_execution_allowed": manifest["render_execution_allowed"],
                "release_execution_allowed": manifest["release_execution_allowed"],
            },
            {
                "geometry_certified": False,
                "content_qa_approved": False,
                "visual_qa_approved": False,
                "render_execution_allowed": False,
                "release_execution_allowed": False,
            },
        )
        self.assertEqual(
            [item["slide_id"] for item in manifest["artifacts"]],
            ["01", "02", "03", "04"],
        )
        for item in manifest["artifacts"]:
            with self.subTest(slide_id=item["slide_id"]):
                path = RUNTIME / "layered_templates" / item["output"]
                data = path.read_bytes()
                self.assertEqual(len(data), item["output_bytes"])
                self.assertEqual(
                    hashlib.sha256(data).hexdigest(), item["output_sha256"]
                )
                chunks = normalizer._parse_png(data)
                cabx = next(chunk for chunk in chunks if chunk.chunk_type == b"caBX")
                self.assertEqual(len(cabx.body), item["source_cabx_bytes"])
                for marker in normalizer.REQUIRED_CABX_MARKERS:
                    self.assertIn(marker, cabx.body)
                with Image.open(io.BytesIO(data)) as opened:
                    opened.load()
                    self.assertEqual(opened.mode, "RGB")
                    self.assertEqual(opened.size, normalizer.TARGET_SIZE)

    def test_normalizes_all_allowed_extents_without_resampling(self) -> None:
        for width, height in sorted(normalizer.ALLOWED_SOURCE_SIZES):
            with self.subTest(width=width, height=height):
                source, source_image, cabx = fixture(width, height)
                result = normalizer.normalize_imagegen_png_bytes(source)
                self.assertIn(cabx, result)
                with Image.open(io.BytesIO(result)) as normalized:
                    normalized.load()
                    self.assertEqual(normalized.mode, "RGB")
                    self.assertEqual(normalized.size, normalizer.TARGET_SIZE)
                    self.assertEqual(
                        normalized.crop((0, 0, width, 1448)).tobytes(),
                        source_image.crop((0, 0, width, 1448)).tobytes(),
                    )
                    if width == 1085:
                        self.assertEqual(
                            normalized.crop((1085, 0, 1086, 1448)).tobytes(),
                            source_image.crop((1084, 0, 1085, 1448)).tobytes(),
                        )

    def test_result_is_deterministic(self) -> None:
        source, _, _ = fixture(1085, 1449)
        self.assertEqual(
            normalizer.normalize_imagegen_png_bytes(source),
            normalizer.normalize_imagegen_png_bytes(source),
        )

    def test_rejects_unexpected_extent_mode_chunks_crc_and_markers(self) -> None:
        source, _, _ = fixture(1086, 1449)
        with self.assertRaisesRegex(normalizer.NormalizationError, "NIP004"):
            wrong, _, _ = fixture(1084, 1449)
            normalizer.normalize_imagegen_png_bytes(wrong)

        rgba = Image.new("RGBA", (1086, 1449), (1, 2, 3, 4))
        encoded = io.BytesIO()
        rgba.save(encoded, format="PNG")
        data = encoded.getvalue()
        ihdr_end = 8 + 12 + 13
        cabx = chunk(
            b"caBX", b"OpenAI trainedAlgorithmicMedia c2pa.created"
        )
        with self.assertRaisesRegex(normalizer.NormalizationError, "NIP004"):
            normalizer.normalize_imagegen_png_bytes(
                data[:ihdr_end] + cabx + data[ihdr_end:]
            )

        with self.assertRaisesRegex(normalizer.NormalizationError, "NIP003"):
            normalizer.normalize_imagegen_png_bytes(
                source[:-12] + chunk(b"tEXt", b"unexpected") + source[-12:]
            )

        corrupted = bytearray(source)
        corrupted[-5] ^= 1
        with self.assertRaisesRegex(normalizer.NormalizationError, "NIP002"):
            normalizer.normalize_imagegen_png_bytes(bytes(corrupted))

        parsed = normalizer._parse_png(source)
        repaired = normalizer.PNG_SIGNATURE + b"".join(
            chunk(b"caBX", item.body.replace(b"OpenAI", b"Closed", 1))
            if item.chunk_type == b"caBX"
            else item.raw
            for item in parsed
        )
        with self.assertRaisesRegex(normalizer.NormalizationError, "NIP006"):
            normalizer.normalize_imagegen_png_bytes(repaired)

    def test_file_boundary_refuses_overwrite(self) -> None:
        source, _, _ = fixture(1086, 1449)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "source.png"
            output_path = root / "output.png"
            source_path.write_bytes(source)
            size, digest = normalizer.normalize_file(source_path, output_path)
            self.assertEqual(size, output_path.stat().st_size)
            self.assertEqual(len(digest), 64)
            with self.assertRaisesRegex(normalizer.NormalizationError, "NIP009"):
                normalizer.normalize_file(source_path, output_path)


if __name__ == "__main__":
    unittest.main()
