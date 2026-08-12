"""Pure bounded raw-ZIP observer; extraction and exact topologies stay locked."""

from __future__ import annotations

from dataclasses import dataclass
import binascii
import hashlib
from pathlib import PurePosixPath
import re
import struct
import zlib

from . import errors


EOCD_SIGNATURE = 0x06054B50
CENTRAL_SIGNATURE = 0x02014B50
LOCAL_SIGNATURE = 0x04034B50
EOCD = struct.Struct("<IHHHHIIH")
CENTRAL = struct.Struct("<IHHHHHHIIIHHHHHII")
LOCAL = struct.Struct("<IHHHHHIIIHH")

MAX_ARCHIVE_BYTES = 128 * 1024 * 1024
MAX_MEMBERS = 20_000
MAX_MEMBER_UNCOMPRESSED_BYTES = 512 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 2 * 1024 * 1024 * 1024
MAX_COMPRESSION_RATIO = 250
ALLOWED_METHODS = frozenset({0, 8})
UTF8_FLAG = 0x0800
ENCRYPTED_FLAG = 0x0001
ALLOWED_FLAGS = frozenset({0, UTF8_FLAG})

TOPOLOGY_STATUS = "OBSERVATION_CANDIDATE_EXACT_EXPECTED_TOPOLOGIES_UNSET"
EXACT_TOPOLOGY_ACCEPTED = False
EXTRACTION_ALLOWED = False

_COMPONENT = re.compile(r"[A-Za-z0-9_.+-]+\Z")
_RESERVED = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{number}" for number in range(1, 10)}
    | {f"LPT{number}" for number in range(1, 10)}
)


@dataclass(frozen=True, slots=True)
class ObservedZipMember:
    name: str
    is_directory: bool
    compression_method: int
    flags: int
    crc32: int
    compressed_size: int
    uncompressed_size: int
    data_start: int
    data_end: int


@dataclass(frozen=True, slots=True)
class ObservedZipTopology:
    members: tuple[ObservedZipMember, ...]
    member_count: int
    total_uncompressed_bytes: int
    topology_sha256: str
    exact_expected_topology_sha256: str
    accepted: bool


def _component(value: str) -> None:
    stem = value.split(".", 1)[0].upper()
    if (
        not value
        or not _COMPONENT.fullmatch(value)
        or value.endswith((".", " "))
        or stem in _RESERVED
    ):
        errors.fail(errors.ZIP_INVALID)


def _path(raw_name: bytes) -> tuple[str, bool]:
    if not raw_name or b"\x00" in raw_name or b"\\" in raw_name:
        errors.fail(errors.ZIP_INVALID)
    try:
        name = raw_name.decode("utf-8", errors="strict")
    except UnicodeError:
        errors.fail(errors.ZIP_INVALID)
    if name in {".", "./"}:
        errors.fail(errors.ZIP_INVALID)
    is_directory = name.endswith("/")
    if is_directory:
        name = name[:-1]
    path = PurePosixPath(name)
    if (
        not name
        or not path.parts
        or path.is_absolute()
        or str(path) != name
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        errors.fail(errors.ZIP_INVALID)
    for part in path.parts:
        _component(part)
    return name, is_directory


def _topology_digest(members: tuple[ObservedZipMember, ...]) -> str:
    digest = hashlib.sha256()
    for item in sorted(members, key=lambda member: member.name.casefold()):
        record = (
            item.name
            + "\x00"
            + ("directory" if item.is_directory else "file")
            + "\x00"
            + str(item.compression_method)
            + "\x00"
            + str(item.flags)
            + "\x00"
            + f"{item.crc32:08x}"
            + "\x00"
            + str(item.compressed_size)
            + "\x00"
            + str(item.uncompressed_size)
            + "\n"
        )
        digest.update(record.encode("utf-8"))
    return digest.hexdigest()


def _stream_crc_and_length(
    archive: bytes, *, data_start: int, data_end: int, method: int
) -> tuple[int, int]:
    """Bound transient output while checking the complete uncompressed stream."""

    view = memoryview(archive)
    checksum = 0
    produced = 0
    if method == 0:
        for offset in range(data_start, data_end, 64 * 1024):
            block = view[offset : min(offset + 64 * 1024, data_end)]
            checksum = binascii.crc32(block, checksum)
            produced += len(block)
        return checksum & 0xFFFFFFFF, produced
    decoder = zlib.decompressobj(-15)
    cursor = data_start
    try:
        while cursor < data_end:
            pending = bytes(view[cursor : min(cursor + 64 * 1024, data_end)])
            cursor += len(pending)
            while pending:
                output = decoder.decompress(pending, 1024 * 1024)
                checksum = binascii.crc32(output, checksum)
                produced += len(output)
                if produced > MAX_MEMBER_UNCOMPRESSED_BYTES:
                    errors.fail(errors.ZIP_INVALID)
                pending = decoder.unconsumed_tail
        while True:
            output = decoder.flush(1024 * 1024)
            if not output:
                break
            checksum = binascii.crc32(output, checksum)
            produced += len(output)
            if produced > MAX_MEMBER_UNCOMPRESSED_BYTES:
                errors.fail(errors.ZIP_INVALID)
    except errors.Phase26PreparationError:
        raise
    except BaseException:
        errors.fail(errors.ZIP_INVALID)
    if decoder.unused_data or decoder.unconsumed_tail or not decoder.eof:
        errors.fail(errors.ZIP_INVALID)
    return checksum & 0xFFFFFFFF, produced


def observe_raw_zip(archive: object) -> ObservedZipTopology:
    """Observe complete non-ZIP64 local/central consistency and CRC in memory."""

    if type(archive) is not bytes or not EOCD.size <= len(archive) <= MAX_ARCHIVE_BYTES:
        errors.fail(errors.ZIP_INVALID)
    eocd_offset = archive.rfind(struct.pack("<I", EOCD_SIGNATURE))
    if eocd_offset < 0 or eocd_offset + EOCD.size > len(archive):
        errors.fail(errors.ZIP_INVALID)
    try:
        (
            signature,
            disk_number,
            central_disk,
            disk_entries,
            total_entries,
            central_size,
            central_offset,
            comment_length,
        ) = EOCD.unpack_from(archive, eocd_offset)
    except struct.error:
        errors.fail(errors.ZIP_INVALID)
    if (
        signature != EOCD_SIGNATURE
        or disk_number != 0
        or central_disk != 0
        or disk_entries != total_entries
        or not 1 <= total_entries <= MAX_MEMBERS
        or eocd_offset + EOCD.size + comment_length != len(archive)
        or central_offset + central_size != eocd_offset
        or central_offset < 0
        or central_size < 0
    ):
        errors.fail(errors.ZIP_INVALID)
    cursor = central_offset
    result: list[ObservedZipMember] = []
    keys: set[str] = set()
    component_keys: dict[tuple[str, ...], bool] = {}
    data_ranges: list[tuple[int, int]] = []
    total_uncompressed = 0
    for _index in range(total_entries):
        if cursor + CENTRAL.size > eocd_offset:
            errors.fail(errors.ZIP_INVALID)
        try:
            fields = CENTRAL.unpack_from(archive, cursor)
        except struct.error:
            errors.fail(errors.ZIP_INVALID)
        (
            signature,
            _version_made,
            _version_needed,
            flags,
            method,
            _mtime,
            _mdate,
            crc32,
            compressed_size,
            uncompressed_size,
            name_length,
            extra_length,
            central_comment_length,
            disk_start,
            _internal_attributes,
            _external_attributes,
            local_offset,
        ) = fields
        variable_start = cursor + CENTRAL.size
        variable_end = variable_start + name_length + extra_length + central_comment_length
        if (
            signature != CENTRAL_SIGNATURE
            or disk_start != 0
            or variable_end > eocd_offset
            or flags & ENCRYPTED_FLAG
            or flags not in ALLOWED_FLAGS
            or method not in ALLOWED_METHODS
            or compressed_size == 0xFFFFFFFF
            or uncompressed_size == 0xFFFFFFFF
            or local_offset == 0xFFFFFFFF
            or uncompressed_size > MAX_MEMBER_UNCOMPRESSED_BYTES
            or (uncompressed_size and compressed_size == 0)
            or (
                uncompressed_size
                and uncompressed_size > compressed_size * MAX_COMPRESSION_RATIO
            )
        ):
            errors.fail(errors.ZIP_INVALID)
        central_name = archive[variable_start : variable_start + name_length]
        name, is_directory = _path(central_name)
        key = name.casefold()
        if key in keys:
            errors.fail(errors.ZIP_INVALID)
        parts = tuple(part.casefold() for part in PurePosixPath(name).parts)
        keys.add(key)
        component_keys[parts] = is_directory
        if local_offset + LOCAL.size > central_offset:
            errors.fail(errors.ZIP_INVALID)
        try:
            local = LOCAL.unpack_from(archive, local_offset)
        except struct.error:
            errors.fail(errors.ZIP_INVALID)
        (
            local_signature,
            _local_version_needed,
            local_flags,
            local_method,
            _local_mtime,
            _local_mdate,
            local_crc32,
            local_compressed_size,
            local_uncompressed_size,
            local_name_length,
            local_extra_length,
        ) = local
        local_name_start = local_offset + LOCAL.size
        local_name_end = local_name_start + local_name_length
        data_start = local_name_end + local_extra_length
        data_end = data_start + compressed_size
        if (
            local_signature != LOCAL_SIGNATURE
            or local_flags != flags
            or local_method != method
            or archive[local_name_start:local_name_end] != central_name
            or data_start > data_end
            or data_end > central_offset
            or local_crc32 != crc32
            or local_compressed_size != compressed_size
            or local_uncompressed_size != uncompressed_size
            or (is_directory and (compressed_size != 0 or uncompressed_size != 0))
        ):
            errors.fail(errors.ZIP_INVALID)
        for prior_start, prior_end in data_ranges:
            if local_offset < prior_end and prior_start < data_end:
                errors.fail(errors.ZIP_INVALID)
        data_ranges.append((local_offset, data_end))
        observed_crc32, observed_uncompressed_size = _stream_crc_and_length(
            archive,
            data_start=data_start,
            data_end=data_end,
            method=method,
        )
        if (
            observed_uncompressed_size != uncompressed_size
            or observed_crc32 != crc32
        ):
            errors.fail(errors.ZIP_INVALID)
        total_uncompressed += uncompressed_size
        if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
            errors.fail(errors.ZIP_INVALID)
        result.append(
            ObservedZipMember(
                name=name,
                is_directory=is_directory,
                compression_method=method,
                flags=flags,
                crc32=crc32,
                compressed_size=compressed_size,
                uncompressed_size=uncompressed_size,
                data_start=data_start,
                data_end=data_end,
            )
        )
        cursor = variable_end
    if cursor != eocd_offset:
        errors.fail(errors.ZIP_INVALID)
    ordered_components = sorted(component_keys)
    for current, following in zip(ordered_components, ordered_components[1:]):
        if len(current) < len(following) and following[: len(current)] == current:
            if component_keys[current] is not True:
                errors.fail(errors.ZIP_INVALID)
    ordered_ranges = sorted(data_ranges)
    if (
        ordered_ranges[0][0] != 0
        or ordered_ranges[-1][1] != central_offset
        or any(
            previous[1] != current[0]
            for previous, current in zip(ordered_ranges, ordered_ranges[1:])
        )
    ):
        errors.fail(errors.ZIP_INVALID)
    members = tuple(result)
    return ObservedZipTopology(
        members=members,
        member_count=len(members),
        total_uncompressed_bytes=total_uncompressed,
        topology_sha256=_topology_digest(members),
        exact_expected_topology_sha256="<UNSET_PENDING_PHASE27_OBSERVATION_AND_REVIEW>",
        accepted=False,
    )


def extract_archive(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def build_bundle(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
