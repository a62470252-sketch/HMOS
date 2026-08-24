"""Verify the post-repin completion audit without executing the generator."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_remaining_14_registry_to_stage_binding_v1 as binding_verifier


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v11.json"
READINESS = ROOT / "pipeline" / "controlled_1_5_15_readiness_v12.json"
PREFLIGHT = ROOT / "pipeline" / "all_15_batch_source_stage_preflight_v4.json"
PROJECTIONS = ROOT / "pipeline" / "all_15_batch_stage_projection_v4.json"
RECONSTRUCTION = ROOT / "pipeline" / "reconstructed_preview_7_generator_binding_v1.json"
EXPECTED_EVIDENCE = {
    "local_source_preparation": ("pipeline/all_15_local_source_preparation_receipt_v2.json", "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"),
    "current_configuration_repin": ("pipeline/all_15_local_source_preparation_receipt_v3.json", "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"),
    "photobank_priority_audit": ("pipeline/selected_15_photobank_priority_audit_v1.json", "6f18341380d5235cd21e64d098c89dfe3ca18a3a77b2b2cc51be05cc74aa4364"),
    "current_source_use_authority": ("pipeline/all_15_source_use_authority_v2.json", "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"),
    "last_passed_batch_source_stage": ("pipeline/all_15_batch_source_stage_preflight_v4.json", "df9f153a38037a32ea70627a91679f7027632617fd23765a876a4f6f58b7ec09"),
    "last_passed_stage_projections": ("pipeline/all_15_batch_stage_projection_v4.json", "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18"),
    "registry_create_result": ("pipeline/remaining_14_registry_create_result_v1.json", "a1afbc73f44893edb0fa0f7abe400d735de935913a0634fe31f350ff38ce8ae2"),
    "approved_registry": ("HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx", "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"),
    "registry_stage_binding_result": ("pipeline/remaining_14_registry_to_stage_binding_result_v1.json", "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"),
    "registry_bound_stage_configuration": ("pipeline/all_15_registry_bound_stage_configuration_v1.json", "f19b9c3947db468d1d7bd423381786b8a13ca44660fd2ad973da661280a2e09e"),
    "current_pilot_visual_qa": ("pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json", "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d"),
    "mobile_hero_correction": ("pipeline/artwork_1042_mobile_hero_correction_application_v1.json", "f815c211f05e8a2b8dcf2fe50cb5fb6f577220dc26fb7f9a78b6c2d0300bd872"),
    "marketplace_copy_approval": ("pipeline/artwork_1042_marketplace_copy_approval_v1.json", "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d"),
    "marketplace_copy_application": ("pipeline/artwork_1042_marketplace_copy_application_v1.json", "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db"),
    "historical_preview_reconstruction": ("pipeline/reconstructed_preview_7_generator_binding_v1.json", "98cbdd195b1ccd29a51ae7c851bd58f3ffc3e0aaba86d39bae29f1106cea98e5"),
    "historical_preview_generator": ("outputs/019fe660-1c60-7011-b0c0-76c840d95014/preview_7_historical_bindings/RECONSTRUCTED_BYTE_IDENTICAL_project_generator_36433c77ec70.py", "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8"),
    "historical_preview_registry": ("outputs/019fe660-1c60-7011-b0c0-76c840d95014/registry_create_remaining_14/HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx", "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"),
    "controlled_stage_readiness": ("pipeline/controlled_1_5_15_readiness_v12.json", "c98be33db24f183e4b738a6a3fe352bbf4f361e5a4e0e9feafd75c9d4e1d1519"),
    "active_project": ("generator/runtime/project.base.json", "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"),
    "active_generator": ("generator/runtime/project_generator.py", "ff5c860f6e47e584d100bf6cd273c2af4e386ef409bf31b093b9507fd3890552"),
    "active_runtime_config": ("generator/runtime/runtime_config.py", "e4fc5fcfe5dc2d2c0e7d5d4e6119d79526c4001b6f0ce3561d6fd1b9e52591f5"),
    "historical_preview_entry": ("generator/runtime/one_local_preview_1042.py", "e9d977678fa269085aa5e3b7b17892fb22c05766e648168f43fc76d12e78060a"),
    "active_source_stage_preflight": ("generator/runtime/batch_source_stage_preflight.py", "2538a717509b5791caf934d5927c7bda73610f818ac9260f0a931606c6d5ce19"),
}


class AuditError(ValueError):
    def __init__(self) -> None:
        self.code = "MGC011_COMPLETION_AUDIT_INVALID"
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
    preflight = _load(PREFLIGHT)
    projections = _load(PROJECTIONS)
    reconstruction = _load(RECONSTRUCTION)
    _require(audit.get("schema") == "hmos.mass-generator-completion-audit.v11")
    _require(audit.get("status") == "BLOCKED_OBJECTIVE_NOT_COMPLETE")
    evidence = audit.get("evidence")
    _require(type(evidence) is dict and set(evidence) == set(EXPECTED_EVIDENCE))
    for key, (relative, digest) in EXPECTED_EVIDENCE.items():
        _require(evidence.get(key) == {"path": relative, "sha256": digest})
        _require(_sha256(ROOT / relative) == digest)

    _require(preflight.get("schema") == "hmos.all-15-batch-source-stage-preflight.v4")
    _require(preflight.get("status") == "BATCH_SOURCE_STAGE_PASS_NO_DECODE_NO_RENDER")
    _require(preflight.get("artwork_count") == 15)
    _require(preflight.get("output_count") == 240)
    _require(preflight.get("locked_process_boundary_validation_passed") is True)
    _require(preflight.get("frozen_runtime_bundle_validation_passed") is True)
    _require(projections.get("schema") == "hmos.all-15-batch-stage-projection.v4")
    _require([item.get("artwork_count") for item in projections.get("projections", [])] == [1, 5, 15])
    _require([item.get("output_count") for item in projections.get("projections", [])] == [16, 80, 240])

    _require(reconstruction.get("status") == "RECONSTRUCTED_BYTE_IDENTICAL_SHA256_VERIFIED")
    classification = reconstruction.get("classification")
    _require(type(classification) is dict)
    _require(classification.get("historical_original_found") is False)
    _require(classification.get("reconstructed_after_event") is True)
    _require(classification.get("byte_identical_by_sha256") is True)
    _require(classification.get("active_execution_candidate") is False)

    _require(readiness.get("schema") == "hmos.controlled-1-5-15-readiness.v12")
    _require(readiness.get("standard_no_render_preflight_current") is True)
    _require(readiness.get("standard_no_render_preflight_blocker") is None)
    _require(readiness.get("frozen_runtime_bundle_validation_current") is True)
    _require(readiness.get("frozen_runtime_bundle_outputs_written") is False)
    _require(readiness.get("registry_ready_artwork_count") == 15)
    _require(readiness.get("frozen_runtime_registry_ready_artwork_count") == 1)
    _require(readiness.get("manual_visual_ready_artwork_count") == 1)
    _require(readiness.get("frozen_runtime_manual_visual_ready_artwork_count") == 0)
    _require(readiness.get("ready_stage_count") == 0)
    _require("CONTROLLED_RUNTIME_READINESS_INTEGRATION_STALE" in readiness.get("blockers", []))

    requirements = audit.get("requirements")
    _require(type(requirements) is list and len(requirements) == 14)
    by_id = {item.get("id"): item for item in requirements if type(item) is dict}
    _require(len(by_id) == 14)
    _require(by_id["STANDARD_NO_RENDER_STAGE_VALIDATION"]["state"] == "COMPLETE_CURRENT_REPINNED_AND_FROZEN_VALIDATED")
    _require(by_id["FULL_GENERATOR_REGRESSION"] == {
        "id": "FULL_GENERATOR_REGRESSION",
        "state": "COMPLETE_ALL_TESTS_PASS",
        "proof": {
            "tests_total": 674,
            "tests_passed": 674,
            "tests_failed": 0,
            "historical_preview_generator_sha256": "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8",
            "historical_preview_registry_sha256": "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2",
            "historical_snapshot_reconstructed": True,
            "active_generator_registry_sha256": "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
        },
    })
    _require(by_id["CONTROLLED_EXECUTION_1_5_15"]["state"] == "BLOCKED_RUNTIME_READINESS_STALE_AND_ZERO_OF_THREE")
    _require(audit.get("summary") == {
        "completed_requirement_count": 12,
        "blocked_requirement_count": 1,
        "prohibited_output_gate_count": 1,
        "objective_complete": False,
        "next_blocker": "CONTROLLED_RUNTIME_READINESS_INTEGRATION_AND_BATCH_VISUAL_QA",
    })
    scope = audit.get("scope")
    _require(type(scope) is dict and len(scope) > 0)
    _require(all(value is False for value in scope.values()))
    _require(binding["registry_to_stage_bound_artworks"] == 15)
    _require(binding["bound_skus"] == 90)
    return {
        "status": "PASS_BLOCKED_OBJECTIVE_NOT_COMPLETE",
        "standard_no_render_preflight_current": True,
        "frozen_runtime_bundle_validation_current": True,
        "generator_tests_passed": 674,
        "generator_tests_total": 674,
        "registry_ready_artworks": 15,
        "runtime_registry_ready_artworks": 1,
        "manual_visual_ready_artworks": 1,
        "runtime_manual_visual_ready_artworks": 0,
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
