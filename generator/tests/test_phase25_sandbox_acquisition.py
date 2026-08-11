from __future__ import annotations

from pathlib import Path
import stat
import sys
import unittest


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERATOR_ROOT / "runtime"))

from phase25_sandbox import acquisition, errors  # noqa: E402


def _file(
    name: str,
    *,
    compressed: int = 1,
    uncompressed: int = 1,
    external_attributes: int = stat.S_IFREG << 16,
    encrypted: bool = False,
) -> acquisition.ZipMemberMetadata:
    return acquisition.ZipMemberMetadata(
        name=name,
        compressed_size=compressed,
        uncompressed_size=uncompressed,
        external_attributes=external_attributes,
        is_directory=False,
        encrypted=encrypted,
    )


def _directory(name: str) -> acquisition.ZipMemberMetadata:
    return acquisition.ZipMemberMetadata(
        name=name,
        compressed_size=0,
        uncompressed_size=0,
        external_attributes=stat.S_IFDIR << 16,
        is_directory=True,
        encrypted=False,
    )


class AcquisitionTests(unittest.TestCase):
    def assert_rejected(self, *members: acquisition.ZipMemberMetadata) -> None:
        with self.assertRaises(errors.Phase25SandboxError):
            acquisition.validate_zip_members(tuple(members))

    def test_valid_directories_in_either_order_and_zero_byte_regular(self) -> None:
        zero = _file("pkg/empty.bin", compressed=0, uncompressed=0)
        for members in (
            (_directory("pkg/"), zero),
            (zero, _directory("pkg/")),
        ):
            with self.subTest(order=tuple(member.name for member in members)):
                self.assertEqual(acquisition.validate_zip_members(members), members)

    def test_traversal_absolute_unc_drive_ads_and_separator_aliases_reject(self) -> None:
        unsafe = (
            ".",
            "../escape",
            "a/../escape",
            "/absolute",
            "//server/share",
            "C:/drive",
            "a\\backslash",
            "name:stream",
            "a//duplicate-separator",
            "./relative",
            "nul\x00suffix",
        )
        for name in unsafe:
            with self.subTest(name=repr(name)):
                self.assert_rejected(_file(name))
        self.assert_rejected(_directory("./"))

    def test_reserved_and_trailing_dot_space_components_reject(self) -> None:
        for name in (
            "CON",
            "aux.txt",
            "dir/COM1.log",
            "dir/LPT9",
            "trailing.",
            "trailing ",
            "dir/name./child",
        ):
            with self.subTest(name=name):
                self.assert_rejected(_file(name))

    def test_encrypted_symlink_special_and_dos_reparse_modes_reject(self) -> None:
        cases = (
            _file("encrypted.bin", encrypted=True),
            _file("link", external_attributes=stat.S_IFLNK << 16),
            _file("socket", external_attributes=stat.S_IFSOCK << 16),
            _file(
                "reparse.bin",
                external_attributes=(stat.S_IFREG << 16)
                | acquisition.DOS_FILE_ATTRIBUTE_REPARSE_POINT,
            ),
            acquisition.ZipMemberMetadata(
                name="claimed-dir/",
                compressed_size=0,
                uncompressed_size=0,
                external_attributes=stat.S_IFREG << 16,
                is_directory=True,
                encrypted=False,
            ),
        )
        for member in cases:
            with self.subTest(name=member.name):
                self.assert_rejected(member)

    def test_duplicate_casefold_and_file_directory_aliases_reject_both_orders(self) -> None:
        cases = (
            (_file("same.bin"), _file("same.bin")),
            (_file("Case.bin"), _file("case.BIN")),
            (_directory("node/"), _file("node")),
            (_file("node"), _directory("node/")),
            (_file("parent"), _file("parent/child")),
            (_file("parent/child"), _file("parent")),
        )
        for members in cases:
            with self.subTest(order=tuple(member.name for member in members)):
                self.assert_rejected(*members)

    def test_member_total_ratio_and_count_limits_reject(self) -> None:
        self.assert_rejected(
            _file(
                "too-large.bin",
                compressed=acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES + 1,
                uncompressed=acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES + 1,
            )
        )
        self.assert_rejected(
            _file(
                "ratio.bin",
                compressed=1,
                uncompressed=acquisition.MAX_COMPRESSION_RATIO + 1,
            )
        )
        total_members = tuple(
            _file(
                f"total-{index}.bin",
                compressed=size,
                uncompressed=size,
            )
            for index, size in enumerate(
                (
                    acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES,
                    acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES,
                    acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES,
                    acquisition.MAX_MEMBER_UNCOMPRESSED_BYTES,
                    1,
                )
            )
        )
        self.assert_rejected(*total_members)
        self.assert_rejected()
        too_many = tuple(
            _file(f"member-{index}.bin")
            for index in range(acquisition.MAX_ARCHIVE_MEMBERS + 1)
        )
        self.assert_rejected(*too_many)

    def test_exact_official_pin_count_and_operational_build_are_locked(self) -> None:
        self.assertEqual(acquisition.validate_acquisition_pins(), 3)
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            acquisition.download_or_build()
        self.assertEqual(caught.exception.code, errors.PREPARATION_ONLY)

    def test_raw_zip_and_post_extract_gates_are_explicit_operational_blockers(self) -> None:
        self.assertEqual(
            acquisition.LOCKED_OPERATIONAL_ACQUISITION_REQUIREMENTS,
            (
                "EXACT_COMPRESSION_METHOD_AND_GENERAL_PURPOSE_FLAG_ALLOWLIST",
                "RAW_CENTRAL_FILENAME_STRICT_UTF8_NO_NUL_NORMALIZATION",
                "CENTRAL_AND_LOCAL_HEADER_NAME_METHOD_FLAG_SIZE_EQUALITY",
                "NONOVERLAPPING_MEMBER_DATA_RANGES_AND_EXACT_CRC_STREAM_LENGTH",
                "POST_EXTRACTION_NO_ADS_REPARSE_OR_REPARSE_ANCESTRY",
                "POST_EXTRACTION_LINK_COUNT_ONE_AND_UNIQUE_FILE_IDENTITIES",
                "PINNED_PER_ARCHIVE_MEMBER_COUNT_TOTAL_SIZE_AND_TREE_PLAN",
            ),
        )


if __name__ == "__main__":
    unittest.main()
