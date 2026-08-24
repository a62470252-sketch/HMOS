"""Pure exact authority record for the accepted all-15 local source set."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import re


VERSION = "2.0"
STATUS = "USER_SOURCE_USE_AUTHORITY_ACCEPTED"
ARTWORK_COUNT = 15
PREPARATION_RECEIPT_SHA256 = (
    "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"
)
HISTORICAL_SOURCE_USE_AUTHORITY_SHA256 = (
    "296b9cad8c7a642eeb1d83c09a1748950232762592d8fc6750ca87f56e818b5e"
)
AUTHORITY_REBIND_REQUEST_SHA256 = (
    "b35ce2c4e26930fd0bf732c26eabe16c27c319cd85a758d7c89cae7ba3c9b05e"
)
DECISION_SHA256 = (
    "aac84c07f1f0cf1b9a7c68306b7cc1a404260bc3971bbea048bda37381e3e726"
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
    decision_sha256: str
    preparation_receipt_sha256: str
    historical_source_use_authority_sha256: str
    authority_rebind_request_sha256: str
    provenance_observation_sha256: str
    provenance_observation_current_for_complete_set: bool
    artwork_count: int
    historical_authority_still_matching_artwork_count: int
    exact_rebind_accepted_artwork_count: int
    user_source_use_authority: bool
    embedded_manifest_artwork_count: int
    technical_signature_verified_artwork_count: int
    external_license_audit_performed: bool
    absence_of_c2pa_jumbf_is_independent_source_use_blocker: bool
    point_of_use_reverification_required: bool
    composed_content_visual_qa_approved: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    preview_execution_allowed: bool
    fast_workers_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    publication_allowed: bool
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
        "decision_sha256": value.decision_sha256,
        "preparation_receipt_sha256": value.preparation_receipt_sha256,
        "historical_source_use_authority_sha256": (
            value.historical_source_use_authority_sha256
        ),
        "authority_rebind_request_sha256": value.authority_rebind_request_sha256,
        "provenance_observation_sha256": value.provenance_observation_sha256,
        "provenance_observation_current_for_complete_set": (
            value.provenance_observation_current_for_complete_set
        ),
        "artwork_count": value.artwork_count,
        "historical_authority_still_matching_artwork_count": (
            value.historical_authority_still_matching_artwork_count
        ),
        "exact_rebind_accepted_artwork_count": (
            value.exact_rebind_accepted_artwork_count
        ),
        "user_source_use_authority": value.user_source_use_authority,
        "embedded_manifest_artwork_count": value.embedded_manifest_artwork_count,
        "technical_signature_verified_artwork_count": (
            value.technical_signature_verified_artwork_count
        ),
        "external_license_audit_performed": value.external_license_audit_performed,
        "absence_of_c2pa_jumbf_is_independent_source_use_blocker": (
            value.absence_of_c2pa_jumbf_is_independent_source_use_blocker
        ),
        "point_of_use_reverification_required": (
            value.point_of_use_reverification_required
        ),
        "composed_content_visual_qa_approved": (
            value.composed_content_visual_qa_approved
        ),
        "decode_execution_allowed": value.decode_execution_allowed,
        "render_execution_allowed": value.render_execution_allowed,
        "preview_execution_allowed": value.preview_execution_allowed,
        "fast_workers_allowed": value.fast_workers_allowed,
        "wb_action_allowed": value.wb_action_allowed,
        "release_execution_allowed": value.release_execution_allowed,
        "publication_allowed": value.publication_allowed,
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
        "decision_sha256": DECISION_SHA256,
        "preparation_receipt_sha256": PREPARATION_RECEIPT_SHA256,
        "historical_source_use_authority_sha256": (
            HISTORICAL_SOURCE_USE_AUTHORITY_SHA256
        ),
        "authority_rebind_request_sha256": AUTHORITY_REBIND_REQUEST_SHA256,
        "provenance_observation_sha256": PROVENANCE_OBSERVATION_SHA256,
        "provenance_observation_current_for_complete_set": False,
        "artwork_count": ARTWORK_COUNT,
        "historical_authority_still_matching_artwork_count": 6,
        "exact_rebind_accepted_artwork_count": 9,
        "user_source_use_authority": True,
        "embedded_manifest_artwork_count": 0,
        "technical_signature_verified_artwork_count": 0,
        "external_license_audit_performed": False,
        "absence_of_c2pa_jumbf_is_independent_source_use_blocker": False,
        "point_of_use_reverification_required": True,
        "composed_content_visual_qa_approved": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "fast_workers_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "publication_allowed": False,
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
            and type(value.decision_sha256) is str
            and value.decision_sha256 == DECISION_SHA256
            and type(value.preparation_receipt_sha256) is str
            and value.preparation_receipt_sha256 == PREPARATION_RECEIPT_SHA256
            and type(value.historical_source_use_authority_sha256) is str
            and value.historical_source_use_authority_sha256
            == HISTORICAL_SOURCE_USE_AUTHORITY_SHA256
            and type(value.authority_rebind_request_sha256) is str
            and value.authority_rebind_request_sha256
            == AUTHORITY_REBIND_REQUEST_SHA256
            and type(value.provenance_observation_sha256) is str
            and value.provenance_observation_sha256 == PROVENANCE_OBSERVATION_SHA256
            and value.provenance_observation_current_for_complete_set is False
            and type(value.artwork_count) is int
            and value.artwork_count == ARTWORK_COUNT
            and type(value.historical_authority_still_matching_artwork_count) is int
            and value.historical_authority_still_matching_artwork_count == 6
            and type(value.exact_rebind_accepted_artwork_count) is int
            and value.exact_rebind_accepted_artwork_count == 9
            and value.user_source_use_authority is True
            and type(value.embedded_manifest_artwork_count) is int
            and value.embedded_manifest_artwork_count == 0
            and type(value.technical_signature_verified_artwork_count) is int
            and value.technical_signature_verified_artwork_count == 0
            and value.external_license_audit_performed is False
            and value.absence_of_c2pa_jumbf_is_independent_source_use_blocker
            is False
            and value.point_of_use_reverification_required is True
            and value.composed_content_visual_qa_approved is False
            and all(
                getattr(value, name) is False
                for name in (
                    "decode_execution_allowed",
                    "render_execution_allowed",
                    "preview_execution_allowed",
                    "fast_workers_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "publication_allowed",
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
        "absence_of_c2pa_jumbf_is_independent_source_use_blocker": False,
        "point_of_use_reverification_required": True,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "fast_workers_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "publication_allowed": False,
        "push_allowed": False,
    }
