from __future__ import annotations

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json

import data_authority


class SharedArtworkSourceAuthorityError(ValueError):
    """Fixed, value-free failure at the shared Artwork identity boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


AUTHORITY_VERSION = "1.0"
AUTHORITY_STATUS = "SHARED_ARTWORK_IDENTITY_BOUND_PREPARATION_ONLY"
SOURCE_ROLE = "SIZE_INDEPENDENT_SHARED_SLIDE_ARTWORK_CONTENT"

PHYSICAL_PLAN_INVALID = "SAA001_PHYSICAL_PLAN_INVALID"
IDENTITY_INVALID = "SAA002_IDENTITY_INVALID"
IDENTITY_MISMATCH = "SAA003_IDENTITY_MISMATCH"
INTERNAL_INVARIANT_FAILED = "SAA004_INTERNAL_INVARIANT_FAILED"

_AUTHORITY_CAPABILITY = object()
_SERIALIZATION_DENIED = "opaque shared Artwork authority serialization denied"


def _deny_serialization(*_args: object, **_kwargs: object) -> object:
    raise TypeError(_SERIALIZATION_DENIED)


class SharedArtworkIdentityAuthority:
    """Sealed exact-(Artwork, format) authority without public identities."""

    __slots__ = (
        "version",
        "status",
        "source_role",
        "exact_artwork_format_identity_bound",
        "source_content_reviewed",
        "source_provenance_approved",
        "visual_qa_passed",
        "decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_identity_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("shared Artwork authorities are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> SharedArtworkIdentityAuthority:
        return self

    def __repr__(self) -> str:
        return (
            "SharedArtworkIdentityAuthority("
            f"version={AUTHORITY_VERSION!r}, "
            f"status={AUTHORITY_STATUS!r}, "
            f"source_role={SOURCE_ROLE!r}, "
            "exact_artwork_format_identity_bound=True, "
            "source_content_reviewed=False, "
            "source_provenance_approved=False, "
            "visual_qa_passed=False, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )


def _error(code: str) -> SharedArtworkSourceAuthorityError:
    return SharedArtworkSourceAuthorityError(code)


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _identity_commitment(artwork_id: object, format_code: object) -> str:
    if (
        type(artwork_id) is not str
        or artwork_id == ""
        or artwork_id.isspace()
        or type(format_code) is not str
        or format_code not in data_authority.FORMAT_CONTRACT
    ):
        raise _error(IDENTITY_INVALID)
    try:
        # json.dumps(ensure_ascii=True) would otherwise preserve an unpaired
        # surrogate as an escape and create an identity that no UTF-8 locator
        # can represent.
        artwork_id.encode("utf-8")
        material = json.dumps(
            {
                "artwork_id": artwork_id,
                "format_code": format_code,
                "identity_domain": "HMOS_SHARED_ARTWORK_SOURCE_V1",
            },
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError):
        raise _error(IDENTITY_INVALID) from None
    return sha256(material).hexdigest()


def _new_authority(identity_commitment_sha256: str) -> SharedArtworkIdentityAuthority:
    result = object.__new__(SharedArtworkIdentityAuthority)
    values = {
        "version": AUTHORITY_VERSION,
        "status": AUTHORITY_STATUS,
        "source_role": SOURCE_ROLE,
        "exact_artwork_format_identity_bound": True,
        "source_content_reviewed": False,
        "source_provenance_approved": False,
        "visual_qa_passed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_identity_commitment_sha256": identity_commitment_sha256,
        "_capability": _AUTHORITY_CAPABILITY,
    }
    for name, value in values.items():
        object.__setattr__(result, name, value)
    return result


def plan_shared_artwork_identity(
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> SharedArtworkIdentityAuthority:
    """Bind the accepted exact Artwork and format without carrying SKU data."""

    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except Exception:
        raise _error(PHYSICAL_PLAN_INVALID) from None
    commitment = _identity_commitment(physical.artwork_id, physical.format_code)
    return _new_authority(commitment)


def validate_shared_artwork_identity_authority(
    value: object,
    *,
    physical_format_plan: data_authority.PhysicalFormatPlan,
) -> SharedArtworkIdentityAuthority:
    """Strictly rederive and sanitize a transported identity authority."""

    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except Exception:
        raise _error(PHYSICAL_PLAN_INVALID) from None
    if (
        type(value) is not SharedArtworkIdentityAuthority
        or getattr(value, "_capability", None) is not _AUTHORITY_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    authority = value
    try:
        invalid = (
            type(authority.version) is not str
            or authority.version != AUTHORITY_VERSION
            or type(authority.status) is not str
            or authority.status != AUTHORITY_STATUS
            or type(authority.source_role) is not str
            or authority.source_role != SOURCE_ROLE
            or authority.exact_artwork_format_identity_bound is not True
            or authority.source_content_reviewed is not False
            or authority.source_provenance_approved is not False
            or authority.visual_qa_passed is not False
            or authority.decode_execution_allowed is not False
            or authority.render_execution_allowed is not False
            or authority.release_execution_allowed is not False
            or not _valid_digest(authority._identity_commitment_sha256)
        )
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if invalid:
        raise _error(INTERNAL_INVARIANT_FAILED)
    expected = _identity_commitment(physical.artwork_id, physical.format_code)
    if authority._identity_commitment_sha256 != expected:
        raise _error(INTERNAL_INVARIANT_FAILED)
    return _new_authority(expected)


def require_exact_artwork_format_identity(
    value: object,
    *,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    artwork_id: object,
    format_code: object,
) -> SharedArtworkIdentityAuthority:
    """Require an exact locator identity without normalization or disclosure."""

    authority = validate_shared_artwork_identity_authority(
        value,
        physical_format_plan=physical_format_plan,
    )
    try:
        supplied = _identity_commitment(artwork_id, format_code)
    except SharedArtworkSourceAuthorityError:
        raise _error(IDENTITY_MISMATCH) from None
    if supplied != authority._identity_commitment_sha256:
        raise _error(IDENTITY_MISMATCH)
    return authority


def safe_shared_artwork_authority_summary(value: object) -> dict[str, object]:
    if (
        type(value) is not SharedArtworkIdentityAuthority
        or getattr(value, "_capability", None) is not _AUTHORITY_CAPABILITY
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        invalid = (
            type(value.version) is not str
            or value.version != AUTHORITY_VERSION
            or type(value.status) is not str
            or value.status != AUTHORITY_STATUS
            or type(value.source_role) is not str
            or value.source_role != SOURCE_ROLE
            or value.exact_artwork_format_identity_bound is not True
            or value.source_content_reviewed is not False
            or value.source_provenance_approved is not False
            or value.visual_qa_passed is not False
            or value.decode_execution_allowed is not False
            or value.render_execution_allowed is not False
            or value.release_execution_allowed is not False
            or not _valid_digest(value._identity_commitment_sha256)
        )
        if invalid:
            raise _error(INTERNAL_INVARIANT_FAILED)
        return {
            "version": value.version,
            "status": value.status,
            "source_role": value.source_role,
            "exact_artwork_format_identity_bound": (
                value.exact_artwork_format_identity_bound
            ),
            "source_content_reviewed": value.source_content_reviewed,
            "source_provenance_approved": value.source_provenance_approved,
            "visual_qa_passed": value.visual_qa_passed,
            "decode_execution_allowed": value.decode_execution_allowed,
            "render_execution_allowed": value.render_execution_allowed,
            "release_execution_allowed": value.release_execution_allowed,
        }
    except SharedArtworkSourceAuthorityError:
        raise
    except Exception:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
