"""Pure exact authority record for the accepted all-15 local source set."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import re


VERSION = "1.0"
STATUS = "USER_SOURCE_USE_AUTHORITY_ACCEPTED"
ARTWORK_COUNT = 15
PREPARATION_RECEIPT_SHA256 = (
    "6d52215a3758f223a45f3b5f5357e3e2f5a30848a4e4f171f0024ff2bbd4437b"
)
PROVENANCE_OBSERVATION_SHA256 = (
    "b85456b94e699fbca73913ffb959613aec4ba9346f84993f1e72720ef09c4e7c"
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class SourceUseAuthorityError(ValueError):
    """Fixed, value-free error for invalid or mutated authority evidence."""

    def __init__(self, code: str = "SUA001_AUTHORITY_INVALID") -> None:
        super().__init__(code)
        self.code = code


def _deny_serialization(*_args, **_kwargs):
    raise SourceUseAuthorityError()


@dataclass(frozen=True, slots=True, repr=False)
class SourceUseAuthority:
    version: str
    status: str
    preparation_receipt_sha256: str
    provenance_observation_sha256: str
    artwork_count: int
    user_source_use_authority: bool
    embedded_manifest_artwork_count: int
    technical_signature_verified_artwork_count: int
    external_license_audit_performed: bool
    point_of_use_reverification_required: bool
    composed_content_visual_qa_approved: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    preview_execution_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    push_allowed: bool
    _commitment_sha256: str = field(repr=False)

    __copy__ = _deny_serialization
    __deepcopy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization


def _payload(value: SourceUseAuthority) -> dict[str, object]:
    return {
        "version": value.version,
        "status": value.status,
        "preparation_receipt_sha256": value.preparation_receipt_sha256,
        "provenance_observation_sha256": value.provenance_observation_sha256,
        "artwork_count": value.artwork_count,
        "user_source_use_authority": value.user_source_use_authority,
        "embedded_manifest_artwork_count": value.embedded_manifest_artwork_count,
        "technical_signature_verified_artwork_count": (
            value.technical_signature_verified_artwork_count
        ),
        "external_license_audit_performed": value.external_license_audit_performed,
        "point_of_use_reverification_required": (
            value.point_of_use_reverification_required
        ),
        "composed_content_visual_qa_approved": (
            value.composed_content_visual_qa_approved
        ),
        "decode_execution_allowed": value.decode_execution_allowed,
        "render_execution_allowed": value.render_execution_allowed,
        "preview_execution_allowed": value.preview_execution_allowed,
        "wb_action_allowed": value.wb_action_allowed,
        "release_execution_allowed": value.release_execution_allowed,
        "push_allowed": value.push_allowed,
    }


def _digest(value: SourceUseAuthority) -> str:
    encoded = json.dumps(
        _payload(value), ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def accepted_all_15_source_use_authority() -> SourceUseAuthority:
    """Return the exact user authority without inventing signature evidence."""

    values = {
        "version": VERSION,
        "status": STATUS,
        "preparation_receipt_sha256": PREPARATION_RECEIPT_SHA256,
        "provenance_observation_sha256": PROVENANCE_OBSERVATION_SHA256,
        "artwork_count": ARTWORK_COUNT,
        "user_source_use_authority": True,
        "embedded_manifest_artwork_count": 0,
        "technical_signature_verified_artwork_count": 0,
        "external_license_audit_performed": False,
        "point_of_use_reverification_required": True,
        "composed_content_visual_qa_approved": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
    provisional = SourceUseAuthority(**values, _commitment_sha256="0" * 64)
    value = SourceUseAuthority(**values, _commitment_sha256=_digest(provisional))
    return validate_source_use_authority(value)


def validate_source_use_authority(value: object) -> SourceUseAuthority:
    """Deeply validate the exact immutable authority record."""

    try:
        valid = (
            type(value) is SourceUseAuthority
            and type(value.version) is str
            and value.version == VERSION
            and type(value.status) is str
            and value.status == STATUS
            and type(value.preparation_receipt_sha256) is str
            and value.preparation_receipt_sha256 == PREPARATION_RECEIPT_SHA256
            and type(value.provenance_observation_sha256) is str
            and value.provenance_observation_sha256 == PROVENANCE_OBSERVATION_SHA256
            and type(value.artwork_count) is int
            and value.artwork_count == ARTWORK_COUNT
            and value.user_source_use_authority is True
            and type(value.embedded_manifest_artwork_count) is int
            and value.embedded_manifest_artwork_count == 0
            and type(value.technical_signature_verified_artwork_count) is int
            and value.technical_signature_verified_artwork_count == 0
            and value.external_license_audit_performed is False
            and value.point_of_use_reverification_required is True
            and value.composed_content_visual_qa_approved is False
            and all(
                getattr(value, name) is False
                for name in (
                    "decode_execution_allowed",
                    "render_execution_allowed",
                    "preview_execution_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "push_allowed",
                )
            )
            and type(value._commitment_sha256) is str
            and _HEX64.fullmatch(value._commitment_sha256) is not None
            and value._commitment_sha256 == _digest(value)
        )
    except Exception:
        valid = False
    if not valid:
        raise SourceUseAuthorityError()
    return value


def safe_source_use_authority_summary(value: object) -> dict[str, object]:
    """Return aggregate authority facts without paths, identities, or actions."""

    authority = validate_source_use_authority(value)
    return {
        "status": authority.status,
        "source_use_authority_ready_artwork_count": authority.artwork_count,
        "required_artwork_count": ARTWORK_COUNT,
        "technical_signature_verified_artwork_count": 0,
        "external_license_audit_performed": False,
        "point_of_use_reverification_required": True,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
