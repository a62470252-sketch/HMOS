from __future__ import annotations

from hashlib import sha256
import os
from pathlib import Path
import stat


class SlideAssetError(ValueError):
    """Fixed, value-free failure at the slide-template byte boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


ASSET_CONTRACT_VERSION = "1.0"
ASSET_STATUS = "SLIDE_ASSET_BYTES_PINNED_NO_RENDER"
PAYLOAD_STATUS = "SLIDE_ASSET_POINT_OF_USE_BYTES_VERIFIED_NO_RENDER"
SUPPORTED_ASSET_SUFFIXES = frozenset({".png"})
SUPPORTED_ASSET_ROLES = frozenset({"template", "lighting_template"})
MAX_ASSET_BYTES = 104_857_600
WINDOWS_FORBIDDEN_FILENAME_CHARACTERS = frozenset('<>:"/\\|?*')
WINDOWS_RESERVED_FILENAME_STEMS = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{index}" for index in range(1, 10)}
    | {f"LPT{index}" for index in range(1, 10)}
)

ASSET_INPUT_INVALID = "SA001_ASSET_INPUT_INVALID"
ASSET_BASE_INVALID = "SA002_ASSET_BASE_INVALID"
ASSET_PATH_INVALID = "SA003_ASSET_PATH_INVALID"
ASSET_UNAVAILABLE = "SA004_ASSET_UNAVAILABLE"
ASSET_PATH_UNSAFE = "SA005_ASSET_PATH_UNSAFE"
ASSET_FORMAT_UNSUPPORTED = "SA006_ASSET_FORMAT_UNSUPPORTED"
ASSET_EXPECTED_DIGEST_INVALID = "SA007_EXPECTED_DIGEST_INVALID"
ASSET_BYTES_CHANGED = "SA008_ASSET_BYTES_CHANGED"
ASSET_INTERNAL_INVARIANT = "SA009_INTERNAL_INVARIANT"

_HANDLE_CAPABILITY = object()
_PAYLOAD_CAPABILITY = object()
_NATIVE_PATH_TYPE = type(Path())


class VerifiedSlideAssetHandle:
    """Immutable local handle whose repr never exposes a path or digest."""

    __slots__ = (
        "version",
        "status",
        "role",
        "sha256",
        "size_bytes",
        "point_of_use_required",
        "render_execution_allowed",
        "release_execution_allowed",
        "_base",
        "_relative",
        "_resolved",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified slide asset handles are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified slide asset handle is immutable")

    def __repr__(self) -> str:
        return (
            "VerifiedSlideAssetHandle("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"role={self.role!r}, "
            "sha256='<verified>', "
            f"size_bytes={self.size_bytes!r}, "
            f"point_of_use_required={self.point_of_use_required!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __eq__(self, other: object) -> bool:
        return (
            type(other) is VerifiedSlideAssetHandle
            and self._capability is _HANDLE_CAPABILITY
            and other._capability is _HANDLE_CAPABILITY
            and self.version == other.version
            and self.status == other.status
            and self.role == other.role
            and self.sha256 == other.sha256
            and self.size_bytes == other.size_bytes
            and self.point_of_use_required == other.point_of_use_required
            and self.render_execution_allowed == other.render_execution_allowed
            and self.release_execution_allowed == other.release_execution_allowed
            and self._base == other._base
            and self._relative == other._relative
            and self._resolved == other._resolved
        )

    def __deepcopy__(self, _memo: object) -> VerifiedSlideAssetHandle:
        return self


class VerifiedSlideAssetPayload:
    """The exact verified bytes consumed by a future image decoder."""

    __slots__ = (
        "version",
        "status",
        "role",
        "sha256",
        "size_bytes",
        "point_of_use_bytes_verified",
        "render_execution_allowed",
        "release_execution_allowed",
        "content",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("verified slide asset payloads are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("verified slide asset payload is immutable")

    def __repr__(self) -> str:
        return (
            "VerifiedSlideAssetPayload("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"role={self.role!r}, "
            "sha256='<verified>', "
            f"size_bytes={self.size_bytes!r}, "
            f"point_of_use_bytes_verified={self.point_of_use_bytes_verified!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> VerifiedSlideAssetPayload:
        return self


def _error(code: str) -> SlideAssetError:
    return SlideAssetError(code)


def _valid_digest(value: object) -> str:
    if (
        type(value) is not str
        or len(value) != 64
        or value != value.casefold()
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise _error(ASSET_EXPECTED_DIGEST_INVALID)
    return value


def _is_within(candidate: Path, root: Path, *, allow_equal: bool) -> bool:
    try:
        relative = candidate.relative_to(root)
    except ValueError:
        return False
    return allow_equal or bool(relative.parts)


def _is_reparse_point(
    path: Path,
    status: os.stat_result | None = None,
) -> bool:
    if status is None:
        status = os.lstat(path)
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    attributes = getattr(status, "st_file_attributes", 0)
    return stat.S_ISLNK(status.st_mode) or bool(attributes & flag)


def _resolved_base(value: object) -> Path:
    if type(value) is not _NATIVE_PATH_TYPE:
        raise _error(ASSET_BASE_INVALID)
    try:
        base = value.resolve(strict=True)
        status = os.lstat(base)
    except (OSError, RuntimeError, ValueError):
        raise _error(ASSET_BASE_INVALID) from None
    if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(base, status):
        raise _error(ASSET_BASE_INVALID)
    return base


def _resolved_asset(base: Path, relative_value: object) -> tuple[str, Path]:
    if (
        type(relative_value) is not str
        or not relative_value
        or relative_value != relative_value.strip()
        or "\x00" in relative_value
    ):
        raise _error(ASSET_PATH_INVALID)
    relative = Path(relative_value)
    if (
        relative.is_absolute()
        or relative.drive
        or relative.root
        or any(part in {"", ".", ".."} for part in relative.parts)
    ):
        raise _error(ASSET_PATH_INVALID)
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
            raise _error(ASSET_PATH_INVALID)
    if relative.suffix.casefold() not in SUPPORTED_ASSET_SUFFIXES:
        raise _error(ASSET_FORMAT_UNSUPPORTED)
    lexical = base / relative
    try:
        current = base
        for part in relative.parts:
            current = current / part
            status = os.lstat(current)
            if _is_reparse_point(current, status):
                raise _error(ASSET_PATH_UNSAFE)
        resolved = lexical.resolve(strict=True)
        status = os.lstat(resolved)
    except SlideAssetError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise _error(ASSET_UNAVAILABLE) from None
    if not _is_within(resolved, base, allow_equal=False):
        raise _error(ASSET_PATH_INVALID)
    if not stat.S_ISREG(status.st_mode) or _is_reparse_point(resolved, status):
        raise _error(ASSET_PATH_UNSAFE)
    return relative_value, resolved


def _stable_bytes(path: Path) -> tuple[bytes, os.stat_result]:
    try:
        before = os.lstat(path)
        if (
            not stat.S_ISREG(before.st_mode)
            or _is_reparse_point(path, before)
            or before.st_size <= 0
            or before.st_size > MAX_ASSET_BYTES
        ):
            raise _error(ASSET_PATH_UNSAFE)
        content = path.read_bytes()
        after = os.lstat(path)
    except SlideAssetError:
        raise
    except OSError:
        raise _error(ASSET_UNAVAILABLE) from None
    identity_fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    if (
        len(content) != before.st_size
        or any(getattr(before, key, None) != getattr(after, key, None) for key in identity_fields)
        or _is_reparse_point(path, after)
    ):
        raise _error(ASSET_BYTES_CHANGED)
    return content, after


def _new_handle(
    *,
    base: Path,
    relative: str,
    resolved: Path,
    role: str,
    digest: str,
    size_bytes: int,
) -> VerifiedSlideAssetHandle:
    result = object.__new__(VerifiedSlideAssetHandle)
    values = {
        "version": ASSET_CONTRACT_VERSION,
        "status": ASSET_STATUS,
        "role": role,
        "sha256": digest,
        "size_bytes": size_bytes,
        "point_of_use_required": True,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_base": base,
        "_relative": relative,
        "_resolved": resolved,
        "_capability": _HANDLE_CAPABILITY,
    }
    for key, value in values.items():
        object.__setattr__(result, key, value)
    return result


def pin_slide_asset(
    *,
    base: Path,
    relative_path: object,
    role: object,
) -> VerifiedSlideAssetHandle:
    """Hash one exact contained asset without granting render permission."""

    if type(role) is not str or role not in SUPPORTED_ASSET_ROLES:
        raise _error(ASSET_INPUT_INVALID)
    resolved_base = _resolved_base(base)
    relative, resolved = _resolved_asset(resolved_base, relative_path)
    content, status = _stable_bytes(resolved)
    return _new_handle(
        base=resolved_base,
        relative=relative,
        resolved=resolved,
        role=role,
        digest=sha256(content).hexdigest(),
        size_bytes=status.st_size,
    )


def bind_expected_slide_asset(
    *,
    base: Path,
    relative_path: object,
    role: object,
    expected_sha256: object,
) -> VerifiedSlideAssetHandle:
    """Require an existing preflight digest before any path or file access."""

    expected = _valid_digest(expected_sha256)
    handle = pin_slide_asset(
        base=base,
        relative_path=relative_path,
        role=role,
    )
    if handle.sha256 != expected:
        raise _error(ASSET_BYTES_CHANGED)
    return handle


def validate_slide_asset_handle(value: object) -> VerifiedSlideAssetHandle:
    if (
        type(value) is not VerifiedSlideAssetHandle
        or value._capability is not _HANDLE_CAPABILITY
    ):
        raise _error(ASSET_INTERNAL_INVARIANT)
    handle = value
    try:
        digest = _valid_digest(handle.sha256)
    except (AttributeError, SlideAssetError):
        raise _error(ASSET_INTERNAL_INVARIANT) from None
    if (
        type(handle.version) is not str
        or handle.version != ASSET_CONTRACT_VERSION
        or type(handle.status) is not str
        or handle.status != ASSET_STATUS
        or type(handle.role) is not str
        or handle.role not in SUPPORTED_ASSET_ROLES
        or digest != handle.sha256
        or type(handle.size_bytes) is not int
        or not 0 < handle.size_bytes <= MAX_ASSET_BYTES
        or handle.point_of_use_required is not True
        or handle.render_execution_allowed is not False
        or handle.release_execution_allowed is not False
        or type(handle._base) is not _NATIVE_PATH_TYPE
        or type(handle._relative) is not str
        or type(handle._resolved) is not _NATIVE_PATH_TYPE
    ):
        raise _error(ASSET_INTERNAL_INVARIANT)
    return handle


def read_verified_slide_asset_bytes(
    value: object,
) -> VerifiedSlideAssetPayload:
    """Recheck one asset and return the exact bytes a decoder must consume."""

    try:
        handle = validate_slide_asset_handle(value)
        checked_base = _resolved_base(handle._base)
        relative, resolved = _resolved_asset(checked_base, handle._relative)
        if (
            checked_base != handle._base
            or relative != handle._relative
            or resolved != handle._resolved
        ):
            raise _error(ASSET_BYTES_CHANGED)
        content, status = _stable_bytes(resolved)
        digest = sha256(content).hexdigest()
    except SlideAssetError as error:
        if error.code == ASSET_INTERNAL_INVARIANT:
            raise
        raise _error(ASSET_BYTES_CHANGED) from None
    if digest != handle.sha256 or status.st_size != handle.size_bytes:
        raise _error(ASSET_BYTES_CHANGED)
    result = object.__new__(VerifiedSlideAssetPayload)
    values = {
        "version": ASSET_CONTRACT_VERSION,
        "status": PAYLOAD_STATUS,
        "role": handle.role,
        "sha256": digest,
        "size_bytes": status.st_size,
        "point_of_use_bytes_verified": True,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "content": content,
        "_capability": _PAYLOAD_CAPABILITY,
    }
    for key, item in values.items():
        object.__setattr__(result, key, item)
    return result


def safe_slide_asset_summary(value: object) -> dict[str, object]:
    handle = validate_slide_asset_handle(value)
    return {
        "version": handle.version,
        "status": handle.status,
        "role": handle.role,
        "size_bytes": handle.size_bytes,
        "point_of_use_required": handle.point_of_use_required,
        "render_execution_allowed": handle.render_execution_allowed,
        "release_execution_allowed": handle.release_execution_allowed,
    }
