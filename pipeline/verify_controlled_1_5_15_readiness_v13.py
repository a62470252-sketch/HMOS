"""Verify the current no-effect 1 -> 5 -> 15 readiness integration."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "pipeline" / "controlled_1_5_15_readiness_v13.json"
RECEIPT_SHA256 = (
    "021f75dbca1c0908ff9d9ec5f166be99fe9d376cdb7c07e8ff18c2600059f83b"
)
ERROR = "CSR013_READINESS_RECEIPT_INVALID"
EVIDENCE = {
    "source_preparation_receipt_sha256": (
        "pipeline/all_15_local_source_preparation_receipt_v2.json",
        "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f",
    ),
    "configuration_repin_receipt_sha256": (
        "pipeline/all_15_local_source_preparation_receipt_v3.json",
        "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001",
    ),
    "current_batch_preflight_receipt_sha256": (
        "pipeline/all_15_batch_source_stage_preflight_v4.json",
        "df9f153a38037a32ea70627a91679f7027632617fd23765a876a4f6f58b7ec09",
    ),
    "current_stage_projection_receipt_sha256": (
        "pipeline/all_15_batch_stage_projection_v4.json",
        "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18",
    ),
    "current_source_use_authority_sha256": (
        "pipeline/all_15_source_use_authority_v2.json",
        "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef",
    ),
    "remaining_14_registry_to_stage_binding_result_sha256": (
        "pipeline/remaining_14_registry_to_stage_binding_result_v1.json",
        "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962",
    ),
    "approved_registry_sha256": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
        "HMOS_Product_Master_Registry_v1.1.xlsx",
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ),
    "current_product_data_sha256": (
        "generator/runtime/product_data.local.json",
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
    ),
    "current_source_visual_qa_sha256": (
        "pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json",
        "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d",
    ),
    "manual_visual_qa_module_sha256": (
        "generator/runtime/manual_visual_qa.py",
        "a15f3b159ccdf0688b6144de8b95407ffdf20a547340da8e331a9059fa2c8915",
    ),
    "controlled_stage_readiness_module_sha256": (
        "generator/runtime/controlled_stage_readiness.py",
        "b1b51165584ec2b5d2bad90689f86b1ad3d41f25a7fd7217ae8ea36c669e4db3",
    ),
    "runtime_bundle_entry_sha256": (
        "generator/runtime/runtime_bundle_entry.py",
        "44eeaf1483c983df55cc735cb5327c837dd63089bcc3466a23fa59e40591a788",
    ),
}


class ReadinessReceiptError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


def _error() -> ReadinessReceiptError:
    return ReadinessReceiptError()


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        raise _error() from None
    return digest.hexdigest()


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    except ReadinessReceiptError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value


def _require(value: object) -> None:
    if value is not True:
        raise _error()


def verify_readiness(
    root: Path = ROOT,
    receipt_path: Path | None = None,
) -> dict[str, object]:
    path = receipt_path or root / "pipeline" / RECEIPT.name
    _require(_sha256(path) == RECEIPT_SHA256)
    receipt = _load(path)
    for field, (relative, digest) in EVIDENCE.items():
        _require(receipt.get(field) == digest)
        _require(_sha256(root / relative) == digest)
    _require(receipt.get("schema") == "hmos.controlled-1-5-15-readiness.v13")
    _require(receipt.get("status") == "BLOCKED")
    _require(receipt.get("runtime_readiness_integration_current") is True)
    _require(receipt.get("standard_no_render_preflight_current") is True)
    _require(receipt.get("frozen_runtime_bundle_validation_current") is True)
    _require(receipt.get("frozen_runtime_bundle_outputs_written") is False)
    _require(receipt.get("frozen_runtime_registry_ready_artwork_count") == 15)
    _require(receipt.get("frozen_runtime_manual_visual_ready_artwork_count") == 1)
    _require(receipt.get("pilot_visual_ready") is True)
    _require(receipt.get("batch_visual_qa_complete") is False)
    _require(receipt.get("ready_stage_count") == 0)
    _require(receipt.get("required_stage_count") == 3)
    _require(receipt.get("source_ready_artwork_count") == 15)
    _require(receipt.get("source_use_authority_ready_artwork_count") == 15)
    _require(receipt.get("technical_signature_verified_artwork_count") == 0)
    _require(receipt.get("registry_ready_artwork_count") == 15)
    _require(receipt.get("registry_to_stage_bound_artwork_count") == 15)
    _require(receipt.get("manual_visual_ready_artwork_count") == 1)
    stages = receipt.get("stages")
    _require(type(stages) is list and len(stages) == 3)
    _require([item.get("artwork_count") for item in stages] == [1, 5, 15])
    _require([item.get("output_count") for item in stages] == [16, 80, 240])
    _require([item.get("registry_ready_count") for item in stages] == [1, 5, 15])
    _require([item.get("manual_visual_ready_count") for item in stages] == [1, 1, 1])
    _require(all(item.get("stage_ready") is False for item in stages))
    _require(
        stages[0].get("blockers")
        == ["POINT_OF_USE_REVERIFICATION_REQUIRED", "EXECUTION_AUTHORITY_ABSENT"]
    )
    _require(
        stages[1].get("blockers")
        == stages[2].get("blockers")
        == [
            "BATCH_VISUAL_QA_INCOMPLETE",
            "POINT_OF_USE_REVERIFICATION_REQUIRED",
            "EXECUTION_AUTHORITY_ABSENT",
        ]
    )
    _require(
        receipt.get("blockers")
        == [
            "BATCH_VISUAL_QA_INCOMPLETE",
            "POINT_OF_USE_REVERIFICATION_REQUIRED",
            "EXECUTION_AUTHORITY_ABSENT",
        ]
    )
    scope = receipt.get("scope")
    _require(type(scope) is dict and len(scope) == 9)
    _require(all(value is False for value in scope.values()))
    return {
        "status": "PASS_CURRENT_READINESS_BLOCKED_NO_EXECUTION",
        "registry_ready_artworks": 15,
        "manual_visual_ready_artworks": 1,
        "ready_stages": 0,
        "required_stages": 3,
        "pilot_visual_ready": True,
        "batch_visual_qa_complete": False,
        "execution_authority_present": False,
        "outputs_written": False,
    }


def main() -> int:
    print(json.dumps(verify_readiness(), ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
