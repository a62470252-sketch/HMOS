from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_matrix_prep_15_execution_result_v1 as stage15_verifier


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v13.json"


def _load(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if type(value) is not dict:
        raise ValueError(f"JSON root is not an object: {path.name}")
    return value


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify() -> dict[str, object]:
    audit = _load(AUDIT)
    if (
        audit.get("schema") != "hmos.mass-generator-completion-audit.v13"
        or audit.get("status")
        != "OBJECTIVE_COMPLETE_CONTROLLED_GENERATOR_PREPARATION"
    ):
        raise ValueError("Completion audit identity is invalid")
    evidence = audit.get("evidence")
    if type(evidence) is not dict:
        raise ValueError("Completion audit evidence is invalid")
    for key in (
        "controlled_stage_readiness",
        "matrix_prep_15_execution_result",
        "matrix_prep_15_visual_qa",
        "runtime_receipt",
        "approved_registry",
    ):
        item = evidence.get(key)
        if type(item) is not dict:
            raise ValueError(f"Completion audit evidence is missing: {key}")
        path = ROOT / str(item["path"])
        if not path.is_file() or _sha256(path) != item.get("sha256"):
            raise ValueError(f"Completion audit evidence changed: {key}")
    readiness = _load(
        ROOT / str(evidence["controlled_stage_readiness"]["path"])
    )
    result = _load(
        ROOT / str(evidence["matrix_prep_15_execution_result"]["path"])
    )
    visual = _load(ROOT / str(evidence["matrix_prep_15_visual_qa"]["path"]))
    if (
        readiness.get("status") != "COMPLETE_ALL_CONTROLLED_STAGES"
        or readiness.get("ready_stage_count") != 3
        or readiness.get("required_stage_count") != 3
        or result.get("status") != "COMPLETE_TECHNICALLY_VERIFIED"
        or visual.get("status")
        != "PASS_WITH_NONBLOCKING_SOURCE_RESOLUTION_WARNINGS"
    ):
        raise ValueError("Completion evidence does not close stages 1, 5 and 15")
    technical = stage15_verifier.verify()
    if technical.get("verified_png_count") != 240:
        raise ValueError("Stage 15 technical verification is incomplete")
    summary = audit.get("summary")
    scope = audit.get("scope")
    if (
        type(summary) is not dict
        or summary.get("controlled_generator_preparation_objective_complete")
        is not True
        or summary.get("stage_15_verified_output_count") != 240
        or summary.get("blocking_defect_count") != 0
        or type(scope) is not dict
        or any(
            scope.get(key) is not False
            for key in (
                "fast_workers_executed",
                "wb_action_executed",
                "release_executed",
                "publication_executed",
                "network_upload_executed",
                "push_executed",
                "registry_mutation_during_stage_15",
                "product_data_mutation_during_stage_15",
                "source_file_mutation_during_stage_15",
            )
        )
    ):
        raise ValueError("Completion audit scope is invalid")
    return {
        "status": "PASS_OBJECTIVE_COMPLETE_CONTROLLED_GENERATOR_PREPARATION",
        "controlled_stages_complete": 3,
        "verified_stage_15_png": 240,
        "blocking_defects": 0,
        "forbidden_actions": 0,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=True, sort_keys=True))
