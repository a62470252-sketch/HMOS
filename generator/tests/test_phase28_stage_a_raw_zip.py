from __future__ import annotations

import io
import struct
import sys
import unittest
import zipfile

sys.path.insert(0, str(__file__).rsplit("\\generator\\tests\\", 1)[0])

from generator.runtime.phase28_stage_a import errors, raw_zip


def ordinary_info(name: str, compression: int, *, extra: bytes = b"") -> zipfile.ZipInfo:
    item = zipfile.ZipInfo(name)
    item.compress_type = compression
    item.create_system = 3
    item.external_attr = ((0o40755 if name.endswith("/") else 0o100644) << 16) | (0x10 if name.endswith("/") else 0)
    item.extra = extra
    return item


def fixed_zip(*, compression: int = zipfile.ZIP_STORED, extra: bytes = b"") -> bytes:
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w", compression=compression) as archive:
        archive.writestr(ordinary_info("secret-name.txt", compression, extra=extra), b"alpha")
        archive.writestr(ordinary_info("nested/beta.bin", compression), b"beta")
    return target.getvalue()


def named_zip(*names: str) -> bytes:
    target = io.BytesIO()
    with zipfile.ZipFile(target, "w") as archive:
        for name in names:
            archive.writestr(ordinary_info(name, zipfile.ZIP_STORED), b"" if name.endswith("/") else b"x")
    return target.getvalue()


def offsets(data: bytes) -> tuple[int, int]:
    local = data.find(struct.pack("<I", raw_zip.LOCAL_SIGNATURE))
    central = data.find(struct.pack("<I", raw_zip.CENTRAL_SIGNATURE))
    if local < 0 or central < 0:
        raise AssertionError("bad fixture")
    return local, central


class RawZipTests(unittest.TestCase):
    def assert_invalid(self, data: object) -> None:
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.ZIP_INVALID) as raised:
            raw_zip.observe_raw_zip(data)
        self.assertNotIn("secret-name", str(raised.exception))
        self.assertNotIn("secret-name", repr(raised.exception))

    def test_observes_stored_deflated_and_ordinary_directory(self):
        for method in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            result = raw_zip.observe_raw_zip(fixed_zip(compression=method))
            self.assertEqual(result.member_count, 2)
            self.assertEqual(result.total_uncompressed_bytes, 9)
            self.assertEqual(repr(result), "ObservedZipTopology(status='REDACTED_AGGREGATE_ONLY')")
            self.assertEqual(repr(result.members[0]), "ObservedZipMember(status='REDACTED_AGGREGATE_ONLY')")
            self.assertNotIn("secret-name", repr(result))
        directory = raw_zip.observe_raw_zip(named_zip("folder/", "folder/file.txt"))
        self.assertTrue(directory.members[0].is_directory)

    def test_crc_trailing_truncated_and_nonbytes_rejected(self):
        data = bytearray(fixed_zip())
        member = raw_zip.observe_raw_zip(bytes(data)).members[0]
        data[member.data_start] ^= 1
        for value in (bytes(data), fixed_zip() + b"x", fixed_zip()[:-1], bytearray(fixed_zip())):
            self.assert_invalid(value)

    def test_duplicate_casefold_file_parent_and_unsafe_names_rejected(self):
        for names in (("A.txt", "a.txt"), ("parent", "parent/child")):
            self.assert_invalid(named_zip(*names))
        for name in (".", "./", "../x", "/x", "CON", "a/../b"):
            self.assert_invalid(named_zip(name))

    def test_version_45_and_local_central_version_mismatch_rejected(self):
        base = fixed_zip()
        local, central = offsets(base)
        both = bytearray(base)
        struct.pack_into("<H", both, local + 4, 45)
        struct.pack_into("<H", both, central + 6, 45)
        self.assert_invalid(bytes(both))
        mismatch = bytearray(base)
        struct.pack_into("<H", mismatch, local + 4, 21)
        self.assert_invalid(bytes(mismatch))

    def test_zip64_extra_and_non_zip64_extra_rejected(self):
        self.assert_invalid(fixed_zip(extra=struct.pack("<HHQ", 0x0001, 8, 5)))
        self.assert_invalid(fixed_zip(extra=struct.pack("<HH", 0xCAFE, 0)))

    def test_zip64_eocd_and_locator_signatures_rejected(self):
        for signature in (raw_zip.ZIP64_EOCD_SIGNATURE, raw_zip.ZIP64_LOCATOR_SIGNATURE):
            data = bytearray(fixed_zip())
            member = raw_zip.observe_raw_zip(bytes(data)).members[0]
            data[member.data_start : member.data_start + 4] = struct.pack("<I", signature)
            self.assert_invalid(bytes(data))

    def test_central_local_fields_and_time_date_mismatch_rejected(self):
        base = fixed_zip()
        local, _central = offsets(base)
        for delta, value in ((6, 8), (8, 8), (10, 1), (12, 1), (14, 1), (18, 1), (22, 1)):
            data = bytearray(base)
            width = 2 if delta in {6, 8, 10, 12} else 4
            struct.pack_into("<H" if width == 2 else "<I", data, local + delta, value)
            self.assert_invalid(bytes(data))

    def test_version_made_host_and_external_attributes_rejected(self):
        base = fixed_zip()
        _local, central = offsets(base)
        cases = (
            (None, 0o120777 << 16),
            (None, 0o060600 << 16),
            (None, (0o040755 << 16) | 0x10),
            ((99 << 8) | 20, None),
            ((3 << 8) | 9, None),
            ((3 << 8) | 45, None),
        )
        for version_made, external_attributes in cases:
            data = bytearray(base)
            if version_made is not None:
                struct.pack_into("<H", data, central + 4, version_made)
            if external_attributes is not None:
                struct.pack_into("<I", data, central + 38, external_attributes)
            self.assert_invalid(bytes(data))

    def test_ordinary_msdos_file_metadata_allowed(self):
        data = bytearray(fixed_zip())
        cursor = data.find(struct.pack("<I", raw_zip.CENTRAL_SIGNATURE))
        while cursor >= 0:
            struct.pack_into("<H", data, cursor + 4, 20)
            struct.pack_into("<I", data, cursor + 38, 0x20)
            cursor = data.find(struct.pack("<I", raw_zip.CENTRAL_SIGNATURE), cursor + 4)
        self.assertEqual(raw_zip.observe_raw_zip(bytes(data)).member_count, 2)

    def test_extraction_fixed_fail(self):
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.PREPARATION_ONLY):
            raw_zip.extract_archive(object(), callback=lambda: self.fail("called"))


if __name__ == "__main__":
    unittest.main()
