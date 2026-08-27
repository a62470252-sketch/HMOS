from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


LOCATOR_ENV = "HMOS_BINDING_LOCATOR"
LOCATOR_VERSION = "2.0"
LEGACY_LOCATOR_VERSION = "1.0"
LOCAL_LOCATOR_FILENAME = "source_locator.local.json"
COMMON_LOCATOR_PATH_KEYS = frozenset(
    {
        "authoritative_source_root",
        "generator_runtime_root",
        "profile_staging_root",
        "product_registry_file",
        "profiles_root",
        "repository_root",
        "upload_catalog_directory",
    }
)
LOCATOR_PATH_KEYS_BY_VERSION = {
    LEGACY_LOCATOR_VERSION: COMMON_LOCATOR_PATH_KEYS | {"wb_export_file"},
    LOCATOR_VERSION: COMMON_LOCATOR_PATH_KEYS | {"wb_export_directory"},
}
LOCATOR_HASH_KEYS = frozenset({"product_registry_file"})
APPLY_LIFECYCLE = "BLOCKED_PENDING_ACCEPTED_TRANSACTIONAL_APPLIER"
PROFILE_STAGING_MARKER = ".hmos-local-profile-staging-root"
PROFILE_STAGING_MARKER_BYTES = b"HMOS LOCAL PROFILE STAGING ONLY\n"


class BindingSafetyError(RuntimeError):
    """A redacted, stable failure that never carries a local path or data value."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class LocatorError(BindingSafetyError):
    pass


class TransactionError(BindingSafetyError):
    pass


class DuplicateJsonKeyError(ValueError):
    pass


@dataclass(frozen=True)
class LocatorSelection:
    path: Path
    source: str


@dataclass(frozen=True)
class LocalLocators:
    locator_version: str
    authoritative_source_root: Path
    generator_runtime_root: Path
    product_registry_file: Path
    product_registry_expected_sha256: str
    profile_staging_root: Path
    profiles_root: Path
    repository_root: Path
    upload_catalog_directory: Path
    wb_export_file: Path | None
    wb_export_directory: Path | None


@dataclass(frozen=True)
class PlannedWrite:
    target: Path
    content: bytes
    expected_before_sha256: str | None


@dataclass(frozen=True)
class TransactionPlan:
    writes: tuple[PlannedWrite, ...]
    summary: Mapping[str, object]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError("JSON object contains a duplicate key")
        result[key] = value
    return result


def strict_json_loads(text: str):
    return json.loads(text, object_pairs_hook=_unique_json_object)


def _redacted_error(error_type, code: str, message: str):
    return error_type(code, message)


def _resolve_named_path(value: object, field: str) -> Path:
    if not isinstance(value, str) or not value:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_PATH_INVALID",
            f"locator field {field} must contain one absolute local path",
        )
    if value.startswith("<") or "${" in value:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_PLACEHOLDER_ACTIVE",
            f"locator field {field} still contains a placeholder",
        )
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        raise _redacted_error(
            LocatorError,
            "LOCATOR_PATH_NOT_ABSOLUTE",
            f"locator field {field} must contain one absolute local path",
        )
    try:
        return candidate.resolve(strict=False)
    except OSError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_PATH_UNRESOLVED",
            f"locator field {field} cannot be resolved",
        ) from None


def _is_within(path: Path, parent: Path, *, allow_equal: bool = True) -> bool:
    try:
        relative = path.relative_to(parent)
    except ValueError:
        return False
    return allow_equal or relative != Path(".")


def _paths_overlap(first: Path, second: Path) -> bool:
    return _is_within(first, second, allow_equal=True) or _is_within(
        second, first, allow_equal=True
    )


def physical_path_collision_key(path: Path) -> str:
    """Return one conservative Windows-safe identity for a physical path."""

    try:
        resolved = path.resolve(strict=False)
    except OSError:
        raise _redacted_error(
            TransactionError,
            "PHYSICAL_PATH_UNRESOLVED",
            "one physical path cannot be resolved safely",
        ) from None
    return os.path.normcase(os.path.normpath(os.fspath(resolved))).casefold()


def _require_directory(path: Path, field: str) -> None:
    if not path.is_dir():
        raise _redacted_error(
            LocatorError,
            "LOCATOR_DIRECTORY_UNAVAILABLE",
            f"locator directory {field} is unavailable",
        )


def _require_file(path: Path, field: str) -> None:
    if not path.is_file():
        raise _redacted_error(
            LocatorError,
            "LOCATOR_FILE_UNAVAILABLE",
            f"locator file {field} is unavailable",
        )


def _require_contained(
    path: Path,
    parent: Path,
    field: str,
    *,
    allow_equal: bool = False,
) -> None:
    if not _is_within(path, parent, allow_equal=allow_equal):
        raise _redacted_error(
            LocatorError,
            "LOCATOR_CONTAINMENT_FAILED",
            f"locator field {field} is outside its declared local root",
        )


def select_locator_path(explicit: str | Path | None) -> LocatorSelection:
    """Select exactly one named locator path without enumerating the environment."""

    if explicit is not None and os.fspath(explicit) != "":
        raw_path = os.fspath(explicit)
        source = "cli"
    else:
        environment_path = os.environ.get(LOCATOR_ENV)
        if environment_path in (None, ""):
            raise _redacted_error(
                LocatorError,
                "LOCATOR_NOT_SELECTED",
                f"binding locator must be supplied by --locator or {LOCATOR_ENV}",
            )
        raw_path = environment_path
        source = "environment"
    try:
        selected = Path(raw_path).expanduser().resolve(strict=False)
    except OSError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_UNRESOLVED",
            "selected binding locator cannot be resolved",
        ) from None
    if selected.name != LOCAL_LOCATOR_FILENAME:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_FILENAME_INVALID",
            "selected binding locator must use the ignored local locator filename",
        )
    if not selected.is_file():
        raise _redacted_error(
            LocatorError,
            "LOCATOR_UNAVAILABLE",
            "selected binding locator file is unavailable",
        )
    return LocatorSelection(path=selected, source=source)


def load_locators(selection: LocatorSelection) -> LocalLocators:
    try:
        payload = strict_json_loads(selection.path.read_text(encoding="utf-8-sig"))
    except DuplicateJsonKeyError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_JSON_DUPLICATE_KEY",
            "binding locator contains a duplicate JSON key",
        ) from None
    except json.JSONDecodeError as exc:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_JSON_INVALID",
            f"binding locator contains invalid JSON at line {exc.lineno}, column {exc.colno}",
        ) from None
    except UnicodeError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_ENCODING_INVALID",
            "binding locator is not valid UTF-8 text",
        ) from None
    except OSError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_UNREADABLE",
            "binding locator file cannot be read",
        ) from None

    if not isinstance(payload, dict) or set(payload) != {
        "version",
        "paths",
        "expected_sha256",
    }:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_SCHEMA_INVALID",
            "binding locator must contain only version, paths, and expected_sha256",
        )
    locator_version = payload.get("version")
    if locator_version not in LOCATOR_PATH_KEYS_BY_VERSION:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_VERSION_UNSUPPORTED",
            "binding locator version is unsupported",
        )
    required_path_keys = LOCATOR_PATH_KEYS_BY_VERSION[locator_version]
    raw_paths = payload.get("paths")
    raw_hashes = payload.get("expected_sha256")
    if not isinstance(raw_paths, dict) or set(raw_paths) != required_path_keys:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_PATH_SCHEMA_INVALID",
            "binding locator paths do not match the required local path contract",
        )
    if not isinstance(raw_hashes, dict) or set(raw_hashes) != LOCATOR_HASH_KEYS:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_HASH_SCHEMA_INVALID",
            "binding locator hashes do not match the required artifact contract",
        )

    paths = {
        key: _resolve_named_path(raw_paths[key], key)
        for key in required_path_keys
    }
    expected_registry_sha256 = raw_hashes["product_registry_file"]
    if not isinstance(expected_registry_sha256, str) or not re.fullmatch(
        r"[0-9A-Fa-f]{64}", expected_registry_sha256
    ):
        raise _redacted_error(
            LocatorError,
            "LOCATOR_HASH_INVALID",
            "product registry expected SHA-256 must contain 64 hexadecimal characters",
        )
    expected_registry_sha256 = expected_registry_sha256.casefold()

    for field in (
        "authoritative_source_root",
        "generator_runtime_root",
        "profile_staging_root",
        "profiles_root",
        "repository_root",
        "upload_catalog_directory",
    ):
        _require_directory(paths[field], field)
    if locator_version == LOCATOR_VERSION:
        _require_directory(paths["wb_export_directory"], "wb_export_directory")
    for field in ("product_registry_file",):
        _require_file(paths[field], field)
    if locator_version == LEGACY_LOCATOR_VERSION:
        _require_file(paths["wb_export_file"], "wb_export_file")

    profile_staging_root = paths["profile_staging_root"]
    filesystem_root = Path(profile_staging_root.anchor).resolve(strict=False)
    if profile_staging_root == filesystem_root:
        raise _redacted_error(
            LocatorError,
            "PROFILE_STAGING_ROOT_TOO_BROAD",
            "profile_staging_root cannot be a filesystem root",
        )
    if _paths_overlap(profile_staging_root, paths["repository_root"]):
        raise _redacted_error(
            LocatorError,
            "PROFILE_STAGING_REPOSITORY_OVERLAP",
            "profile staging must not overlap the canonical tracked repository",
        )
    if _paths_overlap(profile_staging_root, paths["authoritative_source_root"]):
        raise _redacted_error(
            LocatorError,
            "PROFILE_STAGING_SOURCE_OVERLAP",
            "profile staging must not overlap the authoritative source tree",
        )
    try:
        profile_marker = (profile_staging_root / PROFILE_STAGING_MARKER).read_bytes()
    except OSError:
        raise _redacted_error(
            LocatorError,
            "PROFILE_STAGING_MARKER_MISSING",
            "profile_staging_root lacks its dedicated local staging marker",
        ) from None
    if profile_marker != PROFILE_STAGING_MARKER_BYTES:
        raise _redacted_error(
            LocatorError,
            "PROFILE_STAGING_MARKER_INVALID",
            "profile_staging_root has an invalid local staging marker",
        )

    _require_contained(
        paths["upload_catalog_directory"],
        paths["authoritative_source_root"],
        "upload_catalog_directory",
        allow_equal=True,
    )
    wb_export_file = paths.get("wb_export_file")
    wb_export_directory = paths.get("wb_export_directory")
    if wb_export_file is not None:
        _require_contained(
            wb_export_file,
            paths["authoritative_source_root"],
            "wb_export_file",
        )
    if wb_export_directory is not None:
        _require_contained(
            wb_export_directory,
            paths["authoritative_source_root"],
            "wb_export_directory",
            allow_equal=True,
        )
    _require_contained(
        paths["profiles_root"],
        paths["profile_staging_root"],
        "profiles_root",
    )
    if _is_within(
        paths["profiles_root"], paths["repository_root"], allow_equal=True
    ):
        raise _redacted_error(
            LocatorError,
            "PROFILE_ROOT_TRACKED_REPOSITORY_FORBIDDEN",
            "profiles_root must remain outside the canonical tracked repository",
        )
    _require_contained(
        paths["generator_runtime_root"],
        paths["repository_root"],
        "generator_runtime_root",
    )
    _require_contained(
        paths["product_registry_file"],
        paths["repository_root"],
        "product_registry_file",
    )
    for required_name in ("hero.py", "project_generator.py"):
        _require_file(paths["generator_runtime_root"] / required_name, "generator_runtime_root")
    if wb_export_file is not None and wb_export_file.suffix.casefold() != ".xlsx":
        raise _redacted_error(
            LocatorError,
            "LOCATOR_WORKBOOK_TYPE_INVALID",
            "WB export locator must identify one XLSX file",
        )
    if paths["product_registry_file"].suffix.casefold() != ".xlsx":
        raise _redacted_error(
            LocatorError,
            "LOCATOR_REGISTRY_TYPE_INVALID",
            "product registry locator must identify one XLSX file",
        )
    try:
        actual_registry_sha256 = file_sha256(paths["product_registry_file"])
    except OSError:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_REGISTRY_UNREADABLE",
            "product registry locator cannot be verified",
        ) from None
    if actual_registry_sha256 != expected_registry_sha256:
        raise _redacted_error(
            LocatorError,
            "LOCATOR_REGISTRY_HASH_MISMATCH",
            "product registry locator does not match its expected SHA-256",
        )

    return LocalLocators(
        locator_version=locator_version,
        authoritative_source_root=paths["authoritative_source_root"],
        generator_runtime_root=paths["generator_runtime_root"],
        product_registry_file=paths["product_registry_file"],
        product_registry_expected_sha256=expected_registry_sha256,
        profile_staging_root=paths["profile_staging_root"],
        profiles_root=paths["profiles_root"],
        repository_root=paths["repository_root"],
        upload_catalog_directory=paths["upload_catalog_directory"],
        wb_export_file=wb_export_file,
        wb_export_directory=wb_export_directory,
    )


def contained_target(root: Path, *parts: str) -> Path:
    try:
        root_lexical = Path(os.path.abspath(root))
        candidate_lexical = Path(os.path.abspath(root_lexical.joinpath(*parts)))
        root_resolved = root_lexical.resolve(strict=False)
        candidate_resolved = candidate_lexical.resolve(strict=False)
    except OSError:
        raise _redacted_error(
            LocatorError,
            "TARGET_UNRESOLVED",
            "planned target cannot be resolved",
        ) from None
    if not _is_within(candidate_resolved, root_resolved, allow_equal=False):
        raise _redacted_error(
            LocatorError,
            "TARGET_CONTAINMENT_FAILED",
            "planned target is outside its declared local root",
        )
    # Preserve the lexical leaf so planned_write() can detect a symlink or
    # reparse-point target instead of silently following it.
    return candidate_lexical


def _is_reparse_point(status: os.stat_result) -> bool:
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    file_attributes = getattr(status, "st_file_attributes", 0)
    return bool(reparse_flag and file_attributes & reparse_flag)


def require_unaliased_directory(path: Path) -> None:
    try:
        status = path.lstat()
    except OSError:
        raise _redacted_error(
            TransactionError,
            "PLAN_WORKSPACE_UNAVAILABLE",
            "one profile workspace is unavailable during planning",
        ) from None
    if not stat.S_ISDIR(status.st_mode) or _is_reparse_point(status):
        raise _redacted_error(
            TransactionError,
            "PLAN_WORKSPACE_NOT_REGULAR_DIRECTORY",
            "one profile workspace is an unsupported filesystem alias",
        )


def planned_write(target: Path, content: bytes) -> PlannedWrite:
    if not isinstance(content, bytes):
        raise TypeError("planned content must be bytes")
    try:
        status = target.lstat()
    except FileNotFoundError:
        before = None
    except OSError:
        raise _redacted_error(
            TransactionError,
            "PLAN_TARGET_UNREADABLE",
            "one planned target cannot be read",
        ) from None
    else:
        if not stat.S_ISREG(status.st_mode) or _is_reparse_point(status):
            raise _redacted_error(
                TransactionError,
                "PLAN_TARGET_NOT_REGULAR_FILE",
                "one planned target must be absent or an existing regular file",
            )
        try:
            before = file_sha256(target)
        except OSError:
            raise _redacted_error(
                TransactionError,
                "PLAN_TARGET_UNREADABLE",
                "one planned target cannot be read",
            ) from None
    return PlannedWrite(
        target=target.resolve(strict=False),
        content=content,
        expected_before_sha256=before,
    )


SYNTHETIC_TEST_ROOT_PREFIX = "hmos-binding-transaction-test-"
SYNTHETIC_TEST_MARKER = ".hmos-binding-synthetic-test-root"
SYNTHETIC_TEST_MARKER_BYTES = b"HMOS SYNTHETIC TRANSACTION TEST ONLY\n"


def commit_transaction(
    plan: TransactionPlan,
    transaction_root: Path,
) -> None:
    """Production transaction entry point; intentionally always lifecycle-locked."""

    raise _redacted_error(
        TransactionError,
        "APPLY_LOCKED",
        "binding transaction apply remains blocked pending explicit acceptance",
    )


def commit_transaction_for_synthetic_test(
    plan: TransactionPlan,
    transaction_root: Path,
    *,
    fail_after_promotions: int | None = None,
) -> None:
    """Exercise rollback only below a marked, dedicated system-temp test root."""

    _commit_transaction_synthetic(
        plan,
        transaction_root,
        fail_after_promotions=fail_after_promotions,
    )


def _require_synthetic_test_root(transaction_root: Path) -> Path:
    root = transaction_root.resolve(strict=False)
    system_temp = Path(tempfile.gettempdir()).resolve(strict=False)
    if (
        not _is_within(root, system_temp, allow_equal=False)
        or not root.name.startswith(SYNTHETIC_TEST_ROOT_PREFIX)
    ):
        raise _redacted_error(
            TransactionError,
            "SYNTHETIC_TRANSACTION_BOUNDARY_REQUIRED",
            "synthetic transaction requires a dedicated system-temp test root",
        )
    marker = root / SYNTHETIC_TEST_MARKER
    try:
        marker_bytes = marker.read_bytes()
    except OSError:
        raise _redacted_error(
            TransactionError,
            "SYNTHETIC_TRANSACTION_MARKER_MISSING",
            "synthetic transaction test root marker is unavailable",
        ) from None
    if marker_bytes != SYNTHETIC_TEST_MARKER_BYTES:
        raise _redacted_error(
            TransactionError,
            "SYNTHETIC_TRANSACTION_MARKER_INVALID",
            "synthetic transaction test root marker is invalid",
        )
    return root


def _require_marked_profile_staging_root(profile_staging_root: Path) -> Path:
    try:
        root = profile_staging_root.resolve(strict=False)
    except OSError:
        raise _redacted_error(
            TransactionError,
            "PROFILE_PLAN_ROOT_UNRESOLVED",
            "profile-plan staging root cannot be resolved",
        ) from None
    if not root.is_dir():
        raise _redacted_error(
            TransactionError,
            "PROFILE_PLAN_ROOT_UNAVAILABLE",
            "profile-plan staging root is unavailable",
        )
    try:
        marker = (root / PROFILE_STAGING_MARKER).read_bytes()
    except OSError:
        raise _redacted_error(
            TransactionError,
            "PROFILE_PLAN_MARKER_MISSING",
            "profile-plan staging marker is unavailable",
        ) from None
    if marker != PROFILE_STAGING_MARKER_BYTES:
        raise _redacted_error(
            TransactionError,
            "PROFILE_PLAN_MARKER_INVALID",
            "profile-plan staging marker is invalid",
        )
    return root


def validate_profile_plan_read_only(
    plan: TransactionPlan,
    profile_staging_root: Path,
) -> None:
    """Validate a complete profile plan without exposing any mutation path."""

    root = _require_marked_profile_staging_root(profile_staging_root)
    _validate_transaction_plan(plan, root)


def _validate_transaction_plan(plan: TransactionPlan, transaction_root: Path) -> None:
    root = transaction_root.resolve(strict=False)
    if not root.is_dir():
        raise _redacted_error(
            TransactionError,
            "TRANSACTION_ROOT_UNAVAILABLE",
            "transaction root is unavailable",
        )
    targets = [item.target.resolve(strict=False) for item in plan.writes]
    target_keys = [physical_path_collision_key(item.target) for item in plan.writes]
    if len(target_keys) != len(set(target_keys)):
        raise _redacted_error(
            TransactionError,
            "TRANSACTION_TARGET_DUPLICATE",
            "transaction plan contains a duplicate target",
        )
    devices = set()
    for item, target in zip(plan.writes, targets):
        if not _is_within(target, root, allow_equal=False):
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_TARGET_OUTSIDE_ROOT",
                "transaction plan contains a target outside its root",
            )
        if not target.parent.is_dir():
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_PARENT_UNAVAILABLE",
                "transaction target parent is unavailable",
            )
        try:
            original_status = item.target.lstat()
        except FileNotFoundError:
            original_status = None
        except OSError:
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_PRECONDITION_UNREADABLE",
                "transaction target precondition cannot be verified",
            ) from None
        if original_status is not None and (
            not stat.S_ISREG(original_status.st_mode)
            or _is_reparse_point(original_status)
        ):
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_TARGET_NOT_REGULAR_FILE",
                "transaction target must be absent or an existing regular file",
            )
        try:
            devices.add(os.stat(target.parent).st_dev)
            actual_before = file_sha256(target) if target.is_file() else None
        except OSError:
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_PRECONDITION_UNREADABLE",
                "transaction target precondition cannot be verified",
            ) from None
        if actual_before != item.expected_before_sha256:
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_PRECONDITION_CHANGED",
                "transaction target changed after planning",
            )
    if len(devices) > 1:
        raise _redacted_error(
            TransactionError,
            "TRANSACTION_FILESYSTEM_MISMATCH",
            "all transaction targets must use one filesystem",
        )


def _commit_transaction_synthetic(
    plan: TransactionPlan,
    transaction_root: Path,
    *,
    fail_after_promotions: int | None,
) -> None:
    synthetic_root = _require_synthetic_test_root(transaction_root)
    _validate_transaction_plan(plan, synthetic_root)
    transaction_id = uuid.uuid4().hex
    entries: list[dict[str, object]] = []
    try:
        for item in plan.writes:
            target = item.target.resolve(strict=False)
            descriptor, temporary_name = tempfile.mkstemp(
                prefix=f".{target.name}.hmos-binding-",
                suffix=".tmp",
                dir=target.parent,
            )
            temporary = Path(temporary_name)
            try:
                with os.fdopen(descriptor, "wb") as handle:
                    handle.write(item.content)
                    handle.flush()
                    os.fsync(handle.fileno())
            except Exception:
                temporary.unlink(missing_ok=True)
                raise
            entries.append(
                {
                    "target": target,
                    "temporary": temporary,
                    "backup": None,
                    "original_moved": False,
                    "promoted": False,
                }
            )

        promotions = 0
        for entry in entries:
            target = entry["target"]
            temporary = entry["temporary"]
            if not isinstance(target, Path) or not isinstance(temporary, Path):
                raise AssertionError("invalid internal transaction entry")
            if target.exists():
                backup = target.with_name(f".{target.name}.{transaction_id}.bak")
                if backup.exists():
                    raise OSError("transaction backup collision")
                os.replace(target, backup)
                entry["backup"] = backup
                entry["original_moved"] = True
            os.replace(temporary, target)
            entry["promoted"] = True
            promotions += 1
            if (
                fail_after_promotions is not None
                and promotions >= fail_after_promotions
            ):
                raise OSError("synthetic transaction failure")
    except Exception:
        rollback_failed = False
        for entry in reversed(entries):
            target = entry["target"]
            temporary = entry["temporary"]
            backup = entry["backup"]
            if not isinstance(target, Path) or not isinstance(temporary, Path):
                rollback_failed = True
                continue
            try:
                if bool(entry["promoted"]) and target.exists():
                    target.unlink()
                if bool(entry["original_moved"]) and isinstance(backup, Path):
                    if backup.exists():
                        os.replace(backup, target)
                    else:
                        rollback_failed = True
                temporary.unlink(missing_ok=True)
            except OSError:
                rollback_failed = True
        code = "TRANSACTION_ROLLBACK_INCOMPLETE" if rollback_failed else "TRANSACTION_ROLLED_BACK"
        message = (
            "binding transaction failed and rollback is incomplete"
            if rollback_failed
            else "binding transaction failed and all promoted targets were rolled back"
        )
        raise _redacted_error(TransactionError, code, message) from None
    else:
        cleanup_failed = False
        for entry in entries:
            backup = entry["backup"]
            if isinstance(backup, Path):
                try:
                    backup.unlink(missing_ok=True)
                except OSError:
                    cleanup_failed = True
        if cleanup_failed:
            raise _redacted_error(
                TransactionError,
                "TRANSACTION_BACKUP_CLEANUP_FAILED",
                "transaction targets were committed but backup cleanup is incomplete",
            )
    finally:
        for entry in entries:
            temporary = entry["temporary"]
            if isinstance(temporary, Path):
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
