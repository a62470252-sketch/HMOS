"""Bounded exact-schema observation for the CPython SPDX sidecar."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from . import errors
from .pins import SPDX_KEY, PIN_BY_KEY
from .transport import InjectedArtifact, observe_injected_bytes


MAX_SPDX_PACKAGES = 2_048
MAX_SPDX_FILES = 20_000
MAX_SPDX_RELATIONSHIPS = 40_000
MAX_SPDX_DEPTH = 12
MAX_SPDX_NODES = 200_000
MAX_STRING_CHARS = 16_384
SUPPORTED_SPDX_VERSIONS = frozenset({"SPDX-2.2", "SPDX-2.3"})


@dataclass(frozen=True, slots=True, repr=False)
class ObservedSpdx:
    byte_size: int
    sha256: str
    spdx_version: str
    document_id: str
    package_count: int
    file_count: int
    relationship_count: int
    schema_valid: bool
    relationship_to_archive_pending_review: bool

    def __repr__(self) -> str:
        return "ObservedSpdx(status='REDACTED_AGGREGATE_ONLY')"

    def __reduce__(self) -> "None":
        raise TypeError("PHASE28_AGGREGATE_SERIALIZATION_DENIED")


def _bounded_shape(root: object) -> None:
    stack: list[tuple[object, int]] = [(root, 0)]
    nodes = 0
    while stack:
        value, depth = stack.pop()
        nodes += 1
        if nodes > MAX_SPDX_NODES or depth > MAX_SPDX_DEPTH:
            errors.fail(errors.SPDX_INVALID)
        if type(value) is dict:
            if len(value) > 256:
                errors.fail(errors.SPDX_INVALID)
            for key, child in value.items():
                if type(key) is not str or not key or len(key) > 256:
                    errors.fail(errors.SPDX_INVALID)
                stack.append((child, depth + 1))
        elif type(value) is list:
            if len(value) > MAX_SPDX_RELATIONSHIPS:
                errors.fail(errors.SPDX_INVALID)
            for child in value:
                stack.append((child, depth + 1))
        elif type(value) is str:
            if len(value) > MAX_STRING_CHARS or "\x00" in value:
                errors.fail(errors.SPDX_INVALID)
        elif value is not None and type(value) not in {bool, int, float}:
            errors.fail(errors.SPDX_INVALID)


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            errors.fail(errors.SPDX_INVALID)
        result[key] = value
    return result


def _reject_constant(_value: str) -> "None":
    errors.fail(errors.SPDX_INVALID)


def _exact_list(root: dict[str, object], name: str, cap: int) -> list[object]:
    value = root.get(name)
    if type(value) is not list or len(value) > cap:
        errors.fail(errors.SPDX_INVALID)
    return value


def _nonempty_string(value: object) -> bool:
    return type(value) is str and bool(value) and len(value) <= MAX_STRING_CHARS


def _validate_package(value: object) -> None:
    if type(value) is not dict or not value:
        errors.fail(errors.SPDX_INVALID)
    if not _nonempty_string(value.get("SPDXID")) or not _nonempty_string(value.get("name")):
        errors.fail(errors.SPDX_INVALID)


def _validate_file(value: object) -> None:
    if type(value) is not dict or not value:
        errors.fail(errors.SPDX_INVALID)
    if not _nonempty_string(value.get("SPDXID")) or not _nonempty_string(value.get("fileName")):
        errors.fail(errors.SPDX_INVALID)


def _validate_relationship(value: object) -> None:
    if type(value) is not dict or not value:
        errors.fail(errors.SPDX_INVALID)
    required = (
        value.get("spdxElementId"),
        value.get("relationshipType"),
        value.get("relatedSpdxElement"),
    )
    if not all(_nonempty_string(item) for item in required):
        errors.fail(errors.SPDX_INVALID)


def observe_cpython_spdx(injected: object) -> ObservedSpdx:
    pin = PIN_BY_KEY[SPDX_KEY]
    observed = observe_injected_bytes(pin, injected)
    if type(injected) is not InjectedArtifact:
        errors.fail(errors.SPDX_INVALID)
    try:
        text = injected.payload.decode("utf-8", errors="strict")
        root = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except BaseException:
        errors.fail(errors.SPDX_INVALID)
    if type(root) is not dict or not root:
        errors.fail(errors.SPDX_INVALID)
    _bounded_shape(root)
    version = root.get("spdxVersion")
    document_id = root.get("SPDXID")
    namespace = root.get("documentNamespace")
    data_license = root.get("dataLicense")
    name = root.get("name")
    if (
        type(version) is not str
        or version not in SUPPORTED_SPDX_VERSIONS
        or type(document_id) is not str
        or document_id != "SPDXRef-DOCUMENT"
        or type(namespace) is not str
        or not namespace.startswith("https://")
        or data_license != "CC0-1.0"
        or not _nonempty_string(name)
    ):
        errors.fail(errors.SPDX_INVALID)
    packages = _exact_list(root, "packages", MAX_SPDX_PACKAGES)
    files = _exact_list(root, "files", MAX_SPDX_FILES)
    relationships = _exact_list(root, "relationships", MAX_SPDX_RELATIONSHIPS)
    if not packages or not relationships:
        errors.fail(errors.SPDX_INVALID)
    for item in packages:
        _validate_package(item)
    for item in files:
        _validate_file(item)
    for item in relationships:
        _validate_relationship(item)
    canonical = json.dumps(root, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    hashlib.sha256(canonical.encode("utf-8")).digest()
    return ObservedSpdx(
        observed.byte_size,
        observed.sha256,
        version,
        document_id,
        len(packages),
        len(files),
        len(relationships),
        True,
        True,
    )
