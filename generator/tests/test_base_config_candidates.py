from __future__ import annotations

import json
import os
import re
import sys
import unittest
from pathlib import Path, PureWindowsPath
from typing import Any, Iterator
from unittest.mock import patch


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
CONFIG_PATH = RUNTIME / "config.base.json"
PROJECT_PATH = RUNTIME / "project.base.json"
PRODUCT_EXAMPLE_PATH = GENERATOR / "config" / "examples" / "product_data.example.json"
sys.path.insert(0, str(RUNTIME))

import runtime_config  # noqa: E402


EXPECTED_CONFIG_KEYS = {
    "_contract",
    "adaptive_palette_enabled",
    "bevel_highlight_rgb",
    "bevel_highlight_sigma_px",
    "bevel_highlight_strength",
    "bevel_highlight_width_px",
    "blend_blue",
    "blend_blur_mix",
    "blend_blur_sigma",
    "blend_brightness",
    "blend_contrast",
    "blend_green",
    "blend_red",
    "blend_saturation",
    "canvas_texture_noise_mix",
    "canvas_texture_period_x",
    "canvas_texture_period_y",
    "canvas_texture_seed",
    "canvas_texture_strength",
    "continuous_wrap_seam",
    "edge_shadow_sigma_px",
    "edge_shadow_strength",
    "expected_input_ratio",
    "extensions",
    "format_edge_profiles",
    "front_light_left",
    "front_light_right",
    "front_light_warmth",
    "front_quad",
    "jpeg_quality",
    "left_quad",
    "left_shading_outer",
    "left_shading_seam",
    "output_suffix",
    "palette_accent_value",
    "palette_adaptation_strength",
    "palette_max_chroma",
    "palette_min_art_saturation",
    "palette_minimum_value",
    "palette_neutral_saturation_limit",
    "physical_front_height",
    "physical_front_width",
    "ratio_warning_tolerance",
    "template_path",
    "working_front_height_px",
    "working_front_width_px",
    "wrap_bleed_fraction",
    "wrap_mode",
    "wrap_nonvertical_bottom_shading_outer",
    "wrap_nonvertical_edge_shadow_strength",
    "wrap_nonvertical_horizontal_seam_luminance",
    "wrap_nonvertical_side_ambient_mix",
    "wrap_nonvertical_side_auto_shading_max",
    "wrap_nonvertical_side_seam_luminance",
    "wrap_nonvertical_top_shading_outer",
    "wrap_seam_shadow_scale",
    "wrap_shading_gamma",
    "wrap_side_seam_luminance",
    "wrap_source_return_sharpen_sigma",
    "wrap_source_return_sharpen_strength",
    "wrap_thickness",
}

EXPECTED_PROJECT_KEYS = {
    "_contract",
    "active_controls",
    "approved_reference_directory",
    "artwork_fidelity_lock",
    "artwork_format_detection",
    "artwork_format_overrides",
    "catalog_diversity",
    "category",
    "desktop_semantic_profiles",
    "input_directory",
    "layout_canvas",
    "mobile_export",
    "mobile_native_composition",
    "mobile_reflow_profiles",
    "orientation",
    "output_directory_preview",
    "output_directory_release",
    "production_canvas",
    "product_registry",
    "project_name",
    "recommended_minimum_source_dimensions",
    "release_readiness",
    "repository_root",
    "size_variant_sources",
    "slides",
}

SECRET_KEY = re.compile(
    r"(?:api[_-]?key|access[_-]?token|password|secret|credential|cookie|"
    r"connection[_-]?string|private[_-]?key)",
    re.IGNORECASE,
)
SECRET_VALUE_PATTERNS = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{12,}", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
    re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@"),
)
IDENTITY_KEYS = {"product_id", "seller_article", "wb_article", "barcode"}


def strict_json(path: Path) -> dict[str, Any]:
    def reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle, object_pairs_hook=reject_duplicates)
    if not isinstance(value, dict):
        raise TypeError("top-level JSON value must be an object")
    return value


def walk(value: Any) -> Iterator[tuple[str | None, Any]]:
    if isinstance(value, dict):
        for key, child in value.items():
            yield key, child
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield None, child
            yield from walk(child)


def is_absolute_string(value: str) -> bool:
    return PureWindowsPath(value).is_absolute() or value.startswith("\\\\")


def reference_repository(project: dict[str, Any], configured: Path) -> Path:
    def has_required_artifacts(candidate: Path) -> bool:
        approved = candidate / str(project["approved_reference_directory"])
        registry = candidate / str(project["product_registry"])
        return approved.is_dir() and registry.is_file()

    if has_required_artifacts(configured):
        return configured
    override = os.environ.get("HMOS_CONFIG_REFERENCE_ROOT")
    if override:
        candidate = Path(override).resolve()
        if has_required_artifacts(candidate):
            return candidate
    for ancestor in GENERATOR.parents:
        candidate = (ancestor.parent / "HMOS_STABILIZATION").resolve()
        if has_required_artifacts(candidate):
            return candidate
    raise AssertionError("canonical reference repository is unavailable")


class BaseConfigCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = strict_json(CONFIG_PATH)
        cls.project = strict_json(PROJECT_PATH)
        cls.product_example = strict_json(PRODUCT_EXAMPLE_PATH)

    def test_reviewed_schema_is_complete_and_stable(self) -> None:
        self.assertEqual(set(self.config), EXPECTED_CONFIG_KEYS)
        self.assertEqual(set(self.project), EXPECTED_PROJECT_KEYS)
        self.assertEqual(len(self.project["slides"]), 11)

    def test_release_and_authority_fail_closed(self) -> None:
        for document in (self.config, self.project):
            contract = document["_contract"]
            self.assertEqual(contract["lifecycle"], "STABILIZATION")
            self.assertEqual(contract["release"], "BLOCKED")
            self.assertEqual(contract["execution"], "VALIDATE_CONFIG_ONLY")
            self.assertIn("PROHIBITED", contract["production_use"])
        self.assertEqual(
            self.config["_contract"]["physical_front_dimensions_authority"],
            "NOT_CURRENT_ALL_SKU_PRODUCT_AUTHORITY",
        )
        self.assertEqual(
            self.project["release_readiness"]["release_status"], "BLOCKED"
        )

    def test_validate_only_default_bundle_selects_reviewed_bases(self) -> None:
        expected_runtime_root = (RUNTIME / ".runtime").resolve()
        runtime_root_existed_before = expected_runtime_root.exists()
        empty_environment = {
            runtime_config.VISUAL_CONFIG_ENV: "",
            runtime_config.PROJECT_CONFIG_ENV: "",
            runtime_config.PROJECT_OVERLAY_ENV: "",
            runtime_config.PRODUCT_DATA_ENV: "",
            runtime_config.RUNTIME_ROOT_ENV: "",
        }
        with patch.dict(os.environ, empty_environment, clear=False):
            bundle = runtime_config.resolve_bundle(
                source_root=RUNTIME,
                require_product_data=False,
            )
        self.assertEqual(bundle.visual.path, CONFIG_PATH.resolve())
        self.assertEqual(bundle.visual.source, "default")
        self.assertEqual(bundle.project.path, PROJECT_PATH.resolve())
        self.assertEqual(bundle.project.source, "default")
        self.assertIsNone(bundle.project_overlay.path)
        local_product = (RUNTIME / "product_data.local.json").resolve()
        if local_product.is_file():
            self.assertEqual(bundle.product_data.path, local_product)
            self.assertEqual(bundle.product_data.source, "default")
        else:
            self.assertIsNone(bundle.product_data.path)
            self.assertEqual(bundle.product_data.source, "absent")
        self.assertEqual(bundle.runtime_root, expected_runtime_root)
        self.assertEqual(bundle.runtime_root.exists(), runtime_root_existed_before)
        self.assertEqual(runtime_config.load_json_object(bundle.visual), self.config)
        self.assertEqual(runtime_config.load_json_object(bundle.project), self.project)

    def test_current_authority_and_runtime_path_contract(self) -> None:
        self.assertEqual(self.project["production_canvas"], [1200, 1600])
        self.assertEqual(self.project["size_variant_sources"], [])
        self.assertEqual(self.project["artwork_format_overrides"], {})
        runtime_config.validate_current_authority(self.project)
        with patch.dict(
            os.environ, {runtime_config.RUNTIME_ROOT_ENV: ""}, clear=False
        ):
            runtime_root, selection_source = runtime_config.select_runtime_root(
                source_root=RUNTIME,
                explicit=None,
            )
        self.assertEqual(selection_source, "default")
        self.assertEqual(runtime_root, (RUNTIME / ".runtime").resolve())
        repository_root = (
            runtime_root / self.project["repository_root"]
        ).resolve()
        self.assertEqual(repository_root, GENERATOR.parent.resolve())
        approved = (
            repository_root / self.project["approved_reference_directory"]
        ).resolve()
        runtime_config.validate_project_path_contract(
            project=self.project,
            runtime_root=runtime_root,
            source_root=RUNTIME,
            repository_root=repository_root,
            approved_references=approved,
        )

    def test_geometry_contract_without_numpy_or_cv2(self) -> None:
        front = self.config["front_quad"]
        left = self.config["left_quad"]
        for quad in (front, left):
            self.assertIsInstance(quad, list)
            self.assertEqual(len(quad), 4)
            self.assertTrue(
                all(
                    isinstance(point, list)
                    and len(point) == 2
                    and all(isinstance(coord, (int, float)) for coord in point)
                    for point in quad
                )
            )
        self.assertEqual(left[1], front[0])
        self.assertEqual(left[2], front[3])
        self.assertGreater(self.config["physical_front_width"], 0)
        self.assertGreater(self.config["physical_front_height"], 0)
        self.assertGreater(self.config["working_front_width_px"], 0)
        self.assertGreater(self.config["working_front_height_px"], 0)
        self.assertAlmostEqual(
            self.config["working_front_width_px"]
            / self.config["working_front_height_px"],
            self.config["physical_front_width"]
            / self.config["physical_front_height"],
        )
        self.assertIn(
            self.config["wrap_mode"],
            {
                "source_bleed_gallery_wrap",
                "true_gallery_wrap",
                "full_face_source_wrap",
            },
        )

    def test_no_secret_material_machine_paths_or_legacy_batches(self) -> None:
        secret_match_count = 0
        absolute_path_count = 0
        legacy_match_count = 0
        for document in (self.config, self.project, self.product_example):
            for key, value in walk(document):
                if key is not None and SECRET_KEY.search(key):
                    secret_match_count += 1
                if isinstance(value, str):
                    secret_match_count += sum(
                        bool(pattern.search(value)) for pattern in SECRET_VALUE_PATTERNS
                    )
                    absolute_path_count += int(is_absolute_string(value))
                    legacy_match_count += int(
                        bool(re.search(r"Batch(?:58|60)", value, re.IGNORECASE))
                    )
        self.assertEqual(secret_match_count, 0)
        self.assertEqual(absolute_path_count, 0)
        self.assertEqual(legacy_match_count, 0)

    def test_no_product_identity_values(self) -> None:
        config_identity_values = sum(
            key in IDENTITY_KEYS and value not in (None, "", [], {})
            for document in (self.config, self.project)
            for key, value in walk(document)
            if key is not None
        )
        example_identity_values = sum(
            key in IDENTITY_KEYS and value not in (None, "", [], {})
            for key, value in walk(self.product_example)
            if key is not None
        )
        self.assertEqual(config_identity_values, 0)
        self.assertEqual(example_identity_values, 0)
        self.assertEqual(self.product_example["artworks"], {})

    def test_all_template_references_are_relative_contained_and_exist(self) -> None:
        with patch.dict(
            os.environ, {runtime_config.RUNTIME_ROOT_ENV: ""}, clear=False
        ):
            runtime_root, _ = runtime_config.select_runtime_root(
                source_root=RUNTIME,
                explicit=None,
            )
        configured_repository = (
            runtime_root / self.project["repository_root"]
        ).resolve()
        reference_root = reference_repository(self.project, configured_repository)
        approved = (
            reference_root / self.project["approved_reference_directory"]
        ).resolve()
        registry = (reference_root / self.project["product_registry"]).resolve()
        self.assertTrue(approved.is_dir())
        self.assertTrue(registry.is_file())

        config_template = str(self.config["template_path"])
        self.assertFalse(is_absolute_string(config_template))
        self.assertNotIn("..", Path(config_template).parts)
        self.assertTrue((RUNTIME / config_template).resolve().is_file())

        checked = 0
        for slide in self.project["slides"]:
            definitions = [slide]
            definitions.extend(
                {**slide, **variant}
                for variant in slide.get("format_variants", {}).values()
            )
            for definition in definitions:
                for path_key, scope_key in (
                    ("template", "template_scope"),
                    ("lighting_template", "lighting_template_scope"),
                ):
                    configured = definition.get(path_key)
                    if configured in (None, ""):
                        continue
                    configured = str(configured)
                    self.assertFalse(is_absolute_string(configured))
                    self.assertNotIn("..", Path(configured).parts)
                    base = RUNTIME if definition.get(scope_key) == "local" else approved
                    resolved = (base / configured).resolve()
                    self.assertTrue(resolved.is_relative_to(base.resolve()))
                    self.assertTrue(resolved.is_file())
                    checked += 1
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()
