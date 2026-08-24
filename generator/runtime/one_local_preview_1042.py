"""Consume the exact one-run Artwork-1042 / 28x35 local Preview authority."""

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


ENTRY_STATUS = "ONE_LOCAL_PREVIEW_1042_28X35_R7_COMPLETE"
BLOCKED_STATUS = "ONE_LOCAL_PREVIEW_BLOCKED"
EXPECTED_SHARED_SHA256 = (
    "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637"
)
EXPECTED_SOURCE_STAGE_SHA256 = (
    "c8a6a2eecdb0383d055bb5c13d27f3ba6f927e5f399bbd27b47eb0163b982f09"
)
EXPECTED_PRODUCT_DATA_SHA256 = (
    "fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705"
)
EXPECTED_SHARED_LOCATOR_SHA256 = (
    "0fd226af3323e0fd335074228eb7439acc10ac4c185750c99653e014cf6b5f26"
)
EXPECTED_SIZE_LOCATOR_SHA256 = (
    "7e3a46b6f1f1e49ad4a0a47adabe1c63d8d4478f12fa8ebac6b423ff4e91a836"
)
EXPECTED_SOURCE_PREPARATION_SHA256 = (
    "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"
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
EXPECTED_APPROVED_REGISTRY_SHA256 = (
    "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"
)
EXPECTED_PRODUCT_ARTWORK_IDS = frozenset(
    {
        "396",
        "510",
        "512",
        "518",
        "525",
        "598",
        "966",
        "1042",
        "1043",
        "1047",
        "1048",
        "1050",
        "1101",
        "1136",
        "2008",
    }
)
EXPECTED_SOURCE_ROUTING_STATUS = (
    "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"
)
LOCAL_BINDING = RUNTIME_DIRECTORY / "runtime_bundle.local.json"
SHARED_LOCATOR = RUNTIME_DIRECTORY / "shared_artwork_source_locator.local.json"
SIZE_LOCATOR = RUNTIME_DIRECTORY / "source_geometry_locator.local.json"
PRODUCT_DATA = RUNTIME_DIRECTORY / "product_data.local.json"
SOURCE_STAGE_BINDING = (
    RUNTIME_DIRECTORY / "one_local_preview_source_stage.local.json"
)
RUNTIME_ROOT = (
    RUNTIME_DIRECTORY / ".runtime" / "one-local-preview-1042-28x35-r7"
)
INPUT_DIRECTORY = RUNTIME_ROOT / "input"
STAGED_SOURCE = INPUT_DIRECTORY / "1042.png"
PROJECT_OVERLAY = RUNTIME_ROOT / "project.local.json"
OUTPUT_ROOT = RUNTIME_ROOT / "project_output_preview"
RELEASE_ROOT = RUNTIME_ROOT / "project_output_release"
MARKER_PATH = RUNTIME_ROOT / "authorization_state.json"
RECEIPT_PATH = RUNTIME_ROOT / "ONE_LOCAL_PREVIEW_RECEIPT.json"
PROJECT_BASE = RUNTIME_DIRECTORY / "project.base.json"
PROJECT_GENERATOR = (
    REPOSITORY_ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "preview_7_historical_bindings"
    / "RECONSTRUCTED_BYTE_IDENTICAL_project_generator_36433c77ec70.py"
)
SLIDE06_TEMPLATE = (
    RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
SLIDE06_ACTIVATION = (
    REPOSITORY_ROOT / "pipeline" / "artwork_1042_size_slide_activation_v1.json"
)
SOURCE_PREPARATION_RECEIPT = (
    REPOSITORY_ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v2.json"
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
APPROVED_REGISTRY = (
    REPOSITORY_ROOT
    / "outputs"
    / "019fe660-1c60-7011-b0c0-76c840d95014"
    / "registry_create_remaining_14"
    / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx"
)
EXPECTED_PROJECT_BASE_SHA256 = (
    "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b"
)
EXPECTED_PROJECT_GENERATOR_SHA256 = (
    "36433c77ec70d87f1a23aaed0c1e0ccb3b7966af37dc978a0fe009f8cfd822a8"
)
HISTORICAL_MARKETPLACE_PROJECT_SHA256 = (
    "3349046557caf151a17add187a1a14a18d742f79699aa53fa1e9320a67570cc2"
)
HISTORICAL_MARKETPLACE_GENERATOR_SHA256 = (
    "067eabb766b5d47951cbb730394803275c2aaa0bcaad580a3298a89f433e7e03"
)
HISTORICAL_ACTIVATION_PROJECT_SHA256 = (
    "4eaaffabff25aaa6dd7c60cfb27f50b6d5d45bc86dc660c018b280c7f8bba1ab"
)
HISTORICAL_ACTIVATION_GENERATOR_SHA256 = (
    "af449db8cfba95d0c17853ce3906bb99a556a1c900582225c3f29e20a08af4d2"
)
HISTORICAL_ACTIVATION_LOCK_SHA256 = (
    "0e93ea6b4ec78fb724d4ba21c04e86d372ab88eb3724d0ff15b5d54b0567068c"
)
EXPECTED_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
EXPECTED_DECISION_SHA256 = (
    "107facc8c0fb5e9febcd2abe4299452fc389f1d0f018f710268c253a5384767f"
)


class OneLocalPreviewError(RuntimeError):
    """Fixed, value-free error for the exact one-run entry."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> "None":
    raise OneLocalPreviewError(code)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    return digest.hexdigest()
                digest.update(chunk)
    except OSError:
        _fail("OLP_FILE_HASH_FAILED")


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
        result[key] = value
    return result


def _load_source_stage_index() -> tuple[Path, str]:
    try:
        content = SOURCE_STAGE_BINDING.read_bytes()
        if not content or len(content) > 4096:
            _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                OneLocalPreviewError("OLP_SOURCE_STAGE_BINDING_INVALID")
            ),
        )
        if (
            type(payload) is not dict
            or set(payload) != {"schema", "source_stage_index"}
            or payload.get("schema")
            != "hmos.generator.one-local-preview-source-stage-binding.v1"
            or type(payload.get("source_stage_index")) is not str
            or not payload["source_stage_index"]
            or payload["source_stage_index"]
            != payload["source_stage_index"].strip()
        ):
            _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
        source_stage_index = Path(payload["source_stage_index"])
        if not source_stage_index.is_absolute():
            _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
        resolved = source_stage_index.resolve(strict=True)
        if resolved != source_stage_index or not resolved.is_file():
            _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
    except OneLocalPreviewError:
        raise
    except (OSError, RuntimeError, UnicodeError, ValueError, RecursionError):
        _fail("OLP_SOURCE_STAGE_BINDING_INVALID")
    digest = _sha256_file(resolved)
    if digest != EXPECTED_SOURCE_STAGE_SHA256:
        _fail("OLP_SOURCE_STAGE_BINDING_CHANGED")
    return resolved, digest


def _exclusive_json(path: Path, payload: dict[str, Any]) -> str:
    content = (
        json.dumps(
            payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("ascii")
    try:
        with path.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        _fail("OLP_STATE_WRITE_FAILED")
    return hashlib.sha256(content).hexdigest()


def _replace_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_name(path.name + ".tmp")
    content = (
        json.dumps(
            payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("ascii")
    try:
        with temporary.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    except OSError:
        _fail("OLP_STATE_FINALIZE_FAILED")


def _configure_frozen_runtime() -> tuple[object, tuple[str, ...]]:
    if sys.argv[1:]:
        _fail("OLP_ARGUMENTS_FORBIDDEN")
    try:
        verified = runtime_bundle_entry.verify_binding(LOCAL_BINDING)
        initial_paths = runtime_bundle_entry._assert_isolated_interpreter(verified)
    except Exception:
        _fail("OLP_RUNTIME_BINDING_INVALID")
    configured_paths = [
        str(RUNTIME_DIRECTORY),
        *initial_paths,
        str(verified.application_site_root),
    ]
    if len(configured_paths) != len(set(configured_paths)):
        _fail("OLP_RUNTIME_PATH_INVALID")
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
                require_module_version=package.distribution
                in {"Pillow", "openpyxl"},
            )
    except Exception:
        _fail("OLP_RUNTIME_MODULE_INVALID")
    if tuple(sys.path) != stable_paths:
        _fail("OLP_RUNTIME_PATH_MUTATED")
    return verified, stable_paths


def _minimalize_environment(verified: object) -> None:
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    windir = os.environ.get("WINDIR", system_root)
    scratch = Path(verified.practical_root) / "scratch"
    try:
        scratch = scratch.resolve(strict=True)
    except OSError:
        _fail("OLP_RUNTIME_SCRATCH_INVALID")
    if not system_root or not windir or not scratch.is_dir():
        _fail("OLP_RUNTIME_ENVIRONMENT_INVALID")
    os.environ.clear()
    os.environ.update(
        {
            "SystemRoot": system_root,
            "WINDIR": windir,
            "TEMP": str(scratch),
            "TMP": str(scratch),
        }
    )


def _load_and_reverify_shared_payload() -> tuple[object, dict[str, Any]]:
    if (
        _sha256_file(PRODUCT_DATA) != EXPECTED_PRODUCT_DATA_SHA256
        or _sha256_file(SHARED_LOCATOR) != EXPECTED_SHARED_LOCATOR_SHA256
        or _sha256_file(SIZE_LOCATOR) != EXPECTED_SIZE_LOCATOR_SHA256
        or _sha256_file(SOURCE_PREPARATION_RECEIPT)
        != EXPECTED_SOURCE_PREPARATION_SHA256
    ):
        _fail("OLP_CURRENT_R2_BINDING_CHANGED")
    try:
        data_authority = importlib.import_module("data_authority")
        runtime_config = importlib.import_module("runtime_config")
        shared_authority = importlib.import_module(
            "shared_artwork_source_authority"
        )
        shared_locator = importlib.import_module("shared_artwork_source_locator")
        source_routing_handoff = importlib.import_module(
            "source_routing_handoff"
        )
        routing_preflight = importlib.import_module("source_routing_preflight")

        product_selection = runtime_config.ConfigSelection(
            name="product data",
            path=PRODUCT_DATA,
            source="one-local-preview",
        )
        catalog = data_authority.validate_product_catalog(
            runtime_config.load_json_object(product_selection)
        )
        artworks = catalog.get("artworks")
        if (
            type(artworks) is not dict
            or set(artworks) != EXPECTED_PRODUCT_ARTWORK_IDS
        ):
            _fail("OLP_PRODUCT_DATA_INVALID")
        product = artworks["1042"]
        if type(product) is not dict:
            _fail("OLP_PRODUCT_DATA_INVALID")
        physical = data_authority.plan_physical_format(
            product,
            artwork_id="1042",
        )
        authority = shared_authority.plan_shared_artwork_identity(physical)
        selection = shared_locator.select_shared_artwork_source_locator(
            SHARED_LOCATOR
        )
        plan = shared_locator.validate_shared_artwork_source_locator(
            selection,
            authority=authority,
            physical_format_plan=physical,
            repository_root=REPOSITORY_ROOT,
        )
        payload = shared_locator.read_verified_shared_artwork_source_bytes(
            plan.handle,
            authority=authority,
            physical_format_plan=physical,
        )
        payload = shared_locator.validate_verified_shared_artwork_source_payload(
            payload,
            authority=authority,
            physical_format_plan=physical,
        )
        project = runtime_config.load_json_object(
            runtime_config.ConfigSelection(
                name="project",
                path=PROJECT_BASE,
                source="tracked-base",
            )
        )
        prepared = routing_preflight.prepare_source_routing_for_product(
            artwork_id="1042",
            product=product,
            project=project,
            shared_source_locator=SHARED_LOCATOR,
            size_source_locator=SIZE_LOCATOR,
        )
        routing = {
            **source_routing_handoff.safe_source_routing_summary(
                prepared.source_handoff
            ),
            "status": EXPECTED_SOURCE_ROUTING_STATUS,
        }
    except OneLocalPreviewError:
        raise
    except Exception:
        _fail("OLP_SOURCE_REVALIDATION_FAILED")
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
    if any(routing.get(key) != value for key, value in required_routing.items()):
        _fail("OLP_SOURCE_ROUTING_INVALID")
    if (
        payload.source_sha256 != EXPECTED_SHARED_SHA256
        or payload.source_extent_px != (900, 1125)
        or payload.byte_count != len(payload.content)
        or hashlib.sha256(payload.content).hexdigest() != EXPECTED_SHARED_SHA256
        or payload.point_of_use_bytes_verified is not True
    ):
        _fail("OLP_SHARED_SOURCE_INVALID")
    return payload, routing


def _verify_active_corrected_slide06() -> str:
    expected = {
        PROJECT_BASE: EXPECTED_PROJECT_BASE_SHA256,
        PROJECT_GENERATOR: EXPECTED_PROJECT_GENERATOR_SHA256,
        SLIDE06_TEMPLATE: EXPECTED_SLIDE06_TEMPLATE_SHA256,
    }
    for path, digest in expected.items():
        try:
            resolved = path.resolve(strict=True)
            if resolved != path or not resolved.is_file():
                _fail("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
        except OneLocalPreviewError:
            raise
        except (OSError, RuntimeError, ValueError):
            _fail("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
        if _sha256_file(resolved) != digest:
            _fail("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
    try:
        content = SLIDE06_ACTIVATION.read_bytes()
        record = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                OneLocalPreviewError("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
            ),
        )
        bindings = record.get("active_bindings")
        execution = bindings.get("execution_lock")
        template = bindings.get("template")
        scope = record.get("scope")
        if (
            type(record) is not dict
            or record.get("schema")
            != "hmos.artwork-1042-size-slide-activation.v1"
            or record.get("status") != "ACTIVE_NO_RENDER_VERIFIED"
            or record.get("artwork_id") != "1042"
            or record.get("slide_id") != "06"
            or type(bindings) is not dict
            or bindings.get("project_base", {}).get("sha256")
            != HISTORICAL_ACTIVATION_PROJECT_SHA256
            or bindings.get("project_generator", {}).get("sha256")
            != HISTORICAL_ACTIVATION_GENERATOR_SHA256
            or type(execution) is not dict
            or execution.get("path") != "generator/runtime/runtime_config.py"
            or execution.get("sha256")
            != HISTORICAL_ACTIVATION_LOCK_SHA256
            or type(template) is not dict
            or template.get("sha256") != EXPECTED_SLIDE06_TEMPLATE_SHA256
            or type(scope) is not dict
            or scope.get("preview_executed") is not False
            or scope.get("render_executed") is not False
            or scope.get("fast_workers_executed") is not False
            or scope.get("wb_action_executed") is not False
            or scope.get("release_executed") is not False
            or scope.get("push_executed") is not False
        ):
            _fail("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
    except OneLocalPreviewError:
        raise
    except (OSError, RuntimeError, UnicodeError, ValueError, RecursionError):
        _fail("OLP_CORRECTED_SLIDE06_BINDING_INVALID")
    return hashlib.sha256(content).hexdigest()


def _verify_marketplace_copy_inputs() -> None:
    expected = {
        MARKETPLACE_APPROVAL: EXPECTED_MARKETPLACE_APPROVAL_SHA256,
        MARKETPLACE_APPLICATION: EXPECTED_MARKETPLACE_APPLICATION_SHA256,
        MOBILE_HERO_CORRECTION: EXPECTED_MOBILE_HERO_CORRECTION_SHA256,
        APPROVED_REGISTRY: EXPECTED_APPROVED_REGISTRY_SHA256,
    }
    if any(_sha256_file(path) != digest for path, digest in expected.items()):
        _fail("OLP_MARKETPLACE_COPY_BINDING_CHANGED")
    try:
        application = json.loads(
            MARKETPLACE_APPLICATION.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                OneLocalPreviewError("OLP_MARKETPLACE_COPY_BINDING_INVALID")
            ),
        )
        correction = json.loads(
            MOBILE_HERO_CORRECTION.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                OneLocalPreviewError("OLP_MARKETPLACE_COPY_BINDING_INVALID")
            ),
        )
        active = application.get("active_components")
        authority = application.get("authority")
        applied = application.get("applied_copy")
        scope = application.get("scope")
        correction_authority = correction.get("authority")
        correction_active = correction.get("active_components")
        correction_layout = correction.get("correction")
        correction_scope = correction.get("scope")
        if (
            type(application) is not dict
            or application.get("schema")
            != "hmos.artwork-1042-marketplace-copy-application.v1"
            or application.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or application.get("artwork_id") != "1042"
            or application.get("selected_size") != "28×35"
            or type(active) is not dict
            or active.get("project", {}).get("sha256")
            != HISTORICAL_MARKETPLACE_PROJECT_SHA256
            or active.get("generator", {}).get("sha256")
            != HISTORICAL_MARKETPLACE_GENERATOR_SHA256
            or type(authority) is not dict
            or authority.get("approval", {}).get("sha256")
            != EXPECTED_MARKETPLACE_APPROVAL_SHA256
            or authority.get("approved_registry", {}).get("sha256")
            != EXPECTED_APPROVED_REGISTRY_SHA256
            or type(applied) is not dict
            or applied.get("hero_subtitle") != "Городская улица"
            or applied.get("slide06_status")
            != "Артикул продавца: КИ1042(28х35)"
            or applied.get("gift_title") != "Подарок"
            or applied.get("wb_article") is not None
            or applied.get("wb_article_invented") is not False
            or type(scope) is not dict
            or scope.get("preview_executed") is not False
            or scope.get("render_executed") is not False
            or scope.get("fast_workers_executed") is not False
            or scope.get("wb_action_executed") is not False
            or scope.get("release_executed") is not False
            or scope.get("publication_executed") is not False
            or scope.get("push_executed") is not False
            or type(correction) is not dict
            or correction.get("schema")
            != "hmos.artwork-1042-mobile-hero-correction-application.v1"
            or correction.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or correction.get("artwork_id") != "1042"
            or correction.get("selected_size") != "28×35"
            or type(correction_authority) is not dict
            or correction_authority.get("decision", {}).get("sha256")
            != EXPECTED_DECISION_SHA256
            or correction_authority.get("marketplace_copy_application", {}).get(
                "sha256"
            )
            != EXPECTED_MARKETPLACE_APPLICATION_SHA256
            or type(correction_active) is not dict
            or correction_active.get("project", {}).get("sha256")
            != EXPECTED_PROJECT_BASE_SHA256
            or correction_active.get("generator", {}).get("sha256")
            != EXPECTED_PROJECT_GENERATOR_SHA256
            or type(correction_layout) is not dict
            or correction_layout.get("slide_id") != "01"
            or correction_layout.get("desktop_changed") is not False
            or correction_layout.get("mobile_widths") != [320, 375, 430]
            or correction_layout.get("layout")
            != "2x2_ABOVE_PREVIEW_WATERMARK"
            or correction_layout.get("minimum_reference_watermark_clearance_px")
            != 6
            or correction_layout.get("feature_labels_unchanged") is not True
            or correction_layout.get("source_crop_changed") is not False
            or correction_layout.get("other_slides_changed") is not False
            or type(correction_scope) is not dict
            or set(correction_scope)
            != {
                "source_pixels_read",
                "decode_executed",
                "preview_executed",
                "render_executed",
                "fast_workers_executed",
                "wb_action_executed",
                "release_executed",
                "publication_executed",
                "push_executed",
            }
            or any(value is not False for value in correction_scope.values())
        ):
            _fail("OLP_MARKETPLACE_COPY_BINDING_INVALID")
    except OneLocalPreviewError:
        raise
    except (OSError, RuntimeError, UnicodeError, ValueError, RecursionError):
        _fail("OLP_MARKETPLACE_COPY_BINDING_INVALID")


def _ensure_project_overlay() -> None:
    expected = b'{"repository_root":"../../../.."}\n'
    if PROJECT_OVERLAY.exists():
        try:
            if PROJECT_OVERLAY.read_bytes() != expected:
                _fail("OLP_PROJECT_OVERLAY_INVALID")
        except OSError:
            _fail("OLP_PROJECT_OVERLAY_INVALID")
        return
    _exclusive_json(PROJECT_OVERLAY, {"repository_root": "../../../.."})


def _load_consumed_marker() -> dict[str, Any]:
    try:
        runtime_config = importlib.import_module("runtime_config")
        marker, _digest = runtime_config._read_one_local_preview_marker(
            MARKER_PATH
        )
    except Exception:
        _fail("OLP_CONSUMED_STATE_INVALID")
    return marker


def _prepare_or_resume_one_shot_runtime(
    *,
    source_content: bytes,
    runtime_binding_sha256: str,
    source_stage_index_sha256: str,
    slide06_activation_sha256: str,
    routing: dict[str, Any],
) -> dict[str, Any]:
    if RUNTIME_ROOT.exists():
        if (
            OUTPUT_ROOT.exists()
            or RELEASE_ROOT.exists()
            or RECEIPT_PATH.exists()
            or not STAGED_SOURCE.is_file()
            or _sha256_file(STAGED_SOURCE) != EXPECTED_SHARED_SHA256
        ):
            _fail("OLP_AUTHORIZATION_ALREADY_CONSUMED")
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
        _fail("OLP_RUNTIME_PREPARATION_FAILED")
    if _sha256_file(STAGED_SOURCE) != EXPECTED_SHARED_SHA256:
        _fail("OLP_STAGED_SOURCE_CHANGED")
    _ensure_project_overlay()
    marker = {
        "schema": "hmos.generator.one-local-preview-authorization.v7",
        "status": "CONSUMED_BEFORE_RENDER",
        "attempt": 7,
        "decision_sha256": EXPECTED_DECISION_SHA256,
        "artwork_id": "1042",
        "size_cm": [28, 35],
        "mode": "preview",
        "selected_output_ids": [
            "01",
            "02",
            "03",
            "04",
            "05",
            "06-28x35",
            "07",
            "08",
            "09",
            "10",
            "11",
        ],
        "shared_source_sha256": EXPECTED_SHARED_SHA256,
        "source_routing_status": routing["status"],
        "source_stage_index_sha256": source_stage_index_sha256,
        "product_data_sha256": EXPECTED_PRODUCT_DATA_SHA256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_base_sha256": EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": EXPECTED_PROJECT_GENERATOR_SHA256,
        "slide06_template_sha256": EXPECTED_SLIDE06_TEMPLATE_SHA256,
        "slide06_activation_sha256": slide06_activation_sha256,
        "source_preparation_receipt_sha256": EXPECTED_SOURCE_PREPARATION_SHA256,
        "marketplace_copy_approval_sha256": EXPECTED_MARKETPLACE_APPROVAL_SHA256,
        "marketplace_copy_application_sha256": EXPECTED_MARKETPLACE_APPLICATION_SHA256,
        "mobile_hero_correction_application_sha256": EXPECTED_MOBILE_HERO_CORRECTION_SHA256,
        "approved_registry_sha256": EXPECTED_APPROVED_REGISTRY_SHA256,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _exclusive_json(MARKER_PATH, marker)
    return marker


def _validate_configuration(project_generator: object) -> None:
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(RUNTIME_DIRECTORY / "project_generator.py"),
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
        _fail("OLP_CONFIGURATION_INVALID")


def _execute_preview(
    project_generator: object,
    *,
    source_stage_index: Path,
) -> None:
    runtime_config = project_generator.runtime_config
    saved = sys.argv[:]
    try:
        sys.argv = [
            str(RUNTIME_DIRECTORY / "project_generator.py"),
            *runtime_config.one_local_preview_arguments(source_stage_index),
        ]
        with runtime_config.authorized_one_local_preview(
            MARKER_PATH,
            source_stage_index=source_stage_index,
        ):
            result = runtime_config.run_cli_safely(project_generator.main)
    finally:
        sys.argv = saved
    if result != 0:
        _fail("OLP_RENDER_FAILED")


def _verify_outputs(
    runtime_binding_sha256: str,
    *,
    source_stage_index_sha256: str,
    slide06_activation_sha256: str,
) -> dict[str, Any]:
    art_output = OUTPUT_ROOT / "1042"
    masters = art_output / "masters"
    expected_ids = (
        "01",
        "02",
        "03",
        "04",
        "05",
        "06-28x35",
        "07",
        "08",
        "09",
        "10",
        "11",
    )
    if RELEASE_ROOT.exists() or not art_output.is_dir() or not masters.is_dir():
        _fail("OLP_OUTPUT_SCOPE_INVALID")
    try:
        all_desktop_jpegs = sorted(
            path for path in art_output.glob("*.jpg") if path.is_file()
        )
        desktop = [
            path
            for path in all_desktop_jpegs
            if any(path.name.startswith(output_id + "_") for output_id in expected_ids)
        ]
        master_files = sorted(
            path for path in masters.glob("*.png") if path.is_file()
        )
    except OSError:
        _fail("OLP_OUTPUT_VALIDATION_FAILED")
    if len(desktop) != 11 or len(master_files) != 11:
        _fail("OLP_OUTPUT_COUNT_INVALID")
    if [path.name for path in all_desktop_jpegs if path not in desktop] != [
        "00_CONTACT_SHEET.jpg"
    ]:
        _fail("OLP_OUTPUT_SCOPE_INVALID")
    for output_id in expected_ids:
        if (
            len([path for path in desktop if path.name.startswith(output_id + "_")])
            != 1
            or len(
                [
                    path
                    for path in master_files
                    if path.name.startswith(output_id + "_")
                ]
            )
            != 1
        ):
            _fail("OLP_OUTPUT_ID_INVALID")
    mobile_counts: dict[str, int] = {}
    for width in (320, 375, 430):
        directory = art_output / "mobile" / f"{width}px"
        try:
            count = len([path for path in directory.glob("*.jpg") if path.is_file()])
        except OSError:
            _fail("OLP_OUTPUT_VALIDATION_FAILED")
        if count != 11:
            _fail("OLP_MOBILE_OUTPUT_COUNT_INVALID")
        mobile_counts[str(width)] = count
    receipt = {
        "schema": "hmos.generator.one-local-preview-receipt.v5",
        "status": ENTRY_STATUS,
        "artwork_id": "1042",
        "size_cm": [28, 35],
        "mode": "preview",
        "selected_output_ids": list(expected_ids),
        "shared_source_sha256": EXPECTED_SHARED_SHA256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "source_stage_index_sha256": source_stage_index_sha256,
        "product_data_sha256": EXPECTED_PRODUCT_DATA_SHA256,
        "source_stage_process_connected": True,
        "point_of_use_payload_decoded": True,
        "project_base_sha256": EXPECTED_PROJECT_BASE_SHA256,
        "project_generator_sha256": EXPECTED_PROJECT_GENERATOR_SHA256,
        "slide06_template_sha256": EXPECTED_SLIDE06_TEMPLATE_SHA256,
        "slide06_activation_sha256": slide06_activation_sha256,
        "source_preparation_receipt_sha256": EXPECTED_SOURCE_PREPARATION_SHA256,
        "marketplace_copy_approval_sha256": EXPECTED_MARKETPLACE_APPROVAL_SHA256,
        "marketplace_copy_application_sha256": EXPECTED_MARKETPLACE_APPLICATION_SHA256,
        "mobile_hero_correction_application_sha256": EXPECTED_MOBILE_HERO_CORRECTION_SHA256,
        "approved_registry_sha256": EXPECTED_APPROVED_REGISTRY_SHA256,
        "fast_workers_used": False,
        "desktop_output_count": 11,
        "master_output_count": 11,
        "mobile_output_counts": mobile_counts,
        "preview_watermark_required": True,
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
    completed["status"] = "COMPLETED_ONE_LOCAL_PREVIEW"
    completed["completed_at"] = receipt["completed_at"]
    completed["receipt_sha256"] = _sha256_file(RECEIPT_PATH)
    _replace_json(MARKER_PATH, completed)


def main() -> int:
    verified, stable_paths = _configure_frozen_runtime()
    _minimalize_environment(verified)
    slide06_activation_sha256 = _verify_active_corrected_slide06()
    _verify_marketplace_copy_inputs()
    source_stage_index, source_stage_index_sha256 = _load_source_stage_index()
    payload, routing = _load_and_reverify_shared_payload()
    if tuple(sys.path) != stable_paths:
        _fail("OLP_RUNTIME_PATH_MUTATED")
    try:
        project_generator = importlib.import_module("project_generator")
        project_origin = Path(project_generator.__file__).resolve(strict=True)
    except Exception:
        _fail("OLP_GENERATOR_IMPORT_FAILED")
    if project_origin != RUNTIME_DIRECTORY / "project_generator.py":
        _fail("OLP_GENERATOR_ORIGIN_INVALID")
    if OUTPUT_ROOT.exists():
        if RELEASE_ROOT.exists() or RECEIPT_PATH.exists():
            _fail("OLP_AUTHORIZATION_ALREADY_CONSUMED")
        marker = _load_consumed_marker()
        receipt = _verify_outputs(
            verified.binding_sha256,
            source_stage_index_sha256=source_stage_index_sha256,
            slide06_activation_sha256=slide06_activation_sha256,
        )
        _finalize_marker(marker, receipt)
        _print_receipt_summary(receipt)
        return 0
    marker = _prepare_or_resume_one_shot_runtime(
        source_content=payload.content,
        runtime_binding_sha256=verified.binding_sha256,
        source_stage_index_sha256=source_stage_index_sha256,
        slide06_activation_sha256=slide06_activation_sha256,
        routing=routing,
    )
    _validate_configuration(project_generator)
    _execute_preview(
        project_generator,
        source_stage_index=source_stage_index,
    )
    receipt = _verify_outputs(
        verified.binding_sha256,
        source_stage_index_sha256=source_stage_index_sha256,
        slide06_activation_sha256=slide06_activation_sha256,
    )
    _finalize_marker(marker, receipt)
    _print_receipt_summary(receipt)
    return 0


def _print_receipt_summary(receipt: dict[str, Any]) -> None:
    print(
        json.dumps(
            {
                "status": receipt["status"],
                "artwork_id": receipt["artwork_id"],
                "size_cm": receipt["size_cm"],
                "desktop_output_count": receipt["desktop_output_count"],
                "master_output_count": receipt["master_output_count"],
                "mobile_output_counts": receipt["mobile_output_counts"],
                "source_stage_process_connected": True,
                "point_of_use_payload_decoded": True,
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


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OneLocalPreviewError as error:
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
                {"status": BLOCKED_STATUS, "code": "OLP_UNEXPECTED_FAILURE"},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        raise SystemExit(3)
