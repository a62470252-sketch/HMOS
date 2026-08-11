"""Deterministic archive-safety contract; download/extraction remain locked.

The future operational builder must start only from the three exact HTTPS,
filename, size, and SHA-256 pins in `trusted_pins`, reject redirects, validate
every ZIP member with this policy, and write only into a newly created derived
LocalAppData root. This module performs no network or filesystem operation.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
import re
import stat

from . import errors
from . import trusted_pins


MAX_ARCHIVE_MEMBERS = 20_000
MAX_MEMBER_UNCOMPRESSED_BYTES = 512 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 2 * 1024 * 1024 * 1024
MAX_COMPRESSION_RATIO = 250
DOS_FILE_ATTRIBUTE_REPARSE_POINT = 0x0400
FIXED_PTH_BYTES = b"python313.zip\n.\nLib\\site-packages\n"
FIXED_PTH_PATH = "python313._pth"

# These gates require raw ZIP records and post-extraction Win32 handle queries,
# which the metadata-only preparation validator cannot perform. The future
# operational acquisition backend must implement every item before unlock.
LOCKED_OPERATIONAL_ACQUISITION_REQUIREMENTS = (
    "EXACT_COMPRESSION_METHOD_AND_GENERAL_PURPOSE_FLAG_ALLOWLIST",
    "RAW_CENTRAL_FILENAME_STRICT_UTF8_NO_NUL_NORMALIZATION",
    "CENTRAL_AND_LOCAL_HEADER_NAME_METHOD_FLAG_SIZE_EQUALITY",
    "NONOVERLAPPING_MEMBER_DATA_RANGES_AND_EXACT_CRC_STREAM_LENGTH",
    "POST_EXTRACTION_NO_ADS_REPARSE_OR_REPARSE_ANCESTRY",
    "POST_EXTRACTION_LINK_COUNT_ONE_AND_UNIQUE_FILE_IDENTITIES",
    "PINNED_PER_ARCHIVE_MEMBER_COUNT_TOTAL_SIZE_AND_TREE_PLAN",
)

_COMPONENT = re.compile(r"[A-Za-z0-9_.+-]+\Z")
_RESERVED = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{number}" for number in range(1, 10)}
    | {f"LPT{number}" for number in range(1, 10)}
)


@dataclass(frozen=True, slots=True)
class ZipMemberMetadata:
    name: str
    compressed_size: int
    uncompressed_size: int
    external_attributes: int
    is_directory: bool
    encrypted: bool


@dataclass(frozen=True, slots=True)
class AcquisitionOperation:
    sequence: int
    code: str


def acquisition_operation_plan() -> tuple[AcquisitionOperation, ...]:
    return tuple(
        AcquisitionOperation(index, code)
        for index, code in enumerate(
            (
                "DERIVE_KNOWN_FOLDER_NEW_ABSENT_ROOTS",
                "FETCH_EXACT_HTTPS_URL_NO_REDIRECT",
                "VERIFY_ARCHIVE_SIZE_AND_SHA256_BEFORE_PARSE",
                "VALIDATE_RAW_CENTRAL_AND_LOCAL_HEADERS_WITH_EXACT_LIMITS",
                "REJECT_UNSAFE_OR_ALIASING_MEMBERS",
                "WRITE_EACH_REGULAR_MEMBER_WITH_EXCLUSIVE_NOFOLLOW_OPEN",
                "PRESERVE_ALL_DIST_INFO_AND_LICENSE_FILES",
                "WRITE_FIXED_PTH_AND_REVIEWED_WORKER_BYTES",
                "GENERATE_DETERMINISTIC_SPDX_AND_FULL_TREE_RECORDS",
                "WRITE_EXTERNAL_MANIFEST_OUTSIDE_BUNDLE",
                "REOPEN_REHASH_AND_COMPARE_COMPLETE_TREE",
                "LEAVE_ACQUISITION_DISABLED_PENDING_SEPARATE_REVIEW",
            ),
            start=1,
        )
    )


def _validate_component(value: str) -> None:
    stem = value.split(".", 1)[0].upper()
    if (
        not value
        or not _COMPONENT.fullmatch(value)
        or value.endswith((".", " "))
        or stem in _RESERVED
        or ":" in value
    ):
        errors.fail(errors.PATH_INVALID)


def validate_zip_members(
    members: object,
) -> tuple[ZipMemberMetadata, ...]:
    """Validate metadata only; callers must stream/exact-open every member."""

    if type(members) is not tuple or not 1 <= len(members) <= MAX_ARCHIVE_MEMBERS:
        errors.fail(errors.MANIFEST_INVALID)
    result: list[ZipMemberMetadata] = []
    entries: dict[tuple[str, ...], bool] = {}
    total = 0
    for member in members:
        if type(member) is not ZipMemberMetadata or type(member.name) is not str:
            errors.fail(errors.MANIFEST_INVALID)
        name = member.name
        if (
            not name
            or "\\" in name
            or "\x00" in name
            or name.startswith(("/", "//"))
            or re.match(r"[A-Za-z]:", name)
        ):
            errors.fail(errors.PATH_INVALID)
        canonical = name[:-1] if member.is_directory and name.endswith("/") else name
        path = PurePosixPath(canonical)
        if (
            not canonical
            or not path.parts
            or path.is_absolute()
            or str(path) != canonical
            or any(part in {"", ".", ".."} for part in path.parts)
        ):
            errors.fail(errors.PATH_INVALID)
        for part in path.parts:
            _validate_component(part)
        if (
            type(member.compressed_size) is not int
            or type(member.uncompressed_size) is not int
            or member.compressed_size < 0
            or member.uncompressed_size < 0
            or member.uncompressed_size > MAX_MEMBER_UNCOMPRESSED_BYTES
            or type(member.external_attributes) is not int
            or type(member.is_directory) is not bool
            or type(member.encrypted) is not bool
            or member.encrypted
        ):
            errors.fail(errors.MANIFEST_INVALID)
        if member.uncompressed_size and (
            member.compressed_size == 0
            or member.uncompressed_size
            > member.compressed_size * MAX_COMPRESSION_RATIO
        ):
            errors.fail(errors.MANIFEST_INVALID)
        unix_mode = (member.external_attributes >> 16) & 0xFFFF
        dos_attributes = member.external_attributes & 0xFFFF
        file_type = stat.S_IFMT(unix_mode)
        if (
            file_type not in {0, stat.S_IFREG, stat.S_IFDIR}
            or dos_attributes & DOS_FILE_ATTRIBUTE_REPARSE_POINT
        ):
            errors.fail(errors.PATH_INVALID)
        if (
            member.is_directory
            and (not name.endswith("/") or file_type not in {0, stat.S_IFDIR})
        ) or (
            not member.is_directory
            and (name.endswith("/") or file_type == stat.S_IFDIR)
        ):
            errors.fail(errors.MANIFEST_INVALID)
        key = tuple(part.casefold() for part in path.parts)
        if key in entries:
            errors.fail(errors.PATH_INVALID)
        for length in range(1, len(key)):
            parent = key[:length]
            if parent in entries and entries[parent] is False:
                errors.fail(errors.PATH_INVALID)
        entries[key] = member.is_directory
        total += member.uncompressed_size
        if total > MAX_TOTAL_UNCOMPRESSED_BYTES:
            errors.fail(errors.MANIFEST_INVALID)
        result.append(member)
    # A file cannot also be an implicit parent of another file, regardless of
    # central-directory order.
    file_keys = {key for key, is_directory in entries.items() if not is_directory}
    for key in entries:
        if any(key[:length] in file_keys for length in range(1, len(key))):
            errors.fail(errors.PATH_INVALID)
    return tuple(result)


def validate_acquisition_pins() -> int:
    """Return aggregate count only; exact URLs are validated in trusted_pins."""

    pins = trusted_pins.reviewed_pin_set()
    return len(pins.archives)


def download_or_build(*_args: object, **_kwargs: object) -> "None":
    """Network, archive extraction, and bundle writes are out of this phase."""

    errors.fail(errors.PREPARATION_ONLY)
