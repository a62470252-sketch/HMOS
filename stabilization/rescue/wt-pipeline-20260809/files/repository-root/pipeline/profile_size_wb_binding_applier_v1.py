from __future__ import annotations

import argparse
import copy
import json
import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

PROFILES = {
    "GP-CEREMONIAL-FIGURE-01": [518, 510, 525, 512, 966],
    "GP-LIGHT-LARGE-FLORAL-01": [1101, 2008, 1136, 396, 598],
    "GP-URBAN-REFLECTIONS-01": [1048, 1042, 1047, 1050, 1043],
}
SELLER = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b \u043f\u0440\u043e\u0434\u0430\u0432\u0446\u0430"
WB_ARTICLE = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b WB"
BARCODE = "\u0411\u0430\u0440\u043a\u043e\u0434"
BARCODES = "\u0411\u0430\u0440\u043a\u043e\u0434\u044b"
CYR_X = "\u0445"
TIMES = "\u00d7"
NOT_ASSIGNED = "\u043d\u0435 \u043f\u0440\u0438\u0441\u0432\u043e\u0435\u043d"
ARTICLE_RE = re.compile(r"^\s*([^\d(]+?)\s*\(?(\d+)\)?")
SIZE_RE = re.compile(r"(\d+)\s*[\u0445x\u00d7]\s*(\d+)", re.I)
ORIENTATION = {"VERTICAL": "Portrait", "SQUARE": "Square", "HORIZONTAL": "Landscape"}
CANONICAL_REGISTRY = (
    "C:\\Users\\anna-\\OneDrive\\\u0414\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u044b\\HMOS_RAW HMOS SORTED\\registry\\"
    "HMOS_Product_Master_Registry_v1.1.xlsx"
)
CANONICAL_HASH = "9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9"


def scalar(value):
    if value in (None, ""):
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def parse_article(value, targets):
    article = scalar(value)
    if not article:
        return None
    identity = ARTICLE_RE.match(article)
    sizes = SIZE_RE.findall(article)
    if not identity or not sizes:
        return None
    artwork_id = int(identity.group(2))
    if artwork_id not in targets:
        return None
    width, height = map(int, sizes[-1])
    artwork_format = "VERTICAL" if height > width else "SQUARE" if height == width else "HORIZONTAL"
    return {
        "artwork_id": artwork_id,
        "seller_type": identity.group(1).strip(" ()"),
        "seller_article": article,
        "width_cm": width,
        "height_cm": height,
        "source_size": f"{width}{CYR_X}{height}",
        "size": f"{width}{TIMES}{height}",
        "format": artwork_format,
    }


def scan(path, role, targets):
    workbook = load_workbook(path, read_only=True, data_only=True)
    records = []
    try:
        for sheet in workbook.worksheets:
            rows = sheet.iter_rows(values_only=True)
            header = None
            header_row = 0
            for row_number, row in enumerate(rows, 1):
                candidate = {scalar(value): index for index, value in enumerate(row) if scalar(value)}
                if SELLER in candidate:
                    header, header_row = candidate, row_number
                    break
                if row_number >= 40:
                    break
            if not header:
                continue
            seller_col = header[SELLER]
            wb_col = header.get(WB_ARTICLE)
            barcode_col = header.get(BARCODE, header.get(BARCODES))
            for row_number, row in enumerate(rows, header_row + 1):
                if seller_col >= len(row):
                    continue
                item = parse_article(row[seller_col], targets)
                if not item:
                    continue
                item.update({
                    "source_role": role,
                    "source_path": str(path.resolve()),
                    "source_file": path.name,
                    "source_sheet": sheet.title,
                    "source_row": row_number,
                    "wb_article": scalar(row[wb_col]) if wb_col is not None and wb_col < len(row) else None,
                    "barcode": scalar(row[barcode_col]) if barcode_col is not None and barcode_col < len(row) else None,
                })
                records.append(item)
    finally:
        workbook.close()
    return records


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def renderer_override():
    return """from __future__ import annotations

import copy

NOT_ASSIGNED = "\\u043d\\u0435 \\u043f\\u0440\\u0438\\u0441\\u0432\\u043e\\u0435\\u043d"
CM = "\\u0441\\u043c"


def install(module):
    original = module.render_sizes_hmos
    if getattr(original, "_holstory_wb_binding_v1", False):
        return

    def render_with_exact_wb(template, product, slide):
        display_product = copy.deepcopy(product)
        display_slide = copy.deepcopy(slide)
        for variant in display_product.get("size_variants", []):
            variant["size"] = f'{variant.get("size", "")} {CM}'.strip()
            if not variant.get("wb_article"):
                variant["wb_article"] = NOT_ASSIGNED
        current = display_slide.get("current_size_variant")
        if isinstance(current, dict):
            current["size"] = f'{current.get("size", "")} {CM}'.strip()
            if not current.get("wb_article"):
                current["wb_article"] = NOT_ASSIGNED
        return original(template, display_product, display_slide)

    render_with_exact_wb._holstory_wb_binding_v1 = True
    module.render_sizes_hmos = render_with_exact_wb
"""


def runner_source(workspace):
    generator = Path(
        "C:\\Users\\anna-\\Documents\\Codex\\2026-08-04\\herogenerator-v0-6-1\\work\\"
        "HeroGenerator_v0.6.1_candidate"
    )
    return f"""from __future__ import annotations

import sys
from pathlib import Path

STAGING_ROOT = Path({str(workspace)!r})
GENERATOR_ROOT = Path({str(generator)!r})
sys.path.insert(0, str(GENERATOR_ROOT))

import hero
import project_generator
from holstory_size_renderer_override import install as install_size_renderer_override

hero.ROOT = STAGING_ROOT
project_generator.ROOT = STAGING_ROOT
install_size_renderer_override(project_generator)
project_generator.main()
"""


def build(args):
    targets = {item for values in PROFILES.values() for item in values}
    profile_for = {item: profile for profile, values in PROFILES.items() for item in values}

    upload_records = []
    for workbook in sorted(args.upload_dir.glob("*.xlsx")):
        upload_records.extend(scan(workbook, "PRODUCT_UPLOAD_EXCEL", targets))
    wb_records = scan(args.wb_export, "WB_CABINET_EXPORT", targets)

    upload_by_article = {}
    for item in upload_records:
        article = item["seller_article"]
        previous = upload_by_article.get(article)
        if previous and (
            previous["artwork_id"], previous["source_size"], previous["format"]
        ) != (item["artwork_id"], item["source_size"], item["format"]):
            raise ValueError(f"Conflicting upload rows: {article}")
        upload_by_article[article] = item

    wb_by_article = {}
    for item in wb_records:
        article = item["seller_article"]
        if article not in upload_by_article:
            continue
        previous = wb_by_article.get(article)
        if previous and (previous.get("wb_article"), previous.get("barcode")) != (
            item.get("wb_article"), item.get("barcode")
        ):
            raise ValueError(f"Conflicting WB rows: {article}")
        wb_by_article[article] = item

    grouped = defaultdict(lambda: defaultdict(list))
    for item in upload_by_article.values():
        grouped[item["artwork_id"]][item["format"]].append(item)
    missing = sorted(targets - set(grouped))
    if missing:
        raise ValueError(f"Selected artworks missing from upload files: {missing}")

    bindings = {}
    for artwork_id in sorted(targets):
        formats = grouped[artwork_id]
        if len(formats) != 1:
            raise ValueError(
                f"Artwork {artwork_id} has {sorted(formats)}; separate format workspaces are required"
            )
        artwork_format, rows = next(iter(formats.items()))
        rows.sort(key=lambda row: (row["width_cm"], row["height_cm"]))
        if len(rows) != 6:
            raise ValueError(
                f"Artwork {artwork_id} format {artwork_format} has {len(rows)} sizes, expected 6"
            )
        variants = []
        for row in rows:
            wb = wb_by_article.get(row["seller_article"])
            wb_number = wb.get("wb_article") if wb else None
            barcode = wb.get("barcode") if wb else None
            sources = [{
                "source_role": "PRODUCT_UPLOAD_EXCEL",
                "path": row["source_path"],
                "sheet": row["source_sheet"],
                "row": row["source_row"],
            }]
            if wb:
                sources.append({
                    "source_role": "WB_CABINET_EXPORT",
                    "path": wb["source_path"],
                    "sheet": wb["source_sheet"],
                    "row": wb["source_row"],
                })
            variants.append({
                "size": row["size"],
                "source_size": row["source_size"],
                "format": artwork_format,
                "seller_article": row["seller_article"],
                "wb_article": wb_number,
                "barcode": barcode,
                "verified": True,
                "wb_verified": bool(wb_number),
                "source": "PRODUCT_UPLOAD_EXCEL_PLUS_EXACT_WB_JOIN",
                "lifecycle": "published" if wb_number else "future",
                "release_allowed": False,
                "release_blocker": (
                    "PENDING_PRODUCT_SKU_AND_RELEASE_GATES"
                    if wb_number else "WB_ARTICLE_NOT_ASSIGNED_YET"
                ),
                "source_records": sources,
            })
        bindings[artwork_id] = {
            "profile_id": profile_for[artwork_id],
            "format": artwork_format,
            "orientation": ORIENTATION[artwork_format],
            "variants": variants,
        }

    for profile, artwork_ids in PROFILES.items():
        workspace = args.staging_root / "generator_profiles" / profile
        project_path = workspace / "project.json"
        products_path = workspace / "product_data.json"
        project = json.loads(project_path.read_text(encoding="utf-8-sig"))
        products = json.loads(products_path.read_text(encoding="utf-8-sig"))
        artworks = products["artworks"]

        for artwork_id in artwork_ids:
            key = str(artwork_id)
            product = copy.deepcopy(artworks[key])
            binding = bindings[artwork_id]
            old_variants = {
                str(item.get("seller_article")): item for item in product.get("size_variants", [])
            }
            variants = copy.deepcopy(binding["variants"])
            for variant in variants:
                old = old_variants.get(variant["seller_article"], {})
                if (
                    old.get("sku_id")
                    and product.get("registry_sync", {}).get("sku_verified")
                    and variant.get("wb_article")
                ):
                    variant["sku_id"] = old.get("sku_id")
                    variant["variant_code"] = old.get("variant_code")
            product["orientation"] = binding["orientation"]
            product["artwork_format"] = binding["format"]
            product["available_sizes"] = [item["size"] for item in variants]
            product["size_variants"] = variants
            selected_article = str(product.get("seller_article") or "")
            selected = next(
                (item for item in variants if item["seller_article"] == selected_article),
                variants[0],
            )
            product["selected_size"] = selected["size"]
            product["seller_article"] = selected["seller_article"]
            product["wb_article"] = selected.get("wb_article")
            product["barcode"] = selected.get("barcode")
            product["wb_status"] = (
                "ASSIGNED_EXACT_MATCH" if selected.get("wb_article") else "WB_NOT_ASSIGNED_YET"
            )
            product["source_authority"] = "PRODUCT_UPLOAD_EXCEL_PLUS_EXACT_WB_EXPORT_JOIN"
            artworks[key] = product

        project["size_variant_sources"] = []
        project["product_registry"] = CANONICAL_REGISTRY
        project["product_registry_expected_sha256"] = CANONICAL_HASH
        project["size_binding"] = {
            "version": "1.0",
            "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
            "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
            "wb_identity_source": "WB_CABINET_EXPORT",
            "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
            "legacy_repository_size_sources_disabled": True,
            "release_execution_allowed": False,
        }
        write_json(project_path, project)
        write_json(products_path, products)
        (workspace / "holstory_size_renderer_override.py").write_text(
            renderer_override(), encoding="utf-8"
        )
        (workspace / "run_profile_preview.py").write_text(
            runner_source(workspace), encoding="utf-8"
        )
        write_json(workspace / "size_wb_binding_manifest.json", {
            "version": "1.0",
            "profile_id": profile,
            "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
            "artworks": {
                str(item): {
                    "format": bindings[item]["format"],
                    "size_count": 6,
                    "media_master_count": 16,
                    "wb_assigned_count": sum(
                        bool(row.get("wb_article")) for row in bindings[item]["variants"]
                    ),
                    "wb_not_assigned_count": sum(
                        not row.get("wb_article") for row in bindings[item]["variants"]
                    ),
                }
                for item in artwork_ids
            },
            "legacy_repository_size_sources_disabled": True,
            "release_execution_allowed": False,
        })

    artwork_rows = []
    for artwork_id in [item for values in PROFILES.values() for item in values]:
        binding = bindings[artwork_id]
        artwork_rows.append({
            "artwork_id": artwork_id,
            "group_profile_id": binding["profile_id"],
            "confirmed_formats": [binding["format"]],
            "media_master_assets": 16,
            "size_records": [{
                "size_cm": item["source_size"],
                "display_size_cm": item["size"],
                "seller_article": item["seller_article"],
                "wb_article": item["wb_article"],
                "barcode": item["barcode"],
                "wb_status": (
                    "ASSIGNED_EXACT_MATCH" if item["wb_article"] else "WB_NOT_ASSIGNED_YET"
                ),
                "source_records": item["source_records"],
            } for item in binding["variants"]],
        })

    assigned = sum(
        bool(item["wb_article"])
        for binding in bindings.values()
        for item in binding["variants"]
    )
    matrix = {
        "document_type": "HOLSTORY_SELECTED_15_FORMAT_SIZE_WB_MATRIX",
        "version": "1.0",
        "status": "AUTHORITATIVE_SOURCE_BOUND",
        "sources": {
            "product_upload_directory": str(args.upload_dir.resolve()),
            "wb_export": str(args.wb_export.resolve()),
            "product_scope_authority": "PRODUCT_UPLOAD_EXCEL",
            "wb_identity_authority": "WB_CABINET_EXPORT",
            "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
            "absence_from_wb_export": (
                "The product exists in the upload set but is not uploaded or has no WB article yet."
            ),
        },
        "summary": {
            "selected_artworks": 15,
            "product_size_records": 90,
            "formats_found": ["VERTICAL"],
            "sizes_per_artwork_format": 6,
            "media_master_assets_per_artwork_format": 16,
            "total_media_master_assets": 240,
            "release_assets_per_sku": 11,
            "wb_exact_matches": assigned,
            "wb_not_assigned_yet": 90 - assigned,
        },
        "artworks": artwork_rows,
    }
    write_json(args.pipeline_dir / "selected_15_format_size_wb_matrix_v1.0.json", matrix)

    architecture = {
        "document_type": "HOLSTORY_PROFILE_MEDIA_MASTER_ARCHITECTURE_CONFIRMATION",
        "version": "1.0",
        "status": "USER_CONFIRMED",
        "rules": {
            "finished_card_canvas": "1200x1600 px, 3:4",
            "separate_set_per_artwork_format": True,
            "media_master_assets_per_artwork_format": 16,
            "format_specific_shared_assets": 10,
            "size_specific_assets": 6,
            "release_assets_per_sku": 11,
            "sku_assembly": "10 shared cards from the exact format plus 1 exact size card",
            "shape_fidelity": "Vertical is vertical, square is square, horizontal is horizontal",
            "no_aspect_ratio_substitution": True,
            "size_card": "Show physical size in cm, exact seller article, and exact WB article below it",
            "missing_wb_article": "Show not assigned in Preview and block final Release",
            "seller_article_spelling": "Preserve exact source spelling including Cyrillic \u0445",
        },
        "source_policy": {
            "product_format_size_and_seller_article": "PRODUCT_UPLOAD_EXCEL_ONLY",
            "wb_article_and_barcode": "WB_CABINET_EXPORT_ONLY",
            "join": "EXACT_FULL_SELLER_ARTICLE_ONLY",
            "wb_export_is_subset": True,
        },
        "source_matrix": "pipeline/selected_15_format_size_wb_matrix_v1.0.json",
        "release_execution_allowed": False,
    }
    write_json(
        args.pipeline_dir / "profile_media_master_architecture_confirmation_v1.0.json",
        architecture,
    )

    summary = {
        "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
        "profiles": 3,
        "artworks": 15,
        "size_variants": 90,
        "media_master_assets": 240,
        "wb_assigned": assigned,
        "wb_not_assigned": 90 - assigned,
        "legacy_repository_size_sources_disabled": True,
        "release_execution_allowed": False,
    }
    write_json(args.staging_root / "size_wb_binding_summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upload-dir", type=Path, required=True)
    parser.add_argument("--wb-export", type=Path, required=True)
    parser.add_argument("--staging-root", type=Path, required=True)
    parser.add_argument("--pipeline-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


