"""Pure exact-byte evidence transport; live acquisition stays fixed-fail."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib

from . import errors
from .pins import ArtifactPin, validate_pin


@dataclass(frozen=True, slots=True, repr=False)
class InjectedArtifact:
    key: str
    payload: bytes = field(repr=False)

    def __repr__(self) -> str:
        return "InjectedArtifact(<redacted>)"

    def __reduce__(self) -> "None":
        raise TypeError("PHASE28_RAW_SERIALIZATION_DENIED")


@dataclass(frozen=True, slots=True)
class ObservedArtifact:
    key: str
    byte_size: int
    sha256: str
    publication_pin_matched: bool


def observe_injected_bytes(pin: object, injected: object) -> ObservedArtifact:
    pin = validate_pin(pin)
    if type(injected) is not InjectedArtifact or type(injected.key) is not str:
        errors.fail(errors.ARTIFACT_INVALID)
    if injected.key != pin.key or type(injected.payload) is not bytes:
        errors.fail(errors.ARTIFACT_INVALID)
    size = len(injected.payload)
    if size > pin.max_bytes or size != pin.byte_size:
        errors.fail(errors.ARTIFACT_INVALID)
    digest = hashlib.sha256(injected.payload).hexdigest()
    matched = pin.sha256 is not None and digest == pin.sha256
    if pin.kind == "archive" and not matched:
        errors.fail(errors.ARTIFACT_INVALID)
    return ObservedArtifact(pin.key, size, digest, matched)


def acquire_live(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
