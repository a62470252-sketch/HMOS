from __future__ import annotations

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import stat
import struct
import zlib

import data_authority
import source_geometry_authority


class SourceLocatorError(ValueError):
    """Fixed, value-free failure for local exact-size source resolution."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


SOURCE_LOCATOR_VERSION = "1.0"
SOURCE_LOCATOR_STATUS = "SIX_SIZE_LOCAL_SOURCE_LOCATOR_VALIDATED_NO_RENDER"
LOCAL_LOCATOR_FILENAME = "source_geometry_locator.local.json"
LOCATOR_ENV = "HOLSTORY_SOURCE_GEOMETRY_LOCATOR"
CONTROLLED_ROOT_MARKER = ".hmos-controlled-per-size-source-root"
CONTROLLED_ROOT_MARKER_TEXT = "HMOS CONTROLLED PER-SIZE SOURCES ONLY\n"
SUPPORTED_SOURCE_SUFFIXES = frozenset({".png"})
MAX_LOCATOR_BYTES = 1_048_576
MAX_SOURCE_BYTES = 268_435_456
MAX_SOURCE_DIMENSION_PX = 100_000
MAX_SOURCE_PIXELS = 1_000_000_000
MAX_JSON_DEPTH = 64

LOCATOR_SELECTION_REQUIRED = "SL001_LOCATOR_SELECTION_REQUIRED"
LOCATOR_FILENAME_INVALID = "SL002_LOCATOR_FILENAME_INVALID"
LOCATOR_UNAVAILABLE = "SL003_LOCATOR_UNAVAILABLE"
LOCATOR_JSON_INVALID = "SL004_LOCATOR_JSON_INVALID"
LOCATOR_SCHEMA_INVALID = "SL005_LOCATOR_SCHEMA_INVALID"
PHYSICAL_PLAN_INVALID = "SL006_PHYSICAL_PLAN_INVALID"
ARTWORK_ID_MISMATCH = "SL007_ARTWORK_ID_MISMATCH"
SOURCE_ROOT_INVALID = "SL008_SOURCE_ROOT_INVALID"
SOURCE_ROOT_UNSAFE = "SL009_SOURCE_ROOT_UNSAFE"
RECORD_SET_INVALID = "SL010_RECORD_SET_INVALID"
SOURCE_PATH_INVALID = "SL011_SOURCE_PATH_INVALID"
SOURCE_FILE_UNAVAILABLE = "SL012_SOURCE_FILE_UNAVAILABLE"
SOURCE_FILE_UNSAFE = "SL013_SOURCE_FILE_UNSAFE"
SOURCE_HASH_MISMATCH = "SL014_SOURCE_HASH_MISMATCH"
SOURCE_DIMENSIONS_MISMATCH = "SL015_SOURCE_DIMENSIONS_MISMATCH"
SOURCE_FORMAT_UNSUPPORTED = "SL016_SOURCE_FORMAT_UNSUPPORTED"
SOURCE_GEOMETRY_INCOMPATIBLE = "SL017_SOURCE_GEOMETRY_INCOMPATIBLE"
POINT_OF_USE_CHANGED = "SL018_POINT_OF_USE_CHANGED"
INTERNAL_INVARIANT_FAILED = "SL019_INTERNAL_INVARIANT_FAILED"
PRODUCT_CATALOG_INVALID = "SL020_PRODUCT_CATALOG_INVALID"
PRODUCT_RECORD_UNAVAILABLE = "SL021_PRODUCT_RECORD_UNAVAILABLE"

_SELECTION_CAPABILITY = object()
_HANDLE_CAPABILITY = object()
_PAYLOAD_CAPABILITY = object()
_PLAN_CAPABILITY = object()
OPAQUE_SERIALIZATION_DENIED = "opaque source-bearing value serialization denied"


def _deny_opaque_serialization(*_args: object, **_kwargs: object) -> object:
    raise TypeError(OPAQUE_SERIALIZATION_DENIED)


class SourceLocatorSelection:
    __slots__ = ("path", "source", "_capability")

    def __init__(self) -> None:
        raise TypeError("source locator selections are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("source locator selection is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return f"SourceLocatorSelection(source={self.source!r})"

    def __deepcopy__(self, _memo: object) -> SourceLocatorSelection:
        return self


class VerifiedSourceHandle:
    """An in-memory handle whose local paths never appear in its repr."""

    __slots__ = (
        "size_cm",
        "source_sha256",
        "source_extent_px",
        "source_role",
        "_path",
        "_source_root",
        "_repository_root",
        "_artwork_identity_sha256",
        "_identity_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified source handles are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified source handle is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "VerifiedSourceHandle("
            f"size_cm={self.size_cm!r}, "
            "source_sha256='<verified>', "
            f"source_extent_px={self.source_extent_px!r}, "
            f"source_role={self.source_role!r})"
        )

    def __eq__(self, other: object) -> bool:
        return (
            type(other) is VerifiedSourceHandle
            and other._capability is _HANDLE_CAPABILITY
            and self._capability is _HANDLE_CAPABILITY
            and self.size_cm == other.size_cm
            and self.source_sha256 == other.source_sha256
            and self.source_extent_px == other.source_extent_px
            and self.source_role == other.source_role
            and self._path == other._path
            and self._source_root == other._source_root
            and self._repository_root == other._repository_root
            and self._artwork_identity_sha256
            == other._artwork_identity_sha256
            and self._identity_commitment_sha256
            == other._identity_commitment_sha256
        )

    def __deepcopy__(self, _memo: object) -> VerifiedSourceHandle:
        return self


class PerSizeSourceLocatorPlan:
    __slots__ = (
        "version",
        "status",
        "binding_matrix_sha256",
        "format_code",
        "sizes_cm",
        "handles",
        "source_geometry_plan",
        "exact_artwork_identity_matched",
        "dedicated_source_root_validated",
        "exact_size_set_validated",
        "source_files_hash_validated",
        "source_files_png_container_validated",
        "source_locator_validated",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_required",
        "visual_qa_passed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_artwork_identity_sha256",
        "_handle_set_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("source locator plans are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "PerSizeSourceLocatorPlan("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"format_code={self.format_code!r}, "
            f"source_count={len(self.handles)!r}, "
            f"source_locator_validated={self.source_locator_validated!r}, "
            f"source_content_reviewed={self.source_content_reviewed!r}, "
            f"source_provenance_approved={self.source_provenance_approved!r}, "
            f"visual_qa_passed={self.visual_qa_passed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __eq__(self, other: object) -> bool:
        if (
            type(other) is not PerSizeSourceLocatorPlan
            or self._capability is not _PLAN_CAPABILITY
            or other._capability is not _PLAN_CAPABILITY
        ):
            return False
        fields = (
            "version",
            "status",
            "binding_matrix_sha256",
            "format_code",
            "sizes_cm",
            "handles",
            "source_geometry_plan",
            "exact_artwork_identity_matched",
            "dedicated_source_root_validated",
            "exact_size_set_validated",
            "source_files_hash_validated",
            "source_files_png_container_validated",
            "source_locator_validated",
            "source_content_reviewed",
            "source_provenance_approved",
            "visual_qa_required",
            "visual_qa_passed",
            "render_execution_allowed",
            "release_execution_allowed",
            "_artwork_identity_sha256",
            "_handle_set_commitment_sha256",
        )
        return all(getattr(self, name) == getattr(other, name) for name in fields)

    def __deepcopy__(self, _memo: object) -> PerSizeSourceLocatorPlan:
        return self


class VerifiedSourcePayload:
    __slots__ = (
        "size_cm",
        "source_sha256",
        "source_extent_px",
        "point_of_use_bytes_verified",
        "source_content_reviewed",
        "render_execution_allowed",
        "release_execution_allowed",
        "content",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified source payloads are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified source payload is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "VerifiedSourcePayload("
            f"size_cm={self.size_cm!r}, "
            "source_sha256='<verified>', "
            f"source_extent_px={self.source_extent_px!r}, "
            f"point_of_use_bytes_verified={self.point_of_use_bytes_verified!r}, "
            f"source_content_reviewed={self.source_content_reviewed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> VerifiedSourcePayload:
        return self


def _error(code: str) -> SourceLocatorError:
    return SourceLocatorError(code)


def _artwork_identity_commitment(value: str, *, code: str) -> str:
    try:
        encoded = value.encode("utf-8")
    except (AttributeError, TypeError, UnicodeError):
        raise _error(code) from None
    return sha256(encoded).hexdigest()


def _valid_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _handle_identity_commitment(
    *,
    artwork_identity_sha256: object,
    size_cm: object,
    source_sha256: object,
    source_extent_px: object,
    source_role: object,
    path: object,
    source_root: object,
    repository_root: object,
) -> str:
    try:
        payload = json.dumps(
            {
                "artwork_identity_sha256": artwork_identity_sha256,
                "size_cm": list(size_cm),
                "source_sha256": source_sha256,
                "source_extent_px": list(source_extent_px),
                "source_role": source_role,
                "path": os.fspath(path),
                "source_root": os.fspath(source_root),
                "repository_root": os.fspath(repository_root),
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (AttributeError, TypeError, ValueError, OSError, UnicodeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return sha256(payload).hexdigest()


def _handle_shape_valid(value: object) -> bool:
    if (
        type(value) is not VerifiedSourceHandle
        or getattr(value, "_capability", None) is not _HANDLE_CAPABILITY
    ):
        return False
    handle = value
    try:
        path_type = type(Path())
        if (
            type(handle.size_cm) is not tuple
            or len(handle.size_cm) != 2
            or any(type(part) is not int or part <= 0 for part in handle.size_cm)
            or not _valid_sha256(handle.source_sha256)
            or type(handle.source_extent_px) is not tuple
            or len(handle.source_extent_px) != 2
            or any(
                type(part) is not int or part <= 0
                for part in handle.source_extent_px
            )
            or type(handle.source_role) is not str
            or handle.source_role != source_geometry_authority.SOURCE_EVIDENCE_ROLE
            or not _valid_sha256(handle._artwork_identity_sha256)
            or type(handle._path) is not path_type
            or type(handle._source_root) is not path_type
            or type(handle._repository_root) is not path_type
            or not _valid_sha256(handle._identity_commitment_sha256)
        ):
            return False
        expected = _handle_identity_commitment(
            artwork_identity_sha256=handle._artwork_identity_sha256,
            size_cm=handle.size_cm,
            source_sha256=handle.source_sha256,
            source_extent_px=handle.source_extent_px,
            source_role=handle.source_role,
            path=handle._path,
            source_root=handle._source_root,
            repository_root=handle._repository_root,
        )
        return handle._identity_commitment_sha256 == expected
    except (AttributeError, TypeError, ValueError, OSError, UnicodeError):
        return False


def _handle_set_commitment(
    *,
    artwork_identity_sha256: object,
    handles: object,
) -> str:
    try:
        if (
            not _valid_sha256(artwork_identity_sha256)
            or type(handles) is not tuple
            or len(handles) != 6
        ):
            raise ValueError
        commitments: list[str] = []
        for handle in handles:
            if (
                type(handle) is not VerifiedSourceHandle
                or not _valid_sha256(handle._identity_commitment_sha256)
            ):
                raise ValueError
            commitments.append(handle._identity_commitment_sha256)
        payload = json.dumps(
            {
                "artwork_identity_sha256": artwork_identity_sha256,
                "ordered_handle_identity_commitments": commitments,
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return sha256(payload).hexdigest()


def _physical_collision_key(path: Path) -> str:
    return os.path.normcase(os.path.normpath(os.fspath(path))).casefold()


def _is_within(candidate: Path, root: Path, *, allow_equal: bool) -> bool:
    try:
        relative = candidate.relative_to(root)
    except ValueError:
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


def _require_regular_unlinked_file(path: Path, code: str) -> os.stat_result:
    try:
        status = os.lstat(path)
    except OSError:
        raise _error(code) from None
    if not stat.S_ISREG(status.st_mode) or _is_reparse_point(path, status):
        raise _error(SOURCE_FILE_UNSAFE if code == SOURCE_FILE_UNAVAILABLE else code)
    return status


def _file_identity(status: os.stat_result) -> tuple[int, int, int]:
    """Return only identity fields stable across Windows lstat/fstat."""

    device = getattr(status, "st_dev", None)
    inode = getattr(status, "st_ino", None)
    size = getattr(status, "st_size", None)
    if (
        type(device) is not int
        or type(inode) is not int
        or type(size) is not int
        or device <= 0
        or inode <= 0
        or size < 0
    ):
        raise _error(SOURCE_FILE_UNSAFE)
    return device, inode, size


def _require_safe_chain(source_root: Path, target: Path) -> None:
    if not _is_within(target, source_root, allow_equal=False):
        raise _error(SOURCE_PATH_INVALID)
    try:
        if _is_reparse_point(source_root):
            raise _error(SOURCE_ROOT_UNSAFE)
        current = source_root
        for part in target.relative_to(source_root).parts:
            current = current / part
            if _is_reparse_point(current):
                raise _error(SOURCE_FILE_UNSAFE)
    except SourceLocatorError:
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
        return [_plain_json_clone(item, depth + 1) for item in value]
    if type(value) is dict:
        cloned: dict[str, object] = {}
        for key, item in value.items():
            if type(key) is not str:
                raise _error(PRODUCT_CATALOG_INVALID)
            cloned[key] = _plain_json_clone(item, depth + 1)
        return cloned
    raise _error(PRODUCT_CATALOG_INVALID)


def _reject_json_constant(_value: str) -> object:
    raise _error(LOCATOR_JSON_INVALID)


def _new_selection(path: Path, source: str) -> SourceLocatorSelection:
    result = object.__new__(SourceLocatorSelection)
    object.__setattr__(result, "path", path)
    object.__setattr__(result, "source", source)
    object.__setattr__(result, "_capability", _SELECTION_CAPABILITY)
    return result


def select_source_locator_path(
    explicit: str | os.PathLike[str] | None,
) -> SourceLocatorSelection:
    """Select one exact local locator without enumerating the environment."""

    raw: str | os.PathLike[str] | None
    source: str
    if explicit is not None:
        if not isinstance(explicit, (str, os.PathLike)):
            raise _error(LOCATOR_SELECTION_REQUIRED)
        raw = explicit
        source = "cli"
    else:
        raw = os.getenv(LOCATOR_ENV)
        source = "environment"
    try:
        raw_text = os.fspath(raw) if raw is not None else None
    except TypeError:
        raise _error(LOCATOR_SELECTION_REQUIRED) from None
    if (
        type(raw_text) is not str
        or raw_text == ""
        or "\x00" in raw_text
    ):
        raise _error(LOCATOR_SELECTION_REQUIRED)
    try:
        candidate = Path(raw_text).expanduser()
        if not candidate.is_absolute():
            raise _error(LOCATOR_FILENAME_INVALID)
        if candidate.name != LOCAL_LOCATOR_FILENAME:
            raise _error(LOCATOR_FILENAME_INVALID)
        resolved = candidate.resolve(strict=True)
    except SourceLocatorError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(LOCATOR_UNAVAILABLE) from None
    _require_regular_unlinked_file(resolved, LOCATOR_UNAVAILABLE)
    return _new_selection(resolved, source)


def _read_locator(selection: SourceLocatorSelection) -> dict[str, object]:
    if (
        type(selection) is not SourceLocatorSelection
        or selection._capability is not _SELECTION_CAPABILITY
    ):
        raise _error(LOCATOR_SELECTION_REQUIRED)
    try:
        status = _require_regular_unlinked_file(
            selection.path,
            LOCATOR_UNAVAILABLE,
        )
        if status.st_size <= 0 or status.st_size > MAX_LOCATOR_BYTES:
            raise _error(LOCATOR_JSON_INVALID)
        text = selection.path.read_bytes().decode("utf-8")
        payload = json.loads(
            text,
            object_pairs_hook=_strict_json_object,
            parse_constant=_reject_json_constant,
        )
    except SourceLocatorError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        raise _error(LOCATOR_JSON_INVALID) from None
    if type(payload) is not dict:
        raise _error(LOCATOR_SCHEMA_INVALID)
    return payload


def _resolve_repository_root(value: object) -> Path:
    if not isinstance(value, (str, os.PathLike)):
        raise _error(SOURCE_ROOT_INVALID)
    try:
        root = Path(value).resolve(strict=True)
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(SOURCE_ROOT_INVALID) from None
    if not root.is_dir():
        raise _error(SOURCE_ROOT_INVALID)
    return root


def _resolve_source_root(value: object, *, repository_root: Path) -> Path:
    if type(value) is not str or not value or value != value.strip() or "\x00" in value:
        raise _error(SOURCE_ROOT_INVALID)
    try:
        candidate = Path(value)
        if not candidate.is_absolute():
            raise _error(SOURCE_ROOT_INVALID)
        root = candidate.resolve(strict=True)
    except SourceLocatorError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise _error(SOURCE_ROOT_INVALID) from None
    try:
        filesystem_root = Path(root.anchor).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise _error(SOURCE_ROOT_UNSAFE) from None
    try:
        root_unsafe = (
            not root.is_dir()
            or root == filesystem_root
            or _paths_overlap(root, repository_root)
            or _is_reparse_point(root)
        )
    except OSError:
        raise _error(SOURCE_ROOT_UNSAFE) from None
    if root_unsafe:
        raise _error(SOURCE_ROOT_UNSAFE)
    marker = root / CONTROLLED_ROOT_MARKER
    try:
        marker_resolved = marker.resolve(strict=True)
        if marker_resolved.parent != root:
            raise _error(SOURCE_ROOT_UNSAFE)
        _require_regular_unlinked_file(marker_resolved, SOURCE_ROOT_UNSAFE)
        marker_text = marker_resolved.read_bytes().decode("utf-8")
    except SourceLocatorError:
        raise
    except (OSError, UnicodeError, RuntimeError, ValueError):
        raise _error(SOURCE_ROOT_UNSAFE) from None
    if marker_text != CONTROLLED_ROOT_MARKER_TEXT:
        raise _error(SOURCE_ROOT_UNSAFE)
    return root


def _resolve_source_path(source_root: Path, value: object) -> Path:
    if type(value) is not str or not value or value != value.strip() or "\x00" in value:
        raise _error(SOURCE_PATH_INVALID)
    try:
        relative = Path(value)
        if relative.is_absolute() or relative.drive or relative.root:
            raise _error(SOURCE_PATH_INVALID)
        if any(part in {"", ".", ".."} for part in relative.parts):
            raise _error(SOURCE_PATH_INVALID)
        lexical = source_root / relative
        resolved = lexical.resolve(strict=True)
    except SourceLocatorError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise _error(SOURCE_FILE_UNAVAILABLE) from None
    _require_safe_chain(source_root, lexical)
    if not _is_within(resolved, source_root, allow_equal=False):
        raise _error(SOURCE_PATH_INVALID)
    if resolved.suffix.casefold() not in SUPPORTED_SOURCE_SUFFIXES:
        raise _error(SOURCE_FORMAT_UNSUPPORTED)
    _require_regular_unlinked_file(resolved, SOURCE_FILE_UNAVAILABLE)
    return resolved


def _png_extent(content: bytes) -> tuple[int, int]:
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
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
        if end > len(content) or not all(
            (65 <= byte <= 90) or (97 <= byte <= 122) for byte in chunk_type
        ) or not 65 <= chunk_type[2] <= 90:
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
    return (width, height)


def _inspect_source(
    path: Path,
    *,
    source_root: Path,
) -> tuple[str, tuple[int, int], bytes]:
    _require_safe_chain(source_root, path)
    before = _require_regular_unlinked_file(path, SOURCE_FILE_UNAVAILABLE)
    if before.st_size <= 0 or before.st_size > MAX_SOURCE_BYTES:
        raise _error(SOURCE_FILE_UNSAFE)
    before_identity = _file_identity(before)
    try:
        with path.open("rb") as handle:
            opened = os.fstat(handle.fileno())
            if (
                not stat.S_ISREG(opened.st_mode)
                or _file_identity(opened) != before_identity
            ):
                raise _error(SOURCE_FILE_UNSAFE)
            content = handle.read(MAX_SOURCE_BYTES + 1)
            after_read = os.fstat(handle.fileno())
    except SourceLocatorError:
        raise
    except OSError:
        raise _error(SOURCE_FILE_UNAVAILABLE) from None
    try:
        _require_safe_chain(source_root, path)
        after = _require_regular_unlinked_file(path, SOURCE_FILE_UNAVAILABLE)
        resolved_after = path.resolve(strict=True)
    except SourceLocatorError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise _error(SOURCE_FILE_UNAVAILABLE) from None
    if (
        _file_identity(after_read) != before_identity
        or _file_identity(after) != before_identity
        or _physical_collision_key(resolved_after) != _physical_collision_key(path)
        or len(content) != before.st_size
        or len(content) > MAX_SOURCE_BYTES
    ):
        raise _error(SOURCE_FILE_UNSAFE)
    extent = _png_extent(content)
    return sha256(content).hexdigest(), extent, content


def _validated_record_shape(value: object) -> tuple[
    tuple[int, int], str, str, tuple[int, int], str
]:
    if type(value) is not dict or set(value) != {
        "size_cm",
        "relative_path",
        "sha256",
        "width_px",
        "height_px",
        "role",
    }:
        raise _error(RECORD_SET_INVALID)
    raw_size = value["size_cm"]
    if (
        type(raw_size) is not list
        or len(raw_size) != 2
        or any(type(part) is not int or part <= 0 for part in raw_size)
    ):
        raise _error(RECORD_SET_INVALID)
    digest = value["sha256"]
    if (
        type(digest) is not str
        or len(digest) != 64
        or digest != digest.casefold()
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise _error(RECORD_SET_INVALID)
    width_px = value["width_px"]
    height_px = value["height_px"]
    if (
        type(width_px) is not int
        or type(height_px) is not int
        or width_px <= 0
        or height_px <= 0
        or width_px > MAX_SOURCE_DIMENSION_PX
        or height_px > MAX_SOURCE_DIMENSION_PX
        or width_px * height_px > MAX_SOURCE_PIXELS
    ):
        raise _error(RECORD_SET_INVALID)
    role = value["role"]
    if (
        type(role) is not str
        or role != source_geometry_authority.SOURCE_EVIDENCE_ROLE
    ):
        raise _error(RECORD_SET_INVALID)
    return (
        (raw_size[0], raw_size[1]),
        value["relative_path"],
        digest,
        (width_px, height_px),
        role,
    )


def _new_handle(
    *,
    artwork_identity_sha256: str,
    size_cm: tuple[int, int],
    source_sha256: str,
    source_extent_px: tuple[int, int],
    source_role: str,
    path: Path,
    source_root: Path,
    repository_root: Path,
) -> VerifiedSourceHandle:
    result = object.__new__(VerifiedSourceHandle)
    values = {
        "size_cm": size_cm,
        "source_sha256": source_sha256,
        "source_extent_px": source_extent_px,
        "source_role": source_role,
        "_path": path,
        "_source_root": source_root,
        "_repository_root": repository_root,
        "_artwork_identity_sha256": artwork_identity_sha256,
        "_identity_commitment_sha256": _handle_identity_commitment(
            artwork_identity_sha256=artwork_identity_sha256,
            size_cm=size_cm,
            source_sha256=source_sha256,
            source_extent_px=source_extent_px,
            source_role=source_role,
            path=path,
            source_root=source_root,
            repository_root=repository_root,
        ),
        "_capability": _HANDLE_CAPABILITY,
    }
    for key, value in values.items():
        object.__setattr__(result, key, value)
    return result


def _new_plan(**values: object) -> PerSizeSourceLocatorPlan:
    result = object.__new__(PerSizeSourceLocatorPlan)
    for key, value in values.items():
        object.__setattr__(result, key, value)
    object.__setattr__(result, "_capability", _PLAN_CAPABILITY)
    return result


def validate_per_size_source_locator(
    selection: SourceLocatorSelection,
    *,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    repository_root: str | os.PathLike[str],
) -> PerSizeSourceLocatorPlan:
    """Resolve six local source files while granting no content or render approval."""

    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except Exception:
        raise _error(PHYSICAL_PLAN_INVALID) from None
    repository = _resolve_repository_root(repository_root)
    payload = _read_locator(selection)
    if set(payload) != {"version", "artwork_id", "source_root", "records"}:
        raise _error(LOCATOR_SCHEMA_INVALID)
    if payload["version"] != SOURCE_LOCATOR_VERSION:
        raise _error(LOCATOR_SCHEMA_INVALID)
    artwork_id = payload["artwork_id"]
    if (
        type(artwork_id) is not str
        or artwork_id == ""
        or artwork_id.isspace()
        or artwork_id != physical.artwork_id
    ):
        raise _error(ARTWORK_ID_MISMATCH)
    artwork_identity_sha256 = _artwork_identity_commitment(
        artwork_id,
        code=ARTWORK_ID_MISMATCH,
    )
    raw_records = payload["records"]
    if type(raw_records) is not list or len(raw_records) != 6:
        raise _error(RECORD_SET_INVALID)

    parsed_records = tuple(
        _validated_record_shape(raw_record) for raw_record in raw_records
    )
    parsed_sizes = tuple(sorted(item[0] for item in parsed_records))
    if len(set(parsed_sizes)) != 6 or parsed_sizes != physical.sizes_cm:
        raise _error(RECORD_SET_INVALID)
    source_root = _resolve_source_root(
        payload["source_root"],
        repository_root=repository,
    )

    handles: list[VerifiedSourceHandle] = []
    evidence: list[source_geometry_authority.SourceRasterEvidence] = []
    collision_keys: set[str] = set()
    resolved_paths: list[Path] = []
    for (
        size_cm,
        relative_path,
        expected_digest,
        expected_extent,
        role,
    ) in parsed_records:
        path = _resolve_source_path(source_root, relative_path)
        collision_key = _physical_collision_key(path)
        if collision_key in collision_keys:
            raise _error(SOURCE_PATH_INVALID)
        collision_keys.add(collision_key)
        try:
            if any(os.path.samefile(path, previous) for previous in resolved_paths):
                raise _error(SOURCE_PATH_INVALID)
        except SourceLocatorError:
            raise
        except OSError:
            raise _error(SOURCE_FILE_UNAVAILABLE) from None
        resolved_paths.append(path)
        actual_digest, actual_extent, _content = _inspect_source(
            path,
            source_root=source_root,
        )
        if actual_digest != expected_digest:
            raise _error(SOURCE_HASH_MISMATCH)
        if actual_extent != expected_extent:
            raise _error(SOURCE_DIMENSIONS_MISMATCH)
        handles.append(
            _new_handle(
                artwork_identity_sha256=artwork_identity_sha256,
                size_cm=size_cm,
                source_sha256=actual_digest,
                source_extent_px=actual_extent,
                source_role=role,
                path=path,
                source_root=source_root,
                repository_root=repository,
            )
        )
        evidence.append(
            source_geometry_authority.SourceRasterEvidence(
                size_cm=size_cm,
                source_sha256=actual_digest,
                source_extent_px=actual_extent,
                source_role=role,
            )
        )
    try:
        geometry_plan = source_geometry_authority.plan_per_size_source_geometry(
            physical,
            source_evidence=tuple(evidence),
        )
    except source_geometry_authority.SourceGeometryAuthorityError:
        raise _error(SOURCE_GEOMETRY_INCOMPATIBLE) from None

    ordered_handles = tuple(sorted(handles, key=lambda item: item.size_cm))
    if tuple(item.size_cm for item in ordered_handles) != physical.sizes_cm:
        raise _error(RECORD_SET_INVALID)
    handle_set_commitment_sha256 = _handle_set_commitment(
        artwork_identity_sha256=artwork_identity_sha256,
        handles=ordered_handles,
    )
    result = _new_plan(
        version=SOURCE_LOCATOR_VERSION,
        status=SOURCE_LOCATOR_STATUS,
        binding_matrix_sha256=physical.matrix_sha256,
        format_code=physical.format_code,
        sizes_cm=physical.sizes_cm,
        handles=ordered_handles,
        source_geometry_plan=geometry_plan,
        exact_artwork_identity_matched=True,
        dedicated_source_root_validated=True,
        exact_size_set_validated=True,
        source_files_hash_validated=True,
        source_files_png_container_validated=True,
        source_locator_validated=True,
        source_content_reviewed=False,
        source_provenance_approved=False,
        visual_qa_required=True,
        visual_qa_passed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
        _artwork_identity_sha256=artwork_identity_sha256,
        _handle_set_commitment_sha256=handle_set_commitment_sha256,
    )
    return validate_source_locator_plan(
        result,
        physical_format_plan=physical,
    )


def validate_source_locator_against_product_catalog(
    selection: SourceLocatorSelection,
    *,
    product_catalog: object,
    repository_root: str | os.PathLike[str],
) -> PerSizeSourceLocatorPlan:
    """Select one exact bound product from the locator without exposing its ID."""

    catalog_value = _plain_json_clone(product_catalog)
    if type(catalog_value) is not dict:
        raise _error(PRODUCT_CATALOG_INVALID)
    try:
        catalog = data_authority.validate_product_catalog(catalog_value)
    except data_authority.DataAuthorityError:
        raise _error(PRODUCT_CATALOG_INVALID) from None
    payload = _read_locator(selection)
    if set(payload) != {"version", "artwork_id", "source_root", "records"}:
        raise _error(LOCATOR_SCHEMA_INVALID)
    if payload.get("version") != SOURCE_LOCATOR_VERSION:
        raise _error(LOCATOR_SCHEMA_INVALID)
    artwork_id = payload.get("artwork_id")
    artworks = catalog.get("artworks")
    if (
        type(artwork_id) is not str
        or artwork_id == ""
        or artwork_id.isspace()
        or type(artworks) is not dict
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
    return validate_per_size_source_locator(
        selection,
        physical_format_plan=physical,
        repository_root=repository_root,
    )


def validate_source_locator_plan(
    value: object,
    *,
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> PerSizeSourceLocatorPlan:
    """Strictly validate the in-memory locator plan before later consumption."""

    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except Exception:
        raise _error(PHYSICAL_PLAN_INVALID) from None
    expected_artwork_identity_sha256 = _artwork_identity_commitment(
        physical.artwork_id,
        code=INTERNAL_INVARIANT_FAILED,
    )
    if (
        type(value) is not PerSizeSourceLocatorPlan
        or getattr(value, "_capability", None) is not _PLAN_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    plan = value
    actual_artwork_identity_sha256 = getattr(
        plan,
        "_artwork_identity_sha256",
        None,
    )
    actual_handle_set_commitment_sha256 = getattr(
        plan,
        "_handle_set_commitment_sha256",
        None,
    )
    try:
        invalid = (
            type(plan.version) is not str
            or plan.version != SOURCE_LOCATOR_VERSION
            or type(plan.status) is not str
            or plan.status != SOURCE_LOCATOR_STATUS
            or type(plan.binding_matrix_sha256) is not str
            or not _valid_sha256(plan.binding_matrix_sha256)
            or plan.binding_matrix_sha256 != physical.matrix_sha256
            or type(plan.format_code) is not str
            or plan.format_code != physical.format_code
            or type(plan.sizes_cm) is not tuple
            or len(plan.sizes_cm) != 6
            or any(
                type(size) is not tuple
                or len(size) != 2
                or any(type(part) is not int or part <= 0 for part in size)
                for size in plan.sizes_cm
            )
            or plan.sizes_cm != physical.sizes_cm
            or type(actual_artwork_identity_sha256) is not str
            or len(actual_artwork_identity_sha256) != 64
            or actual_artwork_identity_sha256
            != actual_artwork_identity_sha256.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in actual_artwork_identity_sha256
            )
            or actual_artwork_identity_sha256
            != expected_artwork_identity_sha256
            or not _valid_sha256(actual_handle_set_commitment_sha256)
            or type(plan.handles) is not tuple
            or len(plan.handles) != 6
            or type(plan.source_geometry_plan)
            is not source_geometry_authority.PerSizeSourceGeometryPlan
            or plan.exact_artwork_identity_matched is not True
            or plan.dedicated_source_root_validated is not True
            or plan.exact_size_set_validated is not True
            or plan.source_files_hash_validated is not True
            or plan.source_files_png_container_validated is not True
            or plan.source_locator_validated is not True
            or plan.source_content_reviewed is not False
            or plan.source_provenance_approved is not False
            or plan.visual_qa_required is not True
            or plan.visual_qa_passed is not False
            or plan.render_execution_allowed is not False
            or plan.release_execution_allowed is not False
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    evidence: list[source_geometry_authority.SourceRasterEvidence] = []
    collision_keys: set[str] = set()
    source_roots: set[Path] = set()
    repository_roots: set[Path] = set()
    for handle in plan.handles:
        if (
            not _handle_shape_valid(handle)
            or handle._artwork_identity_sha256
            != expected_artwork_identity_sha256
        ):
            raise _error(INTERNAL_INVARIANT_FAILED)
        collision_key = _physical_collision_key(handle._path)
        if collision_key in collision_keys:
            raise _error(INTERNAL_INVARIANT_FAILED)
        collision_keys.add(collision_key)
        source_roots.add(handle._source_root)
        repository_roots.add(handle._repository_root)
        evidence.append(
            source_geometry_authority.SourceRasterEvidence(
                size_cm=handle.size_cm,
                source_sha256=handle.source_sha256,
                source_extent_px=handle.source_extent_px,
                source_role=handle.source_role,
            )
        )
    if (
        tuple(handle.size_cm for handle in plan.handles) != physical.sizes_cm
        or len(source_roots) != 1
        or len(repository_roots) != 1
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    expected_handle_set_commitment_sha256 = _handle_set_commitment(
        artwork_identity_sha256=expected_artwork_identity_sha256,
        handles=plan.handles,
    )
    if (
        actual_handle_set_commitment_sha256
        != expected_handle_set_commitment_sha256
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        rebuilt = source_geometry_authority.plan_per_size_source_geometry(
            physical,
            source_evidence=tuple(evidence),
        )
    except source_geometry_authority.SourceGeometryAuthorityError:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    return _new_plan(
        version=SOURCE_LOCATOR_VERSION,
        status=SOURCE_LOCATOR_STATUS,
        binding_matrix_sha256=physical.matrix_sha256,
        format_code=physical.format_code,
        sizes_cm=physical.sizes_cm,
        handles=plan.handles,
        source_geometry_plan=rebuilt,
        exact_artwork_identity_matched=True,
        dedicated_source_root_validated=True,
        exact_size_set_validated=True,
        source_files_hash_validated=True,
        source_files_png_container_validated=True,
        source_locator_validated=True,
        source_content_reviewed=False,
        source_provenance_approved=False,
        visual_qa_required=True,
        visual_qa_passed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
        _artwork_identity_sha256=expected_artwork_identity_sha256,
        _handle_set_commitment_sha256=expected_handle_set_commitment_sha256,
    )


def read_verified_source_bytes(handle: VerifiedSourceHandle) -> VerifiedSourcePayload:
    """Recheck one exact file at point of use and return bytes without rendering."""

    if (
        not _handle_shape_valid(handle)
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        checked_root = _resolve_source_root(
            os.fspath(handle._source_root),
            repository_root=handle._repository_root,
        )
        if checked_root != handle._source_root:
            raise _error(POINT_OF_USE_CHANGED)
        digest, extent, content = _inspect_source(
            handle._path,
            source_root=checked_root,
        )
    except SourceLocatorError as exc:
        if exc.code == INTERNAL_INVARIANT_FAILED:
            raise
        raise _error(POINT_OF_USE_CHANGED) from None
    except (AttributeError, TypeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if digest != handle.source_sha256 or extent != handle.source_extent_px:
        raise _error(POINT_OF_USE_CHANGED)
    result = object.__new__(VerifiedSourcePayload)
    values = {
        "size_cm": handle.size_cm,
        "source_sha256": digest,
        "source_extent_px": extent,
        "point_of_use_bytes_verified": True,
        "source_content_reviewed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "content": content,
        "_capability": _PAYLOAD_CAPABILITY,
    }
    for key, value in values.items():
        object.__setattr__(result, key, value)
    return validate_verified_source_payload(result)


def validate_verified_source_payload(value: object) -> VerifiedSourcePayload:
    """Strictly revalidate a point-of-use payload without path access."""

    if (
        type(value) is not VerifiedSourcePayload
        or getattr(value, "_capability", None) is not _PAYLOAD_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    payload = value
    try:
        invalid = (
            type(payload.size_cm) is not tuple
            or len(payload.size_cm) != 2
            or any(type(part) is not int or part <= 0 for part in payload.size_cm)
            or type(payload.source_sha256) is not str
            or len(payload.source_sha256) != 64
            or payload.source_sha256 != payload.source_sha256.casefold()
            or any(
                character not in "0123456789abcdef"
                for character in payload.source_sha256
            )
            or type(payload.source_extent_px) is not tuple
            or len(payload.source_extent_px) != 2
            or any(
                type(part) is not int or part <= 0
                for part in payload.source_extent_px
            )
            or payload.point_of_use_bytes_verified is not True
            or payload.source_content_reviewed is not False
            or payload.render_execution_allowed is not False
            or payload.release_execution_allowed is not False
            or type(payload.content) is not bytes
            or not payload.content
            or len(payload.content) > MAX_SOURCE_BYTES
        )
    except (AttributeError, TypeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        extent = _png_extent(payload.content)
    except SourceLocatorError:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if (
        extent != payload.source_extent_px
        or sha256(payload.content).hexdigest() != payload.source_sha256
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    return payload


def safe_source_locator_summary(value: PerSizeSourceLocatorPlan) -> dict[str, object]:
    """Return an aggregate-only representation with no path or artwork identity."""

    if (
        type(value) is not PerSizeSourceLocatorPlan
        or value._capability is not _PLAN_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    return {
        "version": value.version,
        "status": value.status,
        "format_code": value.format_code,
        "source_count": len(value.handles),
        "distinct_source_digest_count": len(
            {item.source_sha256 for item in value.handles}
        ),
        "exact_artwork_identity_matched": value.exact_artwork_identity_matched,
        "source_locator_validated": value.source_locator_validated,
        "source_content_reviewed": value.source_content_reviewed,
        "source_provenance_approved": value.source_provenance_approved,
        "visual_qa_passed": value.visual_qa_passed,
        "render_execution_allowed": value.render_execution_allowed,
        "release_execution_allowed": value.release_execution_allowed,
    }
