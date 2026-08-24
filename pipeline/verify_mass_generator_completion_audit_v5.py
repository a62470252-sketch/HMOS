"""Verify the current post-R2-Preview mass-generator completion audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v5.json"
ERROR = "MGA501_CURRENT_AUDIT_INVALID"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class CurrentCompletionAuditError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


def _error() -> CurrentCompletionAuditError:
    return CurrentCompletionAuditError()


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read(path: Path) -> tuple[dict[str, object], bytes]:
    try:
        content = path.read_bytes()
        value = json.loads(content, object_pairs_hook=_unique)
    except CurrentCompletionAuditError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _evidence(
    audit: dict[str, object], root: Path
) -> dict[str, dict[str, object]]:
    expected = {
        "local_source_preparation",
        "photobank_priority_audit",
        "current_source_use_authority",
        "batch_source_stage",
        "stage_projections",
        "registry_readiness",
        "current_pilot_visual_qa",
        "controlled_stage_readiness",
        "slide06_candidate",
        "slide06_activation",
        "active_project",
    }
    raw = audit.get("evidence")
    if type(raw) is not dict or set(raw) != expected:
        raise _error()
    result: dict[str, dict[str, object]] = {}
    for name in expected:
        entry = raw.get(name)
        if type(entry) is not dict or set(entry) != {"path", "sha256"}:
            raise _error()
        relative = entry.get("path")
        digest = entry.get("sha256")
        if (
            type(relative) is not str
            or not relative
            or "\\" in relative
            or Path(relative).is_absolute()
            or ".." in Path(relative).parts
            or type(digest) is not str
            or _HEX64.fullmatch(digest) is None
        ):
            raise _error()
        if name == "active_project":
            if entry != {
                "path": "generator/runtime/project.base.json",
                "sha256": "4eaaffabff25aaa6dd7c60cfb27f50b6d5d45bc86dc660c018b280c7f8bba1ab",
            }:
                raise _error()
            result[name] = {}
            continue
        value, content = _read(root / relative)
        if hashlib.sha256(content).hexdigest() != digest:
            raise _error()
        result[name] = value
    return result


def verify_current_completion_audit(root: Path = ROOT) -> dict[str, object]:
    try:
        audit, _content = _read(
            root / "pipeline" / "hmos_mass_generator_completion_audit_v5.json"
        )
        records = _evidence(audit, root)
        source = records["local_source_preparation"]
        authority = records["current_source_use_authority"]
        stage = records["batch_source_stage"]
        projections = records["stage_projections"]
        registry = records["registry_readiness"]
        visual = records["current_pilot_visual_qa"]
        readiness = records["controlled_stage_readiness"]
        requirements = audit.get("requirements")
        expected_states = {
            "APPROVED_LOCAL_SOURCES": "COMPLETE_TIER_ONE_R2_PREPARED",
            "SOURCE_SELECTION_PRIORITY": "COMPLETE_TIER_ONE_R2",
            "SOURCE_USE_AND_PROVENANCE": (
                "COMPLETE_DIRECT_USER_AUTHORITY_CURRENT_R2"
            ),
            "SKU_AND_SHARED_GEOMETRY": "COMPLETE_NO_RENDER",
            "SOURCE_ROUTING_AND_STAGE_PROJECTIONS": (
                "COMPLETE_CURRENT_R2_NO_DECODE_NO_RENDER"
            ),
            "ACTIVE_SLIDE06_VISUAL_CORRECTION": (
                "COMPLETE_ACTIVE_AND_CURRENT_R2_PREVIEWED"
            ),
            "PRODUCTION_REGISTRY": "COMPLETE_KI1042_READY_NO_RENDER",
            "COMPOSED_PILOT_VISUAL_QA": (
                "BLOCKED_MARKETPLACE_COPY_INCOMPLETE"
            ),
            "CONTROLLED_EXECUTION_1_5_15": "BLOCKED_ZERO_OF_THREE",
            "WB_RELEASE_PUBLICATION_PUSH": (
                "PROHIBITED_WITHOUT_SEPARATE_USER_AUTHORITY"
            ),
        }
        if (
            audit.get("schema") != "hmos.mass-generator-completion-audit.v5"
            or audit.get("status") != "BLOCKED_OBJECTIVE_NOT_COMPLETE"
            or source.get("status") != "PASS_LOCAL_NO_CARD_RENDER"
            or type(source.get("records")) is not list
            or len(source["records"]) != 15
            or authority.get("status")
            != "USER_SOURCE_USE_AUTHORITY_ACCEPTED"
            or authority.get("source_use_authority_ready_artwork_count") != 15
            or stage.get("schema")
            != "hmos.all-15-batch-source-stage-preflight.v3"
            or stage.get("artwork_count") != 15
            or stage.get("output_count") != 240
            or projections.get("parent_plan_digest") != stage.get("plan_digest")
            or registry.get("status") != "READY_NO_RENDER"
            or registry.get("runtime_result", {}).get(
                "verified_sku_row_count"
            )
            != 6
            or visual.get("status") != "BLOCKED_CONTENT_CORRECTION_REQUIRED"
            or visual.get("preview_attempt") != 5
            or visual.get("current_source_previewed") is not True
            or visual.get("current_source_composition_visual_passed") is not True
            or visual.get("marketplace_content_ready") is not False
            or visual.get("content_blocked_slides")
            != ["01", "06-28x35", "07"]
            or visual.get("failed_visual_layout_slides") != []
            or visual.get("preview_receipt", {}).get("sha256")
            != readiness.get("current_source_preview_receipt_sha256")
            or readiness.get("schema")
            != "hmos.controlled-1-5-15-readiness.v6"
            or readiness.get("current_source_composition_visual_passed")
            is not True
            or readiness.get("current_source_marketplace_content_ready")
            is not False
            or readiness.get("ready_stage_count") != 0
            or readiness.get("registry_ready_artwork_count") != 1
            or readiness.get("manual_visual_ready_artwork_count") != 0
            or "PILOT_MARKETPLACE_COPY_INCOMPLETE"
            not in readiness.get("blockers", [])
            or type(requirements) is not list
            or {
                item.get("id"): item.get("state")
                for item in requirements
                if type(item) is dict
            }
            != expected_states
            or audit.get("summary")
            != {
                "completed_requirement_count": 7,
                "blocked_requirement_count": 2,
                "prohibited_output_gate_count": 1,
                "objective_complete": False,
                "next_blocker": "PILOT_MARKETPLACE_COPY",
            }
            or type(audit.get("ordered_next_actions")) is not list
            or len(audit["ordered_next_actions"]) != 5
            or type(audit.get("scope")) is not dict
            or any(value is not False for value in audit["scope"].values())
        ):
            raise _error()
        return {
            "status": "BLOCKED_OBJECTIVE_NOT_COMPLETE",
            "completed_requirements": 7,
            "blocked_requirements": 2,
            "ready_stages": 0,
            "required_stages": 3,
            "source_ready_artworks": 15,
            "source_use_authority_ready_artworks": 15,
            "registry_ready_artworks": 1,
            "current_source_previewed": True,
            "current_source_composition_visual_passed": True,
            "marketplace_content_ready": False,
            "next_blocker": "PILOT_MARKETPLACE_COPY",
            "objective_complete": False,
            "render_executed": False,
            "preview_executed": False,
            "push_executed": False,
        }
    except CurrentCompletionAuditError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    print(json.dumps(verify_current_completion_audit(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
