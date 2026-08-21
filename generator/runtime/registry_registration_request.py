"""Pure exact registration request for Artwork 1042; never allocates identifiers."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import re


VERSION = "1.0"
STATUS = "AWAITING_AUTHORIZED_REGISTRY_CREATE_EVENT"
ARTWORK_ID = "1042"
REGISTRATION_DEFINITION_SHA256 = (
    "459672a9b8585cf5b5ce40415be078316536ce5d3d4f204d973e95ed5e5417cc"
)
APPROVED_REGISTRY_SHA256 = (
    "1674501347df754746d3b54ea1450fe265b6dd5ba2bf1dcc99eed4ffb286d9ca"
)
SOURCE_STAGE_PRODUCT_DATA_SHA256 = (
    "e16bdb4bd7870efd2c80cad7cb83db17bd788fced36f40083c48bab0864feb3c"
)
CANONICAL_SIZES = (
    "28×35",
    "35×44",
    "44×55",
    "55×70",
    "80×100",
    "100×120",
)
PRODUCT_REQUIRED_FIELDS = (
    "Product ID",
    "Internal Name",
    "Lifecycle Status",
    "Creation Date",
    "Modification Date",
    "Record Version",
    "Change Basis",
    "Data Owner",
    "Verification State",
)
PASSPORT_REQUIRED_FIELDS = (
    "Passport ID",
    "Product ID",
    "Internal Name",
    "Brand",
    "Category",
    "Base Description",
    "Passport Status",
    "Creation Date",
    "Modification Date",
    "Record Version",
    "Change Basis",
    "Data Owner",
    "Source Evidence",
    "Verification Date",
    "Verification Result",
)
SKU_REQUIRED_FIELDS = (
    "SKU ID",
    "Product ID",
    "Passport ID",
    "Variant Code",
    "Size",
    "SKU Status",
    "Creation Date",
    "Modification Date",
    "Record Version",
    "Change Basis",
    "Data Owner",
    "Verification State",
)
UNRESOLVED_AUTHORITATIVE_INPUTS = (
    "AUTHORIZED_CREATE_EVENT",
    "AUTHORIZATION_REFERENCE",
    "PRODUCT_ID",
    "PASSPORT_ID",
    "SIX_SKU_IDS",
    "SIX_VARIANT_CODES",
    "INTERNAL_NAMES",
    "LIFECYCLE_STATUSES",
    "CREATION_AND_MODIFICATION_DATES",
    "RECORD_VERSIONS",
    "CHANGE_BASIS",
    "DATA_OWNER",
    "PASSPORT_SOURCE_EVIDENCE",
    "VERIFICATION_DATE_AND_RESULTS",
    "AUTHORITATIVE_PACKAGE_CONTENTS",
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class RegistryRegistrationRequestError(ValueError):
    """Fixed, value-free request validation failure."""

    def __init__(self, code: str = "RRR001_REQUEST_INVALID") -> None:
        super().__init__(code)
        self.code = code


def _deny_serialization(*_args, **_kwargs):
    raise RegistryRegistrationRequestError()


@dataclass(frozen=True, slots=True, repr=False)
class RequestedSku:
    size: str
    sku_id: None
    passport_id: None
    variant_code: None


@dataclass(frozen=True, slots=True, repr=False)
class RegistryRegistrationRequest:
    version: str
    status: str
    artwork_id: str
    registration_definition_sha256: str
    approved_registry_sha256: str
    source_stage_product_data_sha256: str
    product_record_count: int
    passport_record_count: int
    requested_skus: tuple[RequestedSku, ...]
    product_required_fields: tuple[str, ...]
    passport_required_fields: tuple[str, ...]
    sku_required_fields: tuple[str, ...]
    unresolved_authoritative_inputs: tuple[str, ...]
    identifiers_allocated_count: int
    authorized_create_event_present: bool
    registry_write_allowed: bool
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


def _payload(request: RegistryRegistrationRequest) -> dict[str, object]:
    return {
        "version": request.version,
        "status": request.status,
        "artwork_id": request.artwork_id,
        "registration_definition_sha256": (
            request.registration_definition_sha256
        ),
        "approved_registry_sha256": request.approved_registry_sha256,
        "source_stage_product_data_sha256": (
            request.source_stage_product_data_sha256
        ),
        "product_record_count": request.product_record_count,
        "passport_record_count": request.passport_record_count,
        "requested_skus": [
            {
                "size": item.size,
                "sku_id": item.sku_id,
                "passport_id": item.passport_id,
                "variant_code": item.variant_code,
            }
            for item in request.requested_skus
        ],
        "product_required_fields": list(request.product_required_fields),
        "passport_required_fields": list(request.passport_required_fields),
        "sku_required_fields": list(request.sku_required_fields),
        "unresolved_authoritative_inputs": list(
            request.unresolved_authoritative_inputs
        ),
        "identifiers_allocated_count": request.identifiers_allocated_count,
        "authorized_create_event_present": request.authorized_create_event_present,
        "registry_write_allowed": request.registry_write_allowed,
        "decode_execution_allowed": request.decode_execution_allowed,
        "render_execution_allowed": request.render_execution_allowed,
        "preview_execution_allowed": request.preview_execution_allowed,
        "wb_action_allowed": request.wb_action_allowed,
        "release_execution_allowed": request.release_execution_allowed,
        "push_allowed": request.push_allowed,
    }


def _commitment(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def artwork_1042_registration_request() -> RegistryRegistrationRequest:
    """Return the exact unallocated request without reading or writing a Registry."""

    values = {
        "version": VERSION,
        "status": STATUS,
        "artwork_id": ARTWORK_ID,
        "registration_definition_sha256": REGISTRATION_DEFINITION_SHA256,
        "approved_registry_sha256": APPROVED_REGISTRY_SHA256,
        "source_stage_product_data_sha256": SOURCE_STAGE_PRODUCT_DATA_SHA256,
        "product_record_count": 1,
        "passport_record_count": 1,
        "requested_skus": tuple(
            RequestedSku(
                size=size,
                sku_id=None,
                passport_id=None,
                variant_code=None,
            )
            for size in CANONICAL_SIZES
        ),
        "product_required_fields": PRODUCT_REQUIRED_FIELDS,
        "passport_required_fields": PASSPORT_REQUIRED_FIELDS,
        "sku_required_fields": SKU_REQUIRED_FIELDS,
        "unresolved_authoritative_inputs": UNRESOLVED_AUTHORITATIVE_INPUTS,
        "identifiers_allocated_count": 0,
        "authorized_create_event_present": False,
        "registry_write_allowed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
    provisional = RegistryRegistrationRequest(
        **values,
        _commitment_sha256="0" * 64,
    )
    request = RegistryRegistrationRequest(
        **values,
        _commitment_sha256=_commitment(_payload(provisional)),
    )
    return validate_registry_registration_request(request)


def validate_registry_registration_request(
    request: object,
) -> RegistryRegistrationRequest:
    """Accept only the exact unallocated request; never accept invented IDs."""

    try:
        valid = (
            type(request) is RegistryRegistrationRequest
            and type(request.version) is str
            and request.version == VERSION
            and type(request.status) is str
            and request.status == STATUS
            and type(request.artwork_id) is str
            and request.artwork_id == ARTWORK_ID
            and type(request.registration_definition_sha256) is str
            and request.registration_definition_sha256
            == REGISTRATION_DEFINITION_SHA256
            and _HEX64.fullmatch(request.registration_definition_sha256)
            is not None
            and type(request.approved_registry_sha256) is str
            and request.approved_registry_sha256 == APPROVED_REGISTRY_SHA256
            and _HEX64.fullmatch(request.approved_registry_sha256) is not None
            and type(request.source_stage_product_data_sha256) is str
            and request.source_stage_product_data_sha256
            == SOURCE_STAGE_PRODUCT_DATA_SHA256
            and _HEX64.fullmatch(request.source_stage_product_data_sha256)
            is not None
            and type(request.product_record_count) is int
            and request.product_record_count == 1
            and type(request.passport_record_count) is int
            and request.passport_record_count == 1
            and type(request.requested_skus) is tuple
            and len(request.requested_skus) == 6
            and tuple(item.size for item in request.requested_skus)
            == CANONICAL_SIZES
            and all(
                type(item) is RequestedSku
                and item.sku_id is None
                and item.passport_id is None
                and item.variant_code is None
                for item in request.requested_skus
            )
            and type(request.product_required_fields) is tuple
            and request.product_required_fields == PRODUCT_REQUIRED_FIELDS
            and type(request.passport_required_fields) is tuple
            and request.passport_required_fields == PASSPORT_REQUIRED_FIELDS
            and type(request.sku_required_fields) is tuple
            and request.sku_required_fields == SKU_REQUIRED_FIELDS
            and type(request.unresolved_authoritative_inputs) is tuple
            and request.unresolved_authoritative_inputs
            == UNRESOLVED_AUTHORITATIVE_INPUTS
            and type(request.identifiers_allocated_count) is int
            and request.identifiers_allocated_count == 0
            and type(request.authorized_create_event_present) is bool
            and request.authorized_create_event_present is False
            and all(
                type(getattr(request, field_name)) is bool
                and getattr(request, field_name) is False
                for field_name in (
                    "registry_write_allowed",
                    "decode_execution_allowed",
                    "render_execution_allowed",
                    "preview_execution_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "push_allowed",
                )
            )
            and type(request._commitment_sha256) is str
            and _HEX64.fullmatch(request._commitment_sha256) is not None
            and request._commitment_sha256 == _commitment(_payload(request))
        )
    except Exception:
        valid = False
    if not valid:
        raise RegistryRegistrationRequestError()
    return request


def safe_registry_registration_request_summary(
    request: object,
) -> dict[str, object]:
    """Return the exact path-free missing-authority summary."""

    value = validate_registry_registration_request(request)
    return {
        "status": "WAITING_FOR_AUTHORIZED_REGISTRY_CREATE_EVENT",
        "artwork_id": value.artwork_id,
        "product_records_required": value.product_record_count,
        "passport_records_required": value.passport_record_count,
        "sku_records_required": len(value.requested_skus),
        "canonical_sizes": [item.size for item in value.requested_skus],
        "corporate_identifiers_required": 8,
        "corporate_identifiers_allocated": value.identifiers_allocated_count,
        "variant_codes_required": 6,
        "variant_codes_allocated": 0,
        "unresolved_authoritative_input_count": len(
            value.unresolved_authoritative_inputs
        ),
        "authorized_create_event_present": False,
        "registry_write_allowed": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
