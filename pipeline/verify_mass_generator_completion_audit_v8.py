"""Verify the current post-Preview-7 mass-generator completion audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
ERROR = "MGA801_CURRENT_AUDIT_INVALID"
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
        value = json.loads(content.decode("utf-8"), object_pairs_hook=_unique)
    except CurrentCompletionAuditError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _evidence(audit: dict[str, object], root: Path) -> dict[str, dict[str, object]]:
    expected = {
        "local_source_preparation",
        "photobank_priority_audit",
        "current_source_use_authority",
        "batch_source_stage",
        "stage_projections",
        "registry_readiness",
        "current_pilot_visual_qa",
        "mobile_hero_correction",
        "marketplace_copy_approval",
        "marketplace_copy_application",
        "controlled_stage_readiness",
        "active_project",
        "active_generator",
    }
    raw = audit.get("evidence")
    if type(raw) is not dict or set(raw) != expected:
        raise _error()
    records: dict[str, dict[str, object]] = {}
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
        if name == "active_generator":
            try:
                content = (root / relative).read_bytes()
            except Exception:
                raise _error() from None
            value = {}
        else:
            value, content = _read(root / relative)
        if hashlib.sha256(content).hexdigest() != digest:
            raise _error()
        records[name] = value
    return records


def verify_current_completion_audit(
    root: Path = ROOT,
    audit_path: Path | None = None,
) -> dict[str, object]:
    try:
        audit, _ = _read(
            audit_path
            or root / "pipeline" / "hmos_mass_generator_completion_audit_v8.json"
        )
        records = _evidence(audit, root)
        visual = records["current_pilot_visual_qa"]
        receipt = visual.get("preview_receipt")
        containment = visual.get("change_containment")
        readiness = records["controlled_stage_readiness"]
        requirements = audit.get("requirements")
        states = (
            {
                item.get("id"): item.get("state")
                for item in requirements
                if type(item) is dict
            }
            if type(requirements) is list
            else {}
        )
        expected_states = {
            "APPROVED_LOCAL_SOURCES": "COMPLETE_TIER_ONE_R2_PREPARED",
            "SOURCE_SELECTION_PRIORITY": "COMPLETE_TIER_ONE_R2",
            "SOURCE_USE_AND_PROVENANCE": "COMPLETE_DIRECT_USER_AUTHORITY_CURRENT_R2",
            "SKU_AND_SHARED_GEOMETRY": "COMPLETE_NO_RENDER",
            "SOURCE_ROUTING_AND_STAGE_PROJECTIONS": "COMPLETE_CURRENT_R2_NO_DECODE_NO_RENDER",
            "ACTIVE_SLIDE06_VISUAL_CORRECTION": "COMPLETE_ACTIVE_AND_CURRENT_R7_PREVIEWED",
            "PRODUCTION_REGISTRY": "COMPLETE_KI1042_READY_NO_RENDER",
            "MARKETPLACE_COPY_CONFIGURATION": "COMPLETE_USER_CONFIRMED_APPLIED_AND_PREVIEWED",
            "COMPOSED_PILOT_VISUAL_QA": "COMPLETE_CURRENT_SOURCE_R7",
            "CONTROLLED_EXECUTION_1_5_15": "BLOCKED_ZERO_OF_THREE",
            "WB_RELEASE_PUBLICATION_PUSH": "PROHIBITED_WITHOUT_SEPARATE_USER_AUTHORITY",
        }
        if (
            audit.get("schema") != "hmos.mass-generator-completion-audit.v8"
            or audit.get("status") != "BLOCKED_OBJECTIVE_NOT_COMPLETE"
            or visual.get("schema")
            != "hmos.artwork-1042-mobile-hero-corrected-preview-visual-qa.v1"
            or visual.get("status") != "PASS_PILOT_CURRENT_SOURCE_VISUAL_QA"
            or visual.get("preview_attempt") != 7
            or type(receipt) is not dict
            or receipt.get("status")
            != "ONE_LOCAL_PREVIEW_1042_28X35_R7_COMPLETE"
            or receipt.get("desktop_count") != 11
            or receipt.get("master_count") != 11
            or [receipt.get(f"mobile_{width}_count") for width in (320, 375, 430)]
            != [11, 11, 11]
            or any(
                receipt.get(key) not in (False, 0)
                for key in (
                    "fast_workers_used",
                    "wb_actions",
                    "release_actions",
                    "publication_actions",
                    "push_actions",
                )
            )
            or type(containment) is not dict
            or containment.get("compared_core_card_file_count") != 55
            or containment.get("unchanged_core_card_file_count") != 52
            or containment.get("changed_core_card_file_count") != 3
            or containment.get("changed_relative_paths")
            != [
                "mobile/320px/01_Hero.jpg",
                "mobile/375px/01_Hero.jpg",
                "mobile/430px/01_Hero.jpg",
            ]
            or visual.get("failed_visual_layout_slides") != []
            or visual.get("pilot_visual_ready") is not True
            or visual.get("batch_visual_qa_complete") is not False
            or readiness.get("schema") != "hmos.controlled-1-5-15-readiness.v9"
            or readiness.get("current_preview_failed_slide_ids") != []
            or readiness.get("manual_visual_ready_artwork_count") != 1
            or readiness.get("ready_stage_count") != 0
            or "MOBILE_HERO_FEATURE_LABELS_OBSCURED_BY_PREVIEW_WATERMARK"
            in readiness.get("blockers", [])
            or states != expected_states
            or audit.get("summary")
            != {
                "completed_requirement_count": 9,
                "blocked_requirement_count": 1,
                "prohibited_output_gate_count": 1,
                "objective_complete": False,
                "next_blocker": (
                    "REGISTRY_AND_BATCH_VISUAL_QA_FOR_REMAINING_14_ARTWORKS"
                ),
            }
            or type(audit.get("ordered_next_actions")) is not list
            or len(audit["ordered_next_actions"]) != 4
            or type(audit.get("scope")) is not dict
            or any(value is not False for value in audit["scope"].values())
        ):
            raise _error()
        return {
            "status": "BLOCKED_OBJECTIVE_NOT_COMPLETE",
            "completed_requirements": 9,
            "blocked_requirements": 1,
            "ready_stages": 0,
            "required_stages": 3,
            "registry_ready_artworks": 1,
            "manual_visual_ready_artworks": 1,
            "current_configuration_previewed": True,
            "failed_slides": [],
            "next_blocker": "REGISTRY_AND_BATCH_VISUAL_QA_FOR_REMAINING_14_ARTWORKS",
            "objective_complete": False,
            "audit_render_executed": False,
            "audit_preview_executed": False,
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
