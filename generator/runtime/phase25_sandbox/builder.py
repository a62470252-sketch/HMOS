"""Pure external-manifest and exact-path preparation contracts.

No function here opens a path. A later reviewed Win32 inspector must obtain
Known Folder and same-handle evidence. This phase accepts only synthetic mock
objects and keeps the operational builder locked.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import PurePosixPath, PureWindowsPath
import re

from . import errors
from . import trusted_pins


MANIFEST_SCHEMA = "hmos.phase25.bundle-manifest.v1"
MAX_MANIFEST_BYTES = 1_048_576
MAX_BUNDLE_FILES = 4096
MAX_RELATIVE_PATH_LENGTH = 240

ALLOWED_FILE_ROLES = frozenset(
    {
        "cpython_runtime",
        "python_path_config",
        "numpy_runtime",
        "opencv_runtime",
        "synthetic_worker",
        "license_notice",
        "sbom",
    }
)
REQUIRED_EXACT_FILES = {
    "python.exe": "cpython_runtime",
    "python3.dll": "cpython_runtime",
    "python313.dll": "cpython_runtime",
    "python313.zip": "cpython_runtime",
    "python313._pth": "python_path_config",
    "phase25_synthetic_worker.py": "synthetic_worker",
    "notices/cpython-LICENSE.txt": "license_notice",
    "notices/numpy-LICENSE.txt": "license_notice",
    "notices/opencv-python-headless-LICENSE.txt": "license_notice",
    "SBOM.spdx.json": "sbom",
}

_COMPONENT = re.compile(r"[A-Za-z0-9_.+-]+\Z")
_DRIVE_ABSOLUTE = re.compile(r"[A-Z]:\\[^\x00]*\Z")
_RESERVED_COMPONENTS = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{number}" for number in range(1, 10)}
    | {f"LPT{number}" for number in range(1, 10)}
)


def _deny_opaque_serialization(*_args: object, **_kwargs: object) -> "None":
    raise TypeError(errors.OPAQUE_SERIALIZATION_DENIED)


class _OpaqueValue:
    __slots__ = ()
    __copy__ = _deny_opaque_serialization
    __deepcopy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("opaque preparation value is immutable")


class ManifestFile(_OpaqueValue):
    __slots__ = ("relative_path", "role", "size_bytes", "sha256")

    def __init__(self, relative_path: str, role: str, size_bytes: int, sha256: str):
        object.__setattr__(self, "relative_path", relative_path)
        object.__setattr__(self, "role", role)
        object.__setattr__(self, "size_bytes", size_bytes)
        object.__setattr__(self, "sha256", sha256)

    def __repr__(self) -> str:
        return "ManifestFile(status='OPAQUE_PINNED_FILE')"


class ParsedManifest(_OpaqueValue):
    __slots__ = (
        "raw_sha256",
        "bundle_tree_sha256",
        "external_manifest_path",
        "bundle_root",
        "appcontainer_moniker",
        "files",
    )

    def __init__(
        self,
        *,
        raw_sha256: str,
        bundle_tree_sha256: str,
        external_manifest_path: str,
        bundle_root: str,
        appcontainer_moniker: str,
        files: tuple[ManifestFile, ...],
    ) -> None:
        object.__setattr__(self, "raw_sha256", raw_sha256)
        object.__setattr__(self, "bundle_tree_sha256", bundle_tree_sha256)
        object.__setattr__(self, "external_manifest_path", external_manifest_path)
        object.__setattr__(self, "bundle_root", bundle_root)
        object.__setattr__(self, "appcontainer_moniker", appcontainer_moniker)
        object.__setattr__(self, "files", files)

    def __repr__(self) -> str:
        count = len(self.files) if type(self.files) is tuple else 0
        return f"ParsedManifest(file_count={count!r})"


class KnownFolderEvidence(_OpaqueValue):
    __slots__ = (
        "requested_local_appdata",
        "final_local_appdata",
        "obtained_from_known_folder_api",
        "is_directory",
        "is_reparse_point",
        "reparse_ancestor_count",
        "stable_identity",
        "forbidden_roots",
        "forbidden_roots_derived",
    )

    def __init__(
        self,
        *,
        requested_local_appdata: str,
        final_local_appdata: str,
        obtained_from_known_folder_api: bool,
        is_directory: bool,
        is_reparse_point: bool,
        reparse_ancestor_count: int,
        stable_identity: bool,
        forbidden_roots: tuple[str, ...],
        forbidden_roots_derived: bool,
    ) -> None:
        for name, value in locals().copy().items():
            if name != "self":
                object.__setattr__(self, name, value)

    def __repr__(self) -> str:
        return "KnownFolderEvidence(status='OPAQUE_KNOWN_FOLDER_EVIDENCE')"


class ExternalManifestEvidence(_OpaqueValue):
    __slots__ = (
        "requested_path",
        "final_path",
        "content",
        "size_bytes",
        "sha256",
        "is_regular_file",
        "is_reparse_point",
        "reparse_ancestor_count",
        "stable_file_identity",
        "digest_from_same_handle",
    )

    def __init__(
        self,
        *,
        requested_path: str,
        final_path: str,
        content: bytes,
        size_bytes: int,
        sha256: str,
        is_regular_file: bool,
        is_reparse_point: bool,
        reparse_ancestor_count: int,
        stable_file_identity: bool,
        digest_from_same_handle: bool,
    ) -> None:
        for name, value in locals().copy().items():
            if name != "self":
                object.__setattr__(self, name, value)

    def __repr__(self) -> str:
        return "ExternalManifestEvidence(status='OPAQUE_SAME_HANDLE_EVIDENCE')"


class BundleFileEvidence(_OpaqueValue):
    __slots__ = (
        "relative_path",
        "requested_path",
        "final_path",
        "size_bytes",
        "sha256",
        "is_regular_file",
        "is_reparse_point",
        "reparse_ancestor_count",
        "stable_file_identity",
        "digest_from_same_handle",
        "link_count",
        "volume_serial_number",
        "file_id_128",
        "alternate_data_stream_count",
        "inspection_handle_held_through_prelaunch",
    )

    def __init__(
        self,
        *,
        relative_path: str,
        requested_path: str,
        final_path: str,
        size_bytes: int,
        sha256: str,
        is_regular_file: bool,
        is_reparse_point: bool,
        reparse_ancestor_count: int,
        stable_file_identity: bool,
        digest_from_same_handle: bool,
        link_count: int,
        volume_serial_number: int,
        file_id_128: bytes,
        alternate_data_stream_count: int,
        inspection_handle_held_through_prelaunch: bool,
    ) -> None:
        for name, value in locals().copy().items():
            if name != "self":
                object.__setattr__(self, name, value)

    def __repr__(self) -> str:
        return "BundleFileEvidence(status='OPAQUE_SAME_HANDLE_EVIDENCE')"


class BundleDirectoryEvidence(_OpaqueValue):
    __slots__ = (
        "relative_path",
        "requested_path",
        "final_path",
        "is_directory",
        "is_reparse_point",
        "stable_identity",
    )

    def __init__(
        self,
        *,
        relative_path: str,
        requested_path: str,
        final_path: str,
        is_directory: bool,
        is_reparse_point: bool,
        stable_identity: bool,
    ) -> None:
        for name, value in locals().copy().items():
            if name != "self":
                object.__setattr__(self, name, value)

    def __repr__(self) -> str:
        return "BundleDirectoryEvidence(status='OPAQUE_DIRECTORY_EVIDENCE')"


class BundleInventoryEvidence(_OpaqueValue):
    __slots__ = (
        "requested_root",
        "final_root",
        "root_is_directory",
        "root_is_reparse_point",
        "root_stable_identity",
        "files",
        "directories",
    )

    def __init__(
        self,
        *,
        requested_root: str,
        final_root: str,
        root_is_directory: bool,
        root_is_reparse_point: bool,
        root_stable_identity: bool,
        files: tuple[BundleFileEvidence, ...],
        directories: tuple[BundleDirectoryEvidence, ...],
    ) -> None:
        for name, value in locals().copy().items():
            if name != "self":
                object.__setattr__(self, name, value)

    def __repr__(self) -> str:
        count = len(self.files) if type(self.files) is tuple else 0
        return f"BundleInventoryEvidence(file_count={count!r})"


class PreparedBundle(_OpaqueValue):
    __slots__ = (
        "manifest_sha256",
        "bundle_tree_sha256",
        "bundle_root",
        "python_executable",
        "worker_entrypoint",
        "appcontainer_moniker",
        "file_count",
        "directory_count",
        "exact_paths_verified",
        "non_reparse_verified",
        "external_manifest_verified",
        "real_execution_allowed",
    )

    def __init__(self, **values: object) -> None:
        if set(values) != set(self.__slots__):
            errors.fail(errors.UNEXPECTED_FAILURE)
        for name in self.__slots__:
            object.__setattr__(self, name, values[name])

    def __repr__(self) -> str:
        return (
            "PreparedBundle(status='SYNTHETIC_EVIDENCE_VALIDATED', "
            f"file_count={self.file_count!r}, real_execution_allowed=False)"
        )


_DERIVED_BUILD_CAPABILITY = object()


class DerivedBuildEvidence(_OpaqueValue):
    """Mock of output deterministically derived from pinned archives/bytes."""

    __slots__ = (
        "manifest_sha256",
        "bundle_tree_sha256",
        "worker_sha256",
        "source_archives_exact",
        "fixed_generated_bytes_exact",
        "deterministic_extraction_policy_validated",
        "full_file_set_derived",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("derived build evidence is created internally")

    def __repr__(self) -> str:
        return "DerivedBuildEvidence(status='OPAQUE_ARCHIVE_DERIVED_OUTPUT')"


def _new_derived_build_evidence_for_mocked_tests(
    *, manifest_sha256: str, bundle_tree_sha256: str, worker_sha256: str
) -> DerivedBuildEvidence:
    if (
        not _is_sha256(manifest_sha256)
        or not _is_sha256(bundle_tree_sha256)
        or not _is_sha256(worker_sha256)
    ):
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    result = object.__new__(DerivedBuildEvidence)
    values = {
        "manifest_sha256": manifest_sha256,
        "bundle_tree_sha256": bundle_tree_sha256,
        "worker_sha256": worker_sha256,
        "source_archives_exact": True,
        "fixed_generated_bytes_exact": True,
        "deterministic_extraction_policy_validated": True,
        "full_file_set_derived": True,
        "_capability": _DERIVED_BUILD_CAPABILITY,
    }
    for name, value in values.items():
        object.__setattr__(result, name, value)
    return result


def _validate_derived_build_evidence(value: object) -> DerivedBuildEvidence:
    if (
        type(value) is not DerivedBuildEvidence
        or getattr(value, "_capability", None) is not _DERIVED_BUILD_CAPABILITY
        or not _is_sha256(value.manifest_sha256)
        or not _is_sha256(value.bundle_tree_sha256)
        or not _is_sha256(value.worker_sha256)
        or value.source_archives_exact is not True
        or value.fixed_generated_bytes_exact is not True
        or value.deterministic_extraction_policy_validated is not True
        or value.full_file_set_derived is not True
    ):
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    return value


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _validate_component(value: str) -> None:
    stem = value.split(".", 1)[0].upper()
    if (
        not value
        or not _COMPONENT.fullmatch(value)
        or value.endswith((".", " "))
        or stem in _RESERVED_COMPONENTS
    ):
        errors.fail(errors.PATH_INVALID)


def validate_absolute_windows_path(value: object) -> str:
    """Accept one canonical drive-absolute DOS path; reject aliases and UNC."""

    if (
        type(value) is not str
        or not value
        or len(value) > 32_000
        or not _DRIVE_ABSOLUTE.fullmatch(value)
        or value.startswith(("\\\\", "\\?\\", "\\.\\"))
        or "/" in value
        or value.endswith(("\\", ".", " "))
    ):
        errors.fail(errors.PATH_INVALID)
    path = PureWindowsPath(value)
    if str(path) != value or not path.is_absolute() or len(path.parts) < 2:
        errors.fail(errors.PATH_INVALID)
    for part in path.parts[1:]:
        _validate_component(part)
    return value


def validate_relative_bundle_path(value: object) -> str:
    """Accept one canonical forward-slash manifest path below the bundle."""

    if (
        type(value) is not str
        or not value
        or len(value) > MAX_RELATIVE_PATH_LENGTH
        or "\\" in value
        or "\x00" in value
    ):
        errors.fail(errors.PATH_INVALID)
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or str(path) != value or any(
        part in {"", ".", ".."} for part in path.parts
    ):
        errors.fail(errors.PATH_INVALID)
    for part in path.parts:
        _validate_component(part)
    return value


def _validate_relative_windows_id(value: object) -> str:
    if type(value) is not str or not value or "/" in value or "\x00" in value:
        errors.fail(errors.PATH_INVALID)
    path = PureWindowsPath(value)
    if path.is_absolute() or str(path) != value or any(
        part in {"", ".", ".."} for part in path.parts
    ):
        errors.fail(errors.PATH_INVALID)
    for part in path.parts:
        _validate_component(part)
    return value


def exact_bundle_path(bundle_root: str, relative_path: str) -> str:
    root = PureWindowsPath(validate_absolute_windows_path(bundle_root))
    relative = PurePosixPath(validate_relative_bundle_path(relative_path))
    result = str(root.joinpath(*relative.parts))
    validate_absolute_windows_path(result)
    if not _is_strictly_contained(result, bundle_root):
        errors.fail(errors.PATH_INVALID)
    return result


def _windows_key(value: str) -> str:
    return str(PureWindowsPath(value)).casefold()


def _same_windows_path(left: str, right: str) -> bool:
    return _windows_key(left) == _windows_key(right)


def _is_strictly_contained(candidate: str, root: str) -> bool:
    return _windows_key(candidate).startswith(_windows_key(root) + "\\")


def _derive_local_paths(evidence: KnownFolderEvidence) -> tuple[str, str]:
    if type(evidence) is not KnownFolderEvidence:
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    requested = validate_absolute_windows_path(evidence.requested_local_appdata)
    final = validate_absolute_windows_path(evidence.final_local_appdata)
    if (
        not _same_windows_path(requested, final)
        or evidence.obtained_from_known_folder_api is not True
        or evidence.is_directory is not True
        or evidence.is_reparse_point is not False
        or type(evidence.reparse_ancestor_count) is not int
        or evidence.reparse_ancestor_count != 0
        or evidence.stable_identity is not True
        or type(evidence.forbidden_roots) is not tuple
        or evidence.forbidden_roots_derived is not True
    ):
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    bundle_id = _validate_relative_windows_id(trusted_pins.BUNDLE_RELATIVE_ID)
    manifest_id = _validate_relative_windows_id(trusted_pins.MANIFEST_RELATIVE_ID)
    bundle_root = str(PureWindowsPath(final).joinpath(PureWindowsPath(bundle_id)))
    manifest_path = str(PureWindowsPath(final).joinpath(PureWindowsPath(manifest_id)))
    validate_absolute_windows_path(bundle_root)
    validate_absolute_windows_path(manifest_path)
    if _is_strictly_contained(manifest_path, bundle_root):
        errors.fail(errors.PATH_INVALID)
    seen: set[str] = set()
    for forbidden in evidence.forbidden_roots:
        root = validate_absolute_windows_path(forbidden)
        key = _windows_key(root)
        if key in seen:
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        seen.add(key)
        if (
            _same_windows_path(bundle_root, root)
            or _is_strictly_contained(bundle_root, root)
            or _same_windows_path(manifest_path, root)
            or _is_strictly_contained(manifest_path, root)
        ):
            errors.fail(errors.PATH_INVALID)
    return bundle_root, manifest_path


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if type(key) is not str or key in result:
            errors.fail(errors.MANIFEST_INVALID)
        result[key] = value
    return result


def _reject_float(_value: str) -> None:
    errors.fail(errors.MANIFEST_INVALID)


def _exact_keys(value: object, expected: set[str]) -> dict[str, object]:
    if type(value) is not dict or set(value) != expected:
        errors.fail(errors.MANIFEST_INVALID)
    return value


def _tree_digest(files: tuple[ManifestFile, ...]) -> str:
    digest = hashlib.sha256()
    for item in sorted(files, key=lambda entry: entry.relative_path.casefold()):
        record = (
            item.relative_path
            + "\x00"
            + item.role
            + "\x00"
            + str(item.size_bytes)
            + "\x00"
            + item.sha256
            + "\n"
        )
        digest.update(record.encode("utf-8"))
    return digest.hexdigest()


def _expected_directories(files: tuple[ManifestFile, ...]) -> tuple[str, ...]:
    directories: set[str] = set()
    for item in files:
        parent = PurePosixPath(item.relative_path).parent
        while str(parent) != ".":
            directories.add(str(parent))
            parent = parent.parent
    return tuple(sorted(directories, key=str.casefold))


def _parse_manifest(
    evidence: ExternalManifestEvidence,
    pins: trusted_pins.ReviewedPinSet,
    derived: DerivedBuildEvidence,
    *,
    bundle_root: str,
    manifest_path: str,
) -> ParsedManifest:
    if type(evidence) is not ExternalManifestEvidence:
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    if (
        type(evidence.content) is not bytes
        or not evidence.content
        or len(evidence.content) > MAX_MANIFEST_BYTES
        or evidence.content.startswith(b"\xef\xbb\xbf")
        or type(evidence.size_bytes) is not int
        or evidence.size_bytes != len(evidence.content)
        or not _is_sha256(evidence.sha256)
        or evidence.is_regular_file is not True
        or evidence.is_reparse_point is not False
        or type(evidence.reparse_ancestor_count) is not int
        or evidence.reparse_ancestor_count != 0
        or evidence.stable_file_identity is not True
        or evidence.digest_from_same_handle is not True
    ):
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    requested = validate_absolute_windows_path(evidence.requested_path)
    final = validate_absolute_windows_path(evidence.final_path)
    if not _same_windows_path(requested, manifest_path) or not _same_windows_path(
        final, manifest_path
    ):
        errors.fail(errors.MANIFEST_UNTRUSTED)
    actual_hash = hashlib.sha256(evidence.content).hexdigest()
    if (
        not hmac.compare_digest(actual_hash, evidence.sha256)
        or not hmac.compare_digest(actual_hash, derived.manifest_sha256)
    ):
        errors.fail(errors.MANIFEST_UNTRUSTED)
    try:
        document = json.loads(
            evidence.content.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_float=_reject_float,
            parse_constant=_reject_float,
        )
    except errors.Phase25SandboxError:
        raise
    except (UnicodeError, json.JSONDecodeError, TypeError, ValueError):
        errors.fail(errors.MANIFEST_INVALID)
    top = _exact_keys(
        document,
        {
            "schema",
            "bundle_relative_id",
            "appcontainer_moniker",
            "target",
            "archives",
            "bundle_tree_sha256",
            "files",
        },
    )
    if (
        type(top["schema"]) is not str
        or top["schema"] != MANIFEST_SCHEMA
        or type(top["bundle_relative_id"]) is not str
        or top["bundle_relative_id"] != trusted_pins.BUNDLE_RELATIVE_ID
        or type(top["appcontainer_moniker"]) is not str
        or top["appcontainer_moniker"] != pins.appcontainer_moniker
        or not _is_sha256(top["bundle_tree_sha256"])
        or not hmac.compare_digest(
            top["bundle_tree_sha256"], derived.bundle_tree_sha256
        )
    ):
        errors.fail(errors.MANIFEST_UNTRUSTED)
    _validate_target(top["target"])
    _validate_archives(top["archives"], pins)
    files = _validate_files(top["files"], derived)
    actual_tree = _tree_digest(files)
    if not hmac.compare_digest(actual_tree, derived.bundle_tree_sha256):
        errors.fail(errors.MANIFEST_UNTRUSTED)
    return ParsedManifest(
        raw_sha256=actual_hash,
        bundle_tree_sha256=actual_tree,
        external_manifest_path=manifest_path,
        bundle_root=bundle_root,
        appcontainer_moniker=pins.appcontainer_moniker,
        files=files,
    )


def _validate_target(value: object) -> None:
    target = _exact_keys(value, {"cpython", "numpy", "opencv"})
    expected = {
        "cpython": (trusted_pins.CPYTHON_VERSION, trusted_pins.CPYTHON_DISTRIBUTION_TAG),
        "numpy": (trusted_pins.NUMPY_VERSION, trusted_pins.NUMPY_WHEEL_TAG),
        "opencv": (trusted_pins.OPENCV_VERSION, trusted_pins.OPENCV_WHEEL_TAG),
    }
    for artifact_id, (version, distribution) in expected.items():
        item = _exact_keys(target[artifact_id], {"version", "distribution_tag"})
        if (
            type(item["version"]) is not str
            or type(item["distribution_tag"]) is not str
            or item["version"] != version
            or item["distribution_tag"] != distribution
        ):
            errors.fail(errors.MANIFEST_UNTRUSTED)


def _validate_archives(value: object, pins: trusted_pins.ReviewedPinSet) -> None:
    if type(value) is not list or len(value) != 3:
        errors.fail(errors.MANIFEST_INVALID)
    pin_by_id = {pin.artifact_id: pin for pin in pins.archives}
    seen: set[str] = set()
    expected_keys = {
        "artifact_id",
        "package",
        "version",
        "distribution_tag",
        "filename",
        "source_url",
        "size_bytes",
        "sha256",
    }
    for raw in value:
        item = _exact_keys(raw, expected_keys)
        if any(type(item[key]) is not str for key in expected_keys - {"size_bytes"}):
            errors.fail(errors.MANIFEST_INVALID)
        if type(item["size_bytes"]) is not int:
            errors.fail(errors.MANIFEST_INVALID)
        artifact_id = item["artifact_id"]
        if artifact_id not in pin_by_id or artifact_id in seen:
            errors.fail(errors.MANIFEST_INVALID)
        pin = pin_by_id[artifact_id]
        expected = {
            "artifact_id": pin.artifact_id,
            "package": pin.package,
            "version": pin.version,
            "distribution_tag": pin.distribution_tag,
            "filename": pin.filename,
            "source_url": pin.source_url,
            "size_bytes": pin.size_bytes,
            "sha256": pin.sha256,
        }
        if item != expected:
            errors.fail(errors.MANIFEST_UNTRUSTED)
        seen.add(artifact_id)
    if seen != set(pin_by_id):
        errors.fail(errors.MANIFEST_INVALID)


def _validate_files(
    value: object, derived: DerivedBuildEvidence
) -> tuple[ManifestFile, ...]:
    if type(value) is not list or not len(REQUIRED_EXACT_FILES) <= len(value) <= MAX_BUNDLE_FILES:
        errors.fail(errors.MANIFEST_INVALID)
    result: list[ManifestFile] = []
    path_keys: set[str] = set()
    role_counts = {role: 0 for role in ALLOWED_FILE_ROLES}
    for raw in value:
        item = _exact_keys(raw, {"path", "role", "size_bytes", "sha256"})
        relative_path = validate_relative_bundle_path(item["path"])
        role = item["role"]
        size_bytes = item["size_bytes"]
        digest = item["sha256"]
        path_key = relative_path.casefold()
        if (
            type(role) is not str
            or role not in ALLOWED_FILE_ROLES
            or type(size_bytes) is not int
            or size_bytes < 0
            or not _is_sha256(digest)
            or path_key in path_keys
        ):
            errors.fail(errors.MANIFEST_INVALID)
        path_keys.add(path_key)
        role_counts[role] += 1
        result.append(ManifestFile(relative_path, role, size_bytes, digest))
    component_paths = {
        tuple(part.casefold() for part in PurePosixPath(item.relative_path).parts)
        for item in result
    }
    for parts in component_paths:
        for length in range(1, len(parts)):
            if parts[:length] in component_paths:
                errors.fail(errors.MANIFEST_INVALID)
    by_path = {item.relative_path: item for item in result}
    for exact_path, exact_role in REQUIRED_EXACT_FILES.items():
        item = by_path.get(exact_path)
        if item is None or item.role != exact_role:
            errors.fail(errors.MANIFEST_UNTRUSTED)
    if role_counts["numpy_runtime"] < 1 or role_counts["opencv_runtime"] < 1:
        errors.fail(errors.MANIFEST_UNTRUSTED)
    worker = by_path["phase25_synthetic_worker.py"]
    if not hmac.compare_digest(worker.sha256, derived.worker_sha256):
        errors.fail(errors.MANIFEST_UNTRUSTED)
    return tuple(result)


def _validate_inventory(manifest: ParsedManifest, inventory: BundleInventoryEvidence) -> None:
    if type(inventory) is not BundleInventoryEvidence:
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    requested_root = validate_absolute_windows_path(inventory.requested_root)
    final_root = validate_absolute_windows_path(inventory.final_root)
    if (
        not _same_windows_path(requested_root, manifest.bundle_root)
        or not _same_windows_path(final_root, manifest.bundle_root)
        or inventory.root_is_directory is not True
        or inventory.root_is_reparse_point is not False
        or inventory.root_stable_identity is not True
        or type(inventory.files) is not tuple
        or len(inventory.files) != len(manifest.files)
        or type(inventory.directories) is not tuple
    ):
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    manifest_by_key = {item.relative_path.casefold(): item for item in manifest.files}
    seen: set[str] = set()
    seen_file_ids: set[tuple[int, bytes]] = set()
    for evidence in inventory.files:
        if type(evidence) is not BundleFileEvidence:
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        relative = validate_relative_bundle_path(evidence.relative_path)
        key = relative.casefold()
        item = manifest_by_key.get(key)
        expected_path = exact_bundle_path(manifest.bundle_root, relative)
        requested_path = validate_absolute_windows_path(evidence.requested_path)
        final_path = validate_absolute_windows_path(evidence.final_path)
        identity = (evidence.volume_serial_number, evidence.file_id_128)
        if (
            item is None
            or key in seen
            or not _same_windows_path(requested_path, expected_path)
            or not _same_windows_path(final_path, expected_path)
            or type(evidence.size_bytes) is not int
            or evidence.size_bytes != item.size_bytes
            or not _is_sha256(evidence.sha256)
            or not hmac.compare_digest(evidence.sha256, item.sha256)
            or evidence.is_regular_file is not True
            or evidence.is_reparse_point is not False
            or type(evidence.reparse_ancestor_count) is not int
            or evidence.reparse_ancestor_count != 0
            or evidence.stable_file_identity is not True
            or evidence.digest_from_same_handle is not True
            or type(evidence.link_count) is not int
            or evidence.link_count != 1
            or type(evidence.volume_serial_number) is not int
            or not 0 <= evidence.volume_serial_number <= 0xFFFFFFFFFFFFFFFF
            or type(evidence.file_id_128) is not bytes
            or len(evidence.file_id_128) != 16
            or identity in seen_file_ids
            or type(evidence.alternate_data_stream_count) is not int
            or evidence.alternate_data_stream_count != 0
            or evidence.inspection_handle_held_through_prelaunch is not True
        ):
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        seen.add(key)
        seen_file_ids.add(identity)
    if seen != set(manifest_by_key):
        errors.fail(errors.FILE_EVIDENCE_INVALID)

    expected_directories = set(_expected_directories(manifest.files))
    seen_directories: set[str] = set()
    for evidence in inventory.directories:
        if type(evidence) is not BundleDirectoryEvidence:
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        relative = validate_relative_bundle_path(evidence.relative_path)
        key = relative.casefold()
        expected_path = exact_bundle_path(manifest.bundle_root, relative)
        requested_path = validate_absolute_windows_path(evidence.requested_path)
        final_path = validate_absolute_windows_path(evidence.final_path)
        if (
            relative not in expected_directories
            or key in seen_directories
            or not _same_windows_path(requested_path, expected_path)
            or not _same_windows_path(final_path, expected_path)
            or evidence.is_directory is not True
            or evidence.is_reparse_point is not False
            or evidence.stable_identity is not True
        ):
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        seen_directories.add(key)
    if seen_directories != {item.casefold() for item in expected_directories}:
        errors.fail(errors.FILE_EVIDENCE_INVALID)


def prepare_bundle_from_mocked_evidence(
    *,
    known_folder_evidence: KnownFolderEvidence,
    manifest_evidence: ExternalManifestEvidence,
    inventory_evidence: BundleInventoryEvidence,
    pins: trusted_pins.ReviewedPinSet,
    derived_build_evidence: DerivedBuildEvidence,
) -> PreparedBundle:
    """Validate synthetic/mocked evidence; this performs no filesystem access."""

    if type(pins) is not trusted_pins.ReviewedPinSet:
        errors.fail(errors.PINS_UNAVAILABLE)
    pins = trusted_pins._new_pin_set_for_validation(
        appcontainer_moniker=pins.appcontainer_moniker,
        archives=pins.archives,
    )
    derived = _validate_derived_build_evidence(derived_build_evidence)
    bundle_root, manifest_path = _derive_local_paths(known_folder_evidence)
    manifest = _parse_manifest(
        manifest_evidence,
        pins,
        derived,
        bundle_root=bundle_root,
        manifest_path=manifest_path,
    )
    _validate_inventory(manifest, inventory_evidence)
    return PreparedBundle(
        manifest_sha256=manifest.raw_sha256,
        bundle_tree_sha256=manifest.bundle_tree_sha256,
        bundle_root=manifest.bundle_root,
        python_executable=exact_bundle_path(manifest.bundle_root, "python.exe"),
        worker_entrypoint=exact_bundle_path(
            manifest.bundle_root, "phase25_synthetic_worker.py"
        ),
        appcontainer_moniker=manifest.appcontainer_moniker,
        file_count=len(manifest.files),
        directory_count=len(_expected_directories(manifest.files)),
        exact_paths_verified=True,
        non_reparse_verified=True,
        external_manifest_verified=True,
        real_execution_allowed=False,
    )


def prepare_reviewed_bundle() -> "None":
    """Operational entry point remains locked even after pins are populated."""

    trusted_pins.reviewed_pin_set()
    errors.fail(errors.PREPARATION_ONLY)
