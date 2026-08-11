from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from types import MappingProxyType


class SharedSlideTreatmentError(ValueError):
    """A fixed, value-free failure at the treatment-plan boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


VERSION = "1.0"
FORMAT_KEY = "vertical"
POLICY_CONTRACT_VERSION = "1.1"

ACCEPTED_SHARED_SLIDE_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "07",
    "08",
    "09",
    "10",
    "11",
)
EXACT_SIZE_SLIDE_ID = "06"
ACCEPTED_SLIDE_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06",
    "07",
    "08",
    "09",
    "10",
    "11",
)

ACCEPTED_COMPOSITION = "10_SHARED_PLUS_1_EXACT_SIZE_06"
MEDIA_MASTER_ASSET_COUNT = 16
SKU_PACKAGE_CARD_COUNT = 11
EXACT_SIZE_VARIANT_COUNT = 6

ROLE_SHARED_MEDIA_MASTER = "SHARED_MEDIA_MASTER"
ROLE_EXACT_SIZE_MEDIA_MASTER = "EXACT_SIZE_MEDIA_MASTER"

RETAIN_PINNED_GEOMETRY_NEUTRAL = "RETAIN_PINNED_GEOMETRY_NEUTRAL"
RETAIN_EXACT_SIZE_SLIDE_06 = "RETAIN_EXACT_SIZE_SLIDE_06"
REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED = (
    "REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED"
)

EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE = (
    "EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE"
)
EXISTING_STRICT_EXACT_SIZE_HANDOFF = "EXISTING_STRICT_EXACT_SIZE_HANDOFF"
CURRENT_GEOMETRY_BEARING_CONFIGURATION = (
    "CURRENT_GEOMETRY_BEARING_CONFIGURATION"
)
CURRENT_LEGACY_GEOMETRY_OVERRIDE_FORBIDDEN = (
    "CURRENT_LEGACY_GEOMETRY_OVERRIDE_FORBIDDEN"
)
CURRENT_PINNED_SHARED_ASSET_GEOMETRY_CONFLICT = (
    "CURRENT_PINNED_SHARED_ASSET_GEOMETRY_CONFLICT"
)

SEPARATE_REVIEW_AND_PIN_REQUIRED = "SEPARATE_REVIEW_AND_PIN_REQUIRED"
PLAN_STATUS = "BLOCKED_PENDING_SHARED_SLIDE_NEUTRAL_REDESIGN"

ERROR_INPUT_INVALID = "SHARED_SLIDE_TREATMENT_INPUT_INVALID"
ERROR_CONTRACT_INVALID = "SHARED_SLIDE_TREATMENT_CONTRACT_INVALID"

PINNED_NEUTRAL_SLIDE_IDS = frozenset({"05", "11"})
REDESIGN_REQUIRED_SLIDE_IDS = frozenset(
    {"01", "02", "03", "04", "07", "08", "09", "10"}
)

TREATMENT_BY_SLIDE = MappingProxyType(
    {
        "01": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "02": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "03": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "04": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "05": RETAIN_PINNED_GEOMETRY_NEUTRAL,
        "06": RETAIN_EXACT_SIZE_SLIDE_06,
        "07": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "08": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "09": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "10": REDESIGN_TO_GEOMETRY_NEUTRAL_REQUIRED,
        "11": RETAIN_PINNED_GEOMETRY_NEUTRAL,
    }
)

CURRENT_EVIDENCE_BY_SLIDE = MappingProxyType(
    {
        "01": CURRENT_GEOMETRY_BEARING_CONFIGURATION,
        "02": CURRENT_LEGACY_GEOMETRY_OVERRIDE_FORBIDDEN,
        "03": CURRENT_GEOMETRY_BEARING_CONFIGURATION,
        "04": CURRENT_LEGACY_GEOMETRY_OVERRIDE_FORBIDDEN,
        "05": EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
        "06": EXISTING_STRICT_EXACT_SIZE_HANDOFF,
        "07": CURRENT_PINNED_SHARED_ASSET_GEOMETRY_CONFLICT,
        "08": CURRENT_PINNED_SHARED_ASSET_GEOMETRY_CONFLICT,
        "09": CURRENT_GEOMETRY_BEARING_CONFIGURATION,
        "10": CURRENT_LEGACY_GEOMETRY_OVERRIDE_FORBIDDEN,
        "11": EXISTING_PINNED_VERTICAL_NEUTRAL_CERTIFICATE,
    }
)


@dataclass(frozen=True, slots=True)
class SlideTreatment:
    slide_id: str
    accepted_role: str
    treatment: str
    current_evidence: str
    changed_material_disposition: str
    caller_self_certification_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class SharedSlideTreatmentPlan:
    version: str
    status: str
    format_key: str
    policy_contract_version: str
    accepted_composition: str
    media_master_asset_count: int
    sku_package_card_count: int
    shared_slide_count: int
    pinned_neutral_count: int
    exact_size_count: int
    exact_size_variant_count: int
    redesign_required_count: int
    treatments: tuple[SlideTreatment, ...]
    treatment_plan_fingerprint: str
    mutation_allowed: bool
    caller_self_certification_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


def _error(code: str) -> SharedSlideTreatmentError:
    return SharedSlideTreatmentError(code)


def _role(slide_id: str) -> str:
    if slide_id == EXACT_SIZE_SLIDE_ID:
        return ROLE_EXACT_SIZE_MEDIA_MASTER
    return ROLE_SHARED_MEDIA_MASTER


def _record(slide_id: str) -> SlideTreatment:
    return SlideTreatment(
        slide_id=slide_id,
        accepted_role=_role(slide_id),
        treatment=TREATMENT_BY_SLIDE[slide_id],
        current_evidence=CURRENT_EVIDENCE_BY_SLIDE[slide_id],
        changed_material_disposition=SEPARATE_REVIEW_AND_PIN_REQUIRED,
        caller_self_certification_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )


def _fingerprint(treatments: tuple[SlideTreatment, ...]) -> str:
    payload = {
        "accepted_composition": ACCEPTED_COMPOSITION,
        "format_key": FORMAT_KEY,
        "exact_size_variant_count": EXACT_SIZE_VARIANT_COUNT,
        "media_master_asset_count": MEDIA_MASTER_ASSET_COUNT,
        "policy_contract_version": POLICY_CONTRACT_VERSION,
        "sku_package_card_count": SKU_PACKAGE_CARD_COUNT,
        "treatments": [
            {
                "accepted_role": record.accepted_role,
                "changed_material_disposition": (
                    record.changed_material_disposition
                ),
                "current_evidence": record.current_evidence,
                "slide_id": record.slide_id,
                "treatment": record.treatment,
            }
            for record in treatments
        ],
        "version": VERSION,
    }
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(encoded).hexdigest()


def plan_vertical_shared_slide_treatments() -> SharedSlideTreatmentPlan:
    """Return the fixed no-render treatment plan; callers provide no facts."""

    treatments = tuple(_record(slide_id) for slide_id in ACCEPTED_SLIDE_IDS)
    return SharedSlideTreatmentPlan(
        version=VERSION,
        status=PLAN_STATUS,
        format_key=FORMAT_KEY,
        policy_contract_version=POLICY_CONTRACT_VERSION,
        accepted_composition=ACCEPTED_COMPOSITION,
        media_master_asset_count=MEDIA_MASTER_ASSET_COUNT,
        sku_package_card_count=SKU_PACKAGE_CARD_COUNT,
        shared_slide_count=len(ACCEPTED_SHARED_SLIDE_IDS),
        pinned_neutral_count=len(PINNED_NEUTRAL_SLIDE_IDS),
        exact_size_count=1,
        exact_size_variant_count=EXACT_SIZE_VARIANT_COUNT,
        redesign_required_count=len(REDESIGN_REQUIRED_SLIDE_IDS),
        treatments=treatments,
        treatment_plan_fingerprint=_fingerprint(treatments),
        mutation_allowed=False,
        caller_self_certification_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )


def _require_exact_record(record: object, expected_slide_id: str) -> None:
    if type(record) is not SlideTreatment:
        raise _error(ERROR_INPUT_INVALID)
    expected = _record(expected_slide_id)
    string_fields = (
        "slide_id",
        "accepted_role",
        "treatment",
        "current_evidence",
        "changed_material_disposition",
    )
    for field in string_fields:
        actual_value = getattr(record, field)
        expected_value = getattr(expected, field)
        if type(actual_value) is not str or actual_value != expected_value:
            raise _error(ERROR_CONTRACT_INVALID)
    boolean_fields = (
        "caller_self_certification_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
    )
    for field in boolean_fields:
        actual_value = getattr(record, field)
        if type(actual_value) is not bool or actual_value is not False:
            raise _error(ERROR_CONTRACT_INVALID)


def validate_vertical_shared_slide_treatment_plan(
    plan: object,
) -> SharedSlideTreatmentPlan:
    """Validate exact storage and the fixed accepted treatment contract."""

    if type(plan) is not SharedSlideTreatmentPlan:
        raise _error(ERROR_INPUT_INVALID)
    expected_strings = {
        "version": VERSION,
        "status": PLAN_STATUS,
        "format_key": FORMAT_KEY,
        "policy_contract_version": POLICY_CONTRACT_VERSION,
        "accepted_composition": ACCEPTED_COMPOSITION,
    }
    for field, expected_value in expected_strings.items():
        actual_value = getattr(plan, field)
        if type(actual_value) is not str or actual_value != expected_value:
            raise _error(ERROR_CONTRACT_INVALID)
    expected_counts = {
        "media_master_asset_count": MEDIA_MASTER_ASSET_COUNT,
        "sku_package_card_count": SKU_PACKAGE_CARD_COUNT,
        "shared_slide_count": len(ACCEPTED_SHARED_SLIDE_IDS),
        "pinned_neutral_count": len(PINNED_NEUTRAL_SLIDE_IDS),
        "exact_size_count": 1,
        "exact_size_variant_count": EXACT_SIZE_VARIANT_COUNT,
        "redesign_required_count": len(REDESIGN_REQUIRED_SLIDE_IDS),
    }
    for field, expected_value in expected_counts.items():
        actual_value = getattr(plan, field)
        if type(actual_value) is not int or actual_value != expected_value:
            raise _error(ERROR_CONTRACT_INVALID)
    if type(plan.treatments) is not tuple or len(plan.treatments) != len(
        ACCEPTED_SLIDE_IDS
    ):
        raise _error(ERROR_CONTRACT_INVALID)
    for record, expected_slide_id in zip(plan.treatments, ACCEPTED_SLIDE_IDS):
        _require_exact_record(record, expected_slide_id)
    expected_fingerprint = _fingerprint(plan.treatments)
    if (
        type(plan.treatment_plan_fingerprint) is not str
        or plan.treatment_plan_fingerprint != expected_fingerprint
    ):
        raise _error(ERROR_CONTRACT_INVALID)
    boolean_fields = (
        "mutation_allowed",
        "caller_self_certification_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
    )
    for field in boolean_fields:
        actual_value = getattr(plan, field)
        if type(actual_value) is not bool or actual_value is not False:
            raise _error(ERROR_CONTRACT_INVALID)
    return plan


def aggregate_vertical_shared_slide_treatment_status(
    plan: object,
) -> dict[str, object]:
    """Return counts and locks only; no slide IDs, paths, hashes, or content."""

    checked = validate_vertical_shared_slide_treatment_plan(plan)
    return {
        "status": checked.status,
        "accepted_slide_count": len(checked.treatments),
        "shared_slide_count": checked.shared_slide_count,
        "pinned_neutral_count": checked.pinned_neutral_count,
        "exact_size_count": checked.exact_size_count,
        "exact_size_variant_count": checked.exact_size_variant_count,
        "redesign_required_count": checked.redesign_required_count,
        "mutation_allowed": False,
        "caller_self_certification_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }
