"""Verify the current post-Registry-binding mass-generator completion audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "pipeline"
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import verify_all_15_local_source_preparation_receipt_v2 as source_v2


AUDIT = PIPELINE / "hmos_mass_generator_completion_audit_v4.json"
ERROR = "MGA401_CURRENT_AUDIT_INVALID"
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


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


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
        "historical_pilot_visual_qa",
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
        if _sha(content) != digest:
            raise _error()
        result[name] = value
    return result


def verify_current_completion_audit(root: Path = ROOT) -> dict[str, object]:
    try:
        audit, _content = _read(root / "pipeline" / AUDIT.name)
        records = _evidence(audit, root)
        source_summary = source_v2.verify_current_source_preparation(root)
        authority = records["current_source_use_authority"]
        stage = records["batch_source_stage"]
        projections = records["stage_projections"]
        registry = records["registry_readiness"]
        readiness = records["controlled_stage_readiness"]
        visual = records["historical_pilot_visual_qa"]
        requirements = audit.get("requirements")
        authority_scope = authority.get("scope")
        readiness_scope = readiness.get("scope")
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
            "ACTIVE_SLIDE06_VISUAL_CORRECTION": "COMPLETE_ACTIVE_NO_RENDER",
            "PRODUCTION_REGISTRY": "COMPLETE_KI1042_READY_NO_RENDER",
            "COMPOSED_PILOT_VISUAL_QA": "BLOCKED_CURRENT_SOURCE_NOT_PREVIEWED",
            "CONTROLLED_EXECUTION_1_5_15": "BLOCKED_ZERO_OF_THREE",
            "WB_RELEASE_PUBLICATION_PUSH": (
                "PROHIBITED_WITHOUT_SEPARATE_USER_AUTHORITY"
            ),
        }
        if (
            audit.get("schema") != "hmos.mass-generator-completion-audit.v4"
            or audit.get("status") != "BLOCKED_OBJECTIVE_NOT_COMPLETE"
            or source_summary.get("artworks") != 15
            or source_summary.get("preflight_passes") != 45
            or source_summary.get("source_use_authority_rebind_complete")
            is not True
            or authority.get("status") != "USER_SOURCE_USE_AUTHORITY_ACCEPTED"
            or authority.get("preparation_receipt_sha256")
            != audit["evidence"]["local_source_preparation"]["sha256"]
            or authority.get("source_use_authority_ready_artwork_count") != 15
            or authority.get("technical_signature_verified_artwork_count") != 0
            or authority.get("external_license_audit_performed") is not False
            or type(authority_scope) is not dict
            or any(value is not False for value in authority_scope.values())
            or stage.get("schema")
            != "hmos.all-15-batch-source-stage-preflight.v3"
            or stage.get("artwork_count") != 15
            or stage.get("output_count") != 240
            or stage.get("plan_digest")
            != "43a4db538acd032557d4019d632ca136346fe33d6a991cb3e0d4a4f8b9ff3b0e"
            or projections.get("schema")
            != "hmos.all-15-batch-stage-projection.v3"
            or projections.get("parent_plan_digest") != stage.get("plan_digest")
            or [
                item.get("artwork_count")
                for item in projections.get("projections", [])
            ]
            != [1, 5, 15]
            or registry.get("status") != "READY_NO_RENDER"
            or registry.get("runtime_result", {}).get(
                "registry_readiness_status"
            )
            != "READY"
            or registry.get("runtime_result", {}).get("verified_sku_row_count")
            != 6
            or registry.get("runtime_result", {}).get(
                "verified_passport_link_count"
            )
            != 6
            or readiness.get("schema")
            != "hmos.controlled-1-5-15-readiness.v5"
            or readiness.get("registry_ready_artwork_count") != 1
            or readiness.get("manual_visual_ready_artwork_count") != 0
            or readiness.get("ready_stage_count") != 0
            or type(readiness_scope) is not dict
            or any(value is not False for value in readiness_scope.values())
            or visual.get("status")
            != "PASS_CORRECTED_PREVIEW_VISUAL_QA_WITH_LIMITS"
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
                "next_blocker": "COMPOSED_PILOT_VISUAL_QA",
            }
            or type(audit.get("ordered_next_actions")) is not list
            or len(audit["ordered_next_actions"]) != 3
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
            "next_blocker": "COMPOSED_PILOT_VISUAL_QA",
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
