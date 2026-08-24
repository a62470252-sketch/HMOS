"""Verify the post-binding completion audit without executing the generator."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_remaining_14_registry_to_stage_binding_v1 as binding_verifier


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v10.json"
READINESS = ROOT / "pipeline" / "controlled_1_5_15_readiness_v11.json"
CONFIG_RECORD = ROOT / "pipeline" / "all_15_registry_bound_stage_configuration_v1.json"
EXPECTED_EVIDENCE = {
    "local_source_preparation": ("pipeline/all_15_local_source_preparation_receipt_v2.json", "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"),
    "photobank_priority_audit": ("pipeline/selected_15_photobank_priority_audit_v1.json", "6f18341380d5235cd21e64d098c89dfe3ca18a3a77b2b2cc51be05cc74aa4364"),
    "current_source_use_authority": ("pipeline/all_15_source_use_authority_v2.json", "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"),
    "last_passed_batch_source_stage": ("pipeline/all_15_batch_source_stage_preflight_v3.json", "80306da05e90f79d812de0549ce76b5d59fa9f2445c677b4f9acebc23f002db1"),
    "last_passed_stage_projections": ("pipeline/all_15_batch_stage_projection_v3.json", "4993baa241b9d744c71380df498802ef68a1523f91750772e228abc0facec758"),
    "registry_create_result": ("pipeline/remaining_14_registry_create_result_v1.json", "a1afbc73f44893edb0fa0f7abe400d735de935913a0634fe31f350ff38ce8ae2"),
    "approved_registry": ("HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx", "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"),
    "registry_stage_binding_result": ("pipeline/remaining_14_registry_to_stage_binding_result_v1.json", "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"),
    "registry_bound_stage_configuration": ("pipeline/all_15_registry_bound_stage_configuration_v1.json", "f19b9c3947db468d1d7bd423381786b8a13ca44660fd2ad973da661280a2e09e"),
    "current_pilot_visual_qa": ("pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json", "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d"),
    "mobile_hero_correction": ("pipeline/artwork_1042_mobile_hero_correction_application_v1.json", "f815c211f05e8a2b8dcf2fe50cb5fb6f577220dc26fb7f9a78b6c2d0300bd872"),
    "marketplace_copy_approval": ("pipeline/artwork_1042_marketplace_copy_approval_v1.json", "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d"),
    "marketplace_copy_application": ("pipeline/artwork_1042_marketplace_copy_application_v1.json", "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db"),
    "controlled_stage_readiness": ("pipeline/controlled_1_5_15_readiness_v11.json", "e1b6266f3408165978c4a4c040db17f575a8cd976480a8e2d71a30a203e1fb5a"),
    "active_project": ("generator/runtime/project.base.json", "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"),
    "active_generator": ("generator/runtime/project_generator.py", "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8"),
    "active_source_stage_preflight": ("generator/runtime/batch_source_stage_preflight.py", "ed6257b6c290622899fcaa55bedfedfaf44aba1e629fbc75b9db35b19299ddc6"),
}


class AuditError(ValueError):
    def __init__(self) -> None:
        self.code = "MGC010_COMPLETION_AUDIT_INVALID"
        super().__init__(self.code)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise AuditError()
        result[key] = value
    return result


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    except AuditError:
        raise
    except Exception:
        raise AuditError() from None
    if type(value) is not dict:
        raise AuditError()
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise AuditError() from None
    return digest.hexdigest()


def _require(condition: object) -> None:
    if condition is not True:
        raise AuditError()


def verify_audit(audit_path: Path = AUDIT) -> dict[str, object]:
    try:
        binding = binding_verifier.verify()
    except Exception:
        raise AuditError() from None
    audit = _load(audit_path)
    readiness = _load(READINESS)
    config_record = _load(CONFIG_RECORD)
    _require(audit.get("schema") == "hmos.mass-generator-completion-audit.v10")
    _require(audit.get("status") == "BLOCKED_OBJECTIVE_NOT_COMPLETE")
    evidence = audit.get("evidence")
    _require(type(evidence) is dict and set(evidence) == set(EXPECTED_EVIDENCE))
    for key, (relative, digest) in EXPECTED_EVIDENCE.items():
        _require(evidence.get(key) == {"path": relative, "sha256": digest})
        _require(_sha256(ROOT / relative) == digest)
    _require(config_record.get("schema") == "hmos.all-15-registry-bound-stage-configuration.v1")
    _require(config_record.get("status") == "PASS_EXACT_BINDING_STANDARD_PREFLIGHT_BLOCKED_REPIN_REQUIRED")
    standard = config_record.get("standard_no_render_preflight")
    _require(type(standard) is dict)
    _require(standard.get("status") == "BLOCKED")
    _require(standard.get("code") == "BSP004_STAGE_MANIFEST_INVALID")
    _require(standard.get("code_changed_by_this_step") is False)
    _require(readiness.get("schema") == "hmos.controlled-1-5-15-readiness.v11")
    _require(readiness.get("registry_ready_artwork_count") == 15)
    _require(readiness.get("registry_to_stage_bound_artwork_count") == 15)
    _require(readiness.get("manual_visual_ready_artwork_count") == 1)
    _require(readiness.get("standard_no_render_preflight_current") is False)
    _require(readiness.get("standard_no_render_preflight_blocker") == "BSP004_STAGE_MANIFEST_INVALID")
    _require(readiness.get("ready_stage_count") == 0)
    stages = readiness.get("stages")
    _require(type(stages) is list and len(stages) == 3)
    _require([item.get("registry_to_stage_bound_count") for item in stages] == [1, 5, 15])
    _require(all(item.get("stage_ready") is False for item in stages))
    requirements = audit.get("requirements")
    _require(type(requirements) is list and len(requirements) == 14)
    by_id = {item.get("id"): item for item in requirements if type(item) is dict}
    _require(len(by_id) == 14)
    _require(by_id["REGISTRY_TO_STAGE_BINDING"] == {
        "id": "REGISTRY_TO_STAGE_BINDING",
        "state": "COMPLETE_ALL_15_BOUND_NO_RENDER",
        "proof": {
            "registry_ready_artworks": 15,
            "registry_to_stage_bound_artworks": 15,
            "bound_products": 15,
            "bound_passports": 15,
            "bound_skus": 90,
            "remaining_bindings": 0,
            "binding_authority_present": True,
        },
    })
    _require(by_id["STANDARD_NO_RENDER_STAGE_VALIDATION"]["state"] == "BLOCKED_HASH_REPIN_REQUIRED")
    _require(by_id["FULL_GENERATOR_REGRESSION"] == {
        "id": "FULL_GENERATOR_REGRESSION",
        "state": "BLOCKED_ONE_HISTORICAL_PREVIEW_REGISTRY_PIN",
        "proof": {
            "tests_total": 673,
            "tests_passed": 672,
            "tests_failed": 1,
            "failed_test": "test_consumed_preview_bindings_match_active_bytes",
            "current_approved_registry_sha256": "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
            "historical_preview_expected_registry_sha256": "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
            "code_fix_authority_present": False,
        },
    })
    _require(by_id["CONTROLLED_EXECUTION_1_5_15"] == {
        "id": "CONTROLLED_EXECUTION_1_5_15",
        "state": "BLOCKED_ZERO_OF_THREE",
        "proof": {
            "ready_stages": 0,
            "required_stages": 3,
            "registry_ready_artworks": 15,
            "registry_to_stage_bound_artworks": 15,
            "manual_visual_ready_artworks": 1,
            "execution_authority_present": False,
        },
    })
    _require(audit.get("summary") == {
        "completed_requirement_count": 10,
        "blocked_requirement_count": 3,
        "prohibited_output_gate_count": 1,
        "objective_complete": False,
        "next_blocker": "NARROW_CODE_REPINS_AND_BATCH_VISUAL_QA_FOR_REMAINING_14_ARTWORKS",
    })
    scope = audit.get("scope")
    _require(type(scope) is dict and len(scope) > 0)
    _require(all(value is False for value in scope.values()))
    _require(binding["registry_to_stage_bound_artworks"] == 15)
    _require(binding["bound_skus"] == 90)
    return {
        "status": "PASS_BLOCKED_OBJECTIVE_NOT_COMPLETE",
        "registry_ready_artworks": 15,
        "registry_to_stage_bound_artworks": 15,
        "manual_visual_ready_artworks": 1,
        "standard_no_render_preflight_current": False,
        "standard_no_render_preflight_blocker": "BSP004_STAGE_MANIFEST_INVALID",
        "ready_stages": 0,
        "required_stages": 3,
        "next_blocker": audit["summary"]["next_blocker"],
        "execution_authority_present": False,
        "push_executed": False,
    }


def main() -> int:
    print(json.dumps(verify_audit(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
