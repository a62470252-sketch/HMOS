"""Verify the exact no-render Artwork 1042 mobile-Hero correction."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "pipeline" / "artwork_1042_mobile_hero_correction_application_v1.json"
ERROR = "MHC101_CORRECTION_INVALID"


class MobileHeroCorrectionError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


def _error() -> MobileHeroCorrectionError:
    return MobileHeroCorrectionError()


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read_json(path: Path) -> tuple[dict[str, object], bytes]:
    try:
        content = path.read_bytes()
        value = json.loads(content.decode("utf-8"), object_pairs_hook=_unique)
    except MobileHeroCorrectionError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _bound_file(root: Path, entry: object) -> tuple[Path, bytes]:
    if type(entry) is not dict or set(entry) != {"path", "sha256"}:
        raise _error()
    relative = entry.get("path")
    digest = entry.get("sha256")
    if (
        type(relative) is not str
        or not relative
        or "\\" in relative
        or Path(relative).is_absolute()
        or ".." in Path(relative).parts
        or type(digest) is not str
        or len(digest) != 64
    ):
        raise _error()
    path = root / relative
    try:
        content = path.read_bytes()
    except OSError:
        raise _error() from None
    if hashlib.sha256(content).hexdigest() != digest:
        raise _error()
    return path, content


def verify_mobile_hero_correction(root: Path = ROOT) -> dict[str, object]:
    try:
        record, _ = _read_json(
            root / "pipeline" / "artwork_1042_mobile_hero_correction_application_v1.json"
        )
        authority = record.get("authority")
        components = record.get("active_components")
        correction = record.get("correction")
        validation = record.get("validation")
        scope = record.get("scope")
        if (
            type(authority) is not dict
            or set(authority)
            != {"decision", "marketplace_copy_application", "preview_r6_visual_qa"}
            or type(components) is not dict
            or set(components) != {"project", "generator"}
        ):
            raise _error()
        authority_files = {
            name: _bound_file(root, entry) for name, entry in authority.items()
        }
        component_files = {
            name: _bound_file(root, entry) for name, entry in components.items()
        }
        prior_application, _ = _read_json(
            authority_files["marketplace_copy_application"][0]
        )
        prior_qa, _ = _read_json(authority_files["preview_r6_visual_qa"][0])
        project, _ = _read_json(component_files["project"][0])
        generator_source = component_files["generator"][1].decode("utf-8-sig")
        feature_layout = (
            project.get("mobile_reflow_profiles", {})
            .get("01", {})
            .get("feature_layout")
        )
        slide01 = next(
            (
                slide
                for slide in project.get("slides", [])
                if type(slide) is dict and slide.get("id") == "01"
            ),
            None,
        )
        expected_rects = [
            [8, 331, 156, 360],
            [164, 331, 312, 360],
            [8, 364, 156, 393],
            [164, 364, 312, 393],
        ]
        expected_scope = {
            "source_pixels_read": False,
            "decode_executed": False,
            "preview_executed": False,
            "render_executed": False,
            "fast_workers_executed": False,
            "wb_action_executed": False,
            "release_executed": False,
            "publication_executed": False,
            "push_executed": False,
        }
        if (
            record.get("schema")
            != "hmos.artwork-1042-mobile-hero-correction-application.v1"
            or record.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or record.get("artwork_id") != "1042"
            or record.get("selected_size") != "28×35"
            or prior_application.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or prior_application.get("applied_copy", {}).get("feature_labels")
            != [
                "Холст на подрамнике",
                "Галерейная натяжка",
                "Цифровая печать",
                "Крепление в комплекте",
            ]
            or prior_qa.get("status")
            != "BLOCKED_MOBILE_HERO_CORRECTION_REQUIRED"
            or type(correction) is not dict
            or correction.get("slide_id") != "01"
            or correction.get("desktop_changed") is not False
            or correction.get("mobile_widths") != [320, 375, 430]
            or correction.get("layout") != "2x2_ABOVE_PREVIEW_WATERMARK"
            or correction.get("reference_rects") != expected_rects
            or correction.get("minimum_reference_watermark_clearance_px") != 6
            or correction.get("feature_labels_unchanged") is not True
            or correction.get("source_crop_changed") is not False
            or correction.get("other_slides_changed") is not False
            or type(feature_layout) is not dict
            or feature_layout.get("enabled") is not True
            or feature_layout.get("reference_width") != 320
            or feature_layout.get("reference_rects") != expected_rects
            or feature_layout.get("watermark_clearance_px") != 6
            or type(slide01) is not dict
            or len(slide01.get("feature_overlays", [])) != 4
            or "def apply_mobile_hero_feature_overlays" not in generator_source
            or "mobile_feature_source = result.copy()" not in generator_source
            or "create_mobile_exports(\n            mobile_semantic_base," not in generator_source
            or type(validation) is not dict
            or validation.get("python_ast_parse") != "PASS"
            or validation.get("focused_tests_passed") != 25
            or validation.get("mobile_layout_widths_passed") != 3
            or validation.get("desktop_feature_path_preserved") is not True
            or validation.get("mobile_uses_pre_feature_frame") is not True
            or validation.get("preview_executed") is not False
            or validation.get("render_executed") is not False
            or scope != expected_scope
        ):
            raise _error()
        return {
            "status": "PASS_NO_RENDER",
            "artwork_id": "1042",
            "selected_size": "28×35",
            "slide_id": "01",
            "mobile_widths": [320, 375, 430],
            "feature_count": 4,
            "desktop_changed": False,
            "new_preview_required": True,
            "preview_executed": False,
            "render_executed": False,
            "push_executed": False,
        }
    except MobileHeroCorrectionError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    print(json.dumps(verify_mobile_hero_correction(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
