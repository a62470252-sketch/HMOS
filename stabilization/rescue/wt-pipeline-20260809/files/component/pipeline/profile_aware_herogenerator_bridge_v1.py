from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent

PROFILE_COPY = {
    "GP-CEREMONIAL-FIGURE-01": {
        "hero_subtitle": "Монументальный акцент",
        "representative_artwork_id": "525",
    },
    "GP-LIGHT-LARGE-FLORAL-01": {
        "hero_subtitle": "Светлая выразительность",
        "representative_artwork_id": "1101",
    },
    "GP-URBAN-REFLECTIONS-01": {
        "hero_subtitle": "Ритм города",
        "representative_artwork_id": "1048",
    },
}


class BridgeError(RuntimeError):
    pass


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    temporary.replace(path)


def default_paths() -> dict[str, Path]:
    workspace = Path(
        os.environ.get(
            "HOLSTORY_WORKSPACE",
            Path.home() / "OneDrive" / "Документы" / "HMOS_RAW HMOS SORTED",
        )
    )
    staging = workspace / "HOLSTORY_LOCAL_GENERATION_STAGING" / "profile-aware-v1"
    return {
        "staging_index": staging / "staging_index.json",
        "template_manifest": staging / "profile_templates" / "template_manifest.json",
        "output": staging / "generator_profiles",
        "generator": Path(
            os.environ.get(
                "HOLSTORY_HEROGENERATOR_ROOT",
                Path.home()
                / "Documents"
                / "Codex"
                / "2026-08-04"
                / "herogenerator-v0-6-1"
                / "work"
                / "HeroGenerator_v0.6.1_candidate",
            )
        ),
    }


def parse_args() -> argparse.Namespace:
    defaults = default_paths()
    parser = argparse.ArgumentParser(
        description="Build isolated profile-aware HeroGenerator Preview workspaces"
    )
    parser.add_argument("--staging-index", type=Path, default=defaults["staging_index"])
    parser.add_argument("--template-manifest", type=Path, default=defaults["template_manifest"])
    parser.add_argument("--output-dir", type=Path, default=defaults["output"])
    parser.add_argument("--generator-root", type=Path, default=defaults["generator"])
    return parser.parse_args()


def rewrite_hero_copy(slide: dict[str, Any], subtitle: str, fonts: dict[str, Any]) -> None:
    if str(slide.get("id", "")).zfill(2) != "01":
        return
    for overlay in slide.get("text_overlays", []):
        field = overlay.get("field")
        if field == "hero_title":
            overlay["default_text"] = "Интерьерная картина"
            overlay["font"] = fonts["type-display-01.ttf"]["path"]
        elif field == "hero_subtitle":
            overlay["default_text"] = subtitle
            overlay["font"] = fonts["type-display-01.ttf"]["path"]


def build_project(
    source_project: dict[str, Any],
    profile_id: str,
    profile_templates: dict[str, Any],
    profile_root: Path,
    category: str,
) -> dict[str, Any]:
    project = copy.deepcopy(source_project)
    project["project_name"] = f"HOLSTORY CONTROL PREVIEW {profile_id}"
    project["category"] = category
    project["orientation"] = "Portrait"
    project["input_directory"] = str(profile_root / "input")
    project["output_directory_preview"] = str(profile_root / "output_preview")
    project["output_directory_release"] = str(profile_root / "output_release_BLOCKED")
    project["production_canvas"] = [1200, 1600]
    project["profile_id"] = profile_id
    project["profile_asset_pack_human_qa"] = True
    project["control_preview_only"] = True
    project["release_execution_allowed"] = False
    copy_rules = PROFILE_COPY[profile_id]
    for slide in project.get("slides", []):
        slide_id = str(slide.get("id", "")).zfill(2)
        template = profile_templates["templates"][slide_id]["path"]
        slide["template"] = template
        slide["template_scope"] = "local"
        slide.pop("format_variants", None)
        if slide.get("lighting_template"):
            slide["lighting_template"] = template
            slide["lighting_template_scope"] = "local"
        slide["profile_id"] = profile_id
        slide["asset_pack_id"] = profile_templates["pack_id"]
        rewrite_hero_copy(slide, copy_rules["hero_subtitle"], profile_templates["fonts"])
    return project


def product_record(job: dict[str, Any]) -> dict[str, Any]:
    identity = job["product_identity"]
    facts = job["verified_product_facts"]
    source_labels = job["source_labels"]
    artwork_id = str(job["artwork_id"])
    corporate = (
        {
            "product_id": "PROD-000001",
            "passport_id": "PASS-000001",
            "sku_id": "SKU-000001",
            "variant_id": "VAR-0001",
            "registry_sync": {"product_verified": True, "sku_verified": True},
        }
        if artwork_id == "525"
        else {
            "product_id": None,
            "passport_id": None,
            "sku_id": None,
            "variant_id": None,
            "registry_sync": {"product_verified": False, "sku_verified": False},
        }
    )
    variant = {
        "size": identity["physical_size"],
        "seller_article": identity["seller_article"],
        "wb_article": identity["wb_article"],
        "barcode": identity["barcode"],
        "sku_id": corporate["sku_id"],
        "variant_code": corporate["variant_id"],
        "lifecycle": (
            "published"
            if identity["wb_status"] == "ASSIGNED_EXACT_MATCH"
            else "planned_upload"
        ),
    }
    record = {
        **corporate,
        "artwork_id": artwork_id,
        "seller_article": identity["seller_article"],
        "wb_article": identity["wb_article"],
        "barcode": identity["barcode"],
        "wb_status": identity["wb_status"],
        "category": source_labels["generator_project_category"],
        "orientation": "Portrait",
        "collection": job["profile_id"],
        "collection_approved": True,
        "hero_title": "Интерьерная картина",
        "hero_subtitle": PROFILE_COPY[job["profile_id"]]["hero_subtitle"],
        "available_sizes": [identity["physical_size"]],
        "selected_size": identity["physical_size"],
        "size_variants": [variant],
        "material": facts["base_materials"],
        "canvas_material": facts["canvas_material"],
        "print_technique": facts["print_technique"],
        "package_contents": facts["package_contents"],
        "materials_verified": bool(
            facts["base_materials"]
            and facts["canvas_material"]
            and facts["print_technique"]
        ),
        "package_contents_verified": bool(facts["package_contents"]),
        "canvas_feature": f"Холст: {facts['canvas_material']}",
        "stretch_feature": "Основа: холст, дерево",
        "print_feature": facts["print_technique"],
        "mounting_feature": facts["package_contents"],
        "canvas_feature_verified": bool(facts["canvas_material"]),
        "stretch_feature_verified": bool(facts["base_materials"]),
        "print_feature_verified": bool(facts["print_technique"]),
        "mounting_feature_verified": bool(facts["package_contents"]),
        "gallery_wrap": {
            "full_image_width_cm": 35,
            "full_image_height_cm": 44,
            "wrap_edge_cm_each_side": 1,
            "front_visible_width_cm": 33,
            "front_visible_height_cm": 42,
            "wrap_mode": "CONTINUOUS_SOURCE_IMAGE",
        },
        "brand_safe_verified": False,
        "source_authority": "OWNER_APPROVED_EXCEL_ROWS",
    }
    return record


def build_product_data(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "default": {
            "category": "Картины",
            "orientation": "Portrait",
            "brand_safe_verified": False,
        },
        "artworks": {str(job["artwork_id"]): product_record(job) for job in jobs},
    }


def build_runner(profile_root: Path, generator_root: Path) -> str:
    return f'''from __future__ import annotations

import sys
from pathlib import Path

STAGING_ROOT = Path({str(profile_root)!r})
GENERATOR_ROOT = Path({str(generator_root)!r})
sys.path.insert(0, str(GENERATOR_ROOT))

import hero
import project_generator

hero.ROOT = STAGING_ROOT
project_generator.ROOT = STAGING_ROOT
project_generator.main()
'''


def main() -> None:
    args = parse_args()
    staging_index = load_json(args.staging_index)
    template_manifest = load_json(args.template_manifest)
    source_project = load_json(args.generator_root / "project.json")
    source_config = load_json(args.generator_root / "config.json")
    if staging_index["summary"]["artwork_count"] != 15:
        raise BridgeError("The staging index must contain exactly 15 artworks")
    if template_manifest["template_count"] != 33:
        raise BridgeError("The template manifest must contain exactly 33 profile templates")

    job_summaries = staging_index["jobs"]
    jobs = [load_json(Path(item["job_path"])) for item in job_summaries]
    profiles: dict[str, Any] = {}
    for profile_id, profile_copy in PROFILE_COPY.items():
        profile_jobs = [job for job in jobs if job["profile_id"] == profile_id]
        if len(profile_jobs) != 5:
            raise BridgeError(f"Profile {profile_id} must contain exactly five artworks")
        profile_root = args.output_dir / profile_id
        input_root = profile_root / "input"
        input_root.mkdir(parents=True, exist_ok=True)
        for job in profile_jobs:
            source_path = Path(job["source_image"]["source_path"])
            if not source_path.is_file():
                raise BridgeError(f"Source image is missing: {source_path}")
            shutil.copy2(source_path, input_root / f"{job['artwork_id']}{source_path.suffix.lower()}")

        profile_templates = template_manifest["profiles"][profile_id]
        category = next(
            (
                str(job["source_labels"]["generator_project_category"])
                for job in profile_jobs
                if job["source_labels"]["generator_project_category"]
            ),
            "Картины",
        )
        project = build_project(
            source_project,
            profile_id,
            profile_templates,
            profile_root,
            category,
        )
        config = copy.deepcopy(source_config)
        config["template_path"] = profile_templates["templates"]["01"]["path"]
        config["physical_front_width"] = 35.0
        config["physical_front_height"] = 44.0
        config["wrap_thickness"] = 1.0
        config["expected_input_ratio"] = 35.0 / 44.0
        config["profile_id"] = profile_id
        config["profile_asset_pack_id"] = profile_templates["pack_id"]
        config["control_preview_only"] = True
        config["release_execution_allowed"] = False
        product_data = build_product_data(profile_jobs)
        write_json_atomic(profile_root / "project.json", project)
        write_json_atomic(profile_root / "config.json", config)
        write_json_atomic(profile_root / "product_data.json", product_data)
        runner_path = profile_root / "run_profile_preview.py"
        runner_path.write_text(
            build_runner(profile_root, args.generator_root),
            encoding="utf-8",
            newline="\n",
        )
        representative = profile_copy["representative_artwork_id"]
        profiles[profile_id] = {
            "profile_root": str(profile_root),
            "artwork_ids": [str(job["artwork_id"]) for job in profile_jobs],
            "representative_artwork_id": representative,
            "runner": str(runner_path),
            "control_preview_command": [
                str(runner_path),
                "--mode",
                "preview",
                "--artworks",
                representative,
                "--brand-verified",
            ],
            "release_execution_allowed": False,
        }

    manifest = {
        "schema_version": "1.0",
        "artifact_type": "HOLSTORY_PROFILE_AWARE_HEROGENERATOR_BRIDGE_MANIFEST",
        "artifact_status": "COMPLETE_3_ISOLATED_PROFILE_PREVIEW_WORKSPACES",
        "live_generator_root": str(args.generator_root),
        "live_generator_mode": "READ_ONLY",
        "staging_index": str(args.staging_index),
        "template_manifest": str(args.template_manifest),
        "profile_count": len(profiles),
        "artwork_count": sum(len(profile["artwork_ids"]) for profile in profiles.values()),
        "control_preview_generation_allowed": True,
        "release_execution_allowed": False,
        "wb_upload_allowed": False,
        "profiles": profiles,
    }
    write_json_atomic(args.output_dir / "bridge_manifest.json", manifest)
    print(
        json.dumps(
            {
                "profile_count": manifest["profile_count"],
                "artwork_count": manifest["artwork_count"],
                "control_preview_generation_allowed": True,
                "release_execution_allowed": False,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
