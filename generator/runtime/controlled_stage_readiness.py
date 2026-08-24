"""Pure fail-closed readiness composition for controlled 1 -> 5 -> 15 stages."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import re

import batch_preparation_stages
import batch_source_stage_preflight
import manual_visual_qa
import source_use_authority


VERSION = "8.0"
STATUS = "CONTROLLED_STAGES_BLOCKED"
REGISTRY_TO_STAGE_BINDING_RESULT_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
STAGES = (
    batch_preparation_stages.STAGE_SOURCE_PREP_1,
    batch_preparation_stages.STAGE_PROFILE_PREP_5,
    batch_preparation_stages.STAGE_MATRIX_PREP_15,
)
PILOT_BLOCKERS = (
    "POINT_OF_USE_REVERIFICATION_REQUIRED",
    "EXECUTION_AUTHORITY_ABSENT",
)
BATCH_BLOCKERS = (
    "BATCH_VISUAL_QA_INCOMPLETE",
    *PILOT_BLOCKERS,
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ControlledStageReadinessError(ValueError):
    """Fixed, value-free error for hostile or incomplete readiness inputs."""

    def __init__(self, code: str = "CSR001_READINESS_INVALID") -> None:
        super().__init__(code)
        self.code = code


def _deny_serialization(*_args, **_kwargs):
    raise ControlledStageReadinessError()


@dataclass(frozen=True, slots=True, repr=False)
class StageReadiness:
    stage: str
    projection_digest: str
    artwork_count: int
    output_count: int
    source_ready_count: int
    source_use_authority_ready_count: int
    technical_signature_verified_count: int
    registry_observed_count: int
    registry_ready_count: int
    manual_visual_reviewed_count: int
    manual_visual_ready_count: int
    stage_ready: bool
    blockers: tuple[str, ...]


@dataclass(frozen=True, slots=True, repr=False)
class ControlledStageReadinessPlan:
    version: str
    status: str
    parent_source_plan_digest: str
    stages: tuple[StageReadiness, ...]
    ready_stage_count: int
    source_ready_artwork_count: int
    required_artwork_count: int
    source_use_authority_ready_artwork_count: int
    technical_signature_verified_artwork_count: int
    registry_ready_artwork_count: int
    manual_visual_ready_artwork_count: int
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


def _registry_summary_is_current_ready(value: object) -> bool:
    try:
        return bool(
            type(value) is dict
            and set(value) == {
                "status",
                "registry_tables_present",
                "product_identity_present",
                "passport_identity_present",
                "size_variant_count",
                "declared_sku_identity_count",
                "declared_variant_code_count",
                "validated_sku_binding_count",
                "product_row_verified",
                "passport_row_verified",
                "verified_sku_row_count",
                "verified_passport_link_count",
                "shared_package_contents_verified",
                "required_size_variant_count",
                "required_sku_row_count",
                "required_passport_link_count",
                "blockers",
                "decode_execution_allowed",
                "render_execution_allowed",
                "preview_execution_allowed",
                "wb_action_allowed",
                "release_execution_allowed",
                "push_allowed",
            }
            and value.get("status") == "READY"
            and value.get("registry_tables_present") is True
            and value.get("product_identity_present") is True
            and value.get("passport_identity_present") is True
            and type(value.get("size_variant_count")) is int
            and value.get("size_variant_count") == 6
            and type(value.get("declared_sku_identity_count")) is int
            and value.get("declared_sku_identity_count") == 6
            and type(value.get("declared_variant_code_count")) is int
            and value.get("declared_variant_code_count") == 6
            and type(value.get("validated_sku_binding_count")) is int
            and value.get("validated_sku_binding_count") == 6
            and value.get("product_row_verified") is True
            and value.get("passport_row_verified") is True
            and type(value.get("verified_sku_row_count")) is int
            and value.get("verified_sku_row_count") == 6
            and type(value.get("verified_passport_link_count")) is int
            and value.get("verified_passport_link_count") == 6
            and value.get("shared_package_contents_verified") is True
            and value.get("required_size_variant_count") == 6
            and value.get("required_sku_row_count") == 6
            and value.get("required_passport_link_count") == 6
            and value.get("blockers") == []
            and value.get("decode_execution_allowed") is False
            and value.get("render_execution_allowed") is False
            and value.get("preview_execution_allowed") is False
            and value.get("wb_action_allowed") is False
            and value.get("release_execution_allowed") is False
            and value.get("push_allowed") is False
        )
    except Exception:
        return False


def _stage_payload(stage: StageReadiness) -> dict[str, object]:
    return {
        "stage": stage.stage,
        "projection_digest": stage.projection_digest,
        "artwork_count": stage.artwork_count,
        "output_count": stage.output_count,
        "source_ready_count": stage.source_ready_count,
        "source_use_authority_ready_count": stage.source_use_authority_ready_count,
        "technical_signature_verified_count": stage.technical_signature_verified_count,
        "registry_observed_count": stage.registry_observed_count,
        "registry_ready_count": stage.registry_ready_count,
        "manual_visual_reviewed_count": stage.manual_visual_reviewed_count,
        "manual_visual_ready_count": stage.manual_visual_ready_count,
        "stage_ready": stage.stage_ready,
        "blockers": list(stage.blockers),
    }


def _plan_payload(plan: ControlledStageReadinessPlan) -> dict[str, object]:
    return {
        "version": plan.version,
        "status": plan.status,
        "parent_source_plan_digest": plan.parent_source_plan_digest,
        "stages": [_stage_payload(stage) for stage in plan.stages],
        "ready_stage_count": plan.ready_stage_count,
        "source_ready_artwork_count": plan.source_ready_artwork_count,
        "required_artwork_count": plan.required_artwork_count,
        "source_use_authority_ready_artwork_count": (
            plan.source_use_authority_ready_artwork_count
        ),
        "technical_signature_verified_artwork_count": (
            plan.technical_signature_verified_artwork_count
        ),
        "registry_ready_artwork_count": plan.registry_ready_artwork_count,
        "manual_visual_ready_artwork_count": plan.manual_visual_ready_artwork_count,
        "decode_execution_allowed": plan.decode_execution_allowed,
        "render_execution_allowed": plan.render_execution_allowed,
        "preview_execution_allowed": plan.preview_execution_allowed,
        "wb_action_allowed": plan.wb_action_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
        "push_allowed": plan.push_allowed,
    }


def _digest(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def plan_controlled_stage_readiness(
    source_plan: object,
    *,
    source_use_authority_plan: object,
    registry_readiness: object,
    manual_visual_plan: object,
) -> ControlledStageReadinessPlan:
    """Compose exact current evidence without granting execution authority."""

    try:
        source_summary = batch_source_stage_preflight.safe_batch_source_stage_summary(
            source_plan
        )
        visual_plan = manual_visual_qa.validate_manual_visual_qa_plan(
            manual_visual_plan
        )
        use_authority = source_use_authority.validate_source_use_authority(
            source_use_authority_plan
        )
        if (
            source_summary.get("status")
            != batch_source_stage_preflight.STATUS
            or source_summary.get("artwork_count") != 15
            or source_summary.get("output_count") != 240
            or source_summary.get("source_mapping_complete") is not True
            or source_summary.get("source_content_reviewed") is not True
            or source_summary.get("source_provenance_approved") is not False
            or source_summary.get("composed_visual_qa_passed") is not False
            or source_summary.get("point_of_use_reverification_required") is not True
            or source_summary.get("source_preparation_receipt_sha256")
            != use_authority.preparation_receipt_sha256
            or any(
                source_summary.get(key) is not False
                for key in (
                    "decode_execution_allowed",
                    "render_execution_allowed",
                    "preview_execution_allowed",
                    "wb_action_allowed",
                    "release_allowed",
                    "push_allowed",
                )
            )
            or not _registry_summary_is_current_ready(registry_readiness)
            or batch_source_stage_preflight.REGISTRY_TO_STAGE_BINDING_RESULT_SHA256
            != REGISTRY_TO_STAGE_BINDING_RESULT_SHA256
            or visual_plan.status != manual_visual_qa.STATUS_PILOT_PASS
            or visual_plan.blocker_codes
            != ("BATCH_VISUAL_QA_INCOMPLETE",)
            or visual_plan.pilot_visual_ready is not True
            or visual_plan.batch_visual_qa_complete is not False
        ):
            raise ControlledStageReadinessError()
        entries: list[StageReadiness] = []
        for stage_name in STAGES:
            stage_plan = batch_preparation_stages.plan_batch_preparation_stage(
                stage_name
            )
            if manual_visual_qa.ARTWORK_ID not in stage_plan.artwork_ids:
                raise ControlledStageReadinessError()
            projection = (
                batch_source_stage_preflight.safe_batch_source_stage_projection_summary(
                    source_plan,
                    stage=stage_name,
                )
            )
            entries.append(
                StageReadiness(
                    stage=stage_name,
                    projection_digest=str(projection["projection_digest"]),
                    artwork_count=stage_plan.artwork_count,
                    output_count=stage_plan.media_master_asset_count,
                    source_ready_count=stage_plan.artwork_count,
                    source_use_authority_ready_count=stage_plan.artwork_count,
                    technical_signature_verified_count=0,
                    registry_observed_count=stage_plan.artwork_count,
                    registry_ready_count=stage_plan.artwork_count,
                    manual_visual_reviewed_count=1,
                    manual_visual_ready_count=1,
                    stage_ready=False,
                    blockers=(
                        PILOT_BLOCKERS
                        if stage_name
                        == batch_preparation_stages.STAGE_SOURCE_PREP_1
                        else BATCH_BLOCKERS
                    ),
                )
            )
        values = {
            "version": VERSION,
            "status": STATUS,
            "parent_source_plan_digest": str(source_summary["plan_digest"]),
            "stages": tuple(entries),
            "ready_stage_count": 0,
            "source_ready_artwork_count": 15,
            "required_artwork_count": 15,
            "source_use_authority_ready_artwork_count": use_authority.artwork_count,
            "technical_signature_verified_artwork_count": 0,
            "registry_ready_artwork_count": 15,
            "manual_visual_ready_artwork_count": 1,
            "decode_execution_allowed": False,
            "render_execution_allowed": False,
            "preview_execution_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "push_allowed": False,
        }
        provisional = ControlledStageReadinessPlan(
            **values,
            _commitment_sha256="0" * 64,
        )
        plan = ControlledStageReadinessPlan(
            **values,
            _commitment_sha256=_digest(_plan_payload(provisional)),
        )
    except ControlledStageReadinessError:
        raise
    except Exception:
        raise ControlledStageReadinessError() from None
    return validate_controlled_stage_readiness(plan)


def validate_controlled_stage_readiness(
    plan: object,
) -> ControlledStageReadinessPlan:
    """Deeply revalidate the exact immutable blocked stage composition."""

    try:
        valid = (
            type(plan) is ControlledStageReadinessPlan
            and type(plan.version) is str
            and plan.version == VERSION
            and type(plan.status) is str
            and plan.status == STATUS
            and type(plan.parent_source_plan_digest) is str
            and _HEX64.fullmatch(plan.parent_source_plan_digest) is not None
            and type(plan.stages) is tuple
            and len(plan.stages) == 3
            and tuple(item.stage for item in plan.stages) == STAGES
            and tuple(item.artwork_count for item in plan.stages) == (1, 5, 15)
            and tuple(item.output_count for item in plan.stages) == (16, 80, 240)
            and all(
                type(item) is StageReadiness
                and type(item.projection_digest) is str
                and _HEX64.fullmatch(item.projection_digest) is not None
                and type(item.source_ready_count) is int
                and item.source_ready_count == item.artwork_count
                and type(item.source_use_authority_ready_count) is int
                and item.source_use_authority_ready_count == item.artwork_count
                and type(item.technical_signature_verified_count) is int
                and item.technical_signature_verified_count == 0
                and type(item.registry_observed_count) is int
                and item.registry_observed_count == item.artwork_count
                and type(item.registry_ready_count) is int
                and item.registry_ready_count == item.artwork_count
                and type(item.manual_visual_reviewed_count) is int
                and item.manual_visual_reviewed_count == 1
                and type(item.manual_visual_ready_count) is int
                and item.manual_visual_ready_count == 1
                and type(item.stage_ready) is bool
                and item.stage_ready is False
                and type(item.blockers) is tuple
                and item.blockers
                == (
                    PILOT_BLOCKERS
                    if item.stage
                    == batch_preparation_stages.STAGE_SOURCE_PREP_1
                    else BATCH_BLOCKERS
                )
                for item in plan.stages
            )
            and type(plan.ready_stage_count) is int
            and plan.ready_stage_count == 0
            and type(plan.source_ready_artwork_count) is int
            and plan.source_ready_artwork_count == 15
            and type(plan.required_artwork_count) is int
            and plan.required_artwork_count == 15
            and type(plan.source_use_authority_ready_artwork_count) is int
            and plan.source_use_authority_ready_artwork_count == 15
            and type(plan.technical_signature_verified_artwork_count) is int
            and plan.technical_signature_verified_artwork_count == 0
            and type(plan.registry_ready_artwork_count) is int
            and plan.registry_ready_artwork_count == 15
            and type(plan.manual_visual_ready_artwork_count) is int
            and plan.manual_visual_ready_artwork_count == 1
            and type(plan.decode_execution_allowed) is bool
            and plan.decode_execution_allowed is False
            and type(plan.render_execution_allowed) is bool
            and plan.render_execution_allowed is False
            and type(plan.preview_execution_allowed) is bool
            and plan.preview_execution_allowed is False
            and type(plan.wb_action_allowed) is bool
            and plan.wb_action_allowed is False
            and type(plan.release_execution_allowed) is bool
            and plan.release_execution_allowed is False
            and type(plan.push_allowed) is bool
            and plan.push_allowed is False
            and type(plan._commitment_sha256) is str
            and _HEX64.fullmatch(plan._commitment_sha256) is not None
            and plan._commitment_sha256 == _digest(_plan_payload(plan))
        )
    except Exception:
        valid = False
    if not valid:
        raise ControlledStageReadinessError()
    return plan


def safe_controlled_stage_readiness_summary(
    plan: object,
) -> dict[str, object]:
    """Return aggregate path-free stage evidence with every action false."""

    value = validate_controlled_stage_readiness(plan)
    return {
        "status": "BLOCKED",
        "ready_stage_count": value.ready_stage_count,
        "required_stage_count": len(value.stages),
        "source_ready_artwork_count": value.source_ready_artwork_count,
        "required_artwork_count": value.required_artwork_count,
        "source_use_authority_ready_artwork_count": (
            value.source_use_authority_ready_artwork_count
        ),
        "technical_signature_verified_artwork_count": (
            value.technical_signature_verified_artwork_count
        ),
        "registry_ready_artwork_count": value.registry_ready_artwork_count,
        "manual_visual_ready_artwork_count": value.manual_visual_ready_artwork_count,
        "stage_artwork_counts": [item.artwork_count for item in value.stages],
        "stage_output_counts": [item.output_count for item in value.stages],
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
