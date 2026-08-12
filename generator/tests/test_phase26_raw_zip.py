from __future__ import annotations

import io
import struct
import unittest
import zipfile

from generator.runtime.phase26_sandbox import errors
from generator.runtime.phase26_sandbox import raw_zip


def fixed_zip(*, compression: int = zipfile.ZIP_STORED) -> bytes:
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", compression=compression) as archive:
        first = zipfile.ZipInfo("alpha.txt")
        first.flag_bits |= raw_zip.UTF8_FLAG
        first.compress_type = compression
        archive.writestr(first, b"alpha")
        second = zipfile.ZipInfo("nested/beta.bin")
        second.flag_bits |= raw_zip.UTF8_FLAG
        second.compress_type = compression
        archive.writestr(second, b"beta")
    data = bytearray(target.getvalue())
    # ASCII names let zipfile omit UTF-8; Phase 26 permits flags 0 and 0x800.
    return bytes(data)


class RawZipTests(unittest.TestCase):
    def test_dot_root_alias_rejected(self):
        for name in (".", "./"):
            with self.subTest(name=name):
                target = io.BytesIO()
                with zipfile.ZipFile(target, "w") as archive:
                    archive.writestr(name, b"")
                with self.assertRaisesRegex(errors.Phase26PreparationError, errors.ZIP_INVALID):
                    raw_zip.observe_raw_zip(target.getvalue())

    def test_observes_complete_synthetic_zip_only(self):
        result = raw_zip.observe_raw_zip(fixed_zip())
        self.assertEqual(result.member_count, 2)
        self.assertEqual(result.total_uncompressed_bytes, 9)
        self.assertEqual(result.exact_expected_topology_sha256, "<UNSET_PENDING_PHASE27_OBSERVATION_AND_REVIEW>")
        self.assertFalse(result.accepted)

    def test_observes_deflated_synthetic_zip_with_streamed_crc(self):
        result = raw_zip.observe_raw_zip(fixed_zip(compression=zipfile.ZIP_DEFLATED))
        self.assertEqual(result.member_count, 2)
        self.assertEqual(result.total_uncompressed_bytes, 9)
        self.assertFalse(result.accepted)

    def test_crc_change_rejected(self):
        data = bytearray(fixed_zip())
        observed = raw_zip.observe_raw_zip(bytes(data))
        data[observed.members[0].data_start] ^= 1
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.ZIP_INVALID):
            raw_zip.observe_raw_zip(bytes(data))

    def test_local_central_name_mismatch_rejected(self):
        data = bytearray(fixed_zip())
        observed = raw_zip.observe_raw_zip(bytes(data))
        first = observed.members[0]
        local_name_offset = first.data_start - len(first.name.encode("utf-8"))
        data[local_name_offset] ^= 1
        with self.assertRaises(errors.Phase26PreparationError):
            raw_zip.observe_raw_zip(bytes(data))

    def test_trailing_bytes_rejected(self):
        with self.assertRaises(errors.Phase26PreparationError):
            raw_zip.observe_raw_zip(fixed_zip() + b"x")

    def test_truncated_rejected(self):
        data = fixed_zip()
        with self.assertRaises(errors.Phase26PreparationError):
            raw_zip.observe_raw_zip(data[:-1])

    def test_duplicate_casefold_path_rejected(self):
        target = io.BytesIO()
        with zipfile.ZipFile(target, "w") as archive:
            archive.writestr("A.txt", b"a")
            archive.writestr("a.txt", b"b")
        with self.assertRaises(errors.Phase26PreparationError):
            raw_zip.observe_raw_zip(target.getvalue())

    def test_file_parent_alias_rejected(self):
        target = io.BytesIO()
        with zipfile.ZipFile(target, "w") as archive:
            archive.writestr("parent", b"file")
            archive.writestr("parent/child", b"child")
        with self.assertRaises(errors.Phase26PreparationError):
            raw_zip.observe_raw_zip(target.getvalue())

    def test_operational_extraction_and_build_fixed_fail(self):
        for function in (raw_zip.extract_archive, raw_zip.build_bundle):
            with self.assertRaisesRegex(errors.Phase26PreparationError, errors.PREPARATION_ONLY):
                function(object(), callback=lambda: self.fail("must not run"))


if __name__ == "__main__":
    unittest.main()
