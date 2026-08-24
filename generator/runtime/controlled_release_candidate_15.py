"""Create one exact local all-Artwork Release Candidate without watermarks."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
from typing import Any


RUNTIME_DIRECTORY = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_DIRECTORY.parents[1]
_INSERTED_RUNTIME_PATH = str(RUNTIME_DIRECTORY) not in sys.path
if _INSERTED_RUNTIME_PATH:
    sys.path.insert(0, str(RUNTIME_DIRECTORY))
import runtime_bundle_entry
import controlled_stage_15 as stage15_helpers
if _INSERTED_RUNTIME_PATH:
    sys.path.remove(str(RUNTIME_DIRECTORY))


ENTRY_STATUS = "LOCAL_RELEASE_CANDIDATE_15_V3_FRESH_COMPLETION_COMPLETE"
BLOCKED_STATUS = "LOCAL_RELEASE_CANDIDATE_15_BLOCKED"
EXPECTED_ARTWORK_IDS = (
    "518", "510", "525", "512", "966", "1101", "2008", "1136",
    "396", "598", "1048", "1042", "1047", "1050", "1043",
)
EXPECTED_OUTPUT_IDS = (
    "01", "02", "03", "04", "05",
    "06-28x35", "06-35x44", "06-44x55", "06-55x70",
    "06-80x100", "06-100x120", "07", "08", "09", "10", "11",
)
EXPECTED_DECISION_SHA256 = (
    "b9625e15f4609fc7093bce16ca313841f80731c94288b6ff994ee425695104e9"
)
EXPECTED_REQUEST_SHA256 = (
    "104b4d0682c44f3cbceb8d80d4779ccef4b7b2c68df7d14b9df4412179805d01"
)
EXPECTED_READINESS_SHA256 = (
    "b3b6b6f781daa242312922deb320b50ccf46cbb889ba63ed4bd556df1c74359c"
)
EXPECTED_RECOVERY_APPROVAL_SHA256 = (
    "c7124b6dd262a1b621dc29f6695c9bbc067f38dedb32a54aee126b060b37279e"
)
EXPECTED_FAILED_ATTEMPT_SHA256 = (
    "031e026a5f8f1819c7b734a2f885cbfef901cc0e5d6b7bc8fbeaa8740d98e1f2"
)
EXPECTED_FIRST_FAILED_ATTEMPT_SHA256 = (
    "9e2450e711dd60b0aec8fb57a299d67122437e264fd28f5a3aa38243457a9f63"
)
EXPECTED_V1_MARKER_SHA256 = (
    "c2c240e8d0a0edfbd872a91cb7f8ca4dc43fbb78ded97af5467125691a616b54"
)
EXPECTED_V2_MARKER_SHA256 = (
    "1c30749d9b4c432cdce8837d513eca88145b88fd2e2dcc9dff493884adce4551"
)
EXPECTED_STAGE_15_RESULT_SHA256 = (
    "ce46cedc8791b8a9baf5b6baae756d2c273670827941bffe691334f61989908a"
)
EXPECTED_STAGE_15_VISUAL_QA_SHA256 = (
    "2f46c8683e448731e88eff3b5b50b040a0aaec43e0fb94adf2e722ae96c6af28"
)
EXPECTED_STAGE_15_RECEIPT_SHA256 = (
    "65f7f63fb949a684206c8aaec2490660f019220ac7b0db0d2c2d2f36732e17fc"
)

DECISION = REPOSITORY_ROOT / "decisions" / "2026-08-24-local-release-candidate-15-v3-fresh-completion.md"
REQUEST = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_v3_fresh_completion_request_v1.json"
READINESS = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_v3_execution_readiness_v1.json"
RECOVERY_APPROVAL = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_v3_fresh_completion_approval_v1.json"
FAILED_ATTEMPT = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_v2_partial_attempt_v1.json"
FIRST_FAILED_ATTEMPT = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_failed_attempt_v1.json"
STAGE_15_RESULT = REPOSITORY_ROOT / "pipeline" / "matrix_prep_15_execution_result_v1.json"
STAGE_15_VISUAL_QA = REPOSITORY_ROOT / "pipeline" / "matrix_prep_15_visual_qa_v1.json"
STAGE_15_ROOT = RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-15-all-v1"
STAGE_15_OUTPUT_ROOT = STAGE_15_ROOT / "project_output_preview"
STAGE_15_RECEIPT = STAGE_15_ROOT / "CONTROLLED_STAGE_15_RECEIPT.json"
PREEXECUTION_BINDING = REPOSITORY_ROOT / "pipeline" / "local_release_candidate_15_v3_preexecution_binding_v1.json"
PROJECT_GENERATOR = RUNTIME_DIRECTORY / "project_generator.py"
RUNTIME_CONFIG = RUNTIME_DIRECTORY / "runtime_config.py"
PRODUCT_DATA = RUNTIME_DIRECTORY / "product_data.local.json"
PROJECT_BASE = RUNTIME_DIRECTORY / "project.base.json"
SOURCE_STAGE_BINDING = RUNTIME_DIRECTORY / "controlled_stage_1_source_stage.local.json"

V1_RUNTIME_ROOT = RUNTIME_DIRECTORY / ".runtime" / "local-release-candidate-15-v1"
V1_MARKER_PATH = V1_RUNTIME_ROOT / "authorization_state.json"
V1_OUTPUT_ROOT = V1_RUNTIME_ROOT / "release_candidate_media_masters"
V2_RUNTIME_ROOT = RUNTIME_DIRECTORY / ".runtime" / "local-release-candidate-15-v2"
V2_MARKER_PATH = V2_RUNTIME_ROOT / "authorization_state.json"
V2_OUTPUT_ROOT = V2_RUNTIME_ROOT / "release_candidate_media_masters"
RUNTIME_ROOT = RUNTIME_DIRECTORY / ".runtime" / "local-release-candidate-15-v3"
INPUT_DIRECTORY = RUNTIME_ROOT / "input"
PROJECT_OVERLAY = RUNTIME_ROOT / "project.local.json"
OUTPUT_ROOT = RUNTIME_ROOT / "release_candidate_media_masters"
PROHIBITED_PREVIEW_ROOT = RUNTIME_ROOT / "project_output_preview"
PROHIBITED_RELEASE_ROOT = RUNTIME_ROOT / "project_output_release"
MARKER_PATH = RUNTIME_ROOT / "authorization_state.json"
RECEIPT_PATH = RUNTIME_ROOT / "LOCAL_RELEASE_CANDIDATE_15_V3_RECEIPT.json"


class LocalReleaseCandidate15Error(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> "None":
    raise LocalReleaseCandidate15Error(code)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        _fail("LRC15_FILE_HASH_FAILED")
    return digest.hexdigest()


def _json_bytes(payload: dict[str, Any]) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("ascii")


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError, RecursionError):
        _fail("LRC15_JSON_INVALID")
    if type(value) is not dict:
        _fail("LRC15_JSON_INVALID")
    return value


def _exclusive_bytes(path: Path, content: bytes) -> None:
    try:
        with path.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        _fail("LRC15_STATE_WRITE_FAILED")


def _exclusive_json(path: Path, payload: dict[str, Any]) -> None:
    _exclusive_bytes(path, _json_bytes(payload))


def _replace_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".replacement")
    try:
        _exclusive_bytes(temporary, _json_bytes(payload))
        os.replace(temporary, path)
    except LocalReleaseCandidate15Error:
        raise
    except OSError:
        _fail("LRC15_STATE_WRITE_FAILED")


def _verify_preserved_attempts() -> None:
    first = _load_json(FIRST_FAILED_ATTEMPT)
    partial = _load_json(FAILED_ATTEMPT)
    try:
        v1_files = sorted(path for path in V1_OUTPUT_ROOT.rglob("*") if path.is_file())
        v2_files = sorted(path for path in V2_OUTPUT_ROOT.rglob("*") if path.is_file())
        expected_v2 = {
            item["filename"]: (item["byte_count"], item["sha256"])
            for item in partial.get("candidate_outputs", [])
            if type(item) is dict
        }
        actual_v2 = {
            path.name: (path.stat().st_size, _sha256_file(path))
            for path in v2_files
        }
        if (
            first.get("status") != "BLOCKED_ZERO_CANDIDATE_OUTPUT"
            or first.get("candidate_output", {}).get("actual_png_count") != 0
            or partial.get("status") != "BLOCKED_PARTIAL_CANDIDATE_OUTPUT"
            or partial.get("completed_before_block", {}).get("candidate_png_count")
            != 5
            or _sha256_file(V1_MARKER_PATH) != EXPECTED_V1_MARKER_SHA256
            or _sha256_file(V2_MARKER_PATH) != EXPECTED_V2_MARKER_SHA256
            or v1_files
            or len(v2_files) != 5
            or actual_v2 != expected_v2
        ):
            _fail("LRC15_PRESERVED_ATTEMPT_CHANGED")
    except LocalReleaseCandidate15Error:
        raise
    except (KeyError, OSError, TypeError, ValueError):
        _fail("LRC15_PRESERVED_ATTEMPT_CHANGED")


def _verify_exact_inputs(stage15: object) -> None:
    expected = {
        DECISION: EXPECTED_DECISION_SHA256,
        REQUEST: EXPECTED_REQUEST_SHA256,
        READINESS: EXPECTED_READINESS_SHA256,
        RECOVERY_APPROVAL: EXPECTED_RECOVERY_APPROVAL_SHA256,
        FAILED_ATTEMPT: EXPECTED_FAILED_ATTEMPT_SHA256,
        FIRST_FAILED_ATTEMPT: EXPECTED_FIRST_FAILED_ATTEMPT_SHA256,
        STAGE_15_RESULT: EXPECTED_STAGE_15_RESULT_SHA256,
        STAGE_15_VISUAL_QA: EXPECTED_STAGE_15_VISUAL_QA_SHA256,
        STAGE_15_RECEIPT: EXPECTED_STAGE_15_RECEIPT_SHA256,
    }
    if any(_sha256_file(path) != digest for path, digest in expected.items()):
        _fail("LRC15_BOUND_INPUT_CHANGED")
    result = _load_json(STAGE_15_RESULT)
    visual = _load_json(STAGE_15_VISUAL_QA)
    receipt = _load_json(STAGE_15_RECEIPT)
    recovery_approval = _load_json(RECOVERY_APPROVAL)
    if (
        result.get("status") != "COMPLETE_TECHNICALLY_VERIFIED"
        or result.get("execution_scope", {}).get("media_master_output_count") != 240
        or visual.get("status")
        != "PASS_WITH_NONBLOCKING_SOURCE_RESOLUTION_WARNINGS"
        or visual.get("review_scope", {}).get("media_master_reviewed_count") != 240
        or receipt.get("status") != "CONTROLLED_STAGE_15_COMPLETE"
        or receipt.get("media_master_output_count") != 240
        or recovery_approval.get("status") != "USER_CONFIRMED"
        or recovery_approval.get("authority", {}).get("one_fresh_v3_attempt")
        is not True
    ):
        _fail("LRC15_STAGE_15_EVIDENCE_INVALID")
    _verify_preserved_attempts()
    try:
        stage15._verify_bound_inputs()
    except Exception:
        _fail("LRC15_STAGE_15_INPUT_CHAIN_INVALID")


def _verify_preexecution_binding() -> tuple[dict[str, Any], str]:
    binding = _load_json(PREEXECUTION_BINDING)
    expected_code = {
        "project_generator_sha256": _sha256_file(PROJECT_GENERATOR),
        "runtime_config_sha256": _sha256_file(RUNTIME_CONFIG),
        "executor_sha256": _sha256_file(Path(__file__).resolve()),
    }
    if (
        binding.get("schema")
        != "hmos.local-release-candidate-15-v3-preexecution-binding.v1"
        or binding.get("status") != "BOUND_FOR_ONE_USER_AUTHORIZED_EXECUTION"
        or binding.get("runtime_root")
        != "generator/runtime/.runtime/local-release-candidate-15-v3"
        or binding.get("runtime_root_absent_at_binding") is not True
        or binding.get("artwork_order") != list(EXPECTED_ARTWORK_IDS)
        or binding.get("output_ids_per_artwork") != list(EXPECTED_OUTPUT_IDS)
        or binding.get("expected_media_master_output_count") != 240
        or binding.get("preview_watermark_present") is not False
        or binding.get("code") != expected_code
        or binding.get("authority")
        != {
            "decision_sha256": EXPECTED_DECISION_SHA256,
            "request_sha256": EXPECTED_REQUEST_SHA256,
            "readiness_sha256": EXPECTED_READINESS_SHA256,
            "recovery_approval_sha256": EXPECTED_RECOVERY_APPROVAL_SHA256,
            "failed_attempt_sha256": EXPECTED_FAILED_ATTEMPT_SHA256,
            "first_failed_attempt_sha256": EXPECTED_FIRST_FAILED_ATTEMPT_SHA256,
        }
        or binding.get("stage_15_evidence")
        != {
            "result_sha256": EXPECTED_STAGE_15_RESULT_SHA256,
            "visual_qa_sha256": EXPECTED_STAGE_15_VISUAL_QA_SHA256,
            "receipt_sha256": EXPECTED_STAGE_15_RECEIPT_SHA256,
        }
    ):
        _fail("LRC15_PREEXECUTION_BINDING_INVALID")
    return binding, _sha256_file(PREEXECUTION_BINDING)


def _prepare_runtime(
    *,
    source_bytes: dict[str, bytes],
    source_stage_sha256: str,
    runtime_binding_sha256: str,
    preexecution_binding_sha256: str,
    code: dict[str, str],
    stage15: object,
) -> dict[str, Any]:
    if RUNTIME_ROOT.exists():
        _fail("LRC15_AUTHORIZATION_ALREADY_CONSUMED")
    try:
        INPUT_DIRECTORY.mkdir(parents=True, exist_ok=False)
    except OSError:
        _fail("LRC15_RUNTIME_PREPARATION_FAILED")
    for artwork_id in EXPECTED_ARTWORK_IDS:
        target = INPUT_DIRECTORY / f"{artwork_id}.png"
        _exclusive_bytes(target, source_bytes[artwork_id])
        if _sha256_file(target) != stage15.EXPECTED_SOURCE_SHA256_BY_ARTWORK[artwork_id]:
            _fail("LRC15_STAGED_SOURCE_CHANGED")
    _exclusive_json(
        PROJECT_OVERLAY,
        {
            "repository_root": "../../../..",
            "output_directory_preview": "release_candidate_media_masters",
        },
    )
    marker = {
        "schema": "hmos.generator.local-release-candidate-15-v3-fresh-completion-authorization.v1",
        "status": "CONSUMED_BEFORE_RENDER",
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "request_sha256": EXPECTED_REQUEST_SHA256,
        "readiness_sha256": EXPECTED_READINESS_SHA256,
        "recovery_approval_sha256": EXPECTED_RECOVERY_APPROVAL_SHA256,
        "failed_attempt_sha256": EXPECTED_FAILED_ATTEMPT_SHA256,
        "first_failed_attempt_sha256": EXPECTED_FIRST_FAILED_ATTEMPT_SHA256,
        "stage_15_result_sha256": EXPECTED_STAGE_15_RESULT_SHA256,
        "stage_15_visual_qa_sha256": EXPECTED_STAGE_15_VISUAL_QA_SHA256,
        "stage_15_receipt_sha256": EXPECTED_STAGE_15_RECEIPT_SHA256,
        "preexecution_binding_sha256": preexecution_binding_sha256,
        "stage": "MATRIX_PREP_15",
        "artwork_ids": list(EXPECTED_ARTWORK_IDS),
        "mode": "release-candidate",
        "cli_mode": "preview",
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "expected_media_master_output_count": 240,
        "preview_watermark_present": False,
        "release_candidate_not_release": True,
        "fresh_v3_completion": True,
        "preserved_v1_marker_sha256": EXPECTED_V1_MARKER_SHA256,
        "preserved_v2_marker_sha256": EXPECTED_V2_MARKER_SHA256,
        "marketplace_release_readiness": "BLOCKED",
        "local_visual_candidate_data_gate": "PASS_REQUIRED",
        "shared_source_sha256_by_artwork": stage15.EXPECTED_SOURCE_SHA256_BY_ARTWORK,
        "source_stage_index_sha256": source_stage_sha256,
        "product_data_sha256": stage15.EXPECTED_PRODUCT_DATA_SHA256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_base_sha256": stage15.EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": code["project_generator_sha256"],
        "runtime_config_sha256": code["runtime_config_sha256"],
        "executor_sha256": code["executor_sha256"],
        "slide06_template_sha256": stage15.EXPECTED_SLIDE06_TEMPLATE_SHA256,
        "source_preparation_receipt_sha256": stage15.EXPECTED_SOURCE_PREPARATION_SHA256,
        "source_use_authority_sha256": stage15.EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        "registry_stage_binding_sha256": stage15.EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        "stage_projection_sha256": stage15.EXPECTED_STAGE_PROJECTION_SHA256,
        "stage_projection_digest": stage15.EXPECTED_STAGE_PROJECTION_DIGEST,
        "batch_preflight_sha256": stage15.EXPECTED_BATCH_PREFLIGHT_SHA256,
        "content_activation_sha256": stage15.EXPECTED_CONTENT_ACTIVATION_SHA256,
        "remaining_14_copy_application_sha256": stage15.EXPECTED_REMAINING_COPY_APPLICATION_SHA256,
        "artwork_1042_copy_application_sha256": stage15.EXPECTED_ARTWORK_1042_COPY_APPLICATION_SHA256,
        "approved_registry_sha256": stage15.EXPECTED_APPROVED_REGISTRY_SHA256,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(MARKER_PATH, marker)
    return marker


def _validate_configuration(project_generator: object) -> None:
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(PROJECT_GENERATOR),
            "--project-overlay", str(PROJECT_OVERLAY),
            "--product-data", str(PRODUCT_DATA),
            "--runtime-root", str(RUNTIME_ROOT),
            "--validate-config-only",
        ]
        result = project_generator.runtime_config.run_cli_safely(
            project_generator.main
        )
    finally:
        sys.argv = saved
    if result != 0:
        _fail("LRC15_CONFIGURATION_INVALID")


def _execute(project_generator: object, *, source_stage_index: Path) -> None:
    runtime_config = project_generator.runtime_config
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(PROJECT_GENERATOR),
            *runtime_config.local_release_candidate_15_arguments(
                source_stage_index
            ),
        ]
        with runtime_config.authorized_local_release_candidate_15(
            MARKER_PATH, source_stage_index=source_stage_index
        ):
            result = runtime_config.run_cli_safely(project_generator.main)
    finally:
        sys.argv = saved
    if result != 0:
        _fail("LRC15_RENDER_FAILED")


def _verify_outputs(
    *,
    project_generator: object,
    stage15: object,
    runtime_binding_sha256: str,
    source_stage_sha256: str,
    preexecution_binding_sha256: str,
    code: dict[str, str],
) -> dict[str, Any]:
    _verify_preserved_attempts()
    if (
        PROHIBITED_PREVIEW_ROOT.exists()
        or PROHIBITED_RELEASE_ROOT.exists()
        or not OUTPUT_ROOT.is_dir()
    ):
        _fail("LRC15_OUTPUT_SCOPE_INVALID")
    try:
        if sorted(path.name for path in OUTPUT_ROOT.iterdir()) != sorted(
            EXPECTED_ARTWORK_IDS
        ):
            _fail("LRC15_OUTPUT_SCOPE_INVALID")
        image_module = importlib.import_module("PIL.Image")
        numpy = importlib.import_module("numpy")
    except LocalReleaseCandidate15Error:
        raise
    except Exception:
        _fail("LRC15_OUTPUT_VALIDATION_FAILED")
    old_receipt = _load_json(STAGE_15_RECEIPT)
    old_records = {
        (item["artwork_id"], item["output_id"]): item
        for item in old_receipt.get("outputs", [])
        if type(item) is dict
    }
    if len(old_records) != 240:
        _fail("LRC15_STAGE_15_EVIDENCE_INVALID")
    records: list[dict[str, Any]] = []
    manifest = hashlib.sha256()
    total_bytes = 0
    for artwork_id in EXPECTED_ARTWORK_IDS:
        art_root = OUTPUT_ROOT / artwork_id
        masters = art_root / "masters"
        if sorted(path.name for path in art_root.iterdir()) != ["masters"]:
            _fail("LRC15_OUTPUT_SCOPE_INVALID")
        files = sorted(path for path in masters.iterdir() if path.is_file())
        if len(files) != 16 or any(path.suffix.lower() != ".png" for path in files):
            _fail("LRC15_OUTPUT_COUNT_INVALID")
        for output_id in EXPECTED_OUTPUT_IDS:
            matches = [path for path in files if path.name.startswith(output_id + "_")]
            if len(matches) != 1:
                _fail("LRC15_OUTPUT_ID_INVALID")
            path = matches[0]
            old_record = old_records.get((artwork_id, output_id))
            if type(old_record) is not dict or old_record.get("filename") != path.name:
                _fail("LRC15_STAGE_15_EVIDENCE_INVALID")
            old_path = STAGE_15_OUTPUT_ROOT / artwork_id / "masters" / path.name
            if _sha256_file(old_path) != old_record.get("sha256"):
                _fail("LRC15_STAGE_15_OUTPUT_CHANGED")
            try:
                with image_module.open(path) as candidate_image:
                    candidate_image.load()
                    if (
                        candidate_image.format != "PNG"
                        or candidate_image.mode != "RGB"
                        or candidate_image.size != (1200, 1600)
                    ):
                        _fail("LRC15_OUTPUT_IMAGE_INVALID")
                    candidate = numpy.asarray(candidate_image).copy()
                with image_module.open(old_path) as old_image:
                    old_image.load()
                    old_pixels = numpy.asarray(old_image.convert("RGB")).copy()
                if numpy.array_equal(candidate, old_pixels):
                    _fail("LRC15_WATERMARK_STILL_PRESENT")
                roundtrip = project_generator.apply_preview_watermark(candidate)
                if not numpy.array_equal(roundtrip, old_pixels):
                    _fail("LRC15_WATERMARK_ABSENCE_NOT_PROVEN")
                byte_count = path.stat().st_size
            except LocalReleaseCandidate15Error:
                raise
            except Exception:
                _fail("LRC15_OUTPUT_IMAGE_INVALID")
            digest = _sha256_file(path)
            manifest.update(
                f"{artwork_id}|{output_id}|{path.name}|{digest}|{byte_count}\n".encode(
                    "utf-8"
                )
            )
            total_bytes += byte_count
            records.append(
                {
                    "artwork_id": artwork_id,
                    "output_id": output_id,
                    "filename": path.name,
                    "sha256": digest,
                    "byte_count": byte_count,
                    "width_px": 1200,
                    "height_px": 1600,
                    "colour_mode": "RGB",
                    "format": "PNG",
                    "preview_watermark_present": False,
                    "watermark_roundtrip_matches_verified_stage_15": True,
                }
            )
    if len(records) != 240:
        _fail("LRC15_OUTPUT_COUNT_INVALID")
    receipt = {
        "schema": "hmos.generator.local-release-candidate-15-v3-fresh-completion-receipt.v1",
        "status": ENTRY_STATUS,
        "stage": "MATRIX_PREP_15",
        "local_only": True,
        "release_candidate_not_release": True,
        "fresh_v3_completion": True,
        "v1_runtime_root_preserved": True,
        "v1_runtime_root_candidate_png_count": 0,
        "v2_runtime_root_preserved": True,
        "v2_runtime_root_candidate_png_count": 5,
        "local_visual_candidate_data_readiness": "PASS",
        "marketplace_release_readiness": "BLOCKED",
        "permitted_common_release_blockers": [
            "category_approved",
            "collection_approved",
            "brand_safe_verified",
        ],
        "permitted_size_release_blockers": [
            "category_approved",
            "collection_approved",
            "brand_safe_verified",
            "size_release_allowed",
        ],
        "unexpected_missing_field_count": 0,
        "artwork_ids": list(EXPECTED_ARTWORK_IDS),
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "media_master_output_count": 240,
        "common_slide_output_count": 150,
        "exact_size_slide06_output_count": 90,
        "outputs": records,
        "total_media_master_bytes": total_bytes,
        "output_manifest_digest": manifest.hexdigest(),
        "preview_watermark_present_count": 0,
        "watermark_absence_verified_count": 240,
        "point_of_use_source_reverified": True,
        "source_pixels_decoded": True,
        "controlled_render_executed": True,
        "sequential_execution": True,
        "fast_workers_used": False,
        "ocr_actions": 0,
        "desktop_jpg_output_count": 0,
        "mobile_output_count": 0,
        "contact_sheet_output_count": 0,
        "batch_report_output_count": 0,
        "cache_output_count": 0,
        "wb_actions": 0,
        "product_release_actions": 0,
        "publication_actions": 0,
        "network_upload_actions": 0,
        "push_actions": 0,
        "registry_mutations": 0,
        "product_data_mutations": 0,
        "source_file_mutations": 0,
        "old_results_overwritten": False,
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "request_sha256": EXPECTED_REQUEST_SHA256,
        "readiness_sha256": EXPECTED_READINESS_SHA256,
        "recovery_approval_sha256": EXPECTED_RECOVERY_APPROVAL_SHA256,
        "failed_attempt_sha256": EXPECTED_FAILED_ATTEMPT_SHA256,
        "first_failed_attempt_sha256": EXPECTED_FIRST_FAILED_ATTEMPT_SHA256,
        "stage_15_result_sha256": EXPECTED_STAGE_15_RESULT_SHA256,
        "stage_15_visual_qa_sha256": EXPECTED_STAGE_15_VISUAL_QA_SHA256,
        "stage_15_receipt_sha256": EXPECTED_STAGE_15_RECEIPT_SHA256,
        "preexecution_binding_sha256": preexecution_binding_sha256,
        "source_stage_index_sha256": source_stage_sha256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_generator_sha256": code["project_generator_sha256"],
        "runtime_config_sha256": code["runtime_config_sha256"],
        "executor_sha256": code["executor_sha256"],
        "manual_visual_qa_status": "REQUIRED_SEPARATE_REVIEW",
        "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(RECEIPT_PATH, receipt)
    return receipt


def _finalize_marker(marker: dict[str, Any], receipt: dict[str, Any]) -> None:
    completed = dict(marker)
    completed["status"] = "COMPLETED_LOCAL_RELEASE_CANDIDATE_15_V3_FRESH_COMPLETION"
    completed["completed_at"] = receipt["completed_at"]
    completed["receipt_sha256"] = _sha256_file(RECEIPT_PATH)
    _replace_json(MARKER_PATH, completed)


def main() -> int:
    stage15 = stage15_helpers
    verified, stable_paths = stage15._configure_frozen_runtime()
    stage15._minimalize_environment(verified)
    binding, preexecution_binding_sha256 = _verify_preexecution_binding()
    _verify_exact_inputs(stage15)
    source_stage_index, source_stage_sha256 = stage15._load_source_stage_index()
    if RUNTIME_ROOT.exists():
        _fail("LRC15_AUTHORIZATION_ALREADY_CONSUMED")
    source_bytes, _routings = stage15._load_and_reverify_sources(
        source_stage_index
    )
    if tuple(sys.path) != stable_paths:
        _fail("LRC15_RUNTIME_PATH_MUTATED")
    try:
        project_generator = importlib.import_module("project_generator")
        if Path(project_generator.__file__).resolve(strict=True) != PROJECT_GENERATOR:
            _fail("LRC15_GENERATOR_ORIGIN_INVALID")
    except LocalReleaseCandidate15Error:
        raise
    except Exception:
        _fail("LRC15_GENERATOR_IMPORT_FAILED")
    code = binding["code"]
    marker = _prepare_runtime(
        source_bytes=source_bytes,
        source_stage_sha256=source_stage_sha256,
        runtime_binding_sha256=verified.binding_sha256,
        preexecution_binding_sha256=preexecution_binding_sha256,
        code=code,
        stage15=stage15,
    )
    _validate_configuration(project_generator)
    _execute(project_generator, source_stage_index=source_stage_index)
    receipt = _verify_outputs(
        project_generator=project_generator,
        stage15=stage15,
        runtime_binding_sha256=verified.binding_sha256,
        source_stage_sha256=source_stage_sha256,
        preexecution_binding_sha256=preexecution_binding_sha256,
        code=code,
    )
    _finalize_marker(marker, receipt)
    print(
        json.dumps(
            {
                "status": receipt["status"],
                "media_master_output_count": 240,
                "preview_watermark_present_count": 0,
                "watermark_absence_verified_count": 240,
                "fast_workers_used": False,
                "wb_actions": 0,
                "product_release_actions": 0,
                "publication_actions": 0,
                "network_upload_actions": 0,
                "push_actions": 0,
                "manual_visual_qa_status": "REQUIRED_SEPARATE_REVIEW",
            },
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except LocalReleaseCandidate15Error as error:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(2)
    except stage15_helpers.ControlledStage15Error as error:
        print(
            json.dumps(
                {
                    "status": BLOCKED_STATUS,
                    "code": "LRC15_STAGE15_HELPER_" + error.code,
                },
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(2)
    except Exception:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "code": "LRC15_UNEXPECTED_FAILURE"},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(3)
