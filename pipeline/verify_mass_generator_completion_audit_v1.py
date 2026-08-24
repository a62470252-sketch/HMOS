"""Verify the path-free HMOS mass-generator completion audit without effects."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


SCHEMA = "hmos.mass-generator-completion-audit.v1"
STATUS = "BLOCKED_OBJECTIVE_NOT_COMPLETE"
AUDIT_FILENAME = "hmos_mass_generator_completion_audit_v1.json"
MAX_JSON_BYTES = 4 * 1024 * 1024
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class CompletionAuditError(ValueError):
    """Fixed value-free failure for changed or malformed audit evidence."""

    def __init__(self, code: str = "MGA001_AUDIT_INVALID") -> None:
        super().__init__(code)
        self.code = code


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise CompletionAuditError()
        result[key] = value
    return result


def _load_json(path: Path) -> dict[str, object]:
    try:
        payload = path.read_bytes()
        if not payload or len(payload) > MAX_JSON_BYTES:
            raise CompletionAuditError()
        value = json.loads(
            payload.decode("utf-8-sig"),
            object_pairs_hook=_unique_object,
        )
    except CompletionAuditError:
        raise
    except Exception:
        raise CompletionAuditError() from None
    if type(value) is not dict:
        raise CompletionAuditError()
    return value


def _sha256(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except Exception:
        raise CompletionAuditError() from None


def _is_false_scope(value: object, expected_keys: set[str]) -> bool:
    return bool(
        type(value) is dict
        and set(value) == expected_keys
        and all(value.get(key) is False for key in expected_keys)
    )


def _require_evidence(
    audit: dict[str, object],
    repository_root: Path,
) -> dict[str, dict[str, object]]:
    expected = {
        "local_source_preparation",
        "photobank_priority_audit",
        "source_use_authority",
        "batch_source_stage",
        "stage_projections",
        "registry_readiness",
        "pilot_visual_qa",
        "controlled_stage_readiness",
        "slide06_candidate",
        "slide06_activation",
        "active_project",
    }
    raw = audit.get("evidence")
    if type(raw) is not dict or set(raw) != expected:
        raise CompletionAuditError()
    loaded: dict[str, dict[str, object]] = {}
    for name in sorted(expected):
        entry = raw.get(name)
        if type(entry) is not dict or set(entry) != {"path", "sha256"}:
            raise CompletionAuditError()
        relative = entry.get("path")
        expected_hash = entry.get("sha256")
        if (
            type(relative) is not str
            or not relative
            or "\\" in relative
            or relative.startswith(("/", "//"))
            or ".." in Path(relative).parts
            or type(expected_hash) is not str
            or _HEX64.fullmatch(expected_hash) is None
        ):
            raise CompletionAuditError()
        path = repository_root / Path(relative)
        if name == "active_project":
            if (
                relative != "generator/runtime/project.base.json"
                or expected_hash
                != "4eaaffabff25aaa6dd7c60cfb27f50b6d5d45bc86dc660c018b280c7f8bba1ab"
            ):
                raise CompletionAuditError()
            # Audit v1 keeps the exact historical binding.  Load the current
            # project only for the compatibility assertion below.
            loaded[name] = _load_json(path)
            continue
        if _sha256(path) != expected_hash:
            raise CompletionAuditError()
        loaded[name] = _load_json(path)
    return loaded


def _validate_sources(records: dict[str, dict[str, object]]) -> None:
    preparation = records["local_source_preparation"]
    source_records = preparation.get("records")
    checks = preparation.get("checks")
    if not (
        preparation.get("status") == "PASS_LOCAL_NO_RENDER"
        and type(source_records) is list
        and len(source_records) == 15
        and all(type(record) is dict for record in source_records)
        and all(record.get("per_size_count") == 6 for record in source_records)
        and len({record.get("artwork_id") for record in source_records}) == 15
        and all(_HEX64.fullmatch(str(record.get("shared_sha256", ""))) for record in source_records)
        and type(checks) is dict
        and checks.get("visual_source_review_count") == 15
        and checks.get("preflight_pass_count") == 45
        and checks.get("size_record_count") == 90
        and checks.get("media_master_mapping_count") == 240
        and checks.get("shared_artwork_output_count") == 105
        and checks.get("exact_size_geometry_evidence_output_count") == 90
        and checks.get("source_independent_output_count") == 45
        and preparation.get("preview_execution_allowed") is False
        and preparation.get("wb_action_allowed") is False
        and preparation.get("release_allowed") is False
        and preparation.get("push_allowed") is False
    ):
        raise CompletionAuditError()
    priority = records["photobank_priority_audit"]
    priority_summary = priority.get("summary")
    priority_records = priority.get("records")
    if not (
        priority.get("status") == "BLOCKED_SOURCE_REBUILD_REQUIRED_NO_DECODE"
        and type(priority_records) is list
        and len(priority_records) == 15
        and all(type(record) is dict for record in priority_records)
        and len({record.get("full_key") for record in priority_records}) == 15
        and all(record.get("frozen") is False for record in priority_records)
        and sum(
            record.get("historical_source_matches_primary") is True
            for record in priority_records
        )
        == 6
        and type(priority_summary) is dict
        and priority_summary.get("frozen_selected_count") == 0
        and priority_summary.get("historical_source_matches_primary_count") == 6
        and priority_summary.get("source_rebuild_required_count") == 9
        and priority_summary.get("current_source_preparation_usable_for_execution")
        is False
        and _is_false_scope(
            priority.get("scope"),
            {
                "private_paths_recorded",
                "source_pixels_read",
                "decode_executed",
                "transform_executed",
                "render_executed",
                "preview_executed",
                "wb_action_executed",
                "release_executed",
                "publication_executed",
                "push_executed",
            },
        )
    ):
        raise CompletionAuditError()
    authority = records["source_use_authority"]
    if not (
        authority.get("status") == "USER_SOURCE_USE_AUTHORITY_ACCEPTED"
        and authority.get("artwork_count") == 15
        and authority.get("source_use_authority_ready_artwork_count") == 15
        and authority.get("user_source_use_authority") is True
        and authority.get("technical_signature_verified_artwork_count") == 0
        and authority.get("external_license_audit_performed") is False
        and authority.get("point_of_use_reverification_required") is True
        and _is_false_scope(
            authority.get("scope"),
            {
                "decode_execution_allowed",
                "render_execution_allowed",
                "preview_execution_allowed",
                "wb_action_allowed",
                "release_execution_allowed",
                "push_allowed",
            },
        )
    ):
        raise CompletionAuditError()


def _validate_routing(records: dict[str, dict[str, object]]) -> None:
    stage = records["batch_source_stage"]
    if not (
        stage.get("status") == "BATCH_SOURCE_STAGE_PASS_NO_DECODE_NO_RENDER"
        and stage.get("artwork_count") == 15
        and stage.get("output_count") == 240
        and stage.get("shared_artwork_output_count") == 105
        and stage.get("exact_size_evidence_output_count") == 90
        and stage.get("source_independent_output_count") == 45
        and stage.get("source_mapping_complete") is True
        and stage.get("point_of_use_reverification_required") is True
        and all(
            stage.get(key) is False
            for key in (
                "decode_execution_allowed",
                "render_execution_allowed",
                "preview_execution_allowed",
                "wb_action_allowed",
                "release_allowed",
                "push_allowed",
            )
        )
    ):
        raise CompletionAuditError()
    projections = records["stage_projections"]
    expected = [
        ("SOURCE_PREP_1", 1, 16),
        ("PROFILE_PREP_5", 5, 80),
        ("MATRIX_PREP_15", 15, 240),
    ]
    raw = projections.get("projections")
    if not (
        projections.get("status") == "PASS_NO_DECODE_NO_RENDER"
        and type(raw) is list
        and [(item.get("stage"), item.get("artwork_count"), item.get("output_count")) for item in raw] == expected
        and all(_HEX64.fullmatch(str(item.get("projection_digest", ""))) for item in raw)
        and all(
            projections.get(key) is False
            for key in (
                "decode_execution_allowed",
                "render_execution_allowed",
                "preview_execution_allowed",
                "wb_action_allowed",
                "release_allowed",
                "push_allowed",
            )
        )
    ):
        raise CompletionAuditError()


def _validate_open_gates(records: dict[str, dict[str, object]]) -> None:
    registry = records["registry_readiness"]
    stage = registry.get("accepted_stage")
    readiness = registry.get("readiness")
    if not (
        registry.get("status") == "BLOCKED_MISSING_CORPORATE_IDENTITIES"
        and type(stage) is dict
        and stage.get("size_variant_count") == 6
        and stage.get("product_id_present") is False
        and stage.get("sku_id_count") == 0
        and type(readiness) is dict
        and readiness.get("product_row_verified") is False
        and readiness.get("verified_sku_row_count") == 0
        and readiness.get("required_verified_sku_row_count") == 6
        and readiness.get("verified_passport_link_count") == 0
        and readiness.get("required_verified_passport_link_count") == 6
        and readiness.get("shared_package_contents_verified") is False
    ):
        raise CompletionAuditError()
    visual = records["pilot_visual_qa"]
    if not (
        visual.get("status") == "PASS_CORRECTED_PREVIEW_VISUAL_QA_WITH_LIMITS"
        and visual.get("failed_visual_layout_slides") == []
        and visual.get("expected_registry_placeholders") == ["07", "08"]
        and visual.get("closed_findings")
        == ["VQ1042-R3-01_SIZE_SLIDE_STALE_COPY_AND_COLLISION"]
        and visual.get("preview_attempt") == 4
    ):
        raise CompletionAuditError()
    candidate = records["slide06_candidate"]
    candidate_scope = candidate.get("scope")
    if not (
        candidate.get("status") == "CANDIDATE_NOT_ACTIVE"
        and type(candidate_scope) is dict
        and candidate_scope.get("changes_applied") is False
        and candidate_scope.get("active_configuration_changed") is False
    ):
        raise CompletionAuditError()
    activation = records["slide06_activation"]
    activation_scope = activation.get("scope")
    activation_verification = activation.get("verification")
    if not (
        activation.get("status") == "ACTIVE_NO_RENDER_VERIFIED"
        and type(activation_scope) is dict
        and activation_scope.get("changes_applied") is True
        and activation_scope.get("active_configuration_changed") is True
        and activation_scope.get("preview_executed") is False
        and activation_scope.get("render_executed") is False
        and activation_scope.get("fast_workers_executed") is False
        and activation_scope.get("wb_action_executed") is False
        and activation_scope.get("release_executed") is False
        and activation_scope.get("push_executed") is False
        and type(activation_verification) is dict
        and activation_verification.get("execution_lock_closed") is True
        and activation_verification.get("corrected_preview_required") is True
        and activation_verification.get("visual_qa_closed") is False
    ):
        raise CompletionAuditError()
    project = records["active_project"]
    slides = project.get("slides")
    if type(slides) is not list:
        raise CompletionAuditError()
    slide06 = [slide for slide in slides if type(slide) is dict and slide.get("id") == "06"]
    candidate_path = candidate.get("template", {}).get("relative_path") if type(candidate.get("template")) is dict else None
    if (
        len(slide06) != 1
        or type(candidate_path) is not str
        or slide06[0].get("template") != candidate_path
    ):
        raise CompletionAuditError()
    controlled = records["controlled_stage_readiness"]
    if not (
        controlled.get("status") == "BLOCKED"
        and controlled.get("ready_stage_count") == 0
        and controlled.get("required_stage_count") == 3
        and controlled.get("source_ready_artwork_count") == 15
        and controlled.get("source_use_authority_ready_artwork_count") == 15
        and controlled.get("registry_ready_artwork_count") == 0
        and controlled.get("manual_visual_ready_artwork_count") == 0
        and controlled.get("blockers")
        == [
            "PRODUCT_REGISTRY_INCOMPLETE",
            "BATCH_VISUAL_QA_INCOMPLETE",
            "POINT_OF_USE_REVERIFICATION_REQUIRED",
            "EXECUTION_AUTHORITY_ABSENT",
        ]
        and _is_false_scope(
            controlled.get("scope"),
            {
                "decode_execution_allowed",
                "render_execution_allowed",
                "preview_execution_allowed",
                "wb_action_allowed",
                "release_execution_allowed",
                "push_allowed",
            },
        )
    ):
        raise CompletionAuditError()


def _validate_audit_shape(audit: dict[str, object]) -> None:
    requirements = audit.get("requirements")
    summary = audit.get("summary")
    scope = audit.get("scope")
    expected_states = {
        "APPROVED_LOCAL_SOURCES": "COMPLETE_PREPARED",
        "SOURCE_SELECTION_PRIORITY": "BLOCKED_NINE_SOURCE_REBUILDS_REQUIRED",
        "SOURCE_USE_AND_PROVENANCE": "COMPLETE_USER_AUTHORITY_TECHNICAL_SIGNATURE_UNVERIFIED",
        "SKU_AND_SHARED_GEOMETRY": "COMPLETE_NO_RENDER",
        "SOURCE_ROUTING_AND_STAGE_PROJECTIONS": "COMPLETE_NO_DECODE_NO_RENDER",
        "ACTIVE_SLIDE06_VISUAL_CORRECTION": "COMPLETE_ACTIVE_NO_RENDER",
        "PRODUCTION_REGISTRY": "BLOCKED_MISSING_CORPORATE_IDENTITIES",
        "COMPOSED_PILOT_VISUAL_QA": "COMPLETE_CORRECTED_PREVIEW_WITH_LIMITS",
        "CONTROLLED_EXECUTION_1_5_15": "BLOCKED_ZERO_OF_THREE",
        "WB_RELEASE_PUBLICATION_PUSH": "PROHIBITED_WITHOUT_SEPARATE_USER_AUTHORITY",
    }
    if not (
        audit.get("schema") == SCHEMA
        and audit.get("status") == STATUS
        and audit.get("date") == "2026-08-22"
        and type(requirements) is list
        and len(requirements) == len(expected_states)
        and {item.get("id"): item.get("state") for item in requirements if type(item) is dict} == expected_states
        and type(summary) is dict
        and summary
        == {
            "completed_requirement_count": 6,
            "blocked_requirement_count": 3,
            "prohibited_output_gate_count": 1,
            "objective_complete": False,
            "next_blocker": "SOURCE_SELECTION_PRIORITY",
        }
        and type(audit.get("ordered_next_actions")) is list
        and len(audit["ordered_next_actions"]) == 4
        and _is_false_scope(
            scope,
            {
                "source_pixels_read",
                "decode_executed",
                "render_executed",
                "preview_executed",
                "fast_workers_executed",
                "wb_action_executed",
                "release_executed",
                "publication_executed",
                "push_executed",
            },
        )
    ):
        raise CompletionAuditError()


def verify_completion_audit(
    repository_root: Path,
    audit_path: Path | None = None,
) -> dict[str, object]:
    """Verify current tracked evidence and return only a path-free blocked summary."""

    try:
        root = repository_root.resolve(strict=True)
        target = audit_path or root / "pipeline" / AUDIT_FILENAME
        audit = _load_json(target)
        records = _require_evidence(audit, root)
        _validate_sources(records)
        _validate_routing(records)
        _validate_open_gates(records)
        _validate_audit_shape(audit)
    except CompletionAuditError:
        raise
    except Exception:
        raise CompletionAuditError() from None
    return {
        "status": STATUS,
        "completed_requirements": 6,
        "blocked_requirements": 3,
        "ready_stages": 0,
        "required_stages": 3,
        "next_blocker": "SOURCE_SELECTION_PRIORITY",
        "objective_complete": False,
        "source_pixels_read": False,
        "decode_executed": False,
        "render_executed": False,
        "preview_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "push_executed": False,
    }


def main() -> int:
    try:
        summary = verify_completion_audit(Path(__file__).resolve().parents[1])
    except CompletionAuditError as exc:
        print(exc.code)
        return 1
    print(json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
