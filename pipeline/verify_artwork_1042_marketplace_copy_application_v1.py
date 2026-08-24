"""Verify the exact no-render Artwork 1042 marketplace-copy application."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "pipeline" / "artwork_1042_marketplace_copy_application_v1.json"
ERROR = "MCA101_APPLICATION_INVALID"


class MarketplaceCopyApplicationError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


def _error() -> MarketplaceCopyApplicationError:
    return MarketplaceCopyApplicationError()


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
    except MarketplaceCopyApplicationError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _bound_file(entry: object) -> tuple[Path, bytes]:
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
    path = ROOT / relative
    try:
        content = path.read_bytes()
    except OSError:
        raise _error() from None
    if hashlib.sha256(content).hexdigest() != digest:
        raise _error()
    return path, content


def verify_marketplace_copy_application(root: Path = ROOT) -> dict[str, object]:
    try:
        record, _ = _read_json(
            root / "pipeline" / "artwork_1042_marketplace_copy_application_v1.json"
        )
        authority = record.get("authority")
        components = record.get("active_components")
        copy_data = record.get("applied_copy")
        validation = record.get("no_render_validation")
        scope = record.get("scope")
        if (
            type(authority) is not dict
            or set(authority) != {"candidate", "approval", "decision", "approved_registry"}
            or type(components) is not dict
            or set(components) != {"project", "generator", "copy_authority"}
        ):
            raise _error()
        authority_files = {name: _bound_file(entry) for name, entry in authority.items()}
        component_files = {name: _bound_file(entry) for name, entry in components.items()}
        approval, _ = _read_json(authority_files["approval"][0])
        project, _ = _read_json(component_files["project"][0])
        generator_source = component_files["generator"][1].decode("utf-8-sig")
        profile = project.get("mobile_reflow_profiles", {}).get("06", {})
        blocks = [
            block
            for zone in profile.get("zones", [])
            if type(zone) is dict
            for block in zone.get("blocks", [])
            if type(block) is dict
        ]
        expected_copy = {
            "hero_title": "Интерьерная картина",
            "hero_subtitle": "Городская улица",
            "marketplace_name": "Картина на стену Городская улица на холсте 28×35 см",
            "wb_picture_value": "города и страны",
            "feature_labels": [
                "Холст на подрамнике",
                "Галерейная натяжка",
                "Цифровая печать",
                "Крепление в комплекте",
            ],
            "slide06_output_id": "06-28x35",
            "slide06_status": "Артикул продавца: КИ1042(28х35)",
            "other_size_slide06_outputs_inherit_status": False,
            "gift_title": "Подарок",
            "wb_article": None,
            "wb_article_invented": False,
        }
        expected_scope = {
            "active_configuration_changed": True,
            "registry_changed": False,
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
            != "hmos.artwork-1042-marketplace-copy-application.v1"
            or record.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or record.get("artwork_id") != "1042"
            or record.get("selected_size") != "28×35"
            or copy_data != expected_copy
            or approval.get("status") != "USER_CONFIRMED"
            or approval.get("copy", {}).get("hero_subtitle") != "Городская улица"
            or approval.get("copy", {}).get("marketplace_name")
            != expected_copy["marketplace_name"]
            or approval.get("copy", {}).get("wb_picture_value") != "города и страны"
            or approval.get("copy", {}).get("slide06_status")
            != expected_copy["slide06_status"]
            or not any(
                block.get("slide_field") == "approved_seller_article_status"
                for block in blocks
            )
            or "Артикул выбранного размера появится после регистрации SKU"
            in json.dumps(project, ensure_ascii=False)
            or "def apply_marketplace_copy_approval" not in generator_source
            or "def validate_applied_marketplace_copy" not in generator_source
            or type(validation) is not dict
            or validation.get("status") != "PASS_NO_WRITE_CONFIG_VALIDATION"
            or validation.get("source_stage_status") != "PASS_NO_DECODE_NO_RENDER"
            or validation.get("source_stage_artworks") != 15
            or validation.get("source_stage_outputs") != 240
            or validation.get("outputs_written") is not False
            or validation.get("execution_unlocked") is not False
            or scope != expected_scope
        ):
            raise _error()
        return {
            "status": "PASS_NO_RENDER",
            "artwork_id": "1042",
            "selected_size": "28×35",
            "approved_copy_applied": True,
            "selected_slide06_only": True,
            "wb_article_invented": False,
            "new_preview_required": True,
            "render_executed": False,
            "preview_executed": False,
            "push_executed": False,
        }
    except MarketplaceCopyApplicationError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    print(json.dumps(verify_marketplace_copy_application(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
