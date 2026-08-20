from __future__ import annotations

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json
import math
import ntpath
import os
from pathlib import Path
import stat
import struct
import zlib

import data_authority
import shared_artwork_source_authority as identity_authority


class SharedArtworkSourceLocatorError(ValueError):
    """Fixed, value-free failure for one shared Artwork source."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


LOCATOR_VERSION = "1.0"
LOCATOR_STATUS = "SHARED_ARTWORK_SOURCE_LOCATOR_VALIDATED_PREPARATION_ONLY"
PAYLOAD_STATUS = "SHARED_ARTWORK_SOURCE_POINT_OF_USE_VERIFIED_NO_DECODE"
LOCAL_LOCATOR_FILENAME = "shared_artwork_source_locator.local.json"
LOCATOR_ENV = "HOLSTORY_SHARED_ARTWORK_SOURCE_LOCATOR"
CONTROLLED_ROOT_MARKER = ".hmos-controlled-shared-artwork-source-root"
CONTROLLED_ROOT_MARKER_TEXT = "HMOS CONTROLLED SHARED ARTWORK SOURCE ONLY\n"
SUPPORTED_SUFFIXES = frozenset({".png"})
MAX_LOCATOR_BYTES = 1_048_576
MAX_SOURCE_BYTES = 268_435_456
MAX_SOURCE_DIMENSION_PX = 31_622
MAX_SOURCE_PIXELS = 1_000_000_000
MAX_JSON_DEPTH = 64
WINDOWS_FORBIDDEN_FILENAME_CHARACTERS = frozenset('<>:"/\\|?*')
WINDOWS_RESERVED_FILENAME_STEMS = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{index}" for index in range(1, 10)}
    | {f"LPT{index}" for index in range(1, 10)}
)

LOCATOR_SELECTION_REQUIRED = "SASL001_LOCATOR_SELECTION_REQUIRED"
LOCATOR_FILENAME_INVALID = "SASL002_LOCATOR_FILENAME_INVALID"
LOCATOR_UNAVAILABLE = "SASL003_LOCATOR_UNAVAILABLE"
LOCATOR_JSON_INVALID = "SASL004_LOCATOR_JSON_INVALID"
LOCATOR_SCHEMA_INVALID = "SASL005_LOCATOR_SCHEMA_INVALID"
AUTHORITY_INVALID = "SASL006_AUTHORITY_INVALID"
IDENTITY_MISMATCH = "SASL007_IDENTITY_MISMATCH"
REPOSITORY_ROOT_INVALID = "SASL008_REPOSITORY_ROOT_INVALID"
SOURCE_ROOT_INVALID = "SASL009_SOURCE_ROOT_INVALID"
SOURCE_ROOT_UNSAFE = "SASL010_SOURCE_ROOT_UNSAFE"
SOURCE_RECORD_INVALID = "SASL011_SOURCE_RECORD_INVALID"
SOURCE_PATH_INVALID = "SASL012_SOURCE_PATH_INVALID"
SOURCE_FILE_UNAVAILABLE = "SASL013_SOURCE_FILE_UNAVAILABLE"
SOURCE_FILE_UNSAFE = "SASL014_SOURCE_FILE_UNSAFE"
SOURCE_FORMAT_UNSUPPORTED = "SASL015_SOURCE_FORMAT_UNSUPPORTED"
SOURCE_HASH_MISMATCH = "SASL016_SOURCE_HASH_MISMATCH"
SOURCE_EXTENT_MISMATCH = "SASL017_SOURCE_EXTENT_MISMATCH"
POINT_OF_USE_CHANGED = "SASL018_POINT_OF_USE_CHANGED"
INTERNAL_INVARIANT_FAILED = "SASL019_INTERNAL_INVARIANT_FAILED"
PRODUCT_CATALOG_INVALID = "SASL020_PRODUCT_CATALOG_INVALID"
PRODUCT_RECORD_UNAVAILABLE = "SASL021_PRODUCT_RECORD_UNAVAILABLE"

_SELECTION_CAPABILITY = object()
_HANDLE_CAPABILITY = object()
_PLAN_CAPABILITY = object()
_PAYLOAD_CAPABILITY = object()
_NATIVE_PATH_TYPE = type(Path())
_SERIALIZATION_DENIED = "opaque shared Artwork source serialization denied"
_WINDOWS_DRIVE_FIXED = 3
CANONICAL_REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def _deny_serialization(*_args: object, **_kwargs: object) -> object:
    raise TypeError(_SERIALIZATION_DENIED)


class SharedArtworkSourceLocatorSelection:
    __slots__ = (
        "source",
        "_path",
        "_locator_bytes",
        "_locator_sha256",
        "_file_identity",
        "_path_metadata_identity",
        "_selection_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("shared Artwork locator selections are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("shared Artwork locator selection is immutable")

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> SharedArtworkSourceLocatorSelection:
        return self

    def __repr__(self) -> str:
        return "SharedArtworkSourceLocatorSelection(source='<selected>')"


class VerifiedSharedArtworkSourceHandle:
    """Opaque path-bearing handle bound to one exact Artwork-format pair."""

    __slots__ = (
        "version",
        "status",
        "source_role",
        "source_sha256",
        "source_extent_px",
        "byte_count",
        "point_of_use_required",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_passed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_relative_path",
        "_resolved_path",
        "_source_root",
        "_repository_root",
        "_identity_commitment_sha256",
        "_handle_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified shared Artwork handles are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified shared Artwork handle is immutable")

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> VerifiedSharedArtworkSourceHandle:
        return self

    def __repr__(self) -> str:
        return (
            "VerifiedSharedArtworkSourceHandle("
            f"version={LOCATOR_VERSION!r}, "
            f"status={LOCATOR_STATUS!r}, "
            f"source_role={identity_authority.SOURCE_ROLE!r}, "
            "source_sha256='<verified>', "
            "source_extent_px='<verified>', "
            "byte_count='<verified>', "
            "point_of_use_required=True, "
            "source_content_reviewed=False, "
            "source_provenance_approved=False, "
            "visual_qa_passed=False, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )


class SharedArtworkSourceLocatorPlan:
    __slots__ = (
        "version",
        "status",
        "handle",
        "exact_artwork_format_identity_matched",
        "dedicated_source_root_validated",
        "source_file_hash_validated",
        "source_file_png_container_validated",
        "source_locator_validated",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_passed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_identity_commitment_sha256",
        "_plan_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("shared Artwork locator plans are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> SharedArtworkSourceLocatorPlan:
        return self

    def __repr__(self) -> str:
        return (
            "SharedArtworkSourceLocatorPlan("
            f"version={LOCATOR_VERSION!r}, "
            f"status={LOCATOR_STATUS!r}, "
            "source_count=1, "
            "exact_artwork_format_identity_matched=True, "
            "source_locator_validated=True, "
            "source_content_reviewed=False, "
            "source_provenance_approved=False, "
            "visual_qa_passed=False, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )


class VerifiedSharedArtworkSourcePayload:
    """Exact reverified PNG bytes for a future decoder that must not reopen."""

    __slots__ = (
        "version",
        "status",
        "source_role",
        "source_sha256",
        "source_extent_px",
        "byte_count",
        "point_of_use_bytes_verified",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_passed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "content",
        "_identity_commitment_sha256",
        "_payload_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified shared Artwork payloads are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified shared Artwork payload is immutable")

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> VerifiedSharedArtworkSourcePayload:
        return self

    def __repr__(self) -> str:
        return (
            "VerifiedSharedArtworkSourcePayload("
            f"version={LOCATOR_VERSION!r}, "
            f"status={PAYLOAD_STATUS!r}, "
            f"source_role={identity_authority.SOURCE_ROLE!r}, "
            "source_sha256='<verified>', "
            "source_extent_px='<verified>', "
            "byte_count='<verified>', "
            "point_of_use_bytes_verified=True, "
            "source_content_reviewed=False, "
            "source_provenance_approved=False, "
            "visual_qa_passed=False, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )


def _error(code: str) -> SharedArtworkSourceLocatorError:
    return SharedArtworkSourceLocatorError(code)


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _windows_drive_type(root: str) -> int:
    """Return GetDriveTypeW for one lexical drive root without opening a path."""

    if os.name != "nt":
        return 0
    try:
        import ctypes

        function = ctypes.windll.kernel32.GetDriveTypeW
        function.argtypes = [ctypes.c_wchar_p]
        function.restype = ctypes.c_uint
        result = function(root)
    except Exception:
        return 0
    return result if type(result) is int else 0


def _require_local_absolute_path_text(value: object, *, code: str) -> Path:
    """Reject UNC/device/mapped/aliased paths before any filesystem access."""

    if type(value) is not str or value == "" or "\x00" in value:
        raise _error(code)
    normalized = ntpath.normcase(value)
    if normalized.startswith("\\\\") or any(
        ord(character) < 32 for character in normalized
    ):
        raise _error(code)
    drive, tail = ntpath.splitdrive(normalized)
    if (
        len(drive) != 2
        or drive[1] != ":"
        or not drive[0].isascii()
        or not drive[0].isalpha()
        or not tail.startswith("\\")
        or ":" in tail
    ):
        raise _error(code)
    parts = tail.split("\\")[1:]
    if any(
        part in {".", ".."}
        or (part != "" and part[-1] in {" ", "."})
        for part in parts
    ):
        raise _error(code)
    drive_root = f"{drive[0].upper()}:\\"
    if _windows_drive_type(drive_root) != _WINDOWS_DRIVE_FIXED:
        raise _error(code)
    return Path(value)


def _require_local_nonreparse_parent_chain(path: Path, *, code: str) -> None:
    """Reject a local path whose existing parent chain redirects elsewhere."""

    try:
        current = Path(path.anchor)
        for part in path.parent.relative_to(current).parts:
            current = current / part
            status = os.lstat(current)
            if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(
                current,
                status,
            ):
                raise _error(code)
    except SharedArtworkSourceLocatorError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(code) from None


def _is_within(candidate: Path, root: Path, *, allow_equal: bool) -> bool:
    try:
        relative = candidate.relative_to(root)
    except (TypeError, ValueError):
        return False
    return allow_equal or bool(relative.parts)


def _paths_overlap(first: Path, second: Path) -> bool:
    return _is_within(first, second, allow_equal=True) or _is_within(
        second,
        first,
        allow_equal=True,
    )


def _is_reparse_point(
    path: Path,
    status: os.stat_result | None = None,
) -> bool:
    if status is None:
        status = os.lstat(path)
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    attributes = getattr(status, "st_file_attributes", 0)
    return stat.S_ISLNK(status.st_mode) or bool(attributes & flag)


def _file_identity(status: os.stat_result, *, unsafe_code: str) -> tuple[int, ...]:
    # Windows can report slightly different ctime values for lstat and fstat
    # on the same open file. Device/inode/size are the cross-view identity;
    # path timestamps are compared only lstat-to-lstat below.
    fields = ("st_dev", "st_ino", "st_size")
    values = tuple(getattr(status, field, None) for field in fields)
    if any(type(value) is not int for value in values):
        raise _error(unsafe_code)
    return values  # type: ignore[return-value]


def _path_metadata_identity(
    status: os.stat_result,
    *,
    unsafe_code: str,
) -> tuple[int, ...]:
    fields = ("st_size", "st_mtime_ns", "st_ctime_ns")
    values = tuple(getattr(status, field, None) for field in fields)
    if any(type(value) is not int for value in values):
        raise _error(unsafe_code)
    return values  # type: ignore[return-value]


def _require_regular_nonreparse(
    path: Path,
    *,
    unavailable_code: str,
    unsafe_code: str,
) -> os.stat_result:
    try:
        status = os.lstat(path)
    except OSError:
        raise _error(unavailable_code) from None
    if not stat.S_ISREG(status.st_mode) or _is_reparse_point(path, status):
        raise _error(unsafe_code)
    return status


def _stable_bytes_snapshot(
    path: Path,
    *,
    max_bytes: int,
    unavailable_code: str,
    unsafe_code: str,
    changed_code: str,
) -> tuple[bytes, tuple[int, ...], tuple[int, ...]]:
    before = _require_regular_nonreparse(
        path,
        unavailable_code=unavailable_code,
        unsafe_code=unsafe_code,
    )
    if before.st_size <= 0 or before.st_size > max_bytes:
        raise _error(unsafe_code)
    before_identity = _file_identity(before, unsafe_code=unsafe_code)
    before_metadata = _path_metadata_identity(before, unsafe_code=unsafe_code)
    try:
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            if (
                not stat.S_ISREG(opened.st_mode)
                or _file_identity(opened, unsafe_code=unsafe_code)
                != before_identity
            ):
                raise _error(changed_code)
            content = stream.read(max_bytes + 1)
            after_read = os.fstat(stream.fileno())
        after = os.lstat(path)
        resolved_after = path.resolve(strict=True)
    except SharedArtworkSourceLocatorError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise _error(unavailable_code) from None
    if (
        len(content) != before.st_size
        or len(content) > max_bytes
        or _file_identity(after_read, unsafe_code=unsafe_code) != before_identity
        or _file_identity(after, unsafe_code=unsafe_code) != before_identity
        or _path_metadata_identity(after, unsafe_code=unsafe_code)
        != before_metadata
        or _is_reparse_point(path, after)
        or resolved_after != path
    ):
        raise _error(changed_code)
    return content, before_identity, before_metadata


def _stable_bytes(
    path: Path,
    *,
    max_bytes: int,
    unavailable_code: str,
    unsafe_code: str,
    changed_code: str,
) -> bytes:
    return _stable_bytes_snapshot(
        path,
        max_bytes=max_bytes,
        unavailable_code=unavailable_code,
        unsafe_code=unsafe_code,
        changed_code=changed_code,
    )[0]


def _require_safe_chain(root: Path, target: Path) -> None:
    if not _is_within(target, root, allow_equal=False):
        raise _error(SOURCE_PATH_INVALID)
    try:
        root_status = os.lstat(root)
        if not stat.S_ISDIR(root_status.st_mode) or _is_reparse_point(
            root,
            root_status,
        ):
            raise _error(SOURCE_ROOT_UNSAFE)
        current = root
        for part in target.relative_to(root).parts:
            current = current / part
            status = os.lstat(current)
            if _is_reparse_point(current, status):
                raise _error(SOURCE_FILE_UNSAFE)
    except SharedArtworkSourceLocatorError:
        raise
    except OSError:
        raise _error(SOURCE_FILE_UNAVAILABLE) from None


def _strict_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error(LOCATOR_JSON_INVALID)
        result[key] = value
    return result


def _reject_json_constant(_value: str) -> object:
    raise _error(LOCATOR_JSON_INVALID)


def _plain_json_clone(value: object, depth: int = 0) -> object:
    if depth > MAX_JSON_DEPTH:
        raise _error(PRODUCT_CATALOG_INVALID)
    if value is None or type(value) in {bool, int, str}:
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise _error(PRODUCT_CATALOG_INVALID)
        return value
    if type(value) is list:
        try:
            items = tuple(value)
        except (MemoryError, RuntimeError):
            raise _error(PRODUCT_CATALOG_INVALID) from None
        return [_plain_json_clone(item, depth + 1) for item in items]
    if type(value) is dict:
        cloned: dict[str, object] = {}
        try:
            items = tuple(value.items())
        except (MemoryError, RuntimeError):
            raise _error(PRODUCT_CATALOG_INVALID) from None
        for key, item in items:
            if type(key) is not str:
                raise _error(PRODUCT_CATALOG_INVALID)
            cloned[key] = _plain_json_clone(item, depth + 1)
        return cloned
    raise _error(PRODUCT_CATALOG_INVALID)


def _new_selection(
    path: Path,
    source: str,
    *,
    locator_bytes: bytes,
    file_identity: tuple[int, ...],
    path_metadata_identity: tuple[int, ...],
) -> SharedArtworkSourceLocatorSelection:
    locator_sha256 = sha256(locator_bytes).hexdigest()
    commitment = _selection_commitment(
        source=source,
        path=path,
        locator_sha256=locator_sha256,
        file_identity=file_identity,
        path_metadata_identity=path_metadata_identity,
    )
    result = object.__new__(SharedArtworkSourceLocatorSelection)
    object.__setattr__(result, "source", source)
    object.__setattr__(result, "_path", path)
    object.__setattr__(result, "_locator_bytes", locator_bytes)
    object.__setattr__(result, "_locator_sha256", locator_sha256)
    object.__setattr__(result, "_file_identity", file_identity)
    object.__setattr__(result, "_path_metadata_identity", path_metadata_identity)
    object.__setattr__(result, "_selection_commitment_sha256", commitment)
    object.__setattr__(result, "_capability", _SELECTION_CAPABILITY)
    return result


def _selection_commitment(
    *,
    source: object,
    path: object,
    locator_sha256: object,
    file_identity: object,
    path_metadata_identity: object,
) -> str:
    try:
        material = json.dumps(
            {
                "file_identity": list(file_identity),
                "locator_sha256": locator_sha256,
                "path": os.fspath(path),
                "path_metadata_identity": list(path_metadata_identity),
                "source": source,
                "version": LOCATOR_VERSION,
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (AttributeError, OSError, TypeError, UnicodeError, ValueError):
        raise _error(LOCATOR_SELECTION_REQUIRED) from None
    return sha256(material).hexdigest()


def _valid_identity_tuple(value: object, *, length: int) -> bool:
    return (
        type(value) is tuple
        and len(value) == length
        and all(type(part) is int for part in value)
    )


def select_shared_artwork_source_locator(
    explicit: str | Path | None,
) -> SharedArtworkSourceLocatorSelection:
    """Select one exact ignored locator without an implicit default."""

    source = "cli" if explicit is not None else "environment"
    raw: object = explicit if explicit is not None else os.getenv(LOCATOR_ENV)
    if type(raw) not in {str, _NATIVE_PATH_TYPE}:
        raise _error(LOCATOR_SELECTION_REQUIRED)
    try:
        text = os.fspath(raw)
    except (TypeError, ValueError):
        raise _error(LOCATOR_SELECTION_REQUIRED) from None
    if type(text) is not str or text == "" or "\x00" in text:
        raise _error(LOCATOR_SELECTION_REQUIRED)
    try:
        candidate = _require_local_absolute_path_text(
            text,
            code=LOCATOR_FILENAME_INVALID,
        )
        if candidate.name != LOCAL_LOCATOR_FILENAME:
            raise _error(LOCATOR_FILENAME_INVALID)
        _require_local_nonreparse_parent_chain(
            candidate,
            code=LOCATOR_UNAVAILABLE,
        )
        status = os.lstat(candidate)
        if not stat.S_ISREG(status.st_mode) or _is_reparse_point(candidate, status):
            raise _error(LOCATOR_UNAVAILABLE)
        resolved = candidate.resolve(strict=True)
        if resolved != candidate:
            raise _error(LOCATOR_UNAVAILABLE)
    except SharedArtworkSourceLocatorError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(LOCATOR_UNAVAILABLE) from None
    content, file_identity, path_metadata_identity = _stable_bytes_snapshot(
        resolved,
        max_bytes=MAX_LOCATOR_BYTES,
        unavailable_code=LOCATOR_UNAVAILABLE,
        unsafe_code=LOCATOR_UNAVAILABLE,
        changed_code=LOCATOR_UNAVAILABLE,
    )
    return _new_selection(
        resolved,
        source,
        locator_bytes=content,
        file_identity=file_identity,
        path_metadata_identity=path_metadata_identity,
    )


def _read_locator(
    selection: SharedArtworkSourceLocatorSelection,
) -> dict[str, object]:
    if (
        type(selection) is not SharedArtworkSourceLocatorSelection
        or getattr(selection, "_capability", None) is not _SELECTION_CAPABILITY
    ):
        raise _error(LOCATOR_SELECTION_REQUIRED)
    try:
        if (
            type(selection.source) is not str
            or selection.source not in {"cli", "environment"}
            or type(selection._path) is not _NATIVE_PATH_TYPE
            or selection._path.name != LOCAL_LOCATOR_FILENAME
            or type(selection._locator_bytes) is not bytes
            or not 0 < len(selection._locator_bytes) <= MAX_LOCATOR_BYTES
            or not _valid_digest(selection._locator_sha256)
            or not _valid_identity_tuple(selection._file_identity, length=3)
            or not _valid_identity_tuple(
                selection._path_metadata_identity,
                length=3,
            )
            or not _valid_digest(selection._selection_commitment_sha256)
        ):
            raise _error(LOCATOR_SELECTION_REQUIRED)
        _require_local_absolute_path_text(
            os.fspath(selection._path),
            code=LOCATOR_SELECTION_REQUIRED,
        )
        _require_local_nonreparse_parent_chain(
            selection._path,
            code=LOCATOR_SELECTION_REQUIRED,
        )
        expected_commitment = _selection_commitment(
            source=selection.source,
            path=selection._path,
            locator_sha256=selection._locator_sha256,
            file_identity=selection._file_identity,
            path_metadata_identity=selection._path_metadata_identity,
        )
        if (
            expected_commitment != selection._selection_commitment_sha256
            or sha256(selection._locator_bytes).hexdigest()
            != selection._locator_sha256
        ):
            raise _error(LOCATOR_SELECTION_REQUIRED)
        content, file_identity, path_metadata_identity = _stable_bytes_snapshot(
            selection._path,
            max_bytes=MAX_LOCATOR_BYTES,
            unavailable_code=LOCATOR_UNAVAILABLE,
            unsafe_code=LOCATOR_JSON_INVALID,
            changed_code=LOCATOR_JSON_INVALID,
        )
        if (
            file_identity != selection._file_identity
            or path_metadata_identity != selection._path_metadata_identity
            or sha256(content).hexdigest() != selection._locator_sha256
            or content != selection._locator_bytes
        ):
            raise _error(LOCATOR_JSON_INVALID)
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_strict_json_object,
            parse_constant=_reject_json_constant,
        )
    except SharedArtworkSourceLocatorError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise _error(LOCATOR_JSON_INVALID) from None
    if type(payload) is not dict:
        raise _error(LOCATOR_SCHEMA_INVALID)
    return payload


def _resolve_repository_root(value: object) -> Path:
    if type(value) not in {str, _NATIVE_PATH_TYPE}:
        raise _error(REPOSITORY_ROOT_INVALID)
    try:
        raw = os.fspath(value)
        candidate = _require_local_absolute_path_text(
            raw,
            code=REPOSITORY_ROOT_INVALID,
        )
        _require_local_nonreparse_parent_chain(
            candidate,
            code=REPOSITORY_ROOT_INVALID,
        )
        root = candidate.resolve(strict=True)
        status = os.lstat(root)
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(REPOSITORY_ROOT_INVALID) from None
    if (
        not stat.S_ISDIR(status.st_mode)
        or root != CANONICAL_REPOSITORY_ROOT
    ):
        raise _error(REPOSITORY_ROOT_INVALID)
    return root


def _resolve_source_root(value: object, *, repository_root: Path) -> Path:
    if type(value) is not str or value == "" or value != value.strip() or "\x00" in value:
        raise _error(SOURCE_ROOT_INVALID)
    try:
        candidate = _require_local_absolute_path_text(
            value,
            code=SOURCE_ROOT_INVALID,
        )
        _require_local_nonreparse_parent_chain(
            candidate,
            code=SOURCE_ROOT_INVALID,
        )
        lexical_status = os.lstat(candidate)
        if not stat.S_ISDIR(lexical_status.st_mode) or _is_reparse_point(
            candidate,
            lexical_status,
        ):
            raise _error(SOURCE_ROOT_UNSAFE)
        root = candidate.resolve(strict=True)
        root_status = os.lstat(root)
        filesystem_root = Path(root.anchor).resolve(strict=True)
    except SharedArtworkSourceLocatorError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(SOURCE_ROOT_INVALID) from None
    if (
        not stat.S_ISDIR(root_status.st_mode)
        or _is_reparse_point(root, root_status)
        or root == filesystem_root
        or _paths_overlap(root, repository_root)
    ):
        raise _error(SOURCE_ROOT_UNSAFE)
    marker = root / CONTROLLED_ROOT_MARKER
    try:
        _require_safe_chain(root, marker)
        marker_bytes = _stable_bytes(
            marker,
            max_bytes=256,
            unavailable_code=SOURCE_ROOT_UNSAFE,
            unsafe_code=SOURCE_ROOT_UNSAFE,
            changed_code=SOURCE_ROOT_UNSAFE,
        )
        marker_text = marker_bytes.decode("utf-8")
    except SharedArtworkSourceLocatorError:
        raise _error(SOURCE_ROOT_UNSAFE) from None
    except UnicodeError:
        raise _error(SOURCE_ROOT_UNSAFE) from None
    if marker_text != CONTROLLED_ROOT_MARKER_TEXT:
        raise _error(SOURCE_ROOT_UNSAFE)
    return root


def _validate_relative_path(value: object) -> str:
    if type(value) is not str or value == "" or value != value.strip() or "\x00" in value:
        raise _error(SOURCE_PATH_INVALID)
    relative = Path(value)
    if (
        relative.is_absolute()
        or relative.drive
        or relative.root
        or any(part in {"", ".", ".."} for part in relative.parts)
    ):
        raise _error(SOURCE_PATH_INVALID)
    for part in relative.parts:
        stem = part.split(".", 1)[0].upper()
        if (
            part[-1] in {" ", "."}
            or any(ord(character) < 32 for character in part)
            or any(
                character in WINDOWS_FORBIDDEN_FILENAME_CHARACTERS
                for character in part
            )
            or stem in WINDOWS_RESERVED_FILENAME_STEMS
        ):
            raise _error(SOURCE_PATH_INVALID)
    if relative.suffix not in SUPPORTED_SUFFIXES:
        raise _error(SOURCE_FORMAT_UNSUPPORTED)
    return value


def _resolve_source_path(source_root: Path, relative_value: object) -> tuple[str, Path]:
    relative_text = _validate_relative_path(relative_value)
    relative = Path(relative_text)
    lexical = source_root / relative
    _require_safe_chain(source_root, lexical)
    try:
        resolved = lexical.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise _error(SOURCE_FILE_UNAVAILABLE) from None
    if not _is_within(resolved, source_root, allow_equal=False):
        raise _error(SOURCE_PATH_INVALID)
    _require_regular_nonreparse(
        resolved,
        unavailable_code=SOURCE_FILE_UNAVAILABLE,
        unsafe_code=SOURCE_FILE_UNSAFE,
    )
    return relative_text, resolved


def _png_extent(content: bytes) -> tuple[int, int]:
    if type(content) is not bytes or not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise _error(SOURCE_FORMAT_UNSUPPORTED)
    offset = 8
    saw_ihdr = False
    saw_plte = False
    saw_idat = False
    idat_ended = False
    saw_iend = False
    width = 0
    height = 0
    color_type = -1
    while offset < len(content):
        if offset + 12 > len(content):
            raise _error(SOURCE_FILE_UNSAFE)
        length = struct.unpack(">I", content[offset : offset + 4])[0]
        chunk_type = content[offset + 4 : offset + 8]
        end = offset + 12 + length
        if (
            end > len(content)
            or not all(
                (65 <= byte <= 90) or (97 <= byte <= 122)
                for byte in chunk_type
            )
            or not 65 <= chunk_type[2] <= 90
        ):
            raise _error(SOURCE_FILE_UNSAFE)
        chunk_data = content[offset + 8 : offset + 8 + length]
        expected_crc = struct.unpack(">I", content[offset + 8 + length : end])[0]
        actual_crc = zlib.crc32(chunk_type)
        actual_crc = zlib.crc32(chunk_data, actual_crc) & 0xFFFFFFFF
        if expected_crc != actual_crc:
            raise _error(SOURCE_FILE_UNSAFE)
        if not saw_ihdr:
            if chunk_type != b"IHDR" or length != 13:
                raise _error(SOURCE_FILE_UNSAFE)
            width, height, bit_depth, color_type, compression, filtering, interlace = (
                struct.unpack(">IIBBBBB", chunk_data)
            )
            valid_depths = {
                0: {1, 2, 4, 8, 16},
                2: {8, 16},
                3: {1, 2, 4, 8},
                4: {8, 16},
                6: {8, 16},
            }
            if (
                width <= 0
                or height <= 0
                or width > MAX_SOURCE_DIMENSION_PX
                or height > MAX_SOURCE_DIMENSION_PX
                or width * height > MAX_SOURCE_PIXELS
                or color_type not in valid_depths
                or bit_depth not in valid_depths[color_type]
                or compression != 0
                or filtering != 0
                or interlace not in {0, 1}
            ):
                raise _error(SOURCE_FILE_UNSAFE)
            saw_ihdr = True
        elif chunk_type == b"IHDR":
            raise _error(SOURCE_FILE_UNSAFE)
        if chunk_type == b"PLTE":
            if (
                saw_plte
                or saw_idat
                or color_type in {0, 4}
                or length < 3
                or length > 768
                or length % 3
            ):
                raise _error(SOURCE_FILE_UNSAFE)
            saw_plte = True
        if chunk_type == b"IDAT":
            if idat_ended or (color_type == 3 and not saw_plte):
                raise _error(SOURCE_FILE_UNSAFE)
            saw_idat = True
        elif saw_idat and chunk_type != b"IEND":
            idat_ended = True
        if chunk_type == b"IEND":
            if length != 0 or end != len(content) or not saw_idat:
                raise _error(SOURCE_FILE_UNSAFE)
            saw_iend = True
            offset = end
            break
        if chunk_type and 65 <= chunk_type[0] <= 90 and chunk_type not in {
            b"IHDR",
            b"PLTE",
            b"IDAT",
            b"IEND",
        }:
            raise _error(SOURCE_FILE_UNSAFE)
        offset = end
    if offset != len(content) or not (saw_ihdr and saw_idat and saw_iend):
        raise _error(SOURCE_FILE_UNSAFE)
    return width, height


def _record_shape(value: object) -> tuple[str, str, tuple[int, int], str]:
    if type(value) is not dict or set(value) != {
        "relative_path",
        "sha256",
        "width_px",
        "height_px",
        "role",
    }:
        raise _error(SOURCE_RECORD_INVALID)
    digest = value["sha256"]
    width = value["width_px"]
    height = value["height_px"]
    role = value["role"]
    if not _valid_digest(digest):
        raise _error(SOURCE_RECORD_INVALID)
    if (
        type(width) is not int
        or type(height) is not int
        or width <= 0
        or height <= 0
        or width > MAX_SOURCE_DIMENSION_PX
        or height > MAX_SOURCE_DIMENSION_PX
        or width * height > MAX_SOURCE_PIXELS
        or type(role) is not str
        or role != identity_authority.SOURCE_ROLE
    ):
        raise _error(SOURCE_RECORD_INVALID)
    relative = _validate_relative_path(value["relative_path"])
    return relative, digest, (width, height), role


def _locator_shape(
    payload: object,
) -> tuple[str, str, str, tuple[str, str, tuple[int, int], str]]:
    if type(payload) is not dict or set(payload) != {
        "version",
        "artwork_id",
        "format_code",
        "source_root",
        "record",
    }:
        raise _error(LOCATOR_SCHEMA_INVALID)
    if payload["version"] != LOCATOR_VERSION:
        raise _error(LOCATOR_SCHEMA_INVALID)
    artwork_id = payload["artwork_id"]
    format_code = payload["format_code"]
    source_root = payload["source_root"]
    if (
        type(artwork_id) is not str
        or artwork_id == ""
        or artwork_id.isspace()
        or type(format_code) is not str
        or format_code not in data_authority.FORMAT_CONTRACT
        or type(source_root) is not str
    ):
        raise _error(LOCATOR_SCHEMA_INVALID)
    try:
        artwork_id.encode("utf-8")
        format_code.encode("ascii")
    except UnicodeError:
        raise _error(LOCATOR_SCHEMA_INVALID) from None
    return artwork_id, format_code, source_root, _record_shape(payload["record"])


def _handle_commitment(
    *,
    source_role: object,
    source_sha256: object,
    source_extent_px: object,
    byte_count: object,
    relative_path: object,
    resolved_path: object,
    source_root: object,
    repository_root: object,
    identity_commitment_sha256: object,
) -> str:
    try:
        material = json.dumps(
            {
                "byte_count": byte_count,
                "identity_commitment_sha256": identity_commitment_sha256,
                "relative_path": relative_path,
                "repository_root": os.fspath(repository_root),
                "resolved_path": os.fspath(resolved_path),
                "source_extent_px": list(source_extent_px),
                "source_role": source_role,
                "source_root": os.fspath(source_root),
                "source_sha256": source_sha256,
                "version": LOCATOR_VERSION,
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (AttributeError, TypeError, ValueError, OSError, UnicodeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return sha256(material).hexdigest()


def _new_handle(
    *,
    source_role: str,
    source_sha256: str,
    source_extent_px: tuple[int, int],
    byte_count: int,
    relative_path: str,
    resolved_path: Path,
    source_root: Path,
    repository_root: Path,
    identity_commitment_sha256: str,
) -> VerifiedSharedArtworkSourceHandle:
    result = object.__new__(VerifiedSharedArtworkSourceHandle)
    commitment = _handle_commitment(
        source_role=source_role,
        source_sha256=source_sha256,
        source_extent_px=source_extent_px,
        byte_count=byte_count,
        relative_path=relative_path,
        resolved_path=resolved_path,
        source_root=source_root,
        repository_root=repository_root,
        identity_commitment_sha256=identity_commitment_sha256,
    )
    values = {
        "version": LOCATOR_VERSION,
        "status": LOCATOR_STATUS,
        "source_role": source_role,
        "source_sha256": source_sha256,
        "source_extent_px": source_extent_px,
        "byte_count": byte_count,
        "point_of_use_required": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_relative_path": relative_path,
        "_resolved_path": resolved_path,
        "_source_root": source_root,
        "_repository_root": repository_root,
        "_identity_commitment_sha256": identity_commitment_sha256,
        "_handle_commitment_sha256": commitment,
        "_capability": _HANDLE_CAPABILITY,
    }
    for name, value in values.items():
        object.__setattr__(result, name, value)
    return result


def _validated_handle(
    value: object,
    *,
    expected_identity_commitment_sha256: str | None,
) -> VerifiedSharedArtworkSourceHandle:
    if (
        type(value) is not VerifiedSharedArtworkSourceHandle
        or getattr(value, "_capability", None) is not _HANDLE_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    handle = value
    try:
        invalid = (
            type(handle.version) is not str
            or handle.version != LOCATOR_VERSION
            or type(handle.status) is not str
            or handle.status != LOCATOR_STATUS
            or type(handle.source_role) is not str
            or handle.source_role != identity_authority.SOURCE_ROLE
            or not _valid_digest(handle.source_sha256)
            or type(handle.source_extent_px) is not tuple
            or len(handle.source_extent_px) != 2
            or any(
                type(part) is not int
                or part <= 0
                or part > MAX_SOURCE_DIMENSION_PX
                for part in handle.source_extent_px
            )
            or handle.source_extent_px[0] * handle.source_extent_px[1]
            > MAX_SOURCE_PIXELS
            or type(handle.byte_count) is not int
            or not 0 < handle.byte_count <= MAX_SOURCE_BYTES
            or handle.point_of_use_required is not True
            or handle.source_content_reviewed is not False
            or handle.source_provenance_approved is not False
            or handle.visual_qa_passed is not False
            or handle.decode_execution_allowed is not False
            or handle.render_execution_allowed is not False
            or handle.release_execution_allowed is not False
            or type(handle._relative_path) is not str
            or type(handle._resolved_path) is not _NATIVE_PATH_TYPE
            or type(handle._source_root) is not _NATIVE_PATH_TYPE
            or type(handle._repository_root) is not _NATIVE_PATH_TYPE
            or not _valid_digest(handle._identity_commitment_sha256)
            or not _valid_digest(handle._handle_commitment_sha256)
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        relative = _validate_relative_path(handle._relative_path)
        path_shape_invalid = (
            not handle._resolved_path.is_absolute()
            or not handle._source_root.is_absolute()
            or not handle._repository_root.is_absolute()
            or handle._repository_root != CANONICAL_REPOSITORY_ROOT
            or handle._source_root == Path(handle._source_root.anchor)
            or _paths_overlap(handle._source_root, handle._repository_root)
            or not _is_within(
                handle._resolved_path,
                handle._source_root,
                allow_equal=False,
            )
            or handle._resolved_path != handle._source_root / Path(relative)
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if path_shape_invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    if (
        expected_identity_commitment_sha256 is not None
        and handle._identity_commitment_sha256
        != expected_identity_commitment_sha256
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    expected = _handle_commitment(
        source_role=handle.source_role,
        source_sha256=handle.source_sha256,
        source_extent_px=handle.source_extent_px,
        byte_count=handle.byte_count,
        relative_path=handle._relative_path,
        resolved_path=handle._resolved_path,
        source_root=handle._source_root,
        repository_root=handle._repository_root,
        identity_commitment_sha256=handle._identity_commitment_sha256,
    )
    if handle._handle_commitment_sha256 != expected:
        raise _error(INTERNAL_INVARIANT_FAILED)
    return _new_handle(
        source_role=handle.source_role,
        source_sha256=handle.source_sha256,
        source_extent_px=handle.source_extent_px,
        byte_count=handle.byte_count,
        relative_path=handle._relative_path,
        resolved_path=handle._resolved_path,
        source_root=handle._source_root,
        repository_root=handle._repository_root,
        identity_commitment_sha256=handle._identity_commitment_sha256,
    )


def _plan_commitment(identity_commitment: object, handle_commitment: object) -> str:
    try:
        material = json.dumps(
            {
                "handle_commitment_sha256": handle_commitment,
                "identity_commitment_sha256": identity_commitment,
                "version": LOCATOR_VERSION,
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return sha256(material).hexdigest()


def _new_plan(
    handle: VerifiedSharedArtworkSourceHandle,
    *,
    identity_commitment_sha256: str,
) -> SharedArtworkSourceLocatorPlan:
    result = object.__new__(SharedArtworkSourceLocatorPlan)
    values = {
        "version": LOCATOR_VERSION,
        "status": LOCATOR_STATUS,
        "handle": handle,
        "exact_artwork_format_identity_matched": True,
        "dedicated_source_root_validated": True,
        "source_file_hash_validated": True,
        "source_file_png_container_validated": True,
        "source_locator_validated": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_identity_commitment_sha256": identity_commitment_sha256,
        "_plan_commitment_sha256": _plan_commitment(
            identity_commitment_sha256,
            handle._handle_commitment_sha256,
        ),
        "_capability": _PLAN_CAPABILITY,
    }
    for name, value in values.items():
        object.__setattr__(result, name, value)
    return result


def _validated_plan_shape(
    value: object,
    *,
    expected_identity_commitment_sha256: str | None,
) -> SharedArtworkSourceLocatorPlan:
    if (
        type(value) is not SharedArtworkSourceLocatorPlan
        or getattr(value, "_capability", None) is not _PLAN_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    plan = value
    try:
        invalid = (
            type(plan.version) is not str
            or plan.version != LOCATOR_VERSION
            or type(plan.status) is not str
            or plan.status != LOCATOR_STATUS
            or type(plan.handle) is not VerifiedSharedArtworkSourceHandle
            or plan.exact_artwork_format_identity_matched is not True
            or plan.dedicated_source_root_validated is not True
            or plan.source_file_hash_validated is not True
            or plan.source_file_png_container_validated is not True
            or plan.source_locator_validated is not True
            or plan.source_content_reviewed is not False
            or plan.source_provenance_approved is not False
            or plan.visual_qa_passed is not False
            or plan.decode_execution_allowed is not False
            or plan.render_execution_allowed is not False
            or plan.release_execution_allowed is not False
            or not _valid_digest(plan._identity_commitment_sha256)
            or not _valid_digest(plan._plan_commitment_sha256)
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    if (
        expected_identity_commitment_sha256 is not None
        and plan._identity_commitment_sha256
        != expected_identity_commitment_sha256
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    handle = _validated_handle(
        plan.handle,
        expected_identity_commitment_sha256=plan._identity_commitment_sha256,
    )
    expected = _plan_commitment(
        plan._identity_commitment_sha256,
        handle._handle_commitment_sha256,
    )
    if plan._plan_commitment_sha256 != expected:
        raise _error(INTERNAL_INVARIANT_FAILED)
    return _new_plan(
        handle,
        identity_commitment_sha256=plan._identity_commitment_sha256,
    )


def _validate_payload(
    payload: dict[str, object],
    *,
    authority: identity_authority.SharedArtworkIdentityAuthority,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    repository_root: object,
) -> SharedArtworkSourceLocatorPlan:
    artwork_id, format_code, source_root_value, record = _locator_shape(payload)
    try:
        checked_authority = identity_authority.require_exact_artwork_format_identity(
            authority,
            physical_format_plan=physical_format_plan,
            artwork_id=artwork_id,
            format_code=format_code,
        )
    except identity_authority.SharedArtworkSourceAuthorityError as error:
        if error.code == identity_authority.IDENTITY_MISMATCH:
            raise _error(IDENTITY_MISMATCH) from None
        raise _error(AUTHORITY_INVALID) from None
    repository = _resolve_repository_root(repository_root)
    source_root = _resolve_source_root(
        source_root_value,
        repository_root=repository,
    )
    relative, expected_digest, expected_extent, role = record
    relative, resolved = _resolve_source_path(source_root, relative)
    content = _stable_bytes(
        resolved,
        max_bytes=MAX_SOURCE_BYTES,
        unavailable_code=SOURCE_FILE_UNAVAILABLE,
        unsafe_code=SOURCE_FILE_UNSAFE,
        changed_code=SOURCE_FILE_UNSAFE,
    )
    actual_digest = sha256(content).hexdigest()
    actual_extent = _png_extent(content)
    if actual_digest != expected_digest:
        raise _error(SOURCE_HASH_MISMATCH)
    if actual_extent != expected_extent:
        raise _error(SOURCE_EXTENT_MISMATCH)
    identity_commitment_sha256 = checked_authority._identity_commitment_sha256
    handle = _new_handle(
        source_role=role,
        source_sha256=actual_digest,
        source_extent_px=actual_extent,
        byte_count=len(content),
        relative_path=relative,
        resolved_path=resolved,
        source_root=source_root,
        repository_root=repository,
        identity_commitment_sha256=identity_commitment_sha256,
    )
    return _new_plan(
        handle,
        identity_commitment_sha256=identity_commitment_sha256,
    )


def validate_shared_artwork_source_locator(
    selection: SharedArtworkSourceLocatorSelection,
    *,
    authority: identity_authority.SharedArtworkIdentityAuthority,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    repository_root: str | Path,
) -> SharedArtworkSourceLocatorPlan:
    """Validate one source PNG without decoding, writing, or rendering."""

    try:
        checked_authority = identity_authority.validate_shared_artwork_identity_authority(
            authority,
            physical_format_plan=physical_format_plan,
        )
    except identity_authority.SharedArtworkSourceAuthorityError:
        raise _error(AUTHORITY_INVALID) from None
    payload = _read_locator(selection)
    plan = _validate_payload(
        payload,
        authority=checked_authority,
        physical_format_plan=physical_format_plan,
        repository_root=repository_root,
    )
    return validate_shared_artwork_source_locator_plan(
        plan,
        authority=checked_authority,
        physical_format_plan=physical_format_plan,
    )


def validate_shared_artwork_source_against_product_catalog(
    selection: SharedArtworkSourceLocatorSelection,
    *,
    product_catalog: object,
    repository_root: str | Path,
) -> SharedArtworkSourceLocatorPlan:
    """Exact-select one accepted Artwork-format pair from plain product JSON."""

    payload = _read_locator(selection)
    artwork_id, format_code, _source_root, _record = _locator_shape(payload)
    catalog_value = _plain_json_clone(product_catalog)
    if type(catalog_value) is not dict:
        raise _error(PRODUCT_CATALOG_INVALID)
    try:
        catalog = data_authority.validate_product_catalog(catalog_value)
    except data_authority.DataAuthorityError:
        raise _error(PRODUCT_CATALOG_INVALID) from None
    artworks = catalog.get("artworks")
    if (
        type(artworks) is not dict
        or artwork_id not in artworks
        or type(artworks[artwork_id]) is not dict
    ):
        raise _error(PRODUCT_RECORD_UNAVAILABLE)
    try:
        physical = data_authority.plan_physical_format(
            artworks[artwork_id],
            artwork_id=artwork_id,
        )
    except data_authority.DataAuthorityError:
        raise _error(PRODUCT_CATALOG_INVALID) from None
    if physical.format_code != format_code:
        raise _error(PRODUCT_RECORD_UNAVAILABLE)
    authority = identity_authority.plan_shared_artwork_identity(physical)
    plan = _validate_payload(
        payload,
        authority=authority,
        physical_format_plan=physical,
        repository_root=repository_root,
    )
    return validate_shared_artwork_source_locator_plan(
        plan,
        authority=authority,
        physical_format_plan=physical,
    )


def validate_shared_artwork_source_locator_plan(
    value: object,
    *,
    authority: identity_authority.SharedArtworkIdentityAuthority,
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> SharedArtworkSourceLocatorPlan:
    """Strictly rederive identity and sanitize a transported locator plan."""

    try:
        checked_authority = identity_authority.validate_shared_artwork_identity_authority(
            authority,
            physical_format_plan=physical_format_plan,
        )
    except identity_authority.SharedArtworkSourceAuthorityError:
        raise _error(AUTHORITY_INVALID) from None
    return _validated_plan_shape(
        value,
        expected_identity_commitment_sha256=(
            checked_authority._identity_commitment_sha256
        ),
    )


def _payload_commitment(
    *,
    source_sha256: object,
    source_extent_px: object,
    byte_count: object,
    identity_commitment_sha256: object,
) -> str:
    try:
        material = json.dumps(
            {
                "byte_count": byte_count,
                "identity_commitment_sha256": identity_commitment_sha256,
                "source_extent_px": list(source_extent_px),
                "source_sha256": source_sha256,
                "status": PAYLOAD_STATUS,
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return sha256(material).hexdigest()


def _new_payload(
    *,
    handle: VerifiedSharedArtworkSourceHandle,
    content: bytes,
) -> VerifiedSharedArtworkSourcePayload:
    return _new_payload_from_fields(
        source_role=handle.source_role,
        source_sha256=handle.source_sha256,
        source_extent_px=handle.source_extent_px,
        byte_count=handle.byte_count,
        identity_commitment_sha256=handle._identity_commitment_sha256,
        content=content,
    )


def _new_payload_from_fields(
    *,
    source_role: str,
    source_sha256: str,
    source_extent_px: tuple[int, int],
    byte_count: int,
    identity_commitment_sha256: str,
    content: bytes,
) -> VerifiedSharedArtworkSourcePayload:
    result = object.__new__(VerifiedSharedArtworkSourcePayload)
    values = {
        "version": LOCATOR_VERSION,
        "status": PAYLOAD_STATUS,
        "source_role": source_role,
        "source_sha256": source_sha256,
        "source_extent_px": source_extent_px,
        "byte_count": byte_count,
        "point_of_use_bytes_verified": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "content": content,
        "_identity_commitment_sha256": identity_commitment_sha256,
        "_payload_commitment_sha256": _payload_commitment(
            source_sha256=source_sha256,
            source_extent_px=source_extent_px,
            byte_count=byte_count,
            identity_commitment_sha256=identity_commitment_sha256,
        ),
        "_capability": _PAYLOAD_CAPABILITY,
    }
    for name, value in values.items():
        object.__setattr__(result, name, value)
    return result


def read_verified_shared_artwork_source_bytes(
    value: object,
    *,
    authority: identity_authority.SharedArtworkIdentityAuthority,
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> VerifiedSharedArtworkSourcePayload:
    """Reverify one PNG and return the exact bytes; no image decode occurs."""

    try:
        checked_authority = identity_authority.validate_shared_artwork_identity_authority(
            authority,
            physical_format_plan=physical_format_plan,
        )
    except identity_authority.SharedArtworkSourceAuthorityError:
        raise _error(AUTHORITY_INVALID) from None
    handle = _validated_handle(
        value,
        expected_identity_commitment_sha256=(
            checked_authority._identity_commitment_sha256
        ),
    )
    try:
        repository = _resolve_repository_root(handle._repository_root)
        source_root = _resolve_source_root(
            os.fspath(handle._source_root),
            repository_root=repository,
        )
        relative, resolved = _resolve_source_path(
            source_root,
            handle._relative_path,
        )
        if (
            repository != handle._repository_root
            or source_root != handle._source_root
            or relative != handle._relative_path
            or resolved != handle._resolved_path
        ):
            raise _error(POINT_OF_USE_CHANGED)
        content = _stable_bytes(
            resolved,
            max_bytes=MAX_SOURCE_BYTES,
            unavailable_code=POINT_OF_USE_CHANGED,
            unsafe_code=POINT_OF_USE_CHANGED,
            changed_code=POINT_OF_USE_CHANGED,
        )
        extent = _png_extent(content)
        digest = sha256(content).hexdigest()
        source_root_after = _resolve_source_root(
            os.fspath(handle._source_root),
            repository_root=repository,
        )
        _relative_after, resolved_after = _resolve_source_path(
            source_root_after,
            handle._relative_path,
        )
    except SharedArtworkSourceLocatorError as error:
        if error.code in {AUTHORITY_INVALID, INTERNAL_INVARIANT_FAILED}:
            raise
        raise _error(POINT_OF_USE_CHANGED) from None
    if (
        source_root_after != source_root
        or resolved_after != resolved
        or digest != handle.source_sha256
        or extent != handle.source_extent_px
        or len(content) != handle.byte_count
    ):
        raise _error(POINT_OF_USE_CHANGED)
    return validate_verified_shared_artwork_source_payload(
        _new_payload(handle=handle, content=content),
        authority=checked_authority,
        physical_format_plan=physical_format_plan,
    )


def validate_verified_shared_artwork_source_payload(
    value: object,
    *,
    authority: identity_authority.SharedArtworkIdentityAuthority,
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> VerifiedSharedArtworkSourcePayload:
    """Validate in-memory point-of-use bytes without path access or decoding."""

    try:
        checked_authority = identity_authority.validate_shared_artwork_identity_authority(
            authority,
            physical_format_plan=physical_format_plan,
        )
    except identity_authority.SharedArtworkSourceAuthorityError:
        raise _error(AUTHORITY_INVALID) from None
    if (
        type(value) is not VerifiedSharedArtworkSourcePayload
        or getattr(value, "_capability", None) is not _PAYLOAD_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    payload = value
    try:
        invalid = (
            type(payload.version) is not str
            or payload.version != LOCATOR_VERSION
            or type(payload.status) is not str
            or payload.status != PAYLOAD_STATUS
            or type(payload.source_role) is not str
            or payload.source_role != identity_authority.SOURCE_ROLE
            or not _valid_digest(payload.source_sha256)
            or type(payload.source_extent_px) is not tuple
            or len(payload.source_extent_px) != 2
            or any(
                type(part) is not int or part <= 0
                for part in payload.source_extent_px
            )
            or type(payload.byte_count) is not int
            or not 0 < payload.byte_count <= MAX_SOURCE_BYTES
            or payload.point_of_use_bytes_verified is not True
            or payload.source_content_reviewed is not False
            or payload.source_provenance_approved is not False
            or payload.visual_qa_passed is not False
            or payload.decode_execution_allowed is not False
            or payload.render_execution_allowed is not False
            or payload.release_execution_allowed is not False
            or type(payload.content) is not bytes
            or len(payload.content) != payload.byte_count
            or payload._identity_commitment_sha256
            != checked_authority._identity_commitment_sha256
            or not _valid_digest(payload._payload_commitment_sha256)
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        extent = _png_extent(payload.content)
    except SharedArtworkSourceLocatorError:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    expected_commitment = _payload_commitment(
        source_sha256=payload.source_sha256,
        source_extent_px=payload.source_extent_px,
        byte_count=payload.byte_count,
        identity_commitment_sha256=payload._identity_commitment_sha256,
    )
    if (
        extent != payload.source_extent_px
        or sha256(payload.content).hexdigest() != payload.source_sha256
        or expected_commitment != payload._payload_commitment_sha256
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    return _new_payload_from_fields(
        source_role=payload.source_role,
        source_sha256=payload.source_sha256,
        source_extent_px=payload.source_extent_px,
        byte_count=payload.byte_count,
        identity_commitment_sha256=payload._identity_commitment_sha256,
        content=payload.content,
    )


def safe_shared_artwork_source_summary(value: object) -> dict[str, object]:
    """Return aggregate-only state with no path, identity, digest, or bytes."""

    plan = _validated_plan_shape(
        value,
        expected_identity_commitment_sha256=None,
    )
    return {
        "version": plan.version,
        "status": plan.status,
        "source_count": 1,
        "exact_artwork_format_identity_matched": (
            plan.exact_artwork_format_identity_matched
        ),
        "dedicated_source_root_validated": plan.dedicated_source_root_validated,
        "source_file_hash_validated": plan.source_file_hash_validated,
        "source_file_png_container_validated": (
            plan.source_file_png_container_validated
        ),
        "source_locator_validated": plan.source_locator_validated,
        "source_content_reviewed": plan.source_content_reviewed,
        "source_provenance_approved": plan.source_provenance_approved,
        "visual_qa_passed": plan.visual_qa_passed,
        "decode_execution_allowed": plan.decode_execution_allowed,
        "render_execution_allowed": plan.render_execution_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
    }
