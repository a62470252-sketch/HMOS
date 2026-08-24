"""Verify and launch frozen external dependencies for no-write validation."""

from __future__ import annotations

import contextlib
from dataclasses import dataclass
import hashlib
import importlib
import importlib.metadata
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import unicodedata
from typing import Any, Mapping, Sequence


BINDING_SCHEMA = "hmos.generator.runtime-bundle-binding.v1"
APPLICATION_SITE_SCHEMA = "hmos.generator.application-site-manifest.v1"
LOCAL_BINDING_NAME = "runtime_bundle.local.json"
BINDING_ENVIRONMENT = "HOLSTORY_RUNTIME_BUNDLE_BINDING"
TARGET = "project-generator"
TARGET_ARGUMENTS = ("--validate-config-only",)
SOURCE_STAGE_ARGUMENT = "--source-stage-index"
SOURCE_STAGE_ARTWORKS = 15
SOURCE_STAGE_OUTPUTS = 240
REGISTRY_READINESS_LINE = (
    "Production registry readiness READY "
    "(product_id=true, passport_id=true, size_variants=6/6, sku_ids=6/6, "
    "variant_codes=6/6, verified_skus=6/6, verified_passport_links=6/6, "
    "package_contents=true, decode=false, render=false, preview=false, "
    "wb=false, release=false, push=false)."
)
MANUAL_VISUAL_QA_LINE = (
    "Manual visual QA PILOT_PASS_BATCH_BLOCKED "
    "(artwork=1042, reviewed_slides=11/11, blockers=1, "
    "config_changes=true, new_preview=false, render=false, "
    "wb=false, release=false, push=false)."
)
CONTROLLED_STAGES_LINE = (
    "Controlled stages BLOCKED "
    "(ready_stages=0/3, source=15/15, source_authority=15/15, "
    "signatures=0/15, "
    "registry=15/15, visual=1/15, preview=false, wb=false, "
    "release=false, push=false)."
)
REGISTRY_REGISTRATION_LINE = (
    "Registry registration COMPLETED "
    "(artwork=1042, product=1, passport=1, skus=6, ids=8/8, "
    "variants=6/6, create_event=true, registry_write=false)."
)

GENERATOR_RUNTIME = Path(__file__).resolve().parent
REPOSITORY_ROOT = GENERATOR_RUNTIME.parents[1]
CHUNK_BYTES = 1024 * 1024
MAX_JSON_BYTES = 2 * 1024 * 1024
MAX_APPLICATION_FILES = 5_000
MAX_APPLICATION_BYTES = 512 * 1024 * 1024
MAX_APPLICATION_FILE_BYTES = 128 * 1024 * 1024
MAX_CHILD_OUTPUT_BYTES = 8_192
WINDOWS_REPARSE_POINT = 0x400
HEX64 = re.compile(r"^[0-9a-f]{64}$")
VERSION_TEXT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.!+_-]{0,63}$")

REQUIRED_APPLICATION_PACKAGES = {
    "Pillow": "PIL",
    "openpyxl": "openpyxl",
    "et_xmlfile": "et_xmlfile",
}


@dataclass(frozen=True)
class PracticalPins:
    freeze_sha256: str
    manifest_sha256: str
    tree_sha256: str
    file_count: int
    total_bytes: int


PRACTICAL_PINS = PracticalPins(
    freeze_sha256="d1c8447e190110adca26a82367c91f55baaff22bb64cce123a4825f94cad696f",
    manifest_sha256="2ddc6526e154b06a2734e68bd807950f97eeeef4a8cec0fd600e08557d31a74d",
    tree_sha256="f47895ded71b5de6ffeb29acaadf13d90c2ef7df942c4b515670857336218986",
    file_count=1047,
    total_bytes=181_036_134,
)


@dataclass(frozen=True)
class PackagePin:
    distribution: str
    import_name: str
    version: str


@dataclass(frozen=True)
class VerifiedRuntimeBinding:
    binding_path: Path
    binding_sha256: str
    practical_root: Path
    bundle_root: Path
    python_executable: Path
    application_site_root: Path
    application_manifest: Path
    application_packages: tuple[PackagePin, ...]


class RuntimeBindingError(RuntimeError):
    """A value-safe, path-free runtime binding failure."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def fail(code: str) -> "None":
    raise RuntimeBindingError(code)


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            fail("RBI_JSON_DUPLICATE_KEY")
        result[key] = value
    return result


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while True:
                block = stream.read(CHUNK_BYTES)
                if not block:
                    return digest.hexdigest()
                digest.update(block)
    except OSError:
        fail("RBI_FILE_READ_FAILED")


def _load_json(path: Path, *, expected_sha256: str | None = None) -> dict[str, Any]:
    try:
        size = path.stat(follow_symlinks=False).st_size
        if size <= 0 or size > MAX_JSON_BYTES:
            fail("RBI_JSON_SIZE_INVALID")
        payload = path.read_bytes()
    except OSError:
        fail("RBI_JSON_READ_FAILED")
    if expected_sha256 is not None and hashlib.sha256(payload).hexdigest() != expected_sha256:
        fail("RBI_JSON_IDENTITY_MISMATCH")
    try:
        value = json.loads(payload.decode("utf-8-sig"), object_pairs_hook=_unique_json_object)
    except (UnicodeError, json.JSONDecodeError):
        fail("RBI_JSON_INVALID")
    if type(value) is not dict:
        fail("RBI_JSON_OBJECT_REQUIRED")
    return value


def _require_exact_keys(value: Mapping[str, Any], expected: set[str], code: str) -> None:
    if set(value) != expected:
        fail(code)


def _require_hex(value: object, code: str) -> str:
    if type(value) is not str or HEX64.fullmatch(value) is None:
        fail(code)
    return value


def _absolute_existing_path(value: object, *, directory: bool, code: str) -> Path:
    if type(value) is not str or not value or "\x00" in value:
        fail(code)
    raw = Path(value)
    if not raw.is_absolute():
        fail(code)
    try:
        path = raw.resolve(strict=True)
        status = raw.stat(follow_symlinks=False)
    except OSError:
        fail(code)
    attributes = getattr(status, "st_file_attributes", 0)
    if raw.is_symlink() or attributes & WINDOWS_REPARSE_POINT:
        fail(code)
    if directory:
        if not stat.S_ISDIR(status.st_mode):
            fail(code)
    elif not stat.S_ISREG(status.st_mode):
        fail(code)
    return path


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _require_separate(left: Path, right: Path, code: str) -> None:
    if left == right or _is_within(left, right) or _is_within(right, left):
        fail(code)


def _safe_relative(value: object) -> str:
    if (
        type(value) is not str
        or not value
        or "\x00" in value
        or "\\" in value
        or ":" in value
        or unicodedata.normalize("NFC", value) != value
    ):
        fail("RBI_TREE_PATH_INVALID")
    pure = PurePosixPath(value)
    if pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
        fail("RBI_TREE_PATH_INVALID")
    reserved = {"con", "prn", "aux", "nul"}
    reserved.update(f"com{number}" for number in range(1, 10))
    reserved.update(f"lpt{number}" for number in range(1, 10))
    for part in pure.parts:
        if (
            part.endswith((".", " "))
            or any(ord(character) < 32 for character in part)
            or part.rstrip(". ").split(".", 1)[0].casefold() in reserved
        ):
            fail("RBI_TREE_PATH_INVALID")
    return pure.as_posix()


def _inventory_regular_tree(
    root: Path,
    *,
    max_files: int,
    max_bytes: int,
    max_file_bytes: int,
) -> dict[str, tuple[int, str]]:
    result: dict[str, tuple[int, str]] = {}
    casefolded: set[str] = set()
    total = 0
    stack: list[tuple[Path, PurePosixPath]] = [(root, PurePosixPath())]
    while stack:
        directory, relative_parent = stack.pop()
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError:
            fail("RBI_TREE_SCAN_FAILED")
        for entry in entries:
            relative = relative_parent / entry.name
            relative_text = _safe_relative(relative.as_posix())
            try:
                status = entry.stat(follow_symlinks=False)
            except OSError:
                fail("RBI_TREE_SCAN_FAILED")
            attributes = getattr(status, "st_file_attributes", 0)
            if entry.is_symlink() or attributes & WINDOWS_REPARSE_POINT:
                fail("RBI_TREE_REPARSE_POINT")
            if stat.S_ISDIR(status.st_mode):
                stack.append((Path(entry.path), relative))
                continue
            if not stat.S_ISREG(status.st_mode):
                fail("RBI_TREE_NONREGULAR_ENTRY")
            key = relative_text.casefold()
            if key in casefolded:
                fail("RBI_TREE_CASE_COLLISION")
            casefolded.add(key)
            if status.st_size < 0 or status.st_size > max_file_bytes:
                fail("RBI_TREE_FILE_SIZE_INVALID")
            total += status.st_size
            if len(result) + 1 > max_files or total > max_bytes:
                fail("RBI_TREE_BOUNDS_EXCEEDED")
            result[relative_text] = (status.st_size, _sha256_file(Path(entry.path)))
    return result


def _validate_manifest_tree(
    root: Path,
    record: object,
    *,
    expected_file_count: int,
    expected_total_bytes: int,
    expected_tree_sha256: str,
    max_files: int,
    max_bytes: int,
    max_file_bytes: int,
    allow_metadata: bool = False,
    casefold_order: bool = False,
) -> None:
    if type(record) is not dict:
        fail("RBI_TREE_RECORD_INVALID")
    if set(record) != {"file_count", "total_bytes", "tree_sha256", "files"}:
        fail("RBI_TREE_RECORD_INVALID")
    if (
        record.get("file_count") != expected_file_count
        or record.get("total_bytes") != expected_total_bytes
        or record.get("tree_sha256") != expected_tree_sha256
        or type(record.get("files")) is not list
    ):
        fail("RBI_TREE_IDENTITY_MISMATCH")
    records = record["files"]
    if len(records) != expected_file_count:
        fail("RBI_TREE_IDENTITY_MISMATCH")
    expected: dict[str, tuple[int, str]] = {}
    expected_casefolded: set[str] = set()
    tree = hashlib.sha256()
    total = 0
    ordered_paths: list[str] = []
    for item in records:
        allowed_keys = {"path", "bytes", "sha256"}
        if allow_metadata:
            allowed_keys.update({"component", "role"})
        if (
            type(item) is not dict
            or not {"path", "bytes", "sha256"}.issubset(item)
            or not set(item).issubset(allowed_keys)
        ):
            fail("RBI_TREE_FILE_RECORD_INVALID")
        relative = _safe_relative(item.get("path"))
        size = item.get("bytes")
        digest = _require_hex(item.get("sha256"), "RBI_TREE_FILE_RECORD_INVALID")
        if type(size) is not int or size < 0 or size > max_file_bytes:
            fail("RBI_TREE_FILE_RECORD_INVALID")
        if relative in expected or relative.casefold() in expected_casefolded:
            fail("RBI_TREE_FILE_RECORD_INVALID")
        expected[relative] = (size, digest)
        expected_casefolded.add(relative.casefold())
        ordered_paths.append(relative)
        total += size
        tree.update(f"{relative}\0{size}\0{digest}\n".encode("utf-8"))
    expected_order = sorted(ordered_paths, key=str.casefold) if casefold_order else sorted(ordered_paths)
    if ordered_paths != expected_order:
        fail("RBI_TREE_ORDER_INVALID")
    if (
        total != expected_total_bytes
        or tree.hexdigest() != expected_tree_sha256
        or len(expected) > max_files
        or total > max_bytes
    ):
        fail("RBI_TREE_IDENTITY_MISMATCH")
    actual = _inventory_regular_tree(
        root,
        max_files=max_files,
        max_bytes=max_bytes,
        max_file_bytes=max_file_bytes,
    )
    if actual != expected:
        fail("RBI_TREE_CONTENT_MISMATCH")


def _validate_practical_bundle(
    record: object,
    *,
    pins: PracticalPins,
    repository_root: Path,
) -> tuple[Path, Path, Path]:
    if type(record) is not dict:
        fail("RBI_PRACTICAL_BINDING_INVALID")
    _require_exact_keys(
        record,
        {"root", "freeze_sha256", "manifest_sha256", "tree_sha256"},
        "RBI_PRACTICAL_BINDING_INVALID",
    )
    if (
        record.get("freeze_sha256") != pins.freeze_sha256
        or record.get("manifest_sha256") != pins.manifest_sha256
        or record.get("tree_sha256") != pins.tree_sha256
    ):
        fail("RBI_PRACTICAL_PIN_MISMATCH")
    practical_root = _absolute_existing_path(
        record.get("root"), directory=True, code="RBI_PRACTICAL_ROOT_INVALID"
    )
    _require_separate(practical_root, repository_root, "RBI_PRACTICAL_ROOT_NOT_EXTERNAL")
    bundle_root = _absolute_existing_path(
        str(practical_root / "bundle"), directory=True, code="RBI_PRACTICAL_BUNDLE_INVALID"
    )
    evidence_root = _absolute_existing_path(
        str(practical_root / "evidence"), directory=True, code="RBI_PRACTICAL_EVIDENCE_INVALID"
    )
    freeze_path = _absolute_existing_path(
        str(evidence_root / "FREEZE.json"), directory=False, code="RBI_PRACTICAL_FREEZE_INVALID"
    )
    manifest_path = _absolute_existing_path(
        str(evidence_root / "bundle-manifest.json"), directory=False, code="RBI_PRACTICAL_MANIFEST_INVALID"
    )
    freeze = _load_json(freeze_path, expected_sha256=pins.freeze_sha256)
    freeze_bundle = freeze.get("bundle")
    identities = freeze.get("identities")
    if (
        freeze.get("schema") != "hmos.phase28.practical-freeze.v1"
        or freeze.get("status") != "FROZEN_PRACTICAL_CURRENT_WINDOWS_FUNCTIONAL"
        or freeze.get("real_images_used") is not False
        or freeze.get("global_install_performed") is not False
        or type(freeze_bundle) is not dict
        or freeze_bundle.get("file_count") != pins.file_count
        or freeze_bundle.get("bytes") != pins.total_bytes
        or freeze_bundle.get("tree_sha256") != pins.tree_sha256
        or type(identities) is not dict
        or identities.get("bundle_manifest_sha256") != pins.manifest_sha256
    ):
        fail("RBI_PRACTICAL_FREEZE_INVALID")
    manifest = _load_json(manifest_path, expected_sha256=pins.manifest_sha256)
    if (
        manifest.get("schema") != "hmos.phase28.practical-bundle.v2"
        or manifest.get("status") != "PASS_PRACTICAL_CURRENT_WINDOWS"
        or manifest.get("real_images_used") is not False
        or manifest.get("global_install_performed") is not False
    ):
        fail("RBI_PRACTICAL_MANIFEST_INVALID")
    _validate_manifest_tree(
        bundle_root,
        manifest.get("bundle"),
        expected_file_count=pins.file_count,
        expected_total_bytes=pins.total_bytes,
        expected_tree_sha256=pins.tree_sha256,
        max_files=pins.file_count,
        max_bytes=pins.total_bytes,
        max_file_bytes=pins.total_bytes,
        allow_metadata=True,
        casefold_order=True,
    )
    python_executable = _absolute_existing_path(
        str(bundle_root / "python.exe"), directory=False, code="RBI_PYTHON_INVALID"
    )
    return practical_root, bundle_root, python_executable


def _validate_application_site(
    record: object,
    *,
    practical_root: Path,
    repository_root: Path,
) -> tuple[Path, Path, tuple[PackagePin, ...]]:
    if type(record) is not dict:
        fail("RBI_APPLICATION_BINDING_INVALID")
    _require_exact_keys(
        record,
        {"root", "manifest", "manifest_sha256", "tree_sha256"},
        "RBI_APPLICATION_BINDING_INVALID",
    )
    manifest_sha256 = _require_hex(record.get("manifest_sha256"), "RBI_APPLICATION_BINDING_INVALID")
    tree_sha256 = _require_hex(record.get("tree_sha256"), "RBI_APPLICATION_BINDING_INVALID")
    site_root = _absolute_existing_path(
        record.get("root"), directory=True, code="RBI_APPLICATION_ROOT_INVALID"
    )
    manifest_path = _absolute_existing_path(
        record.get("manifest"), directory=False, code="RBI_APPLICATION_MANIFEST_INVALID"
    )
    for external in (repository_root, practical_root):
        _require_separate(site_root, external, "RBI_APPLICATION_ROOT_NOT_SEPARATE")
    if _is_within(manifest_path, repository_root) or _is_within(manifest_path, practical_root):
        fail("RBI_APPLICATION_MANIFEST_NOT_EXTERNAL")
    if _is_within(manifest_path, site_root):
        fail("RBI_APPLICATION_MANIFEST_INSIDE_TREE")
    manifest = _load_json(manifest_path, expected_sha256=manifest_sha256)
    _require_exact_keys(
        manifest,
        {"schema", "status", "python_abi", "packages", "site"},
        "RBI_APPLICATION_MANIFEST_INVALID",
    )
    if (
        manifest.get("schema") != APPLICATION_SITE_SCHEMA
        or manifest.get("status") != "FROZEN_APPLICATION_SITE"
        or manifest.get("python_abi") != "cp313-win_amd64"
        or type(manifest.get("packages")) is not list
    ):
        fail("RBI_APPLICATION_MANIFEST_INVALID")
    packages: dict[str, PackagePin] = {}
    for item in manifest["packages"]:
        if type(item) is not dict:
            fail("RBI_APPLICATION_PACKAGE_INVALID")
        _require_exact_keys(item, {"distribution", "import_name", "version"}, "RBI_APPLICATION_PACKAGE_INVALID")
        distribution = item.get("distribution")
        import_name = item.get("import_name")
        version = item.get("version")
        if (
            type(distribution) is not str
            or distribution in packages
            or REQUIRED_APPLICATION_PACKAGES.get(distribution) != import_name
            or type(version) is not str
            or VERSION_TEXT.fullmatch(version) is None
        ):
            fail("RBI_APPLICATION_PACKAGE_INVALID")
        packages[distribution] = PackagePin(distribution, import_name, version)
    if set(packages) != set(REQUIRED_APPLICATION_PACKAGES):
        fail("RBI_APPLICATION_PACKAGE_SET_INVALID")
    site = manifest.get("site")
    if type(site) is not dict:
        fail("RBI_APPLICATION_TREE_INVALID")
    file_count = site.get("file_count")
    total_bytes = site.get("total_bytes")
    if (
        type(file_count) is not int
        or not 1 <= file_count <= MAX_APPLICATION_FILES
        or type(total_bytes) is not int
        or not 1 <= total_bytes <= MAX_APPLICATION_BYTES
        or site.get("tree_sha256") != tree_sha256
    ):
        fail("RBI_APPLICATION_TREE_INVALID")
    _validate_manifest_tree(
        site_root,
        site,
        expected_file_count=file_count,
        expected_total_bytes=total_bytes,
        expected_tree_sha256=tree_sha256,
        max_files=MAX_APPLICATION_FILES,
        max_bytes=MAX_APPLICATION_BYTES,
        max_file_bytes=MAX_APPLICATION_FILE_BYTES,
    )
    return site_root, manifest_path, tuple(packages[name] for name in sorted(packages))


def verify_binding(
    binding_path: str | Path,
    *,
    expected_binding_sha256: str | None = None,
    practical_pins: PracticalPins = PRACTICAL_PINS,
    repository_root: Path = REPOSITORY_ROOT,
) -> VerifiedRuntimeBinding:
    raw = Path(binding_path)
    if raw.name != LOCAL_BINDING_NAME:
        fail("RBI_BINDING_NAME_INVALID")
    selected = _absolute_existing_path(str(raw), directory=False, code="RBI_BINDING_PATH_INVALID")
    binding_sha256 = _sha256_file(selected)
    if expected_binding_sha256 is not None:
        _require_hex(expected_binding_sha256, "RBI_BINDING_HASH_INVALID")
        if binding_sha256 != expected_binding_sha256:
            fail("RBI_BINDING_CHANGED")
    binding = _load_json(selected, expected_sha256=binding_sha256)
    _require_exact_keys(binding, {"schema", "practical_bundle", "application_site"}, "RBI_BINDING_INVALID")
    if binding.get("schema") != BINDING_SCHEMA:
        fail("RBI_BINDING_SCHEMA_INVALID")
    repository = repository_root.resolve(strict=True)
    practical_root, bundle_root, python_executable = _validate_practical_bundle(
        binding.get("practical_bundle"), pins=practical_pins, repository_root=repository
    )
    application_root, application_manifest, packages = _validate_application_site(
        binding.get("application_site"), practical_root=practical_root, repository_root=repository
    )
    return VerifiedRuntimeBinding(
        binding_path=selected,
        binding_sha256=binding_sha256,
        practical_root=practical_root,
        bundle_root=bundle_root,
        python_executable=python_executable,
        application_site_root=application_root,
        application_manifest=application_manifest,
        application_packages=packages,
    )


def _minimal_environment(verified: VerifiedRuntimeBinding) -> dict[str, str]:
    scratch = _absolute_existing_path(
        str(verified.practical_root / "scratch"), directory=True, code="RBI_SCRATCH_INVALID"
    )
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    windir = os.environ.get("WINDIR", system_root)
    if not system_root or not windir:
        fail("RBI_WINDOWS_ENVIRONMENT_INVALID")
    return {"SystemRoot": system_root, "WINDIR": windir, "TEMP": str(scratch), "TMP": str(scratch)}


def _target_arguments(values: Sequence[str], *, code: str) -> tuple[str, ...]:
    arguments = tuple(values)
    if arguments == TARGET_ARGUMENTS:
        return arguments
    if (
        len(arguments) != 3
        or arguments[0] != TARGET_ARGUMENTS[0]
        or arguments[1] != SOURCE_STAGE_ARGUMENT
    ):
        fail(code)
    raw_path = arguments[2]
    if (
        type(raw_path) is not str
        or not raw_path
        or raw_path != raw_path.strip()
        or not raw_path.isprintable()
        or raw_path.startswith(("\\\\", "//"))
    ):
        fail(code)
    stage_path = Path(raw_path)
    if not stage_path.is_absolute() or ".." in stage_path.parts:
        fail(code)
    return arguments


def _child_command(
    verified: VerifiedRuntimeBinding,
    target_arguments: Sequence[str] = TARGET_ARGUMENTS,
) -> list[str]:
    arguments = _target_arguments(target_arguments, code="RBI_ARGUMENTS_INVALID")
    return [
        str(verified.python_executable), "-I", "-S", "-E", "-B",
        str(Path(__file__).resolve()), "--internal-child",
        "--binding", str(verified.binding_path),
        "--binding-sha256", verified.binding_sha256,
        "--target", TARGET, "--", *arguments,
    ]


def _parse_public_arguments(
    argv: Sequence[str],
) -> tuple[Path, tuple[str, ...]] | None:
    if tuple(argv) in {("--help",), ("-h",)}:
        print(
            "usage: runtime_bundle_entry.py "
            "[--binding ABSOLUTE_RUNTIME_BINDING] --target project-generator "
            "-- --validate-config-only "
            "[--source-stage-index ABSOLUTE_LOCAL_STAGE_INDEX]"
        )
        return None
    try:
        separator = argv.index("--")
    except ValueError:
        fail("RBI_ARGUMENTS_INVALID")
    options = list(argv[:separator])
    target_arguments = _target_arguments(
        argv[separator + 1 :], code="RBI_ARGUMENTS_INVALID"
    )
    if len(options) not in {2, 4}:
        fail("RBI_ARGUMENTS_INVALID")
    values: dict[str, str] = {}
    for offset in range(0, len(options), 2):
        key, value = options[offset : offset + 2]
        if key not in {"--binding", "--target"} or key in values or not value:
            fail("RBI_ARGUMENTS_INVALID")
        values[key] = value
    if values.get("--target") != TARGET:
        fail("RBI_TARGET_INVALID")
    binding_text = values.get("--binding") or os.environ.get(BINDING_ENVIRONMENT, "").strip()
    if not binding_text:
        fail("RBI_BINDING_REQUIRED")
    return Path(binding_text), target_arguments


def _parse_child_arguments(
    argv: Sequence[str],
) -> tuple[Path, str, tuple[str, ...]]:
    if (
        len(argv) < 9
        or argv[0] != "--internal-child"
        or argv[1] != "--binding"
        or argv[3] != "--binding-sha256"
        or argv[5] != "--target"
        or argv[6] != TARGET
        or argv[7] != "--"
    ):
        fail("RBI_CHILD_ARGUMENTS_INVALID")
    target_arguments = _target_arguments(
        argv[8:], code="RBI_CHILD_ARGUMENTS_INVALID"
    )
    return (
        Path(argv[2]),
        _require_hex(argv[4], "RBI_BINDING_HASH_INVALID"),
        target_arguments,
    )


def _assert_isolated_interpreter(verified: VerifiedRuntimeBinding) -> list[str]:
    flags = sys.flags
    if not (
        flags.isolated == 1 and flags.no_site == 1 and flags.ignore_environment == 1
        and flags.dont_write_bytecode == 1 and flags.no_user_site == 1
    ):
        fail("RBI_PYTHON_FLAGS_INVALID")
    try:
        executable = Path(sys.executable).resolve(strict=True)
    except OSError:
        fail("RBI_PYTHON_EXECUTABLE_INVALID")
    if executable != verified.python_executable:
        fail("RBI_PYTHON_EXECUTABLE_INVALID")
    allowed = {
        verified.bundle_root,
        verified.bundle_root / "python313.zip",
        verified.bundle_root / "Lib" / "site-packages",
    }
    initial: list[str] = []
    seen: set[Path] = set()
    for item in sys.path:
        if type(item) is not str or not item or not Path(item).is_absolute():
            fail("RBI_INITIAL_SYS_PATH_INVALID")
        try:
            resolved = Path(item).resolve(strict=True)
        except OSError:
            fail("RBI_INITIAL_SYS_PATH_INVALID")
        if resolved not in allowed or resolved in seen:
            fail("RBI_INITIAL_SYS_PATH_INVALID")
        seen.add(resolved)
        initial.append(str(resolved))
    if not initial or verified.bundle_root / "python313.zip" not in seen:
        fail("RBI_INITIAL_SYS_PATH_INVALID")
    return initial


def _assert_distribution(
    *, import_name: str, distribution: str, version: str,
    expected_root: Path, require_module_version: bool,
) -> None:
    try:
        module = importlib.import_module(import_name)
        origin_text = getattr(module, "__file__", None)
        if type(origin_text) is not str:
            fail("RBI_MODULE_ORIGIN_INVALID")
        origin = Path(origin_text).resolve(strict=True)
        if not _is_within(origin, expected_root):
            fail("RBI_MODULE_ORIGIN_INVALID")
        installed = importlib.metadata.distribution(distribution)
        metadata_root = Path(installed.locate_file("")).resolve(strict=True)
        if not _is_within(metadata_root, expected_root) or installed.version != version:
            fail("RBI_MODULE_VERSION_INVALID")
        if require_module_version and getattr(module, "__version__", None) != version:
            fail("RBI_MODULE_VERSION_INVALID")
    except RuntimeBindingError:
        raise
    except BaseException:
        fail("RBI_MODULE_IMPORT_FAILED")


def _run_verified_target(
    verified: VerifiedRuntimeBinding,
    target_arguments: Sequence[str] = TARGET_ARGUMENTS,
) -> dict[str, Any]:
    arguments = _target_arguments(
        target_arguments, code="RBI_CHILD_ARGUMENTS_INVALID"
    )
    source_stage_requested = len(arguments) == 3
    initial_paths = _assert_isolated_interpreter(verified)
    configured_paths = [str(GENERATOR_RUNTIME), *initial_paths, str(verified.application_site_root)]
    if len(configured_paths) != len(set(configured_paths)):
        fail("RBI_CONFIGURED_SYS_PATH_INVALID")
    sys.path[:] = configured_paths
    stable_path = tuple(sys.path)
    _assert_distribution(import_name="numpy", distribution="numpy", version="2.3.5", expected_root=verified.bundle_root, require_module_version=True)
    _assert_distribution(import_name="cv2", distribution="opencv-python-headless", version="4.14.0.94", expected_root=verified.bundle_root, require_module_version=False)
    package_versions: dict[str, str] = {}
    for package in verified.application_packages:
        _assert_distribution(
            import_name=package.import_name, distribution=package.distribution,
            version=package.version, expected_root=verified.application_site_root,
            require_module_version=package.distribution in {"Pillow", "openpyxl"},
        )
        package_versions[package.distribution] = package.version
    if tuple(sys.path) != stable_path:
        fail("RBI_SYS_PATH_MUTATED")
    try:
        project_generator = importlib.import_module("project_generator")
        origin = Path(project_generator.__file__).resolve(strict=True)
        visual_qa_origin = Path(
            project_generator.manual_visual_qa.__file__
        ).resolve(strict=True)
        controlled_stages_origin = Path(
            project_generator.controlled_stage_readiness.__file__
        ).resolve(strict=True)
        registry_request_origin = Path(
            project_generator.registry_registration_request.__file__
        ).resolve(strict=True)
        source_use_authority_origin = Path(
            project_generator.source_use_authority.__file__
        ).resolve(strict=True)
    except BaseException:
        fail("RBI_TARGET_IMPORT_FAILED")
    if (
        origin != GENERATOR_RUNTIME / "project_generator.py"
        or visual_qa_origin != GENERATOR_RUNTIME / "manual_visual_qa.py"
        or controlled_stages_origin
        != GENERATOR_RUNTIME / "controlled_stage_readiness.py"
        or registry_request_origin
        != GENERATOR_RUNTIME / "registry_registration_request.py"
        or source_use_authority_origin
        != GENERATOR_RUNTIME / "source_use_authority.py"
    ):
        fail("RBI_TARGET_ORIGIN_INVALID")
    saved_argv = sys.argv[:]
    standard_output = io.StringIO()
    standard_error = io.StringIO()
    try:
        sys.argv = [str(origin), *arguments]
        with contextlib.redirect_stdout(standard_output), contextlib.redirect_stderr(standard_error):
            result = project_generator.runtime_config.run_cli_safely(project_generator.main)
    except BaseException:
        fail("RBI_TARGET_VALIDATION_FAILED")
    finally:
        sys.argv = saved_argv
    output = standard_output.getvalue()
    error = standard_error.getvalue()
    lines = output.splitlines()
    expected_line_count = 6 if source_stage_requested else 1
    if (
        result != 0
        or error
        or len(output.encode("utf-8")) > 4096
        or len(lines) != expected_line_count
        or not lines[0].startswith("Configuration validation PASS ")
        or (
            source_stage_requested
            and (
                "product_data=source-stage" not in lines[0]
                or lines[1] != (
                    "Source stage validation PASS "
                    f"(artworks={SOURCE_STAGE_ARTWORKS}, "
                    f"outputs={SOURCE_STAGE_OUTPUTS}, decode=false, "
                    "render=false, preview=false, wb=false, "
                    "release=false, push=false)."
                )
                or lines[2] != REGISTRY_READINESS_LINE
                or lines[3] != REGISTRY_REGISTRATION_LINE
                or lines[4] != MANUAL_VISUAL_QA_LINE
                or lines[5] != CONTROLLED_STAGES_LINE
            )
        )
    ):
        fail("RBI_TARGET_VALIDATION_FAILED")
    response = {
        "status": "PASS_NO_WRITE_CONFIG_VALIDATION", "target": TARGET,
        "python": "3.13.15",
        "modules": {"numpy": "2.3.5", "opencv-python-headless": "4.14.0.94", **package_versions},
        "isolated_flags": ["-I", "-S", "-E", "-B"],
        "real_sources_used": False, "outputs_written": False, "execution_unlocked": False,
    }
    if source_stage_requested:
        response["source_stage"] = {
            "status": "PASS_NO_DECODE_NO_RENDER",
            "artworks": SOURCE_STAGE_ARTWORKS,
            "outputs": SOURCE_STAGE_OUTPUTS,
        }
        response["registry_readiness"] = {
            "status": "READY",
            "product_id_present": True,
            "passport_id_present": True,
            "size_variants": 6,
            "required_size_variants": 6,
            "sku_ids": 6,
            "required_sku_ids": 6,
            "variant_codes": 6,
            "required_variant_codes": 6,
            "verified_skus": 6,
            "required_verified_skus": 6,
            "verified_passport_links": 6,
            "required_verified_passport_links": 6,
            "shared_package_contents_verified": True,
        }
        response["registry_registration"] = {
            "status": "COMPLETED",
            "artwork_id": "1042",
            "product_records_required": 1,
            "passport_records_required": 1,
            "sku_records_required": 6,
            "canonical_sizes": [
                "28×35",
                "35×44",
                "44×55",
                "55×70",
                "80×100",
                "100×120",
            ],
            "corporate_identifiers_required": 8,
            "corporate_identifiers_allocated": 8,
            "variant_codes_required": 6,
            "variant_codes_allocated": 6,
            "unresolved_authoritative_input_count": 0,
            "authorized_create_event_present": True,
            "registry_write_allowed": False,
        }
        response["manual_visual_qa"] = {
            "status": "PILOT_PASS_BATCH_BLOCKED",
            "artwork_id": "1042",
            "preview_receipt_sha256": (
                "614ae688027d86b876fa354ed12c463b7752b5ecb907a5e1b8c5b78e117f6e69"
            ),
            "reviewed_slides": 11,
            "required_slides": 11,
            "blocker_count": 1,
            "pilot_visual_ready": True,
            "batch_visual_qa_complete": False,
            "configuration_changes_applied": True,
        }
        response["controlled_stages"] = {
            "status": "BLOCKED",
            "ready_stage_count": 0,
            "required_stage_count": 3,
            "source_ready_artwork_count": 15,
            "required_artwork_count": 15,
            "source_use_authority_ready_artwork_count": 15,
            "technical_signature_verified_artwork_count": 0,
            "registry_ready_artwork_count": 15,
            "manual_visual_ready_artwork_count": 1,
            "stage_artwork_counts": [1, 5, 15],
            "stage_output_counts": [16, 80, 240],
        }
    return response


def _run_child(argv: Sequence[str]) -> int:
    binding_path, binding_sha256, target_arguments = _parse_child_arguments(argv)
    verified = verify_binding(binding_path, expected_binding_sha256=binding_sha256)
    print(
        json.dumps(
            _run_verified_target(verified, target_arguments),
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


def _run_public(argv: Sequence[str]) -> int:
    request = _parse_public_arguments(argv)
    if request is None:
        return 0
    binding_path, target_arguments = request
    verified = verify_binding(binding_path)
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        completed = subprocess.run(
            _child_command(verified, target_arguments), cwd=verified.bundle_root,
            env=_minimal_environment(verified), stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180,
            check=False, creationflags=creationflags,
        )
    except (OSError, subprocess.SubprocessError):
        fail("RBI_CHILD_LAUNCH_FAILED")
    if completed.returncode != 0 or completed.stderr or len(completed.stdout) > MAX_CHILD_OUTPUT_BYTES:
        fail("RBI_CHILD_VALIDATION_FAILED")
    try:
        result = json.loads(completed.stdout.decode("ascii"), object_pairs_hook=_unique_json_object)
    except (UnicodeError, json.JSONDecodeError):
        fail("RBI_CHILD_OUTPUT_INVALID")
    expected_versions = {
        "numpy": "2.3.5", "opencv-python-headless": "4.14.0.94",
        **{package.distribution: package.version for package in verified.application_packages},
    }
    expected_source_stage = (
        {
            "status": "PASS_NO_DECODE_NO_RENDER",
            "artworks": SOURCE_STAGE_ARTWORKS,
            "outputs": SOURCE_STAGE_OUTPUTS,
        }
        if len(target_arguments) == 3
        else None
    )
    expected_registry_readiness = (
        {
            "status": "READY",
            "product_id_present": True,
            "passport_id_present": True,
            "size_variants": 6,
            "required_size_variants": 6,
            "sku_ids": 6,
            "required_sku_ids": 6,
            "variant_codes": 6,
            "required_variant_codes": 6,
            "verified_skus": 6,
            "required_verified_skus": 6,
            "verified_passport_links": 6,
            "required_verified_passport_links": 6,
            "shared_package_contents_verified": True,
        }
        if expected_source_stage is not None
        else None
    )
    expected_registry_registration = (
        {
            "status": "COMPLETED",
            "artwork_id": "1042",
            "product_records_required": 1,
            "passport_records_required": 1,
            "sku_records_required": 6,
            "canonical_sizes": [
                "28×35",
                "35×44",
                "44×55",
                "55×70",
                "80×100",
                "100×120",
            ],
            "corporate_identifiers_required": 8,
            "corporate_identifiers_allocated": 8,
            "variant_codes_required": 6,
            "variant_codes_allocated": 6,
            "unresolved_authoritative_input_count": 0,
            "authorized_create_event_present": True,
            "registry_write_allowed": False,
        }
        if expected_source_stage is not None
        else None
    )
    expected_manual_visual_qa = (
        {
            "status": "PILOT_PASS_BATCH_BLOCKED",
            "artwork_id": "1042",
            "preview_receipt_sha256": (
                "614ae688027d86b876fa354ed12c463b7752b5ecb907a5e1b8c5b78e117f6e69"
            ),
            "reviewed_slides": 11,
            "required_slides": 11,
            "blocker_count": 1,
            "pilot_visual_ready": True,
            "batch_visual_qa_complete": False,
            "configuration_changes_applied": True,
        }
        if expected_source_stage is not None
        else None
    )
    expected_controlled_stages = (
        {
            "status": "BLOCKED",
            "ready_stage_count": 0,
            "required_stage_count": 3,
            "source_ready_artwork_count": 15,
            "required_artwork_count": 15,
            "source_use_authority_ready_artwork_count": 15,
            "technical_signature_verified_artwork_count": 0,
            "registry_ready_artwork_count": 15,
            "manual_visual_ready_artwork_count": 1,
            "stage_artwork_counts": [1, 5, 15],
            "stage_output_counts": [16, 80, 240],
        }
        if expected_source_stage is not None
        else None
    )
    if (
        type(result) is not dict or result.get("status") != "PASS_NO_WRITE_CONFIG_VALIDATION"
        or result.get("target") != TARGET or result.get("python") != "3.13.15"
        or result.get("modules") != expected_versions
        or result.get("isolated_flags") != ["-I", "-S", "-E", "-B"]
        or result.get("real_sources_used") is not False
        or result.get("outputs_written") is not False
        or result.get("execution_unlocked") is not False
        or result.get("source_stage") != expected_source_stage
        or result.get("registry_readiness") != expected_registry_readiness
        or result.get("registry_registration")
        != expected_registry_registration
        or result.get("manual_visual_qa") != expected_manual_visual_qa
        or result.get("controlled_stages") != expected_controlled_stages
        or set(result) != {
            "status", "target", "python", "modules", "isolated_flags",
            "real_sources_used", "outputs_written", "execution_unlocked",
            *(
                {
                    "source_stage",
                    "registry_readiness",
                    "registry_registration",
                    "manual_visual_qa",
                    "controlled_stages",
                }
                if expected_source_stage is not None
                else set()
            ),
        }
    ):
        fail("RBI_CHILD_OUTPUT_INVALID")
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    selected = tuple(sys.argv[1:] if argv is None else argv)
    if selected and selected[0] == "--internal-child":
        return _run_child(selected)
    return _run_public(selected)


if __name__ == "__main__":
    try:
        exit_code = main()
    except RuntimeBindingError as exc:
        print(f"Runtime binding error: {exc.code}", file=sys.stderr)
        exit_code = 2
    except BaseException:
        print("Runtime binding error: RBI_UNEXPECTED_FAILURE", file=sys.stderr)
        exit_code = 2
    raise SystemExit(exit_code)
