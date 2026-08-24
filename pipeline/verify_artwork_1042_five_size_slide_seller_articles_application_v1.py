from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RECORD = (
    ROOT
    / "pipeline"
    / "artwork_1042_five_size_slide_seller_articles_application_v1.json"
)
AUTHORITY_SOURCE = (
    ROOT / "generator" / "runtime" / "size_slide_seller_article_authority.py"
)
EXPECTED_FILE_HASHES = {
    "decision": (
        "decisions/2026-08-23-artwork-1042-five-size-slide-seller-articles.md",
        "e5e3664e4c19f7ae04a38e6f22704c7615b86cbf1ff0adf95a603b3f2e3d25f5",
    ),
    "approval": (
        "pipeline/artwork_1042_five_size_slide_seller_articles_approval_v1.json",
        "3c56ce1af462a24ce4547903a17b7473e864b72635013459d08400ec0bb5884e",
    ),
    "approved_registry": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/"
        "HMOS_Product_Master_Registry_v1.1.xlsx",
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ),
    "existing_marketplace_copy_approval": (
        "pipeline/artwork_1042_marketplace_copy_approval_v1.json",
        "e612bb92bc2cf881e016c6d001ec1534360c3b61700862af6923194dcfdc593d",
    ),
    "existing_marketplace_copy_application": (
        "pipeline/artwork_1042_marketplace_copy_application_v1.json",
        "249d326a3939f0de8c17c0b6c16b8ffd15a1a841106da3024abd41e1996b02db",
    ),
    "generator": (
        "generator/runtime/project_generator.py",
        "b9b1b4d8f31f531e6af74378f32b8dc786132cf5316d2989b6f47bf4f0aa91f0",
    ),
    "article_authority": (
        "generator/runtime/size_slide_seller_article_authority.py",
        "8357dda97760d7a360c0221049037ccf0d5b86496aa0c8d80365bd06133cd8ae",
    ),
    "project": (
        "generator/runtime/project.base.json",
        "470c310764e70e164dbfc6392707ab9cc2f286e22c4b9cc6e8a72fe98d42d57b",
    ),
    "product_data": (
        "generator/runtime/product_data.local.json",
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
    ),
}


class FiveSizeSlideSellerArticleApplicationError(ValueError):
    def __init__(self) -> None:
        self.code = "FSSA001_APPLICATION_INVALID"
        super().__init__(self.code)


def _fail() -> "None":
    raise FiveSizeSlideSellerArticleApplicationError()


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail()
        result[key] = value
    return result


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=_unique_object,
        )
    except FiveSizeSlideSellerArticleApplicationError:
        raise
    except Exception:
        _fail()
    if type(value) is not dict:
        _fail()
    return value


def _sha256(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        _fail()


def _resolved_file(root: Path, relative: str) -> Path:
    try:
        repository = root.resolve(strict=True)
        path = (repository / relative).resolve(strict=True)
        path.relative_to(repository)
    except Exception:
        _fail()
    if not path.is_file():
        _fail()
    return path


def _load_authority(root: Path) -> object:
    source = _resolved_file(
        root,
        "generator/runtime/size_slide_seller_article_authority.py",
    )
    spec = importlib.util.spec_from_file_location(
        "verified_size_slide_seller_article_authority",
        source,
    )
    if spec is None or spec.loader is None:
        _fail()
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        _fail()
    return module


def verify_five_size_slide_seller_article_application(
    root: Path = ROOT,
    record_path: Path | None = None,
) -> dict[str, object]:
    try:
        record = _load_json(record_path or (root / RECORD.relative_to(ROOT)))
        if (
            set(record) != {
                "schema",
                "status",
                "date",
                "artwork_id",
                "authority",
                "active_components",
                "applied_bindings",
                "result",
                "no_render_validation",
                "scope",
            }
            or record.get("schema")
            != "hmos.artwork-1042-five-size-slide-seller-articles-application.v1"
            or record.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or record.get("date") != "2026-08-23"
            or record.get("artwork_id") != "1042"
        ):
            _fail()
        authority_files = record.get("authority")
        components = record.get("active_components")
        if (
            type(authority_files) is not dict
            or set(authority_files) != {
                "decision",
                "approval",
                "approved_registry",
                "existing_marketplace_copy_approval",
                "existing_marketplace_copy_application",
            }
            or type(components) is not dict
            or set(components)
            != {"generator", "article_authority", "project", "product_data"}
        ):
            _fail()
        combined = {**authority_files, **components}
        for name, (relative, digest) in EXPECTED_FILE_HASHES.items():
            if combined.get(name) != {"path": relative, "sha256": digest}:
                _fail()
            if _sha256(_resolved_file(root, relative)) != digest:
                _fail()

        authority = _load_authority(root)
        approval = _load_json(_resolved_file(root, EXPECTED_FILE_HASHES["approval"][0]))
        catalog = _load_json(_resolved_file(root, EXPECTED_FILE_HASHES["product_data"][0]))
        product = catalog.get("artworks", {}).get("1042")
        plan = authority.prepare_size_slide_seller_article_plan(
            approval,
            product,
            authority.EXPECTED_EXISTING_STATUS,
        )
        if (
            record.get("applied_bindings") != plan.get("bindings")
            or record.get("result")
            != {
                "existing_06_28x35_preserved": True,
                "new_binding_count": 5,
                "total_size_binding_count": 6,
                "one_article_per_matching_size": True,
                "wb_article_invented": False,
                "other_identifiers_invented": False,
                "visual_acceptance_closed": False,
                "new_visual_review_required": True,
            }
        ):
            _fail()

        validation = record.get("no_render_validation")
        scope = record.get("scope")
        if (
            type(validation) is not dict
            or validation.get("status") != "PASS_NO_WRITE_CONFIG_VALIDATION"
            or validation.get("source_stage_status")
            != "PASS_NO_DECODE_NO_RENDER"
            or validation.get("source_stage_artworks") != 15
            or validation.get("source_stage_outputs") != 240
            or validation.get("registry_readiness") != "READY"
            or validation.get("registry_ready_artworks") != 15
            or validation.get("new_authority_tests_passed") != 7
            or validation.get("existing_marketplace_copy_tests_passed") != 7
            or validation.get("execution_lock_tests_passed") != 21
            or validation.get("outputs_written") is not False
            or validation.get("execution_unlocked") is not False
            or type(scope) is not dict
            or scope.get("active_configuration_changed") is not True
            or scope.get("registry_changed") is not False
            or scope.get("product_data_changed") is not False
            or any(
                scope.get(field) is not False
                for field in (
                    "source_pixels_read",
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
            _fail()

        generator_source = _resolved_file(
            root,
            EXPECTED_FILE_HASHES["generator"][0],
        ).read_text(encoding="utf-8-sig")
        ast.parse(generator_source)
        for required in (
            "import size_slide_seller_article_authority",
            "def load_size_slide_seller_article_approval",
            "def apply_size_slide_seller_article_approval",
            "def validate_applied_size_slide_seller_articles",
            "SIZE_SLIDE_SELLER_ARTICLE_APPROVAL_SHA256",
            EXPECTED_FILE_HASHES["approval"][1],
        ):
            if required not in generator_source:
                _fail()
    except FiveSizeSlideSellerArticleApplicationError:
        raise
    except Exception:
        _fail()
    return {
        "status": "PASS_NO_RENDER_APPLICATION_VERIFIED",
        "artwork_id": "1042",
        "new_binding_count": 5,
        "total_size_binding_count": 6,
        "source_pixels_read": False,
        "preview_executed": False,
        "render_executed": False,
        "outputs_written": False,
        "execution_unlocked": False,
        "push_executed": False,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            verify_five_size_slide_seller_article_application(),
            ensure_ascii=False,
            sort_keys=True,
        )
    )
