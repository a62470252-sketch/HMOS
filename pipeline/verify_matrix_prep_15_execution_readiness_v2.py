"""Verify current Stage-15 content readiness and the inert authority request."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
READINESS = ROOT / "pipeline" / "matrix_prep_15_execution_readiness_v2.json"
REQUEST = ROOT / "pipeline" / "matrix_prep_15_controlled_execution_request_v1.json"
EXPECTED_ARTWORKS = (
    "518", "510", "525", "512", "966", "1101", "2008", "1136",
    "396", "598", "1048", "1042", "1047", "1050", "1043",
)
EXPECTED_OUTPUT_IDS = (
    "01", "02", "03", "04", "05", "06-28x35", "06-35x44",
    "06-44x55", "06-55x70", "06-80x100", "06-100x120",
    "07", "08", "09", "10", "11",
)
EXPECTED_FILES = {
    "source_preparation": (
        "pipeline/all_15_local_source_preparation_receipt_v3.json",
        "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001",
    ),
    "source_use_authority": (
        "pipeline/all_15_source_use_authority_v2.json",
        "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef",
    ),
    "batch_preflight": (
        "pipeline/all_15_batch_source_stage_preflight_v4.json",
        "df9f153a38037a32ea70627a91679f7027632617fd23765a876a4f6f58b7ec09",
    ),
    "stage_projection": (
        "pipeline/all_15_batch_stage_projection_v4.json",
        "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18",
    ),
    "registry_stage_binding": (
        "pipeline/remaining_14_registry_to_stage_binding_result_v1.json",
        "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962",
    ),
    "approved_registry": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx",
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ),
    "product_data": (
        "generator/runtime/product_data.local.json",
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
    ),
    "content_activation": (
        "pipeline/matrix_prep_15_no_render_activation_application_v1.json",
        "9304b930ee9176f1642d4feb70ccab81a0399327276a0d8cb6c5fba9c173649f",
    ),
    "remaining_14_copy": (
        "pipeline/remaining_14_marketplace_copy_application_v1.json",
        "d83ae92da84ccc0c9e96dd4c46a09a63a057f24c2b4373272ebc1d5a7e5efa79",
    ),
    "artwork_1042_copy": (
        "pipeline/artwork_1042_marketplace_copy_application_v1.json",
        "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db",
    ),
}
EXPECTED_HISTORICAL = {
    "stage_1": (
        "pipeline/artwork_1042_controlled_stage_1_execution_result_v1.json",
        "2a3aae044dc941c134b3cae76d384d32d26def2bddd22eb7545655754d6fcff4",
    ),
    "stage_5": (
        "pipeline/profile_prep_5_visual_qa_v1.json",
        "5a50b07f02ee7293cc02a5a03659747d9c1309944b40c7f044c563584b4d339d",
    ),
    "current_slide_06_followup": (
        "pipeline/artwork_1042_six_size_slide06_visual_qa_v1.json",
        "4d2c819dfd61bab2217035a37ae70932c459378188ee2dd00e521285c128e58d",
    ),
}
EXPECTED_READINESS_SHA256 = (
    "7a0a86ec2360ae43677b7450826e75edaf392045580ff3ed1b291515af98bf51"
)


class MatrixPrep15ExecutionReadinessError(ValueError):
    def __init__(self, code: str = "MP15R002_INVALID") -> None:
        self.code = code
        super().__init__(code)


def _error() -> MatrixPrep15ExecutionReadinessError:
    return MatrixPrep15ExecutionReadinessError()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise _error()
        value[key] = item
    return value


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
        )
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value


def _require(condition: object) -> None:
    if condition is not True:
        raise _error()


def verify_matrix_prep_15_execution_readiness(
    root: Path = ROOT,
) -> dict[str, object]:
    try:
        readiness = _load(root / "pipeline" / READINESS.name)
        request = _load(root / "pipeline" / REQUEST.name)
        _require(readiness.get("schema") == "hmos.matrix-prep-15-execution-readiness.v2")
        _require(readiness.get("status") == "READY_FOR_EXACT_CONTROLLED_EXECUTION_AUTHORITY")
        _require(readiness.get("date") == "2026-08-24")
        _require(readiness.get("stage") == "MATRIX_PREP_15")
        _require(tuple(readiness.get("artwork_order", ())) == EXPECTED_ARTWORKS)
        output = readiness.get("output_contract")
        _require(type(output) is dict)
        _require(
            output == {
                "artworks": 15,
                "media_master_png": 240,
                "per_artwork": 16,
                "shared_slides_per_artwork": 10,
                "size_specific_slide_06_per_artwork": 6,
                "width_px": 1200,
                "height_px": 1600,
                "colour_mode": "RGB",
                "format": "PNG",
                "preview_watermark_required": True,
            }
        )
        inputs = readiness.get("authoritative_inputs")
        _require(type(inputs) is dict)
        for key, (relative, expected_hash) in EXPECTED_FILES.items():
            _require(inputs.get(key) == {"path": relative, "sha256": expected_hash})
            _require(_sha256(root / relative) == expected_hash)
        historical = readiness.get("historical_controlled_evidence")
        _require(type(historical) is dict)
        for key, (relative, expected_hash) in EXPECTED_HISTORICAL.items():
            if key in {"stage_1", "stage_5"}:
                item = historical.get(key)
                _require(type(item) is dict)
                source = item.get("execution_result" if key == "stage_1" else "visual_qa")
                _require(item.get("technical_execution_complete") is True)
                _require(item.get("output_count") == (16 if key == "stage_1" else 80))
                _require(item.get("current_configuration_rendered") is False)
                _require(item.get("use_as_final_stage_15_output") is False)
            else:
                source = historical.get(key)
            _require(source == {"path": relative, "sha256": expected_hash})
            _require(_sha256(root / relative) == expected_hash)
        source_preparation = _load(root / EXPECTED_FILES["source_preparation"][0])
        source_authority = _load(root / EXPECTED_FILES["source_use_authority"][0])
        projection = _load(root / EXPECTED_FILES["stage_projection"][0])
        activation = _load(root / EXPECTED_FILES["content_activation"][0])
        remaining_copy = _load(root / EXPECTED_FILES["remaining_14_copy"][0])
        _require(source_preparation.get("status") == "PASS_LOCAL_NO_CARD_RENDER")
        _require(len(source_preparation.get("records", ())) == 15)
        _require(source_preparation.get("checks", {}).get("media_master_mapping_count") == 240)
        _require(source_authority.get("source_use_authority_ready_artwork_count") == 15)
        _require(source_authority.get("absence_of_c2pa_jumbf_is_independent_source_use_blocker") is False)
        _require(source_authority.get("point_of_use_reverification_required") is True)
        matrix = [
            item for item in projection.get("projections", ())
            if type(item) is dict and item.get("stage") == "MATRIX_PREP_15"
        ]
        _require(len(matrix) == 1)
        _require(matrix[0].get("artwork_count") == 15)
        _require(matrix[0].get("output_count") == 240)
        _require(matrix[0].get("projection_digest") == "e90a57d9a97c549d782ce38efd7ff2cc0cfdc5acb557788cc376baac534ca384")
        _require(activation.get("application", {}).get("seller_article_bindings_total") == 90)
        _require(activation.get("application", {}).get("common_claim_artworks_total") == 15)
        _require(remaining_copy.get("application_totals", {}).get("individual_marketplace_copy_artworks_total") == 15)
        provenance = readiness.get("source_and_provenance")
        current = readiness.get("current_configuration")
        stage_15 = readiness.get("stage_15_readiness")
        _require(type(provenance) is dict and type(current) is dict and type(stage_15) is dict)
        _require(provenance.get("source_use_authority_artworks") == 15)
        _require(provenance.get("technical_signature_verified_artworks") == 0)
        _require(provenance.get("external_license_audit_performed") is False)
        _require(current.get("exact_seller_article_bindings") == 90)
        _require(current.get("individual_marketplace_copy_artworks") == 15)
        _require(current.get("remaining_owner_copy_gap_artworks") == 0)
        _require(current.get("outputs_written_by_validation") is False)
        _require(current.get("execution_unlocked_by_validation") is False)
        _require(stage_15.get("configuration_content_ready") is True)
        _require(stage_15.get("ready_to_request_exact_execution_authority") is True)
        _require(stage_15.get("controlled_stage_15_executor_implemented") is False)
        _require(stage_15.get("exact_execution_authority_present") is False)
        _require(stage_15.get("current_output_set_present") is False)
        _require(stage_15.get("current_output_count") == 0)
        _require(stage_15.get("post_render_manual_visual_qa_complete") is False)
        _require(
            readiness.get("remaining_blockers") == [
                "MATRIX_PREP_15_CONTROLLED_EXECUTOR_NOT_IMPLEMENTED",
                "MATRIX_PREP_15_EXACT_EXECUTION_AUTHORITY_ABSENT",
                "MATRIX_PREP_15_CURRENT_240_OUTPUT_SET_ABSENT",
                "MATRIX_PREP_15_POST_RENDER_VISUAL_QA_ABSENT",
            ]
        )
        scope = readiness.get("scope")
        _require(type(scope) is dict)
        _require(all(value is False for value in scope.values()))
        _require(_sha256(root / "pipeline" / READINESS.name) == EXPECTED_READINESS_SHA256)
        _require(request.get("schema") == "hmos.matrix-prep-15-controlled-execution-request.v1")
        _require(request.get("status") == "AWAITING_USER_CONFIRMATION")
        _require(request.get("stage") == "MATRIX_PREP_15")
        _require(request.get("readiness") == {"path": "pipeline/matrix_prep_15_execution_readiness_v2.json", "sha256": EXPECTED_READINESS_SHA256})
        _require(tuple(request.get("exact_scope", {}).get("artwork_order", ())) == EXPECTED_ARTWORKS)
        _require(tuple(request.get("exact_scope", {}).get("output_ids_per_artwork", ())) == EXPECTED_OUTPUT_IDS)
        _require(request.get("requested_authority", {}).get("execute_once") is True)
        _require(request.get("requested_authority", {}).get("fast_workers_allowed") is False)
        _require(request.get("requested_authority", {}).get("media_master_png_count") == 240)
        operational = request.get("operational_preflight")
        _require(type(operational) is dict)
        _require(operational.get("status") == "PASS_NO_PIXEL_NO_OUTPUT")
        _require(operational.get("standard_no_write_validation") == "PASS_NO_WRITE_CONFIG_VALIDATION")
        _require(operational.get("standard_no_write_validation_exit_code") == 0)
        _require(operational.get("source_stage_artworks") == 15)
        _require(operational.get("source_stage_outputs") == 240)
        _require(operational.get("new_runtime_root_absent") is True)
        _require(operational.get("historical_stage_5_media_master_count_sampled_by_metadata") == 80)
        _require(operational.get("estimated_240_media_master_bytes") == 445738905)
        _require(operational.get("minimum_free_space_required_bytes") == 2147483648)
        _require(operational.get("observed_free_space_bytes") >= 2147483648)
        _require(operational.get("free_space_check_passed") is True)
        _require(operational.get("source_pixels_read") is False)
        _require(operational.get("decode_executed") is False)
        _require(operational.get("render_executed") is False)
        _require(all(value is True for value in request.get("prohibited_actions", {}).values()))
        return {
            "status": "PASS_READY_TO_REQUEST_EXACT_STAGE_15_AUTHORITY",
            "artworks": 15,
            "planned_outputs": 240,
            "seller_article_bindings": 90,
            "individual_copy_artworks": 15,
            "current_outputs": 0,
            "estimated_output_bytes": 445738905,
            "free_space_check_passed": True,
            "execution_authority_present": False,
            "render_executed": False,
        }
    except MatrixPrep15ExecutionReadinessError:
        raise
    except Exception:
        raise _error() from None


if __name__ == "__main__":
    print(json.dumps(verify_matrix_prep_15_execution_readiness(), ensure_ascii=False, sort_keys=True))
