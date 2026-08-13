"""Untrusted aggregate-only Stage A observer; no acceptance authority exists."""

from __future__ import annotations

from dataclasses import dataclass
import re

from . import errors
from .pins import ARCHIVE_KEYS, PIN_BY_KEY, SPDX_KEY, validate_all_pins
from .raw_zip import MAX_MEMBERS, MAX_TOTAL_UNCOMPRESSED_BYTES, observe_raw_zip
from .spdx_observer import (
    MAX_SPDX_FILES,
    MAX_SPDX_PACKAGES,
    MAX_SPDX_RELATIONSHIPS,
    ObservedSpdx,
    SUPPORTED_SPDX_VERSIONS,
    observe_cpython_spdx,
)
from .transport import InjectedArtifact, observe_injected_bytes


_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_STATUS = "UNTRUSTED_OBSERVATION_NO_AUTHORITY"


class _OpaqueAggregate:
    __slots__ = ()

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status='REDACTED_AGGREGATE_ONLY')"

    def __reduce__(self) -> "None":
        raise TypeError("PHASE28_AGGREGATE_SERIALIZATION_DENIED")


@dataclass(frozen=True, slots=True, repr=False)
class ArchiveObservation(_OpaqueAggregate):
    key: str
    byte_size: int
    sha256: str
    member_count: int
    total_uncompressed_bytes: int
    topology_sha256: str


@dataclass(frozen=True, slots=True, repr=False)
class StageAObservation(_OpaqueAggregate):
    status: str
    archives: tuple[ArchiveObservation, ...]
    spdx: ObservedSpdx
    artifact_count: int
    archive_count: int
    live_acquisition_unlocked: bool
    extraction_unlocked: bool
    readiness_granted: bool
    authority_granted: bool


def _sha256(value: object) -> bool:
    return type(value) is str and _SHA256.fullmatch(value) is not None


def _validate_archive(value: object, expected_key: str) -> ArchiveObservation:
    if type(value) is not ArchiveObservation:
        errors.fail(errors.ARTIFACT_INVALID)
    try:
        pin = PIN_BY_KEY[expected_key]
        if (
            type(value.key) is not str
            or value.key != expected_key
            or type(value.byte_size) is not int
            or value.byte_size != pin.byte_size
            or not _sha256(value.sha256)
            or value.sha256 != pin.sha256
            or type(value.member_count) is not int
            or not 1 <= value.member_count <= MAX_MEMBERS
            or type(value.total_uncompressed_bytes) is not int
            or not 0 <= value.total_uncompressed_bytes <= MAX_TOTAL_UNCOMPRESSED_BYTES
            or not _sha256(value.topology_sha256)
        ):
            errors.fail(errors.ARTIFACT_INVALID)
        return ArchiveObservation(
            value.key,
            value.byte_size,
            value.sha256,
            value.member_count,
            value.total_uncompressed_bytes,
            value.topology_sha256,
        )
    except (AttributeError, TypeError):
        errors.fail(errors.ARTIFACT_INVALID)


def _validate_spdx(value: object) -> ObservedSpdx:
    if type(value) is not ObservedSpdx:
        errors.fail(errors.ARTIFACT_INVALID)
    try:
        if (
            type(value.byte_size) is not int
            or value.byte_size != PIN_BY_KEY[SPDX_KEY].byte_size
            or not _sha256(value.sha256)
            or type(value.spdx_version) is not str
            or value.spdx_version not in SUPPORTED_SPDX_VERSIONS
            or type(value.document_id) is not str
            or value.document_id != "SPDXRef-DOCUMENT"
            or type(value.package_count) is not int
            or not 1 <= value.package_count <= MAX_SPDX_PACKAGES
            or type(value.file_count) is not int
            or not 0 <= value.file_count <= MAX_SPDX_FILES
            or type(value.relationship_count) is not int
            or not 1 <= value.relationship_count <= MAX_SPDX_RELATIONSHIPS
            or type(value.schema_valid) is not bool
            or value.schema_valid is not True
            or type(value.relationship_to_archive_pending_review) is not bool
            or value.relationship_to_archive_pending_review is not True
        ):
            errors.fail(errors.ARTIFACT_INVALID)
        return ObservedSpdx(
            value.byte_size,
            value.sha256,
            value.spdx_version,
            value.document_id,
            value.package_count,
            value.file_count,
            value.relationship_count,
            True,
            True,
        )
    except (AttributeError, TypeError):
        errors.fail(errors.ARTIFACT_INVALID)


def _reconstruct_untrusted(record: object) -> StageAObservation:
    if type(record) is not StageAObservation:
        errors.fail(errors.ARTIFACT_INVALID)
    try:
        fields_valid = (
            type(record.status) is str
            and record.status == _STATUS
            and type(record.archives) is tuple
            and len(record.archives) == 3
            and type(record.spdx) is ObservedSpdx
            and type(record.artifact_count) is int
            and record.artifact_count == 4
            and type(record.archive_count) is int
            and record.archive_count == 3
            and type(record.live_acquisition_unlocked) is bool
            and record.live_acquisition_unlocked is False
            and type(record.extraction_unlocked) is bool
            and record.extraction_unlocked is False
            and type(record.readiness_granted) is bool
            and record.readiness_granted is False
            and type(record.authority_granted) is bool
            and record.authority_granted is False
        )
    except AttributeError:
        errors.fail(errors.ARTIFACT_INVALID)
    if not fields_valid:
        errors.fail(errors.ARTIFACT_INVALID)
    archives = tuple(
        _validate_archive(value, expected_key)
        for value, expected_key in zip(record.archives, ARCHIVE_KEYS)
    )
    spdx = _validate_spdx(record.spdx)
    return StageAObservation(_STATUS, archives, spdx, 4, 3, False, False, False, False)


@dataclass(slots=True)
class MemoryObservationSink:
    _record: StageAObservation | None = None

    def store(self, record: object) -> None:
        if self._record is not None:
            errors.fail(errors.ARTIFACT_INVALID)
        self._record = _reconstruct_untrusted(record)

    def read(self) -> StageAObservation:
        if self._record is None:
            errors.fail(errors.ARTIFACT_INVALID)
        return _reconstruct_untrusted(self._record)


def observe_stage_a(artifacts: object, sink: object) -> StageAObservation:
    validate_all_pins()
    if type(artifacts) is not tuple or len(artifacts) != 4:
        errors.fail(errors.ARTIFACT_INVALID)
    if type(sink) is not MemoryObservationSink:
        errors.fail(errors.ARTIFACT_INVALID)
    by_key: dict[str, InjectedArtifact] = {}
    for item in artifacts:
        if (
            type(item) is not InjectedArtifact
            or type(item.key) is not str
            or type(item.payload) is not bytes
            or item.key in by_key
        ):
            errors.fail(errors.ARTIFACT_INVALID)
        by_key[item.key] = item
    if set(by_key) != set(PIN_BY_KEY):
        errors.fail(errors.ARTIFACT_INVALID)
    archives: list[ArchiveObservation] = []
    for key in ARCHIVE_KEYS:
        item = by_key[key]
        observed = observe_injected_bytes(PIN_BY_KEY[key], item)
        topology = observe_raw_zip(item.payload)
        archives.append(
            ArchiveObservation(
                key,
                observed.byte_size,
                observed.sha256,
                topology.member_count,
                topology.total_uncompressed_bytes,
                topology.topology_sha256,
            )
        )
    record = StageAObservation(
        _STATUS,
        tuple(archives),
        observe_cpython_spdx(by_key[SPDX_KEY]),
        4,
        3,
        False,
        False,
        False,
        False,
    )
    sink.store(record)
    return sink.read()


def acquire_and_observe_live(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def extract_or_build(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
