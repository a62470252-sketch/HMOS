"""Consume one exact source-independent six-size slide-06 visual authority."""

from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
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


ENTRY_STATUS = "SIX_SIZE_SLIDE06_VISUAL_CHECK_1042_COMPLETE"
BLOCKED_STATUS = "SIX_SIZE_SLIDE06_VISUAL_CHECK_1042_BLOCKED"
EXPECTED_ARTWORK_ID = "1042"
EXPECTED_VARIANTS = (
    ("06-28x35", "28×35", "КИ1042(28х35)"),
    ("06-35x44", "35×44", "КИ1042(35х44)"),
    ("06-44x55", "44×55", "КИ1042(44х55)"),
    ("06-55x70", "55×70", "КИ1042(55х70)"),
    ("06-80x100", "80×100", "КИ1042(80х100)"),
    ("06-100x120", "100×120", "КИ1042(100х120)"),
)

LOCAL_BINDING = RUNTIME_DIRECTORY / "runtime_bundle.local.json"
PROJECT_BASE = RUNTIME_DIRECTORY / "project.base.json"
PRODUCT_DATA = RUNTIME_DIRECTORY / "product_data.local.json"
PROJECT_GENERATOR = RUNTIME_DIRECTORY / "project_generator.py"
RUNTIME_CONFIG = RUNTIME_DIRECTORY / "runtime_config.py"
TEMPLATE = (
    RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
MARKETPLACE_APPROVAL = (
    REPOSITORY_ROOT / "pipeline" / "artwork_1042_marketplace_copy_approval_v1.json"
)
SIZE_ARTICLE_APPROVAL = (
    REPOSITORY_ROOT
    / "pipeline"
    / "artwork_1042_five_size_slide_seller_articles_approval_v1.json"
)
APPROVED_REGISTRY = (
    REPOSITORY_ROOT
    / "HOLSTORY_AI_KNOWLEDGE"
    / "08_PRODUCT_DATA"
    / "Approved"
    / "HMOS_Product_Master_Registry_v1.1.xlsx"
)
DECISION = (
    REPOSITORY_ROOT
    / "decisions"
    / "2026-08-23-artwork-1042-six-size-slide-06-visual-check.md"
)

RUNTIME_ROOT = (
    RUNTIME_DIRECTORY
    / ".runtime"
    / "artwork-1042-six-size-slide06-preview-v2"
)
OUTPUT_DIRECTORY = RUNTIME_ROOT / "masters"
MARKER_PATH = RUNTIME_ROOT / "authorization_state.json"
RECEIPT_PATH = RUNTIME_ROOT / "SIX_SIZE_SLIDE06_VISUAL_CHECK_RECEIPT.json"

EXPECTED_HASHES = {
    DECISION: "f612a85c1dd4d196c164a84c7b18aa2961760a0b39bb880077a8e15d099e367b",
    PROJECT_BASE: "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b",
    PRODUCT_DATA: "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
    PROJECT_GENERATOR: "b9b1b4d8f31f531e6af74378f32b8dc786132cf5316d2989b6f47bf4f0aa91f0",
    RUNTIME_CONFIG: "2ee7a780caab18d0862dcb9df649e1e896d60b5284b0203ffd0223d90a96cd66",
    TEMPLATE: "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf",
    MARKETPLACE_APPROVAL: "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d",
    SIZE_ARTICLE_APPROVAL: "3c56ce1af462a24ce4547903a17b7473e864b72635013459d08400ec0bb5884e",
    APPROVED_REGISTRY: "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
}


class SixSizeSlide06VisualError(RuntimeError):
    """Fixed, value-free failure for the exact one-shot visual check."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> "None":
    raise SixSizeSlide06VisualError(code)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        _fail("S6_FILE_HASH_FAILED")
    return digest.hexdigest()


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail("S6_JSON_INVALID")
        result[key] = value
    return result


def _load_json(path: Path, *, maximum_bytes: int = 8 * 1024 * 1024) -> dict[str, Any]:
    try:
        content = path.read_bytes()
        if not content or len(content) > maximum_bytes:
            _fail("S6_JSON_INVALID")
        value = json.loads(
            content.decode("utf-8-sig"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                SixSizeSlide06VisualError("S6_JSON_INVALID")
            ),
        )
    except SixSizeSlide06VisualError:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError):
        _fail("S6_JSON_INVALID")
    if type(value) is not dict:
        _fail("S6_JSON_INVALID")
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
        _fail("S6_STATE_WRITE_FAILED")
    return hashlib.sha256(content).hexdigest()


def _configure_frozen_runtime() -> tuple[object, tuple[str, ...]]:
    if sys.argv[1:]:
        _fail("S6_ARGUMENTS_FORBIDDEN")
    try:
        verified = runtime_bundle_entry.verify_binding(LOCAL_BINDING)
        initial_paths = runtime_bundle_entry._assert_isolated_interpreter(verified)
    except Exception:
        _fail("S6_RUNTIME_BINDING_INVALID")
    configured_paths = [
        str(RUNTIME_DIRECTORY),
        *initial_paths,
        str(verified.application_site_root),
    ]
    if len(configured_paths) != len(set(configured_paths)):
        _fail("S6_RUNTIME_PATH_INVALID")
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
        _fail("S6_RUNTIME_MODULE_INVALID")
    if tuple(sys.path) != stable_paths:
        _fail("S6_RUNTIME_PATH_MUTATED")
    return verified, stable_paths


def _verify_bound_inputs() -> None:
    if any(_sha256_file(path) != expected for path, expected in EXPECTED_HASHES.items()):
        _fail("S6_BOUND_INPUT_CHANGED")
    if RUNTIME_ROOT.exists():
        _fail("S6_AUTHORIZATION_ALREADY_CONSUMED")


def _consume_authority(runtime_binding_sha256: str) -> str:
    try:
        RUNTIME_ROOT.mkdir(parents=True, exist_ok=False)
    except OSError:
        _fail("S6_RUNTIME_PREPARATION_FAILED")
    marker = {
        "schema": "hmos.generator.six-size-slide06-visual-authorization.v1",
        "status": "CONSUMED_BEFORE_RENDER",
        "artwork_id": EXPECTED_ARTWORK_ID,
        "selected_output_ids": [item[0] for item in EXPECTED_VARIANTS],
        "decision_sha256": EXPECTED_HASHES[DECISION],
        "runtime_binding_sha256": runtime_binding_sha256,
        "project_base_sha256": EXPECTED_HASHES[PROJECT_BASE],
        "product_data_sha256": EXPECTED_HASHES[PRODUCT_DATA],
        "project_generator_sha256": EXPECTED_HASHES[PROJECT_GENERATOR],
        "runtime_config_sha256": EXPECTED_HASHES[RUNTIME_CONFIG],
        "template_sha256": EXPECTED_HASHES[TEMPLATE],
        "marketplace_approval_sha256": EXPECTED_HASHES[MARKETPLACE_APPROVAL],
        "size_article_approval_sha256": EXPECTED_HASHES[SIZE_ARTICLE_APPROVAL],
        "approved_registry_sha256": EXPECTED_HASHES[APPROVED_REGISTRY],
        "executor_sha256": _sha256_file(Path(__file__)),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    return _exclusive_json(MARKER_PATH, marker)


def _prepare_render_plan(project_generator: object) -> tuple[dict, dict, object, tuple]:
    data_authority = importlib.import_module("data_authority")
    geometry_authority = importlib.import_module("geometry_authority")
    size_slide_geometry = importlib.import_module("size_slide_geometry")

    catalog = data_authority.validate_product_catalog(_load_json(PRODUCT_DATA))
    project = _load_json(PROJECT_BASE)
    registry = project_generator.registry_records(REPOSITORY_ROOT, project)
    product = project_generator.product_for_artwork(
        catalog,
        EXPECTED_ARTWORK_ID,
        registry,
        _load_json(MARKETPLACE_APPROVAL),
        _load_json(SIZE_ARTICLE_APPROVAL),
    )
    project_generator.validate_applied_marketplace_copy(product)
    expected_status = {
        article: f"Артикул продавца: {article}"
        for _output_id, _size, article in EXPECTED_VARIANTS
    }
    if product.get("slide06_status_by_seller_article") != expected_status:
        _fail("S6_SELLER_ARTICLE_BINDING_INVALID")
    physical = data_authority.plan_physical_format(
        product,
        artwork_id=EXPECTED_ARTWORK_ID,
    )
    geometry_set = size_slide_geometry.plan_size_slide_geometry_set(
        physical,
        provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
    )
    expanded = project_generator.expand_project_for_product(project, product)
    bindings = size_slide_geometry.bind_expanded_size_slides(
        expanded,
        geometry_set,
        expected_variants=product.get("size_variants"),
    )
    slides = [slide for slide in expanded.get("slides", []) if slide.get("id") == "06"]
    if (
        len(slides) != 6
        or {slide.get("render_id") for slide in slides}
        != {item[0] for item in EXPECTED_VARIANTS}
    ):
        _fail("S6_EXPANDED_SLIDES_INVALID")
    resolved_key = project_generator.slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY
    for slide in slides:
        slide[resolved_key] = EXPECTED_HASHES[TEMPLATE]
        output_id = slide.get("render_id")
        expected = next(item for item in EXPECTED_VARIANTS if item[0] == output_id)
        if (
            slide.get("current_size_variant", {}).get("size") != expected[1]
            or slide.get("current_size_variant", {}).get("seller_article") != expected[2]
            or slide.get("approved_seller_article_status")
            != f"Артикул продавца: {expected[2]}"
        ):
            _fail("S6_EXPANDED_SLIDES_INVALID")
    return project, product, geometry_set, tuple(bindings)


def _decode_template() -> object:
    try:
        numpy = importlib.import_module("numpy")
        image_module = importlib.import_module("PIL.Image")
        content = TEMPLATE.read_bytes()
        if hashlib.sha256(content).hexdigest() != EXPECTED_HASHES[TEMPLATE]:
            _fail("S6_TEMPLATE_CHANGED")
        with image_module.open(BytesIO(content)) as image:
            image.load()
            if image.format != "PNG" or image.size != (1086, 1448):
                _fail("S6_TEMPLATE_INVALID")
            result = numpy.asarray(image.convert("RGB"), dtype=numpy.uint8)
    except SixSizeSlide06VisualError:
        raise
    except Exception:
        _fail("S6_TEMPLATE_INVALID")
    return result


def _render_outputs(
    project_generator: object,
    project: dict,
    product: dict,
    geometry_set: object,
    bindings: tuple,
    template: object,
) -> list[dict[str, Any]]:
    size_slide_geometry = importlib.import_module("size_slide_geometry")
    image_module = importlib.import_module("PIL.Image")
    try:
        OUTPUT_DIRECTORY.mkdir(parents=False, exist_ok=False)
    except OSError:
        _fail("S6_OUTPUT_DIRECTORY_FAILED")
    expanded = project_generator.expand_project_for_product(project, product)
    slides = {
        slide.get("render_id"): slide
        for slide in expanded.get("slides", [])
        if slide.get("id") == "06"
    }
    resolved_key = project_generator.slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY
    records: list[dict[str, Any]] = []
    for output_id, size, article in EXPECTED_VARIANTS:
        slide = slides.get(output_id)
        if type(slide) is not dict:
            _fail("S6_OUTPUT_PLAN_INVALID")
        slide[resolved_key] = EXPECTED_HASHES[TEMPLATE]
        binding = size_slide_geometry.binding_for_output(
            bindings,
            output_id=output_id,
            geometry_set=geometry_set,
        )
        result = project_generator.render_sizes_hmos(
            template,
            product,
            slide,
            binding,
            geometry_set,
        )
        result = project_generator.adapt_glass_card_contrast(result, slide, None)
        result = project_generator.resize_production(result, project)
        semantic_base, clean_qa = project_generator.build_semantic_clean_plate(
            result,
            slide,
            project,
        )
        result, text_qa = project_generator.apply_desktop_semantic_text_layers(
            semantic_base,
            slide,
            product,
            project,
            accent_rgb=None,
        )
        result = project_generator.apply_preview_watermark(result)
        output_path = OUTPUT_DIRECTORY / f"{output_id}_Size.png"
        project_generator.save_srgb_rgb(output_path, result)
        try:
            with image_module.open(output_path) as image:
                image.load()
                if image.format != "PNG" or image.mode != "RGB" or image.size != (1200, 1600):
                    _fail("S6_OUTPUT_IMAGE_INVALID")
            byte_count = output_path.stat().st_size
        except SixSizeSlide06VisualError:
            raise
        except Exception:
            _fail("S6_OUTPUT_IMAGE_INVALID")
        if byte_count <= 0:
            _fail("S6_OUTPUT_IMAGE_INVALID")
        records.append(
            {
                "output_id": output_id,
                "size": size,
                "seller_article": article,
                "seller_article_status": f"Артикул продавца: {article}",
                "filename": output_path.name,
                "sha256": _sha256_file(output_path),
                "byte_count": byte_count,
                "width_px": 1200,
                "height_px": 1600,
                "colour_mode": "RGB",
                "format": "PNG",
                "preview_watermark_present": True,
                "clean_plate_qa_status": clean_qa.get("status"),
                "semantic_text_qa_status": text_qa.get("status"),
            }
        )
    try:
        actual = sorted(path.name for path in OUTPUT_DIRECTORY.iterdir() if path.is_file())
    except OSError:
        _fail("S6_OUTPUT_SCOPE_INVALID")
    expected = sorted(f"{item[0]}_Size.png" for item in EXPECTED_VARIANTS)
    if actual != expected or len(records) != 6:
        _fail("S6_OUTPUT_SCOPE_INVALID")
    return records


def _write_receipt(
    records: list[dict[str, Any]],
    *,
    marker_sha256: str,
    runtime_binding_sha256: str,
) -> str:
    receipt = {
        "schema": "hmos.generator.six-size-slide06-visual-check-receipt.v1",
        "status": ENTRY_STATUS,
        "artwork_id": EXPECTED_ARTWORK_ID,
        "logical_slide_id": "06",
        "output_count": 6,
        "outputs": records,
        "marker_sha256": marker_sha256,
        "runtime_binding_sha256": runtime_binding_sha256,
        "decision_sha256": EXPECTED_HASHES[DECISION],
        "template_sha256": EXPECTED_HASHES[TEMPLATE],
        "project_generator_sha256": EXPECTED_HASHES[PROJECT_GENERATOR],
        "product_data_sha256": EXPECTED_HASHES[PRODUCT_DATA],
        "marketplace_approval_sha256": EXPECTED_HASHES[MARKETPLACE_APPROVAL],
        "size_article_approval_sha256": EXPECTED_HASHES[SIZE_ARTICLE_APPROVAL],
        "approved_registry_sha256": EXPECTED_HASHES[APPROVED_REGISTRY],
        "artwork_or_photobank_file_access_count": 0,
        "artwork_pixels_read": False,
        "template_pixels_read": True,
        "mobile_output_count": 0,
        "fast_workers_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "publication_executed": False,
        "push_executed": False,
        "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    return _exclusive_json(RECEIPT_PATH, receipt)


def main() -> int:
    try:
        verified, stable_paths = _configure_frozen_runtime()
        _verify_bound_inputs()
        runtime_binding_sha256 = _sha256_file(LOCAL_BINDING)
        project_generator = importlib.import_module("project_generator")
        if (
            Path(project_generator.__file__).resolve(strict=True) != PROJECT_GENERATOR
            or tuple(sys.path) != stable_paths
        ):
            _fail("S6_GENERATOR_IMPORT_INVALID")
        project, product, geometry_set, bindings = _prepare_render_plan(
            project_generator
        )
        marker_sha256 = _consume_authority(runtime_binding_sha256)
        template = _decode_template()
        records = _render_outputs(
            project_generator,
            project,
            product,
            geometry_set,
            bindings,
            template,
        )
        receipt_sha256 = _write_receipt(
            records,
            marker_sha256=marker_sha256,
            runtime_binding_sha256=runtime_binding_sha256,
        )
        if tuple(sys.path) != stable_paths:
            _fail("S6_RUNTIME_PATH_MUTATED")
        print(
            json.dumps(
                {
                    "status": ENTRY_STATUS,
                    "artwork_id": EXPECTED_ARTWORK_ID,
                    "output_count": len(records),
                    "artwork_pixels_read": False,
                    "template_pixels_read": True,
                    "receipt_sha256": receipt_sha256,
                    "fast_workers_executed": False,
                    "wb_action_executed": False,
                    "release_executed": False,
                    "publication_executed": False,
                    "push_executed": False,
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )
        return 0
    except SixSizeSlide06VisualError as error:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "error": error.code},
                ensure_ascii=True,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": BLOCKED_STATUS, "error": "S6_UNEXPECTED_FAILURE"},
                ensure_ascii=True,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
