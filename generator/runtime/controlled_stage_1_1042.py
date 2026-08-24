"""Consume one exact Artwork-1042 controlled Stage 1 Media Master authority."""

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


ENTRY_STATUS = "CONTROLLED_STAGE_1_1042_COMPLETE"
BLOCKED_STATUS = "CONTROLLED_STAGE_1_1042_BLOCKED"
EXPECTED_ARTWORK_ID = "1042"
EXPECTED_OUTPUT_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06-28x35",
    "06-35x44",
    "06-44x55",
    "06-55x70",
    "06-80x100",
    "06-100x120",
    "07",
    "08",
    "09",
    "10",
    "11",
)
EXPECTED_SHARED_SHA256 = (
    "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"
)
EXPECTED_SOURCE_STAGE_SHA256 = (
    "93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd"
)
EXPECTED_PRODUCT_DATA_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
EXPECTED_SHARED_LOCATOR_SHA256 = (
    "0fd226af3323e0fd335074228eb7439acc10ac4c185750c99653e014cf6b5f26"
)
EXPECTED_SIZE_LOCATOR_SHA256 = (
    "7e3a46b6f1f1e49ad4a0a47adabe1c63d8d4478f12fa8ebac6b423ff4e91a836"
)
EXPECTED_SOURCE_PREPARATION_SHA256 = (
    "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
)
EXPECTED_SOURCE_USE_AUTHORITY_SHA256 = (
    "d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef"
)
EXPECTED_REGISTRY_STAGE_BINDING_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
EXPECTED_READINESS_SHA256 = (
    "021f75dbca1c0908ff9d9ec5f166be99fe9d376cdb7c07e8ff18c2600059f83b"
)
EXPECTED_APPROVED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_PROJECT_BASE_SHA256 = (
    "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"
)
EXPECTED_PROJECT_GENERATOR_SHA256 = (
    "f8169eb86a3048d29c1a45bef119244d9424f12f21924cca5956c062ecb17293"
)
EXPECTED_RUNTIME_CONFIG_SHA256 = (
    "2ee7a780caab18d0862dcb9df649e1e896d60b5284b0203ffd0223d90a96cd66"
)
EXPECTED_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
EXPECTED_SLIDE06_ACTIVATION_SHA256 = (
    "f3195cf51571682ed562cddb7856c9c6734b0c4c33daa68639af1e1c7911a2bb"
)
EXPECTED_DECISION_SHA256 = (
    "550cd8f065f37bb34e2083097528b79dfd8651faab749a465dfb2e15bff464cf"
)
EXPECTED_MARKETPLACE_APPROVAL_SHA256 = (
    "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d"
)
EXPECTED_MARKETPLACE_APPLICATION_SHA256 = (
    "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db"
)
EXPECTED_MOBILE_HERO_CORRECTION_SHA256 = (
    "f815c211f05e8a2b8dcf2fe50cb5fb6f577220dc26fb7f9a78b6c2d0300bd872"
)
EXPECTED_SOURCE_ROUTING_STATUS = "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"

LOCAL_BINDING = RUNTIME_DIRECTORY / "runtime_bundle.local.json"
SOURCE_STAGE_BINDING = (
    RUNTIME_DIRECTORY / "controlled_stage_1_source_stage.local.json"
)
PRODUCT_DATA = RUNTIME_DIRECTORY / "product_data.local.json"
SHARED_LOCATOR = RUNTIME_DIRECTORY / "shared_artwork_source_locator.local.json"
SIZE_LOCATOR = RUNTIME_DIRECTORY / "source_geometry_locator.local.json"
PROJECT_BASE = RUNTIME_DIRECTORY / "project.base.json"
PROJECT_GENERATOR = RUNTIME_DIRECTORY / "project_generator.py"
RUNTIME_CONFIG = RUNTIME_DIRECTORY / "runtime_config.py"
SLIDE06_TEMPLATE = (
    RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
SLIDE06_ACTIVATION = (
    REPOSITORY_ROOT / "pipeline" / "artwork_1042_size_slide_activation_v1.json"
)
SOURCE_PREPARATION_RECEIPT = (
    REPOSITORY_ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v3.json"
)
SOURCE_USE_AUTHORITY = (
    REPOSITORY_ROOT / "pipeline" / "all_15_source_use_authority_v2.json"
)
REGISTRY_STAGE_BINDING = (
    REPOSITORY_ROOT
    / "pipeline"
    / "remaining_14_registry_to_stage_binding_result_v1.json"
)
READINESS_RECEIPT = (
    REPOSITORY_ROOT / "pipeline" / "controlled_1_5_15_readiness_v13.json"
)
APPROVED_REGISTRY = (
    REPOSITORY_ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HMOS_Product_Master_Registry_v1.1.xlsx"
)
DECISION = (
    REPOSITORY_ROOT / "decisions" / "2026-08-23-artwork-1042-controlled-stage-1.md"
)
MARKETPLACE_APPROVAL = (
    REPOSITORY_ROOT / "pipeline" / "artwork_1042_marketplace_copy_approval_v1.json"
)
MARKETPLACE_APPLICATION = (
    REPOSITORY_ROOT / "pipeline" / "artwork_1042_marketplace_copy_application_v1.json"
)
MOBILE_HERO_CORRECTION = (
    REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_mobile_hero_correction_application_v1.json"
)

RUNTIME_ROOT = RUNTIME_DIRECTORY / ".runtime" / "controlled-stage-1-1042-v1"
INPUT_DIRECTORY = RUNTIME_ROOT / "input"
STAGED_SOURCE = INPUT_DIRECTORY / "1042.png"
PROJECT_OVERLAY = RUNTIME_ROOT / "project.local.json"
OUTPUT_ROOT = RUNTIME_ROOT / "project_output_preview"
RELEASE_ROOT = RUNTIME_ROOT / "project_output_release"
MARKER_PATH = RUNTIME_ROOT / "authorization_state.json"
RECEIPT_PATH = RUNTIME_ROOT / "CONTROLLED_STAGE_1_RECEIPT.json"


class ControlledStage1Error(RuntimeError):
    """Fixed, value-free failure for the exact controlled run."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> "None":
    raise ControlledStage1Error(code)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        _fail("CS1_FILE_HASH_FAILED")
    return digest.hexdigest()


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail("CS1_JSON_INVALID")
        result[key] = value
    return result


def _load_json(path: Path, *, maximum_bytes: int = 1024 * 1024) -> dict[str, Any]:
    try:
        content = path.read_bytes()
        if not content or len(content) > maximum_bytes:
            _fail("CS1_JSON_INVALID")
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ControlledStage1Error("CS1_JSON_INVALID")
            ),
        )
    except ControlledStage1Error:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError):
        _fail("CS1_JSON_INVALID")
    if type(value) is not dict:
        _fail("CS1_JSON_INVALID")
    return value


def _exclusive_json(path: Path, payload: dict[str, Any]) -> str:
    content = (
        json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("ascii")
    try:
        with path.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        _fail("CS1_STATE_WRITE_FAILED")
    return hashlib.sha256(content).hexdigest()


def _replace_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    content = (
        json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("ascii")
    try:
        with temporary.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    except OSError:
        _fail("CS1_STATE_FINALIZE_FAILED")


def _configure_frozen_runtime() -> tuple[object, tuple[str, ...]]:
    if sys.argv[1:]:
        _fail("CS1_ARGUMENTS_FORBIDDEN")
    try:
        verified = runtime_bundle_entry.verify_binding(LOCAL_BINDING)
        initial_paths = runtime_bundle_entry._assert_isolated_interpreter(verified)
    except Exception:
        _fail("CS1_RUNTIME_BINDING_INVALID")
    configured_paths = [
        str(RUNTIME_DIRECTORY),
        *initial_paths,
        str(verified.application_site_root),
    ]
    if len(configured_paths) != len(set(configured_paths)):
        _fail("CS1_RUNTIME_PATH_INVALID")
    sys.path[:] = configured_paths
    stable_paths = tuple(sys.path)
    try:
        runtime_bundle_entry._assert_distribution(
            import_name="numpy",
            distribution="numpy",
            version="2.3.5",
            expected_root=verified.bundle_root,
            require_module_version=True,
        )
        runtime_bundle_entry._assert_distribution(
            import_name="cv2",
            distribution="opencv-python-headless",
            version="4.14.0.94",
            expected_root=verified.bundle_root,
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
        _fail("CS1_RUNTIME_MODULE_INVALID")
    if tuple(sys.path) != stable_paths:
        _fail("CS1_RUNTIME_PATH_MUTATED")
    return verified, stable_paths


def _minimalize_environment(verified: object) -> None:
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    windir = os.environ.get("WINDIR", system_root)
    scratch = Path(verified.practical_root) / "scratch"
    try:
        scratch = scratch.resolve(strict=True)
    except OSError:
        _fail("CS1_RUNTIME_SCRATCH_INVALID")
    if not system_root or not windir or not scratch.is_dir():
        _fail("CS1_RUNTIME_ENVIRONMENT_INVALID")
    os.environ.clear()
    os.environ.update(
        {
            "SystemRoot": system_root,
            "WINDIR": windir,
            "TEMP": str(scratch),
            "TMP": str(scratch),
        }
    )


def _verify_bound_files() -> None:
    expected = {
        DECISION: EXPECTED_DECISION_SHA256,
        PRODUCT_DATA: EXPECTED_PRODUCT_DATA_SHA256,
        SHARED_LOCATOR: EXPECTED_SHARED_LOCATOR_SHA256,
        SIZE_LOCATOR: EXPECTED_SIZE_LOCATOR_SHA256,
        SOURCE_PREPARATION_RECEIPT: EXPECTED_SOURCE_PREPARATION_SHA256,
        SOURCE_USE_AUTHORITY: EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        REGISTRY_STAGE_BINDING: EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        READINESS_RECEIPT: EXPECTED_READINESS_SHA256,
        APPROVED_REGISTRY: EXPECTED_APPROVED_REGISTRY_SHA256,
        PROJECT_BASE: EXPECTED_PROJECT_BASE_SHA256,
        PROJECT_GENERATOR: EXPECTED_PROJECT_GENERATOR_SHA256,
        RUNTIME_CONFIG: EXPECTED_RUNTIME_CONFIG_SHA256,
        SLIDE06_TEMPLATE: EXPECTED_SLIDE06_TEMPLATE_SHA256,
        SLIDE06_ACTIVATION: EXPECTED_SLIDE06_ACTIVATION_SHA256,
        MARKETPLACE_APPROVAL: EXPECTED_MARKETPLACE_APPROVAL_SHA256,
        MARKETPLACE_APPLICATION: EXPECTED_MARKETPLACE_APPLICATION_SHA256,
        MOBILE_HERO_CORRECTION: EXPECTED_MOBILE_HERO_CORRECTION_SHA256,
    }
    if any(_sha256_file(path) != digest for path, digest in expected.items()):
        _fail("CS1_BOUND_INPUT_CHANGED")
    readiness = _load_json(READINESS_RECEIPT)
    stages = readiness.get("stages")
    if (
        readiness.get("schema") != "hmos.controlled-1-5-15-readiness.v13"
        or readiness.get("status") != "BLOCKED"
        or readiness.get("registry_ready_artwork_count") != 15
        or readiness.get("manual_visual_ready_artwork_count") != 1
        or readiness.get("ready_stage_count") != 0
        or readiness.get("required_stage_count") != 3
        or type(stages) is not list
        or len(stages) != 3
        or stages[0].get("stage") != "SOURCE_PREP_1"
        or stages[0].get("artwork_count") != 1
        or stages[0].get("output_count") != 16
        or stages[0].get("manual_visual_ready_count") != 1
        or stages[0].get("blockers")
        != ["POINT_OF_USE_REVERIFICATION_REQUIRED", "EXECUTION_AUTHORITY_ABSENT"]
    ):
        _fail("CS1_READINESS_BINDING_INVALID")


def _load_source_stage_index() -> tuple[Path, str]:
    payload = _load_json(SOURCE_STAGE_BINDING, maximum_bytes=4096)
    value = payload.get("source_stage_index")
    if (
        set(payload) != {"schema", "source_stage_index"}
        or payload.get("schema")
        != "hmos.generator.controlled-stage-1-source-stage-binding.v1"
        or type(value) is not str
        or not value
        or value != value.strip()
    ):
        _fail("CS1_SOURCE_STAGE_BINDING_INVALID")
    try:
        path = Path(value)
        resolved = path.resolve(strict=True)
        if not path.is_absolute() or resolved != path or not resolved.is_file():
            _fail("CS1_SOURCE_STAGE_BINDING_INVALID")
    except ControlledStage1Error:
        raise
    except (OSError, RuntimeError, ValueError):
        _fail("CS1_SOURCE_STAGE_BINDING_INVALID")
    digest = _sha256_file(resolved)
    if digest != EXPECTED_SOURCE_STAGE_SHA256:
        _fail("CS1_SOURCE_STAGE_CHANGED")
    return resolved, digest


def _load_and_reverify_shared_payload(
    source_stage_index: Path,
) -> tuple[object, dict[str, Any]]:
    try:
        data_authority = importlib.import_module("data_authority")
        runtime_config = importlib.import_module("runtime_config")
        shared_authority = importlib.import_module("shared_artwork_source_authority")
        shared_locator = importlib.import_module("shared_artwork_source_locator")
        source_routing_handoff = importlib.import_module("source_routing_handoff")
        batch_preflight = importlib.import_module("batch_source_stage_preflight")

        stage_plan = batch_preflight.prepare_batch_source_stage(source_stage_index)
        prepared = batch_preflight.prepared_routing_for_artwork(
            stage_plan,
            artwork_id=EXPECTED_ARTWORK_ID,
        )
        product = batch_preflight.validated_product_for_artwork(
            stage_plan,
            stage_index=source_stage_index,
            artwork_id=EXPECTED_ARTWORK_ID,
        )
        physical = data_authority.plan_physical_format(
            product,
            artwork_id=EXPECTED_ARTWORK_ID,
        )
        authority = shared_authority.plan_shared_artwork_identity(physical)
        selection = shared_locator.select_shared_artwork_source_locator(SHARED_LOCATOR)
        shared_plan = shared_locator.validate_shared_artwork_source_locator(
            selection,
            authority=authority,
            physical_format_plan=physical,
            repository_root=REPOSITORY_ROOT,
        )
        payload = shared_locator.read_verified_shared_artwork_source_bytes(
            shared_plan.handle,
            authority=authority,
            physical_format_plan=physical,
        )
        payload = shared_locator.validate_verified_shared_artwork_source_payload(
            payload,
            authority=authority,
            physical_format_plan=physical,
        )
        routing = {
            **source_routing_handoff.safe_source_routing_summary(
                prepared.source_handoff
            ),
            "status": EXPECTED_SOURCE_ROUTING_STATUS,
        }
        current_product = data_authority.validate_product_catalog(
            runtime_config.load_json_object(
                runtime_config.ConfigSelection(
                    name="product data",
                    path=PRODUCT_DATA,
                    source="controlled-stage-1",
                )
            )
        )["artworks"][EXPECTED_ARTWORK_ID]
        current_physical = data_authority.plan_physical_format(
            current_product,
            artwork_id=EXPECTED_ARTWORK_ID,
        )
    except ControlledStage1Error:
        raise
    except Exception:
        _fail("CS1_SOURCE_REVALIDATION_FAILED")
    required_routing = {
        "status": EXPECTED_SOURCE_ROUTING_STATUS,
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
    if (
        current_physical != physical
        or any(routing.get(key) != value for key, value in required_routing.items())
        or payload.source_sha256 != EXPECTED_SHARED_SHA256
        or payload.source_extent_px != (900, 1125)
        or payload.byte_count != len(payload.content)
        or hashlib.sha256(payload.content).hexdigest() != EXPECTED_SHARED_SHA256
        or payload.point_of_use_bytes_verified is not True
    ):
        _fail("CS1_SOURCE_REVALIDATION_FAILED")
    return payload, routing


def _ensure_project_overlay() -> None:
    expected = b'{"repository_root":"../../../.."}\n'
    if PROJECT_OVERLAY.exists():
        try:
            if PROJECT_OVERLAY.read_bytes() != expected:
                _fail("CS1_PROJECT_OVERLAY_INVALID")
        except OSError:
            _fail("CS1_PROJECT_OVERLAY_INVALID")
        return
    _exclusive_json(PROJECT_OVERLAY, {"repository_root": "../../../.."})


def _load_consumed_marker() -> dict[str, Any]:
    try:
        runtime_config = importlib.import_module("runtime_config")
        marker, _digest = runtime_config._read_controlled_stage_1_marker(MARKER_PATH)
    except Exception:
        _fail("CS1_CONSUMED_STATE_INVALID")
    return marker


def _prepare_or_resume_runtime(
    *,
    source_content: bytes,
    source_stage_index_sha256: str,
    runtime_binding_sha256: str,
) -> dict[str, Any]:
    if RUNTIME_ROOT.exists():
        if (
            OUTPUT_ROOT.exists()
            or RELEASE_ROOT.exists()
            or RECEIPT_PATH.exists()
            or not STAGED_SOURCE.is_file()
            or _sha256_file(STAGED_SOURCE) != EXPECTED_SHARED_SHA256
        ):
            _fail("CS1_AUTHORIZATION_ALREADY_CONSUMED")
        marker = _load_consumed_marker()
        _ensure_project_overlay()
        return marker
    try:
        INPUT_DIRECTORY.mkdir(parents=True, exist_ok=False)
        with STAGED_SOURCE.open("xb") as stream:
            stream.write(source_content)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        _fail("CS1_RUNTIME_PREPARATION_FAILED")
    if _sha256_file(STAGED_SOURCE) != EXPECTED_SHARED_SHA256:
        _fail("CS1_STAGED_SOURCE_CHANGED")
    _ensure_project_overlay()
    marker = {
        "schema": "hmos.generator.controlled-stage-1-authorization.v1",
        "status": "CONSUMED_BEFORE_RENDER",
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "artwork_id": EXPECTED_ARTWORK_ID,
        "mode": "preview",
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "shared_source_sha256": EXPECTED_SHARED_SHA256,
        "source_stage_index_sha256": source_stage_index_sha256,
        "product_data_sha256": EXPECTED_PRODUCT_DATA_SHA256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_base_sha256": EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": EXPECTED_PROJECT_GENERATOR_SHA256,
        "runtime_config_sha256": EXPECTED_RUNTIME_CONFIG_SHA256,
        "executor_sha256": _sha256_file(Path(__file__)),
        "slide06_template_sha256": EXPECTED_SLIDE06_TEMPLATE_SHA256,
        "slide06_activation_sha256": EXPECTED_SLIDE06_ACTIVATION_SHA256,
        "source_preparation_receipt_sha256": EXPECTED_SOURCE_PREPARATION_SHA256,
        "source_use_authority_sha256": EXPECTED_SOURCE_USE_AUTHORITY_SHA256,
        "registry_stage_binding_sha256": EXPECTED_REGISTRY_STAGE_BINDING_SHA256,
        "readiness_sha256": EXPECTED_READINESS_SHA256,
        "approved_registry_sha256": EXPECTED_APPROVED_REGISTRY_SHA256,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(MARKER_PATH, marker)
    return marker


def _validate_configuration(project_generator: object) -> None:
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(PROJECT_GENERATOR),
            "--project-overlay",
            str(PROJECT_OVERLAY),
            "--product-data",
            str(PRODUCT_DATA),
            "--runtime-root",
            str(RUNTIME_ROOT),
            "--validate-config-only",
        ]
        result = project_generator.runtime_config.run_cli_safely(
            project_generator.main
        )
    finally:
        sys.argv = saved
    if result != 0:
        _fail("CS1_CONFIGURATION_INVALID")


def _execute_stage(project_generator: object, *, source_stage_index: Path) -> None:
    runtime_config = project_generator.runtime_config
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(PROJECT_GENERATOR),
            *runtime_config.controlled_stage_1_arguments(source_stage_index),
        ]
        with runtime_config.authorized_controlled_stage_1(
            MARKER_PATH,
            source_stage_index=source_stage_index,
        ):
            result = runtime_config.run_cli_safely(project_generator.main)
    finally:
        sys.argv = saved
    if result != 0:
        _fail("CS1_RENDER_FAILED")


def _verify_outputs(
    *,
    runtime_binding_sha256: str,
    source_stage_index_sha256: str,
) -> dict[str, Any]:
    art_output = OUTPUT_ROOT / EXPECTED_ARTWORK_ID
    masters = art_output / "masters"
    if RELEASE_ROOT.exists() or not masters.is_dir():
        _fail("CS1_OUTPUT_SCOPE_INVALID")
    try:
        if sorted(path.name for path in OUTPUT_ROOT.iterdir()) != [EXPECTED_ARTWORK_ID]:
            _fail("CS1_OUTPUT_SCOPE_INVALID")
        if sorted(path.name for path in art_output.iterdir()) != ["masters"]:
            _fail("CS1_OUTPUT_SCOPE_INVALID")
        master_files = sorted(path for path in masters.iterdir() if path.is_file())
    except ControlledStage1Error:
        raise
    except OSError:
        _fail("CS1_OUTPUT_SCOPE_INVALID")
    if len(master_files) != 16 or any(path.suffix.lower() != ".png" for path in master_files):
        _fail("CS1_OUTPUT_COUNT_INVALID")
    try:
        image_module = importlib.import_module("PIL.Image")
    except Exception:
        _fail("CS1_OUTPUT_VALIDATION_FAILED")
    output_records: list[dict[str, Any]] = []
    for output_id in EXPECTED_OUTPUT_IDS:
        matching = [
            path for path in master_files if path.name.startswith(output_id + "_")
        ]
        if len(matching) != 1:
            _fail("CS1_OUTPUT_ID_INVALID")
        path = matching[0]
        try:
            with image_module.open(path) as image:
                image.load()
                if image.format != "PNG" or image.mode != "RGB" or image.size != (1200, 1600):
                    _fail("CS1_OUTPUT_IMAGE_INVALID")
            size = path.stat().st_size
        except ControlledStage1Error:
            raise
        except Exception:
            _fail("CS1_OUTPUT_IMAGE_INVALID")
        if size <= 0:
            _fail("CS1_OUTPUT_IMAGE_INVALID")
        output_records.append(
            {
                "output_id": output_id,
                "filename": path.name,
                "sha256": _sha256_file(path),
                "byte_count": size,
                "width_px": 1200,
                "height_px": 1600,
                "colour_mode": "RGB",
                "format": "PNG",
                "preview_watermark_present": True,
            }
        )
    receipt = {
        "schema": "hmos.generator.controlled-stage-1-receipt.v1",
        "status": ENTRY_STATUS,
        "stage": "SOURCE_PREP_1",
        "artwork_id": EXPECTED_ARTWORK_ID,
        "accepted_sizes_cm": [
            [28, 35],
            [35, 44],
            [44, 55],
            [55, 70],
            [80, 100],
            [100, 120],
        ],
        "selected_output_ids": list(EXPECTED_OUTPUT_IDS),
        "media_master_output_count": 16,
        "shared_output_count": 10,
        "exact_size_slide06_output_count": 6,
        "outputs": output_records,
        "source_stage_index_sha256": source_stage_index_sha256,
        "shared_source_sha256": EXPECTED_SHARED_SHA256,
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
    completed["status"] = "COMPLETED_CONTROLLED_STAGE_1"
    completed["completed_at"] = receipt["completed_at"]
    completed["receipt_sha256"] = _sha256_file(RECEIPT_PATH)
    _replace_json(MARKER_PATH, completed)


def _print_summary(receipt: dict[str, Any]) -> None:
    print(
        json.dumps(
            {
                "status": receipt["status"],
                "stage": receipt["stage"],
                "artwork_id": receipt["artwork_id"],
                "media_master_output_count": receipt["media_master_output_count"],
                "point_of_use_source_reverified": True,
                "source_pixels_decoded": True,
                "fast_workers_used": False,
                "wb_actions": 0,
                "release_actions": 0,
                "publication_actions": 0,
                "push_actions": 0,
            },
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )


def main() -> int:
    verified, stable_paths = _configure_frozen_runtime()
    _minimalize_environment(verified)
    _verify_bound_files()
    source_stage_index, source_stage_index_sha256 = _load_source_stage_index()
    payload, routing = _load_and_reverify_shared_payload(source_stage_index)
    if tuple(sys.path) != stable_paths:
        _fail("CS1_RUNTIME_PATH_MUTATED")
    try:
        project_generator = importlib.import_module("project_generator")
        project_origin = Path(project_generator.__file__).resolve(strict=True)
    except Exception:
        _fail("CS1_GENERATOR_IMPORT_FAILED")
    if project_origin != PROJECT_GENERATOR:
        _fail("CS1_GENERATOR_ORIGIN_INVALID")
    if OUTPUT_ROOT.exists():
        if RELEASE_ROOT.exists() or RECEIPT_PATH.exists():
            _fail("CS1_AUTHORIZATION_ALREADY_CONSUMED")
        marker = _load_consumed_marker()
        receipt = _verify_outputs(
            runtime_binding_sha256=verified.binding_sha256,
            source_stage_index_sha256=source_stage_index_sha256,
        )
        _finalize_marker(marker, receipt)
        _print_summary(receipt)
        return 0
    marker = _prepare_or_resume_runtime(
        source_content=payload.content,
        source_stage_index_sha256=source_stage_index_sha256,
        runtime_binding_sha256=verified.binding_sha256,
    )
    _validate_configuration(project_generator)
    _execute_stage(project_generator, source_stage_index=source_stage_index)
    receipt = _verify_outputs(
        runtime_binding_sha256=verified.binding_sha256,
        source_stage_index_sha256=source_stage_index_sha256,
    )
    _finalize_marker(marker, receipt)
    _print_summary(receipt)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ControlledStage1Error as error:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(2)
    except Exception:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "code": "CS1_UNEXPECTED_FAILURE"},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(3)
