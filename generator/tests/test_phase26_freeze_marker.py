from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


DOMAIN = b"HMOS_PHASE26_PREPARATION_CONTENT_MARKER_V1"
SERIALIZATION = (
    "DOMAIN+NUL+LOWER_SHA256+NUL+DECIMAL_SIZE+NUL+"
    "UTF8_POSIX_PATH+LF_PER_ORDINAL_PATH"
)
PACKAGE_ROOT = Path(__file__).resolve().parents[2]


def serialize_content_marker_records(
    records: tuple[tuple[str, str, int], ...],
) -> bytes:
    if type(records) is not tuple or not records:
        raise ValueError("P26_MARKER_VECTOR_INVALID")
    if any(type(item) is not tuple or len(item) != 3 for item in records):
        raise ValueError("P26_MARKER_VECTOR_INVALID")
    if any(
        type(path) is not str
        or type(digest) is not str
        or type(size) is not int
        for path, digest, size in records
    ):
        raise ValueError("P26_MARKER_VECTOR_INVALID")
    paths = tuple(item[0] for item in records)
    if paths != tuple(sorted(paths)) or len(paths) != len(set(paths)):
        raise ValueError("P26_MARKER_VECTOR_INVALID")
    chunks: list[bytes] = []
    for path, digest, size in records:
        if (
            not path
            or "\\" in path
            or path.startswith("/")
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
            or size < 0
        ):
            raise ValueError("P26_MARKER_VECTOR_INVALID")
        chunks.append(
            DOMAIN
            + b"\0"
            + digest.encode("ascii")
            + b"\0"
            + str(size).encode("ascii")
            + b"\0"
            + path.encode("utf-8")
            + b"\n"
        )
    return b"".join(chunks)


class FreezeMarkerTests(unittest.TestCase):
    def test_domain_and_serialization_contract(self):
        self.assertEqual(DOMAIN, b"HMOS_PHASE26_PREPARATION_CONTENT_MARKER_V1")
        self.assertEqual(
            SERIALIZATION,
            "DOMAIN+NUL+LOWER_SHA256+NUL+DECIMAL_SIZE+NUL+UTF8_POSIX_PATH+LF_PER_ORDINAL_PATH",
        )

    def test_known_vector_recomputes_exactly(self):
        records = (
            ("a.txt", "0" * 64, 0),
            ("nested/b.txt", "f" * 64, 17),
        )
        serialized = serialize_content_marker_records(records)
        self.assertTrue(serialized.endswith(b"\n"))
        self.assertEqual(serialized.count(DOMAIN), 2)
        self.assertEqual(
            hashlib.sha256(serialized).hexdigest(),
            "5506e25e860040c6798974cf26ae96ffd6deca2ff64187aa5d62fdd6d6b71294",
        )

    def test_invalid_order_and_nonexact_size_rejected(self):
        with self.assertRaisesRegex(ValueError, "P26_MARKER_VECTOR_INVALID"):
            serialize_content_marker_records(
                (("z", "0" * 64, 0), ("a", "1" * 64, 1))
            )
        with self.assertRaisesRegex(ValueError, "P26_MARKER_VECTOR_INVALID"):
            serialize_content_marker_records((("a", "0" * 64, True),))

    def test_hostile_record_cannot_dispatch_subscript_callback(self):
        calls = []

        class HostileRecord:
            def __getitem__(self, _key):
                calls.append("called")
                return "a"

        with self.assertRaisesRegex(ValueError, "P26_MARKER_VECTOR_INVALID"):
            serialize_content_marker_records((HostileRecord(),))
        self.assertEqual(calls, [])

    def test_hostile_path_cannot_dispatch_comparison_callback(self):
        calls = []

        class HostilePath:
            def __lt__(self, _other):
                calls.append("called")
                return False

        with self.assertRaisesRegex(ValueError, "P26_MARKER_VECTOR_INVALID"):
            serialize_content_marker_records(((HostilePath(), "0" * 64, 0),))
        self.assertEqual(calls, [])

    def test_optional_isolated_metadata_recomputes_marker(self):
        manifest_path = PACKAGE_ROOT / "MANIFEST.sha256"
        freeze_path = PACKAGE_ROOT / "FREEZE.json"
        if not (manifest_path.is_file() and freeze_path.is_file()):
            return
        freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
        if freeze.get("schema") != "hmos.phase26.preparation-freeze.v3":
            return
        records: list[tuple[str, str, int]] = []
        for line in manifest_path.read_text(encoding="utf-8").splitlines():
            digest, size_text, path = line.split("  ", 2)
            records.append((path, digest, int(size_text)))
        serialized = serialize_content_marker_records(tuple(records))
        self.assertEqual(
            hashlib.sha256(serialized).hexdigest(),
            freeze["content_marker_sha256"],
        )
        self.assertEqual(freeze["content_marker_domain"], DOMAIN.decode("ascii"))
        self.assertEqual(freeze["content_marker_serialization"], SERIALIZATION)


if __name__ == "__main__":
    unittest.main()
