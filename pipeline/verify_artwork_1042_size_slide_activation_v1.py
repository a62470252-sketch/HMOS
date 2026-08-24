"""Verify the historical slide-06 activation and current compatibility."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re


RECORD_FILENAME = "artwork_1042_size_slide_activation_v1.json"
SCHEMA = "hmos.artwork-1042-size-slide-activation.v1"
STATUS = "ACTIVE_NO_RENDER_VERIFIED"
MAX_JSON_BYTES = 4 * 1024 * 1024
EXPECTED_TEMPLATE = (
    "generator/runtime/layered_templates/"
    "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
EXPECTED_TEMPLATE_RELATIVE = (
    "layered_templates/06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
EXPECTED_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
EXPECTED_PROJECT_SHA256 = (
    "4eaaffabff25aaa6dd7c60cfb27f50b6d5d45bc86dc660c018b280c7f8bba1ab"
)
EXPECTED_GENERATOR_SHA256 = (
    "af449db8cfba95d0c17853ce3906bb99a556a1c900582225c3f29e20a08af4d2"
)
EXPECTED_LAYOUT_SHA256 = (
    "9e259da9d640367480d1b00b26b76432b8e97ebed158d11fbfd9c7c77e8d8969"
)
EXPECTED_LOCK_SHA256 = (
    "0e93ea6b4ec78fb724d4ba21c04e86d372ab88eb3724d0ff15b5d54b0567068c"
)
EXPECTED_CANDIDATE_SHA256 = (
    "a4b7ca420e9c74fb21e6645db2ad2e905afa507ba8357423ccafc4c4f23e038c"
)
EXPECTED_EFFECTIVE_DIGEST = (
    "371a39e96af2960bec9bc4dbdf2dd845287595850fb0ebc896bc9c07945c446d"
)
CANONICAL_SIZES = (
    "28×35",
    "35×44",
    "44×55",
    "55×70",
    "80×100",
    "100×120",
)
TITLE_RECT = [60, 60, 850, 250]
STATUS_RECT = [120, 1190, 966, 1305]
TITLE_SEMANTIC_RECT = [66, 66, 940, 276]
STATUS_SEMANTIC_RECT = [133, 1315, 1067, 1442]
CARD_RECTS = [
    [44, 358, 280, 741],
    [298, 358, 534, 741],
    [552, 358, 788, 741],
    [806, 358, 1042, 741],
    [298, 759, 534, 1142],
    [552, 759, 788, 1142],
]
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class SizeSlideActivationError(ValueError):
    """Fixed value-free failure for changed activation evidence."""

    def __init__(self, code: str = "SSA001_ACTIVATION_INVALID") -> None:
        super().__init__(code)
        self.code = code


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise SizeSlideActivationError()
        result[key] = value
    return result


def _load_json(path: Path) -> dict[str, object]:
    try:
        payload = path.read_bytes()
        if not payload or len(payload) > MAX_JSON_BYTES:
            raise SizeSlideActivationError()
        value = json.loads(
            payload.decode("utf-8-sig"),
            object_pairs_hook=_unique_object,
        )
    except SizeSlideActivationError:
        raise
    except Exception:
        raise SizeSlideActivationError() from None
    if type(value) is not dict:
        raise SizeSlideActivationError()
    return value


def _sha256(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except Exception:
        raise SizeSlideActivationError() from None


def _require_binding(
    record: dict[str, object],
    root: Path,
    name: str,
    relative: str,
    expected_hash: str,
    *,
    require_current_bytes: bool = True,
) -> Path:
    bindings = record.get("active_bindings")
    entry = bindings.get(name) if type(bindings) is dict else None
    if (
        type(entry) is not dict
        or entry.get("path") != relative
        or entry.get("sha256") != expected_hash
        or _HEX64.fullmatch(expected_hash) is None
    ):
        raise SizeSlideActivationError()
    path = root / relative
    if require_current_bytes and _sha256(path) != expected_hash:
        raise SizeSlideActivationError()
    return path


def _canonical_effective_digest(slide: dict[str, object]) -> str:
    effective = json.loads(json.dumps(slide, ensure_ascii=False))
    effective.pop("format_variants", None)
    effective["_format_key"] = "vertical"
    effective["_resolved_template_sha256"] = EXPECTED_TEMPLATE_SHA256
    encoded = json.dumps(
        effective,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _validate_project(project: dict[str, object]) -> None:
    slides = project.get("slides")
    if type(slides) is not list:
        raise SizeSlideActivationError()
    matches = [
        slide
        for slide in slides
        if type(slide) is dict and slide.get("id") == "06"
    ]
    if len(matches) != 1:
        raise SizeSlideActivationError()
    slide = matches[0]
    desktop = project.get("desktop_semantic_profiles")
    mobile = project.get("mobile_reflow_profiles")
    desktop06 = desktop.get("06") if type(desktop) is dict else None
    mobile06 = mobile.get("06") if type(mobile) is dict else None
    if not (
        slide.get("template") == EXPECTED_TEMPLATE_RELATIVE
        and slide.get("template_scope") == "local"
        and slide.get("renderer") == "sizes_hmos"
        and slide.get("geometry_class") == "EXACT_SKU_GEOMETRY"
        and slide.get("qa_expected_texts") == ["Шесть размеров"]
        and slide.get("qa_text_regions") == [TITLE_RECT, STATUS_RECT]
        and slide.get("adaptive_glass_rects") == CARD_RECTS
        and slide.get("enabled") is True
        and type(desktop06) is dict
        and desktop06.get("template_clean_plate") is True
        and [zone.get("rect") for zone in desktop06.get("zones", [])]
        == [TITLE_SEMANTIC_RECT, STATUS_SEMANTIC_RECT]
        and type(mobile06) is dict
        and [zone.get("rect") for zone in mobile06.get("zones", [])]
        == [TITLE_SEMANTIC_RECT, STATUS_SEMANTIC_RECT]
        and _canonical_effective_digest(slide) == EXPECTED_EFFECTIVE_DIGEST
    ):
        raise SizeSlideActivationError()


def _validate_renderer(source_path: Path) -> None:
    try:
        source = source_path.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename="project_generator.py")
        functions = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "render_sizes_hmos"
        ]
        if len(functions) != 1:
            raise SizeSlideActivationError()
        function_source = ast.get_source_segment(source, functions[0])
    except SizeSlideActivationError:
        raise
    except Exception:
        raise SizeSlideActivationError() from None
    required = {
        "size_slide_followup_candidate.plan_size_slide_followup",
        "size_slide_followup_candidate.EXPECTED_TEMPLATE_SHA256",
        "size_slide_geometry.validate_size_slide_geometry_set",
        "size_slide_geometry.validate_expanded_size_slide_binding",
    }
    forbidden = {
        "article_text",
        "seller_article",
        "wb_article",
        "sku_id",
        "variant_code",
        "barcode",
        "lifecycle",
        "Артикул уточняется",
        "Планируется",
    }
    if (
        type(function_source) is not str
        or any(token not in function_source for token in required)
        or any(token in function_source for token in forbidden)
        or 'SIZE_RENDER_VERSION = "9.2-size-slide-text-free-r1"'
        not in source
    ):
        raise SizeSlideActivationError()


def verify_size_slide_activation(
    repository_root: Path,
    record_path: Path | None = None,
) -> dict[str, object]:
    """Verify immutable activation bindings plus compatible current bytes."""

    try:
        root = repository_root.resolve(strict=True)
        record = _load_json(
            record_path or root / "pipeline" / RECORD_FILENAME
        )
        if not (
            record.get("schema") == SCHEMA
            and record.get("status") == STATUS
            and record.get("date") == "2026-08-22"
            and record.get("artwork_id") == "1042"
            and record.get("slide_id") == "06"
        ):
            raise SizeSlideActivationError()
        candidate = record.get("candidate")
        if not (
            type(candidate) is dict
            and candidate.get("path")
            == "pipeline/artwork_1042_size_slide_candidate_v1.json"
            and candidate.get("sha256") == EXPECTED_CANDIDATE_SHA256
            and _sha256(root / candidate["path"])
            == EXPECTED_CANDIDATE_SHA256
        ):
            raise SizeSlideActivationError()
        project_path = _require_binding(
            record,
            root,
            "project_base",
            "generator/runtime/project.base.json",
            EXPECTED_PROJECT_SHA256,
            require_current_bytes=False,
        )
        generator_path = _require_binding(
            record,
            root,
            "project_generator",
            "generator/runtime/project_generator.py",
            EXPECTED_GENERATOR_SHA256,
            require_current_bytes=False,
        )
        _require_binding(
            record,
            root,
            "layout_contract",
            "generator/runtime/size_slide_followup_candidate.py",
            EXPECTED_LAYOUT_SHA256,
        )
        _require_binding(
            record,
            root,
            "execution_lock",
            "generator/runtime/runtime_config.py",
            EXPECTED_LOCK_SHA256,
        )
        template_path = _require_binding(
            record,
            root,
            "template",
            EXPECTED_TEMPLATE,
            EXPECTED_TEMPLATE_SHA256,
        )
        template = record["active_bindings"]["template"]
        if not (
            template.get("bytes") == 1_567_749
            and template_path.stat().st_size == 1_567_749
            and template.get("width_px") == 1086
            and template.get("height_px") == 1448
            and template.get("color_mode") == "RGB8"
        ):
            raise SizeSlideActivationError()
        _validate_project(_load_json(project_path))
        _validate_renderer(generator_path)
        policy = record.get("geometry_policy")
        identity = record.get("identity_copy_policy")
        verification = record.get("verification")
        scope = record.get("scope")
        if not (
            type(policy) is dict
            and policy.get("declared_class") == "EXACT_SKU_GEOMETRY"
            and policy.get("derived_class") == "EXACT_SKU_GEOMETRY"
            and policy.get("effective_slide_digest")
            == EXPECTED_EFFECTIVE_DIGEST
            and tuple(policy.get("canonical_sizes", [])) == CANONICAL_SIZES
            and policy.get("expanded_output_count") == 6
            and policy.get("source_pixels_consumed") is False
            and type(identity) is dict
            and all(
                identity.get(key) is False
                for key in (
                    "seller_articles_displayed",
                    "wb_articles_displayed",
                    "sku_ids_displayed",
                    "variant_codes_displayed",
                    "barcodes_displayed",
                    "lifecycle_fallbacks_displayed",
                )
            )
            and identity.get("selected_size_badge_displayed") is True
            and type(verification) is dict
            and verification.get("candidate_focused_tests_passed") == 8
            and verification.get("generator_tests_passed") == 657
            and verification.get("pipeline_tests_passed") == 86
            and verification.get("stabilization_tests_passed") == 19
            and verification.get("continuity_status") == "PASS_NO_WRITE"
            and verification.get("frozen_runtime_status")
            == "PASS_NO_WRITE_CONFIG_VALIDATION"
            and verification.get("frozen_source_stage_status")
            == "PASS_NO_DECODE_NO_RENDER"
            and verification.get("geometry_policy_status") == "PASS_NO_RENDER"
            and verification.get("execution_lock_closed") is True
            and verification.get("corrected_preview_required") is True
            and verification.get("visual_qa_closed") is False
            and type(scope) is dict
            and scope.get("changes_applied") is True
            and scope.get("active_configuration_changed") is True
            and all(
                scope.get(key) is False
                for key in (
                    "source_artwork_pixels_read",
                    "decode_executed",
                    "preview_executed",
                    "render_executed",
                    "fast_workers_executed",
                    "wb_action_executed",
                    "release_executed",
                    "publication_executed",
                    "push_executed",
                )
            )
        ):
            raise SizeSlideActivationError()
    except SizeSlideActivationError:
        raise
    except Exception:
        raise SizeSlideActivationError() from None
    return {
        "status": STATUS,
        "slide_id": "06",
        "card_count": 6,
        "geometry_class": "EXACT_SKU_GEOMETRY",
        "identity_fallbacks_displayed": False,
        "execution_lock_closed": True,
        "corrected_preview_required": True,
        "source_artwork_pixels_read": False,
        "decode_executed": False,
        "preview_executed": False,
        "render_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "push_executed": False,
    }


def main() -> int:
    try:
        result = verify_size_slide_activation(
            Path(__file__).resolve().parents[1],
        )
    except SizeSlideActivationError as exc:
        print(exc.code)
        return 1
    print(
        json.dumps(
            result,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
