"""Consume one exact five-artwork PROFILE_PREP_5 Media Master authority."""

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
if _INSERTED_RUNTIME_PATH:
    sys.path.remove(str(RUNTIME_DIRECTORY))


ENTRY_STATUS = "CONTROLLED_STAGE_5_COMPLETE"
BLOCKED_STATUS = "CONTROLLED_STAGE_5_BLOCKED"
EXPECTED_STAGE = "PROFILE_PREP_5"
EXPECTED_ARTWORK_IDS = ("1048", "1042", "1047", "1050", "1043")
EXPECTED_OUTPUT_IDS = (
    "01", "02", "03", "04", "05",
    "06-28x35", "06-35x44", "06-44x55", "06-55x70",
    "06-80x100", "06-100x120",
    "07", "08", "09", "10", "11",
)
EXPECTED_SOURCE_SHA256_BY_ARTWORK = {
    "1048": "09750a525fd463a568e1a9bceaa0c6e4f012676d51dac4264c67d94142b7e35e",
    "1042": "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637",
    "1047": "105777b2f0309f93e6abd6218d7b893616f12c93c3dc7b617e7f79bba3d075fc",
    "1050": "d8f4a4ea4437593fe4d1091ce601aff8a6659d2e09f4bb6e050911787cc71c75",
    "1043": "dcdb4338d97dab0a2a48650f3412cafde969dbede473b0788d0e552ed7ebea64",
}
EXPECTED_SOURCE_EXTENT_BY_ARTWORK = {
    "1048": (900, 1125),
    "1042": (900, 1125),
    "1047": (2000, 2500),
    "1050": (900, 1125),
    "1043": (900, 1125),
}
EXPECTED_SOURCE_STAGE_SHA256 = "93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd"
EXPECTED_PRODUCT_DATA_SHA256 = "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
EXPECTED_PROJECT_BASE_SHA256 = "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"
EXPECTED_PROJECT_GENERATOR_SHA256 = "2657997602274fa054f7ff1ba3f0a7c71efe28a983e349104aa442b938586903"
EXPECTED_RUNTIME_CONFIG_SHA256 = "203f6d6ac87496528d03902c773e25f84515a0a241e171f59695471d25a29877"
EXPECTED_SLIDE06_TEMPLATE_SHA256 = "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
EXPECTED_SOURCE_PREPARATION_SHA256 = "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
EXPECTED_SOURCE_USE_AUTHORITY_SHA256 = "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"
EXPECTED_REGISTRY_STAGE_BINDING_SHA256 = "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
EXPECTED_STAGE_PROJECTION_SHA256 = "d9bd85592731b7eedbdeac48f2a1eb2020dfbc3d0840c2b5e40ef588e07ffd18"
EXPECTED_STAGE_PROJECTION_DIGEST = "7e142f31ca65c3d6ef9c9123ff90bc976a48364e767739895607c5b040357319"
EXPECTED_SELLER_APPROVAL_SHA256 = "a73f43afce1d8ec6ccffbb18c91707bb30fd9175216964f0e15271bef832e0b0"
EXPECTED_APPROVED_REGISTRY_SHA256 = "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
EXPECTED_DECISION_SHA256 = "74dddfcc51e87ec0136a21600ba03001b19bdc4f99952f285ce810a9e8897b1b"
EXPECTED_PARENT_PLAN_DIGEST = "43a4db538acd032557d4019d632ca136346fe33d6a991cb3e0d4a4f8b9ff3b0e"
EXPECTED_ROUTING_STATUS = "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"

LOCAL_BINDING = RUNTIME_DIRECTORY / "runtime_bundle.local.json"
SOURCE_STAGE_BINDING = RUNTIME_DIRECTORY / "controlled_stage_1_source_stage.local.json"
PRODUCT_DATA = RUNTIME_DIRECTORY / "product_data.local.json"
PROJECT_BASE = RUNTIME_DIRECTORY / "project.base.json"
PROJECT_GENERATOR = RUNTIME_DIRECTORY / "project_generator.py"
RUNTIME_CONFIG = RUNTIME_DIRECTORY / "runtime_config.py"
SLIDE06_TEMPLATE = RUNTIME_DIRECTORY / "layered_templates" / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
SOURCE_PREPARATION = REPOSITORY_ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v3.json"
SOURCE_USE_AUTHORITY = REPOSITORY_ROOT / "pipeline" / "all_15_source_use_authority_v2.json"
REGISTRY_STAGE_BINDING = REPOSITORY_ROOT / "pipeline" / "remaining_14_registry_to_stage_binding_result_v1.json"
STAGE_PROJECTION = REPOSITORY_ROOT / "pipeline" / "all_15_batch_stage_projection_v4.json"
SELLER_APPROVAL = REPOSITORY_ROOT / "pipeline" / "profile_prep_5_seller_articles_approval_v1.json"
APPROVED_REGISTRY = REPOSITORY_ROOT / "HOLSTORY_AI_KNOWLEDGE" / "08_PRODUCT_DATA" / "Approved" / "HMOS_Product_Master_Registry_v1.1.xlsx"
DECISION = REPOSITORY_ROOT / "decisions" / "2026-08-23-profile-prep-5-controlled-execution.md"

RUNTIME_ROOT = RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-5-urban-v1"
INPUT_DIRECTORY = RUNTIME_ROOT / "input"
PROJECT_OVERLAY = RUNTIME_ROOT / "project.local.json"
OUTPUT_ROOT = RUNTIME_ROOT / "project_output_preview"
RELEASE_ROOT = RUNTIME_ROOT / "project_output_release"
MARKER_PATH = RUNTIME_ROOT / "authorization_state.json"
RECEIPT_PATH = RUNTIME_ROOT / "CONTROLLED_STAGE_5_RECEIPT.json"


class ControlledStage5Error(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> "None":
    raise ControlledStage5Error(code)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        _fail("CS5_FILE_HASH_FAILED")
    return digest.hexdigest()


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail("CS5_JSON_INVALID")
        result[key] = value
    return result


def _load_json(path: Path, *, maximum_bytes: int = 1024 * 1024) -> dict[str, Any]:
    try:
        content = path.read_bytes()
        if not content or len(content) > maximum_bytes:
            _fail("CS5_JSON_INVALID")
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ControlledStage5Error("CS5_JSON_INVALID")
            ),
        )
    except ControlledStage5Error:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError):
        _fail("CS5_JSON_INVALID")
    if type(value) is not dict:
        _fail("CS5_JSON_INVALID")
    return value


def _json_bytes(payload: dict[str, Any]) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("ascii")


def _exclusive_bytes(path: Path, content: bytes) -> None:
    try:
        with path.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        _fail("CS5_STATE_WRITE_FAILED")


def _exclusive_json(path: Path, payload: dict[str, Any]) -> str:
    content = _json_bytes(payload)
    _exclusive_bytes(path, content)
    return hashlib.sha256(content).hexdigest()


def _replace_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    _exclusive_bytes(temporary, _json_bytes(payload))
    try:
        temporary.replace(path)
    except OSError:
        _fail("CS5_STATE_FINALIZE_FAILED")


def _configure_frozen_runtime() -> tuple[object, tuple[str, ...]]:
    if sys.argv[1:]:
        _fail("CS5_ARGUMENTS_FORBIDDEN")
    try:
        verified = runtime_bundle_entry.verify_binding(LOCAL_BINDING)
        initial_paths = runtime_bundle_entry._assert_isolated_interpreter(verified)
    except Exception:
        _fail("CS5_RUNTIME_BINDING_INVALID")
    configured_paths = [str(RUNTIME_DIRECTORY), *initial_paths, str(verified.application_site_root)]
    if len(configured_paths) != len(set(configured_paths)):
        _fail("CS5_RUNTIME_PATH_INVALID")
    sys.path[:] = configured_paths
    stable_paths = tuple(sys.path)
    try:
        runtime_bundle_entry._assert_distribution(
            import_name="numpy", distribution="numpy", version="2.3.5",
            expected_root=verified.bundle_root, require_module_version=True,
        )
        runtime_bundle_entry._assert_distribution(
            import_name="cv2", distribution="opencv-python-headless",
            version="4.14.0.94", expected_root=verified.bundle_root,
            require_module_version=False,
        )
        for package in verified.application_packages:
            runtime_bundle_entry._assert_distribution(
                import_name=package.import_name,
                distribution=package.distribution,
                version=package.version,
                expected_root=verified.application_site_root,
                require_module_version=package.distribution in {"Pillow", "openpyxl"},
            )
    except Exception:
        _fail("CS5_RUNTIME_MODULE_INVALID")
    if tuple(sys.path) != stable_paths:
        _fail("CS5_RUNTIME_PATH_MUTATED")
    return verified, stable_paths


def _minimalize_environment(verified: object) -> None:
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    windir = os.environ.get("WINDIR", system_root)
    try:
        scratch = (Path(verified.practical_root) / "scratch").resolve(strict=True)
    except OSError:
        _fail("CS5_RUNTIME_SCRATCH_INVALID")
    if not system_root or not windir or not scratch.is_dir():
        _fail("CS5_RUNTIME_ENVIRONMENT_INVALID")
    os.environ.clear()
    os.environ.update({"SystemRoot": system_root, "WINDIR": windir, "TEMP": str(scratch), "TMP": str(scratch)})


def _verify_bound_files() -> None:
    expected = {
        DECISION: EXPECTED_DECISION_SHA256,
        PRODUCT_DATA: EXPECTED_PRODUCT_DATA_SHA256,
        PROJECT_BASE: EXPECTED_PROJECT_BASE_SHA256,
        PROJECT_GENERATOR: EXPECTED_PROJECT_GENERATOR_SHA256,
        RUNTIME_CONFIG: EXPECTED_RUNTIME_CONFIG_SHA256,
        SLIDE06_TEMPLATE: EXPECTED_SLIDE06_TEMPLATE_SHA256,
        SOURCE_PREPARATION: EXPECTED_SOURCE_PREPARATION_SHA256,
        SOURCE_USE_AUTHORITY: EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        REGISTRY_STAGE_BINDING: EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        STAGE_PROJECTION: EXPECTED_STAGE_PROJECTION_SHA256,
        SELLER_APPROVAL: EXPECTED_SELLER_APPROVAL_SHA256,
        APPROVED_REGISTRY: EXPECTED_APPROVED_REGISTRY_SHA256,
    }
    if any(_sha256_file(path) != digest for path, digest in expected.items()):
        _fail("CS5_BOUND_INPUT_CHANGED")
    projection = _load_json(STAGE_PROJECTION)
    matches = [
        item for item in projection.get("projections", [])
        if type(item) is dict and item.get("stage") == EXPECTED_STAGE
    ]
    if (
        projection.get("schema") != "hmos.all-15-batch-stage-projection.v4"
        or projection.get("status") != "PASS_NO_DECODE_NO_RENDER"
        or projection.get("parent_plan_digest") != EXPECTED_PARENT_PLAN_DIGEST
        or len(matches) != 1
        or matches[0] != {
            "stage": EXPECTED_STAGE,
            "artwork_count": 5,
            "output_count": 80,
            "shared_artwork_output_count": 35,
            "exact_size_evidence_output_count": 30,
            "source_independent_output_count": 15,
            "projection_digest": EXPECTED_STAGE_PROJECTION_DIGEST,
        }
    ):
        _fail("CS5_STAGE_PROJECTION_INVALID")


def _load_source_stage_index() -> tuple[Path, str]:
    payload = _load_json(SOURCE_STAGE_BINDING, maximum_bytes=4096)
    value = payload.get("source_stage_index")
    if (
        set(payload) != {"schema", "source_stage_index"}
        or payload.get("schema") != "hmos.generator.controlled-stage-1-source-stage-binding.v1"
        or type(value) is not str or not value or value != value.strip()
    ):
        _fail("CS5_SOURCE_STAGE_BINDING_INVALID")
    try:
        path = Path(value)
        resolved = path.resolve(strict=True)
        if not path.is_absolute() or resolved != path or not resolved.is_file():
            _fail("CS5_SOURCE_STAGE_BINDING_INVALID")
    except ControlledStage5Error:
        raise
    except (OSError, RuntimeError, ValueError):
        _fail("CS5_SOURCE_STAGE_BINDING_INVALID")
    digest = _sha256_file(resolved)
    if digest != EXPECTED_SOURCE_STAGE_SHA256:
        _fail("CS5_SOURCE_STAGE_CHANGED")
    return resolved, digest


def _load_and_reverify_sources(source_stage_index: Path) -> tuple[dict[str, bytes], dict[str, dict[str, Any]]]:
    try:
        batch_preflight = importlib.import_module("batch_source_stage_preflight")
        shared_locator = importlib.import_module("shared_artwork_source_locator")
        source_routing = importlib.import_module("source_routing_handoff")
        stage_plan = batch_preflight.prepare_batch_source_stage(source_stage_index)
        stage_summary = batch_preflight.safe_batch_source_stage_projection_summary(
            stage_plan, stage=EXPECTED_STAGE
        )
    except Exception:
        _fail("CS5_STAGE_PLAN_INVALID")
    required_stage_summary = {
        "stage": EXPECTED_STAGE,
        "projection_digest": EXPECTED_STAGE_PROJECTION_DIGEST,
        "parent_plan_digest": EXPECTED_PARENT_PLAN_DIGEST,
        "artwork_count": 5,
        "output_count": 80,
        "shared_artwork_output_count": 35,
        "exact_size_evidence_output_count": 30,
        "source_independent_output_count": 15,
        "point_of_use_reverification_required": True,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_allowed": False,
        "push_allowed": False,
    }
    if any(stage_summary.get(key) != value for key, value in required_stage_summary.items()):
        _fail("CS5_STAGE_PROJECTION_CHANGED")
    source_bytes: dict[str, bytes] = {}
    routings: dict[str, dict[str, Any]] = {}
    for artwork_id in EXPECTED_ARTWORK_IDS:
        try:
            prepared = batch_preflight.prepared_routing_for_artwork(
                stage_plan, artwork_id=artwork_id
            )
            batch_preflight.validated_product_for_artwork(
                stage_plan, stage_index=source_stage_index, artwork_id=artwork_id
            )
        except Exception:
            _fail(f"CS5_{artwork_id}_PLAN_INVALID")
        try:
            payload = shared_locator.read_verified_shared_artwork_source_bytes(
                prepared.shared_locator_plan.handle,
                authority=prepared.shared_authority,
                physical_format_plan=prepared.physical_format_plan,
            )
            payload = shared_locator.validate_verified_shared_artwork_source_payload(
                payload,
                authority=prepared.shared_authority,
                physical_format_plan=prepared.physical_format_plan,
            )
        except Exception:
            _fail(f"CS5_{artwork_id}_SOURCE_READ_INVALID")
        routing = {
            **source_routing.safe_source_routing_summary(prepared.source_handoff),
            "status": EXPECTED_ROUTING_STATUS,
        }
        required_routing = {
            "status": EXPECTED_ROUTING_STATUS,
            "output_count": 16,
            "shared_artwork_output_count": 7,
            "exact_size_evidence_output_count": 6,
            "source_independent_output_count": 3,
            "source_mapping_complete": True,
            "geometry_policy_validation_required": True,
            "point_of_use_reverification_required": True,
            "decode_execution_allowed": False,
            "render_execution_allowed": False,
            "release_execution_allowed": False,
        }
        if any(routing.get(key) != value for key, value in required_routing.items()):
            _fail(f"CS5_{artwork_id}_ROUTING_INVALID")
        expected_sha = EXPECTED_SOURCE_SHA256_BY_ARTWORK[artwork_id]
        if (
            payload.source_sha256 != expected_sha
            or payload.source_extent_px != EXPECTED_SOURCE_EXTENT_BY_ARTWORK[artwork_id]
            or payload.byte_count != len(payload.content)
            or hashlib.sha256(payload.content).hexdigest() != expected_sha
            or payload.point_of_use_bytes_verified is not True
        ):
            _fail(f"CS5_{artwork_id}_SOURCE_IDENTITY_INVALID")
        source_bytes[artwork_id] = payload.content
        routings[artwork_id] = routing
    if tuple(source_bytes) != EXPECTED_ARTWORK_IDS:
        _fail("CS5_SOURCE_ORDER_INVALID")
    return source_bytes, routings


def _ensure_project_overlay() -> None:
    expected = b'{"repository_root":"../../../.."}\n'
    if PROJECT_OVERLAY.exists():
        try:
            if PROJECT_OVERLAY.read_bytes() != expected:
                _fail("CS5_PROJECT_OVERLAY_INVALID")
        except OSError:
            _fail("CS5_PROJECT_OVERLAY_INVALID")
        return
    _exclusive_json(PROJECT_OVERLAY, {"repository_root": "../../../.."})


def _prepare_runtime(
    *, source_bytes: dict[str, bytes], source_stage_sha256: str,
    runtime_binding_sha256: str,
) -> dict[str, Any]:
    if RUNTIME_ROOT.exists():
        _fail("CS5_AUTHORIZATION_ALREADY_CONSUMED")
    try:
        INPUT_DIRECTORY.mkdir(parents=True, exist_ok=False)
    except OSError:
        _fail("CS5_RUNTIME_PREPARATION_FAILED")
    for artwork_id in EXPECTED_ARTWORK_IDS:
        staged = INPUT_DIRECTORY / f"{artwork_id}.png"
        _exclusive_bytes(staged, source_bytes[artwork_id])
        if _sha256_file(staged) != EXPECTED_SOURCE_SHA256_BY_ARTWORK[artwork_id]:
            _fail("CS5_STAGED_SOURCE_CHANGED")
    _ensure_project_overlay()
    marker = {
        "schema": "hmos.generator.controlled-stage-5-authorization.v1",
        "status": "CONSUMED_BEFORE_RENDER",
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "stage": EXPECTED_STAGE,
        "artwork_ids": list(EXPECTED_ARTWORK_IDS),
        "mode": "preview",
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "expected_media_master_output_count": 80,
        "shared_source_sha256_by_artwork": EXPECTED_SOURCE_SHA256_BY_ARTWORK,
        "source_stage_index_sha256": source_stage_sha256,
        "product_data_sha256": EXPECTED_PRODUCT_DATA_SHA256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_base_sha256": EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": EXPECTED_PROJECT_GENERATOR_SHA256,
        "runtime_config_sha256": EXPECTED_RUNTIME_CONFIG_SHA256,
        "executor_sha256": _sha256_file(Path(__file__)),
        "slide06_template_sha256": EXPECTED_SLIDE06_TEMPLATE_SHA256,
        "source_preparation_receipt_sha256": EXPECTED_SOURCE_PREPARATION_SHA256,
        "source_use_authority_sha256": EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        "registry_stage_binding_sha256": EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        "stage_projection_sha256": EXPECTED_STAGE_PROJECTION_SHA256,
        "stage_projection_digest": EXPECTED_STAGE_PROJECTION_DIGEST,
        "seller_article_approval_sha256": EXPECTED_SELLER_APPROVAL_SHA256,
        "approved_registry_sha256": EXPECTED_APPROVED_REGISTRY_SHA256,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(MARKER_PATH, marker)
    return marker


def _validate_configuration(project_generator: object) -> None:
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(PROJECT_GENERATOR), "--project-overlay", str(PROJECT_OVERLAY),
            "--product-data", str(PRODUCT_DATA), "--runtime-root", str(RUNTIME_ROOT),
            "--validate-config-only",
        ]
        result = project_generator.runtime_config.run_cli_safely(project_generator.main)
    finally:
        sys.argv = saved
    if result != 0:
        _fail("CS5_CONFIGURATION_INVALID")


def _execute_stage(project_generator: object, *, source_stage_index: Path) -> None:
    runtime_config = project_generator.runtime_config
    saved = sys.argv[:]
    try:
        sys.argv = [str(PROJECT_GENERATOR), *runtime_config.controlled_stage_5_arguments(source_stage_index)]
        with runtime_config.authorized_controlled_stage_5(
            MARKER_PATH, source_stage_index=source_stage_index
        ):
            result = runtime_config.run_cli_safely(project_generator.main)
    finally:
        sys.argv = saved
    if result != 0:
        _fail("CS5_RENDER_FAILED")


def _verify_outputs(*, runtime_binding_sha256: str, source_stage_sha256: str) -> dict[str, Any]:
    if RELEASE_ROOT.exists() or not OUTPUT_ROOT.is_dir():
        _fail("CS5_OUTPUT_SCOPE_INVALID")
    try:
        if sorted(path.name for path in OUTPUT_ROOT.iterdir()) != sorted(EXPECTED_ARTWORK_IDS):
            _fail("CS5_OUTPUT_SCOPE_INVALID")
    except ControlledStage5Error:
        raise
    except OSError:
        _fail("CS5_OUTPUT_SCOPE_INVALID")
    try:
        image_module = importlib.import_module("PIL.Image")
    except Exception:
        _fail("CS5_OUTPUT_VALIDATION_FAILED")
    records: list[dict[str, Any]] = []
    for artwork_id in EXPECTED_ARTWORK_IDS:
        art_output = OUTPUT_ROOT / artwork_id
        masters = art_output / "masters"
        try:
            if sorted(path.name for path in art_output.iterdir()) != ["masters"]:
                _fail("CS5_OUTPUT_SCOPE_INVALID")
            master_files = sorted(path for path in masters.iterdir() if path.is_file())
        except ControlledStage5Error:
            raise
        except OSError:
            _fail("CS5_OUTPUT_SCOPE_INVALID")
        if len(master_files) != 16 or any(path.suffix.lower() != ".png" for path in master_files):
            _fail("CS5_OUTPUT_COUNT_INVALID")
        for output_id in EXPECTED_OUTPUT_IDS:
            matching = [path for path in master_files if path.name.startswith(output_id + "_")]
            if len(matching) != 1:
                _fail("CS5_OUTPUT_ID_INVALID")
            path = matching[0]
            try:
                with image_module.open(path) as image:
                    image.load()
                    if image.format != "PNG" or image.mode != "RGB" or image.size != (1200, 1600):
                        _fail("CS5_OUTPUT_IMAGE_INVALID")
                size = path.stat().st_size
            except ControlledStage5Error:
                raise
            except Exception:
                _fail("CS5_OUTPUT_IMAGE_INVALID")
            if size <= 0:
                _fail("CS5_OUTPUT_IMAGE_INVALID")
            records.append({
                "artwork_id": artwork_id,
                "output_id": output_id,
                "filename": path.name,
                "sha256": _sha256_file(path),
                "byte_count": size,
                "width_px": 1200,
                "height_px": 1600,
                "colour_mode": "RGB",
                "format": "PNG",
                "preview_watermark_present": True,
            })
    if len(records) != 80:
        _fail("CS5_OUTPUT_COUNT_INVALID")
    receipt = {
        "schema": "hmos.generator.controlled-stage-5-receipt.v1",
        "status": ENTRY_STATUS,
        "stage": EXPECTED_STAGE,
        "artwork_ids": list(EXPECTED_ARTWORK_IDS),
        "accepted_sizes_cm": [[28, 35], [35, 44], [44, 55], [55, 70], [80, 100], [100, 120]],
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "media_master_output_count": 80,
        "common_slide_output_count": 50,
        "exact_size_slide06_output_count": 30,
        "outputs": records,
        "source_stage_index_sha256": source_stage_sha256,
        "shared_source_sha256_by_artwork": EXPECTED_SOURCE_SHA256_BY_ARTWORK,
        "point_of_use_source_reverified": True,
        "source_pixels_decoded": True,
        "controlled_render_executed": True,
        "preview_attempt_executed": False,
        "desktop_jpg_output_count": 0,
        "mobile_output_count": 0,
        "contact_sheet_output_count": 0,
        "batch_report_output_count": 0,
        "cache_output_count": 0,
        "runtime_binding_sha256": runtime_binding_sha256,
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "project_base_sha256": EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": EXPECTED_PROJECT_GENERATOR_SHA256,
        "runtime_config_sha256": EXPECTED_RUNTIME_CONFIG_SHA256,
        "executor_sha256": _sha256_file(Path(__file__)),
        "product_data_sha256": EXPECTED_PRODUCT_DATA_SHA256,
        "source_preparation_receipt_sha256": EXPECTED_SOURCE_PREPARATION_SHA256,
        "source_use_authority_sha256": EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        "registry_stage_binding_sha256": EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        "stage_projection_sha256": EXPECTED_STAGE_PROJECTION_SHA256,
        "stage_projection_digest": EXPECTED_STAGE_PROJECTION_DIGEST,
        "seller_article_approval_sha256": EXPECTED_SELLER_APPROVAL_SHA256,
        "approved_registry_sha256": EXPECTED_APPROVED_REGISTRY_SHA256,
        "fast_workers_used": False,
        "wb_actions": 0,
        "release_actions": 0,
        "publication_actions": 0,
        "push_actions": 0,
        "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(RECEIPT_PATH, receipt)
    return receipt


def _finalize_marker(marker: dict[str, Any], receipt: dict[str, Any]) -> None:
    completed = dict(marker)
    completed["status"] = "COMPLETED_CONTROLLED_STAGE_5"
    completed["completed_at"] = receipt["completed_at"]
    completed["receipt_sha256"] = _sha256_file(RECEIPT_PATH)
    _replace_json(MARKER_PATH, completed)


def _print_summary(receipt: dict[str, Any]) -> None:
    print(json.dumps({
        "status": receipt["status"],
        "stage": receipt["stage"],
        "artwork_ids": receipt["artwork_ids"],
        "media_master_output_count": 80,
        "point_of_use_source_reverified": True,
        "source_pixels_decoded": True,
        "fast_workers_used": False,
        "mobile_output_count": 0,
        "wb_actions": 0,
        "release_actions": 0,
        "publication_actions": 0,
        "push_actions": 0,
    }, ensure_ascii=True, sort_keys=True, separators=(",", ":")))


def main() -> int:
    verified, stable_paths = _configure_frozen_runtime()
    _minimalize_environment(verified)
    _verify_bound_files()
    source_stage_index, source_stage_sha256 = _load_source_stage_index()
    source_bytes, _routings = _load_and_reverify_sources(source_stage_index)
    if tuple(sys.path) != stable_paths:
        _fail("CS5_RUNTIME_PATH_MUTATED")
    try:
        project_generator = importlib.import_module("project_generator")
        project_origin = Path(project_generator.__file__).resolve(strict=True)
    except Exception:
        _fail("CS5_GENERATOR_IMPORT_FAILED")
    if project_origin != PROJECT_GENERATOR:
        _fail("CS5_GENERATOR_ORIGIN_INVALID")
    marker = _prepare_runtime(
        source_bytes=source_bytes,
        source_stage_sha256=source_stage_sha256,
        runtime_binding_sha256=verified.binding_sha256,
    )
    _validate_configuration(project_generator)
    _execute_stage(project_generator, source_stage_index=source_stage_index)
    receipt = _verify_outputs(
        runtime_binding_sha256=verified.binding_sha256,
        source_stage_sha256=source_stage_sha256,
    )
    _finalize_marker(marker, receipt)
    _print_summary(receipt)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ControlledStage5Error as error:
        print(json.dumps({"status": BLOCKED_STATUS, "code": error.code}, sort_keys=True, separators=(",", ":")), file=sys.stderr)
        raise SystemExit(2)
    except Exception:
        print(json.dumps({"status": BLOCKED_STATUS, "code": "CS5_UNEXPECTED_FAILURE"}, sort_keys=True, separators=(",", ":")), file=sys.stderr)
        raise SystemExit(3)
