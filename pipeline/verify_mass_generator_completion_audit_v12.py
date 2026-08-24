"""Verify the current post-readiness-integration completion audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import verify_controlled_1_5_15_readiness_v13 as readiness_verifier


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "pipeline" / "hmos_mass_generator_completion_audit_v12.json"
ERROR = "MGC012_COMPLETION_AUDIT_INVALID"
EXPECTED_EVIDENCE = {
    "local_source_preparation": ("pipeline/all_15_local_source_preparation_receipt_v2.json", "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"),
    "current_configuration_repin": ("pipeline/all_15_local_source_preparation_receipt_v3.json", "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"),
    "current_source_use_authority": ("pipeline/all_15_source_use_authority_v2.json", "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"),
    "current_batch_source_stage": ("pipeline/all_15_batch_source_stage_preflight_v4.json", "df9f153a38037a32ea70627a91679f7027632617fd23765a876a4f6f58b7ec09"),
    "current_stage_projections": ("pipeline/all_15_batch_stage_projection_v4.json", "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18"),
    "registry_create_result": ("pipeline/remaining_14_registry_create_result_v1.json", "a1afbc73f44893edb0fa0f7abe400d735de935913a0634fe31f350ff38ce8ae2"),
    "approved_registry": ("HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx", "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"),
    "registry_stage_binding_result": ("pipeline/remaining_14_registry_to_stage_binding_result_v1.json", "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"),
    "current_pilot_visual_qa": ("pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json", "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d"),
    "controlled_stage_readiness": ("pipeline/controlled_1_5_15_readiness_v13.json", "021f75dbca1c0908ff9d9ec5f166be99fe9d376cdb7c07e8ff18c2600059f83b"),
    "controlled_stage_readiness_verifier": ("pipeline/verify_controlled_1_5_15_readiness_v13.py", "e06bc45dff4c687fe25c64daada4854c79468adb6034bf8431769492ba5ab026"),
    "active_manual_visual_qa": ("generator/runtime/manual_visual_qa.py", "a15f3b159ccdf0688b6144de8b95407ffdf20a547340da8e331a9059fa2c8915"),
    "active_controlled_stage_readiness": ("generator/runtime/controlled_stage_readiness.py", "b1b51165584ec2b5d2bad90689f86b1ad3d41f25a7fd7217ae8ea36c669e4db3"),
    "active_runtime_bundle_entry": ("generator/runtime/runtime_bundle_entry.py", "44eeaf1483c983df55cc735cb5327c837dd63089bcc3466a23fa59e40591a788"),
    "active_generator": ("generator/runtime/project_generator.py", "ff5c860f6e47e584d100bf6cd273c2af4e386ef409bf31b093b9507fd3890552"),
    "historical_preview_reconstruction": ("pipeline/reconstructed_preview_7_generator_binding_v1.json", "98cbdd195b1ccd29a51ae7c851bd58f3ffc3e0aaba86d39bae29f1106cea98e5"),
    "historical_preview_generator": ("outputs/019fe660-1c60-7011-b0c0-76c840d95014/preview_7_historical_bindings/RECONSTRUCTED_BYTE_IDENTICAL_project_generator_36433c77ec70.py", "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8"),
    "historical_preview_registry": ("outputs/019fe660-1c60-7011-b0c0-76c840d95014/registry_create_remaining_14/HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx", "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"),
}


class AuditError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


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


def _require(value: object) -> None:
    if value is not True:
        raise AuditError()


def verify_audit(audit_path: Path = AUDIT) -> dict[str, object]:
    try:
        readiness = readiness_verifier.verify_readiness()
    except Exception:
        raise AuditError() from None
    audit = _load(audit_path)
    _require(audit.get("schema") == "hmos.mass-generator-completion-audit.v12")
    _require(audit.get("status") == "BLOCKED_OBJECTIVE_NOT_COMPLETE")
    evidence = audit.get("evidence")
    _require(type(evidence) is dict and set(evidence) == set(EXPECTED_EVIDENCE))
    for key, (relative, digest) in EXPECTED_EVIDENCE.items():
        _require(evidence.get(key) == {"path": relative, "sha256": digest})
        _require(_sha256(ROOT / relative) == digest)
    requirements = audit.get("requirements")
    _require(type(requirements) is list and len(requirements) == 15)
    by_id = {item.get("id"): item for item in requirements if type(item) is dict}
    _require(len(by_id) == 15)
    _require(by_id["FULL_GENERATOR_REGRESSION"] == {
        "id": "FULL_GENERATOR_REGRESSION",
        "state": "COMPLETE_ALL_TESTS_PASS",
        "proof": {"tests_total": 675, "tests_passed": 675, "tests_failed": 0},
    })
    _require(by_id["CONTROLLED_RUNTIME_READINESS_INTEGRATION"] == {
        "id": "CONTROLLED_RUNTIME_READINESS_INTEGRATION",
        "state": "COMPLETE_CURRENT_NO_EFFECT",
        "proof": {
            "runtime_registry_ready_artworks": 15,
            "runtime_manual_visual_ready_artworks": 1,
            "stale_runtime_blocker_closed": True,
            "execution_unlocked": False,
        },
    })
    controlled = by_id["CONTROLLED_EXECUTION_1_5_15"]
    _require(controlled.get("state") == "BLOCKED_CURRENT_READINESS_ZERO_OF_THREE")
    _require(controlled.get("proof", {}).get("ready_stages") == 0)
    _require(
        controlled.get("proof", {}).get("stage_1_blockers")
        == ["POINT_OF_USE_REVERIFICATION_REQUIRED", "EXECUTION_AUTHORITY_ABSENT"]
    )
    _require(audit.get("summary") == {
        "completed_requirement_count": 13,
        "blocked_requirement_count": 1,
        "prohibited_output_gate_count": 1,
        "objective_complete": False,
        "next_blocker": "STAGE_1_POINT_OF_USE_REVERIFICATION_AND_EXECUTION_AUTHORITY",
    })
    _require(type(audit.get("ordered_next_actions")) is list)
    _require(len(audit["ordered_next_actions"]) == 4)
    scope = audit.get("scope")
    _require(type(scope) is dict and len(scope) == 9)
    _require(all(value is False for value in scope.values()))
    _require(readiness["registry_ready_artworks"] == 15)
    _require(readiness["manual_visual_ready_artworks"] == 1)
    _require(readiness["ready_stages"] == 0)
    return {
        "status": "PASS_BLOCKED_OBJECTIVE_NOT_COMPLETE",
        "completed_requirements": 13,
        "blocked_requirements": 1,
        "registry_ready_artworks": 15,
        "manual_visual_ready_artworks": 1,
        "ready_stages": 0,
        "required_stages": 3,
        "runtime_readiness_integration_current": True,
        "objective_complete": False,
        "next_blocker": audit["summary"]["next_blocker"],
        "execution_authority_present": False,
        "push_executed": False,
    }


def main() -> int:
    print(json.dumps(verify_audit(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
