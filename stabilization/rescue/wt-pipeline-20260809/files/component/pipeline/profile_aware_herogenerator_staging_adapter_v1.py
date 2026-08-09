from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
DEFAULT_CONTRACT = ROOT / "profile_aware_herogenerator_staging_contract_v1.0.json"
DEFAULT_RENDER_PLAN = ROOT / "render_plan_dry_run_15x11_candidate_v0.1.json"

ARTICLE_PATTERNS = (
    re.compile(r"^(?P<kind>КИД|КИ|КТ)(?P<artwork_id>\d+)\((?P<width>\d+)х(?P<height>\d+)\)$"),
    re.compile(r"^(?P<kind>КИД|КИ|КТ)\((?P<artwork_id>\d+)\)(?P<width>\d+)х(?P<height>\d+)$"),
)


class StagingError(RuntimeError):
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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def exact_identifier(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def parse_seller_article(article: str) -> dict[str, Any]:
    for pattern in ARTICLE_PATTERNS:
        match = pattern.fullmatch(article)
        if match:
            fields = match.groupdict()
            size = f"{fields['width']}х{fields['height']}"
            if "х" not in article or "x" in article or "×" in article:
                raise StagingError(f"Seller article uses a forbidden size separator: {article!r}")
            return {
                "product_type_code": fields["kind"],
                "artwork_id": fields["artwork_id"],
                "size": size,
                "width_cm": int(fields["width"]),
                "height_cm": int(fields["height"]),
            }
    raise StagingError(f"Unsupported seller article format; exact source value was preserved: {article!r}")


def find_header(ws: Any, required: tuple[str, ...], optional: tuple[str, ...]) -> tuple[int, dict[str, int]]:
    wanted = set(required) | set(optional)
    for row_number in range(1, min(ws.max_row, 20) + 1):
        row = next(ws.iter_rows(min_row=row_number, max_row=row_number, max_col=200, values_only=True))
        columns: dict[str, int] = {}
        for column_number, value in enumerate(row, 1):
            if isinstance(value, str):
                label = value.strip()
                if label in wanted and label not in columns:
                    columns[label] = column_number
        if all(label in columns for label in required):
            return row_number, columns
    raise StagingError(f"Required columns were not found in sheet {ws.title!r}: {required!r}")


def read_source_rows(
    path: Path,
    required: tuple[str, ...],
    optional: tuple[str, ...],
) -> list[dict[str, Any]]:
    if not path.is_file():
        raise StagingError(f"Source workbook does not exist: {path}")
    workbook = load_workbook(path, read_only=True, data_only=True)
    if "Товары" not in workbook.sheetnames:
        raise StagingError(f"Sheet 'Товары' does not exist in {path}")
    sheet = workbook["Товары"]
    header_row, columns = find_header(sheet, required, optional)
    selected_columns = {
        name: column
        for name, column in columns.items()
        if name in set(required) | set(optional)
    }
    max_column = max(selected_columns.values())
    rows: list[dict[str, Any]] = []
    for row_number, values in enumerate(
        sheet.iter_rows(min_row=header_row + 1, max_col=max_column, values_only=True),
        header_row + 1,
    ):
        record = {name: values[column - 1] for name, column in selected_columns.items()}
        article = record.get("Артикул продавца")
        if article is None:
            continue
        record["Артикул продавца"] = str(article)
        record["__source_row__"] = row_number
        rows.append(record)
    workbook.close()
    return rows


def index_exact(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        result.setdefault(row["Артикул продавца"], []).append(row)
    return result


def selected_profile_map(contract: dict[str, Any]) -> dict[str, str]:
    result: dict[str, str] = {}
    for profile in contract["confirmed_profiles"]:
        for artwork_id in profile["artwork_ids"]:
            artwork_id = str(artwork_id)
            if artwork_id in result:
                raise StagingError(f"Artwork {artwork_id} appears in more than one profile")
            result[artwork_id] = profile["profile_id"]
    if len(result) != 15:
        raise StagingError(f"Expected exactly 15 selected artworks, found {len(result)}")
    if "966" not in result or "965" in result:
        raise StagingError("Selection must contain 966 and must not contain 965")
    return result


def resolve_selected_products(
    product_rows: list[dict[str, Any]],
    profile_by_artwork: dict[str, str],
    required_size: str,
) -> dict[str, dict[str, Any]]:
    matches: dict[str, list[dict[str, Any]]] = {
        artwork_id: [] for artwork_id in profile_by_artwork
    }
    for row in product_rows:
        article = row["Артикул продавца"]
        try:
            parsed = parse_seller_article(article)
        except StagingError:
            continue
        artwork_id = parsed["artwork_id"]
        if artwork_id in matches and parsed["size"] == required_size:
            matches[artwork_id].append({"row": row, "parsed": parsed})
    resolved: dict[str, dict[str, Any]] = {}
    for artwork_id, candidates in matches.items():
        if len(candidates) != 1:
            raise StagingError(
                f"Artwork {artwork_id} must have exactly one exact {required_size} source row; "
                f"found {len(candidates)}"
            )
        resolved[artwork_id] = candidates[0]
    return resolved


def clean_slide(
    slide: dict[str, Any],
    assets: list[str],
    human_asset_pack_qa_approved: bool,
) -> dict[str, Any]:
    result = copy.deepcopy(slide)
    result.pop("inherits_plan_blockers", None)
    result.pop("plan_status", None)
    result["profile_asset_files"] = assets
    result["staging_status"] = (
        "DATA_BOUND_ASSETS_HUMAN_QA_APPROVED"
        if human_asset_pack_qa_approved
        else "DATA_BOUND_ASSETS_PENDING_HUMAN_QA"
    )
    return result


def default_paths() -> dict[str, Path]:
    workspace = Path(
        os.environ.get(
            "HOLSTORY_WORKSPACE",
            Path.home() / "OneDrive" / "Документы" / "HMOS_RAW HMOS SORTED",
        )
    )
    return {
        "products": Path(
            os.environ.get(
                "HOLSTORY_PRODUCTS_XLSX",
                workspace
                / "HOLSTORY_LOCAL_SOURCE_VAULT"
                / "2026-08-09"
                / "planned_upload_catalogs"
                / "35х44 обновлённый.xlsx",
            )
        ),
        "wb": Path(
            os.environ.get(
                "HOLSTORY_WB_EXPORT_XLSX",
                Path.home()
                / "Desktop"
                / "аналитика с ВБ параметры"
                / "28.07.2026_12.08_Картины.xlsx",
            )
        ),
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
        "output": Path(
            os.environ.get(
                "HOLSTORY_STAGING_OUTPUT",
                workspace / "HOLSTORY_LOCAL_GENERATION_STAGING" / "profile-aware-v1",
            )
        ),
    }


def parse_args() -> argparse.Namespace:
    defaults = default_paths()
    parser = argparse.ArgumentParser(
        description="Build local profile-aware HeroGenerator staging jobs without rendering images"
    )
    parser.add_argument("--products-xlsx", type=Path, default=defaults["products"])
    parser.add_argument("--wb-export-xlsx", type=Path, default=defaults["wb"])
    parser.add_argument("--generator-root", type=Path, default=defaults["generator"])
    parser.add_argument("--output-dir", type=Path, default=defaults["output"])
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--render-plan", type=Path, default=DEFAULT_RENDER_PLAN)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    contract = load_json(args.contract)
    render_plan = load_json(args.render_plan)
    profile_by_artwork = selected_profile_map(contract)
    forbidden = {str(value) for value in contract["forbidden_artwork_ids"]}
    if forbidden & set(profile_by_artwork):
        raise StagingError(
            f"Forbidden artwork IDs are selected: {sorted(forbidden & set(profile_by_artwork))}"
        )

    required_generator_files = (
        "project_generator.py",
        "hero.py",
        "project.json",
        "config.json",
        "product_data.json",
    )
    missing_generator_files = [
        name for name in required_generator_files if not (args.generator_root / name).is_file()
    ]
    if missing_generator_files:
        raise StagingError(f"Read-only generator source is incomplete: {missing_generator_files}")

    product_rows = read_source_rows(
        args.products_xlsx,
        required=("Артикул продавца",),
        optional=(
            "Наименование",
            "Категория продавца",
            "Бренд",
            "Комплектация",
            "Материал основы картины",
            "Материал холста",
            "Техника исполнения картины",
            "Количество картин",
            "Размер картины",
            "Особенности картины",
            "Тип картины",
            "Хрупкость",
        ),
    )
    wb_rows = read_source_rows(
        args.wb_export_xlsx,
        required=("Артикул продавца", "Артикул WB", "Баркод"),
        optional=("Наименование", "Категория продавца", "Бренд"),
    )
    products = resolve_selected_products(
        product_rows,
        profile_by_artwork,
        contract["source_authority"]["seller_article_size_token"],
    )
    wb_by_article = index_exact(wb_rows)
    plan_by_artwork = {
        str(plan["artwork_id"]): plan for plan in render_plan["plans"]
    }

    jobs: list[dict[str, Any]] = []
    for artwork_id in profile_by_artwork:
        profile_id = profile_by_artwork[artwork_id]
        product_match = products[artwork_id]
        product_row = product_match["row"]
        parsed = product_match["parsed"]
        seller_article = product_row["Артикул продавца"]
        wb_matches = wb_by_article.get(seller_article, [])
        if len(wb_matches) > 1:
            raise StagingError(
                f"Exact seller-article join for {seller_article!r} returned duplicate WB rows; "
                f"found {len(wb_matches)}"
            )
        wb_row = wb_matches[0] if wb_matches else None
        wb_article = exact_identifier(wb_row.get("Артикул WB")) if wb_row else None
        barcode = exact_identifier(wb_row.get("Баркод")) if wb_row else None
        if wb_row and (not wb_article or not barcode):
            raise StagingError(
                f"The existing WB row has an empty WB article or barcode for {seller_article!r}"
            )
        wb_status = "ASSIGNED_EXACT_MATCH" if wb_row else "WB_NOT_ASSIGNED_YET"
        if artwork_id not in plan_by_artwork:
            raise StagingError(f"The 11-slide source contract is missing artwork {artwork_id}")

        pack = contract["asset_packs"][profile_id]
        pack_root = ROOT / pack["relative_root"]
        slide_assets = contract["slide_asset_bindings"]
        slides = [
            clean_slide(
                slide,
                slide_assets[f"{int(slide['sequence']):02d}"],
                bool(pack["human_visual_qa"]),
            )
            for slide in plan_by_artwork[artwork_id]["slides"]
        ]
        if len(slides) != 11:
            raise StagingError(f"Artwork {artwork_id} must have exactly 11 slide jobs")

        wb_category = exact_identifier(wb_row.get("Категория продавца")) if wb_row else None
        planned_category = exact_identifier(product_row.get("Категория продавца"))
        job = {
            "schema_version": "1.0",
            "artifact_type": "HOLSTORY_PROFILE_AWARE_HEROGENERATOR_STAGING_JOB",
            "job_status": "DATA_BOUND_ASSETS_APPROVED_PROFILE_BRIDGE_PENDING_NO_RENDER",
            "artwork_id": artwork_id,
            "profile_id": profile_id,
            "product_identity": {
                "seller_article": seller_article,
                "product_type_code": parsed["product_type_code"],
                "physical_size": parsed["size"],
                "width_cm": parsed["width_cm"],
                "height_cm": parsed["height_cm"],
                "wb_article": wb_article,
                "barcode": barcode,
                "wb_status": wb_status,
                "planned_upload_source_row": product_row["__source_row__"],
                "wb_export_source_row": wb_row["__source_row__"] if wb_row else None,
                "join_method": (
                    "EXACT_FULL_SELLER_ARTICLE"
                    if wb_row
                    else "NO_EXACT_WB_ROW_PRODUCT_NOT_UPLOADED_YET"
                ),
                "seller_article_normalized": False,
            },
            "source_labels": {
                "planned_product_name": exact_identifier(product_row.get("Наименование")),
                "planned_category": planned_category,
                "wb_product_name": (
                    exact_identifier(wb_row.get("Наименование")) if wb_row else None
                ),
                "wb_category": wb_category,
                "generator_project_category": wb_category or planned_category,
            },
            "verified_product_facts": {
                "package_contents": exact_identifier(product_row.get("Комплектация")),
                "base_materials": exact_identifier(
                    product_row.get("Материал основы картины")
                ),
                "canvas_material": exact_identifier(product_row.get("Материал холста")),
                "print_technique": exact_identifier(
                    product_row.get("Техника исполнения картины")
                ),
                "item_count": exact_identifier(product_row.get("Количество картин")),
                "source_size_label": exact_identifier(product_row.get("Размер картины")),
                "features": exact_identifier(product_row.get("Особенности картины")),
                "painting_type": exact_identifier(product_row.get("Тип картины")),
                "fragility": exact_identifier(product_row.get("Хрупкость")),
                "authority": "PLANNED_UPLOAD_WORKBOOK_EXACT_SOURCE_ROW",
                "source_row": product_row["__source_row__"],
            },
            "source_image": copy.deepcopy(
                plan_by_artwork[artwork_id]
                .get("data_evidence", {})
                .get("source_image", {})
            ),
            "profile_asset_pack": {
                "pack_id": pack["pack_id"],
                "pack_root": str(pack_root),
                "pack_sha256": pack["pack_sha256"],
                "asset_count": pack["asset_count"],
                "human_visual_qa": pack["human_visual_qa"],
            },
            "card_and_product_geometry": copy.deepcopy(
                contract["card_and_product_geometry"]
            ),
            "generator_binding": {
                "generator_root": str(args.generator_root),
                "generator_root_mode": "READ_ONLY",
                "replace_single_category_default": True,
                "profile_id": profile_id,
                "profile_asset_root": str(pack_root),
                "control_preview_execution_allowed": bool(pack["human_visual_qa"]),
                "render_execution_allowed": False,
            },
            "slides": slides,
            "release": {
                "image_generation_performed": False,
                "technical_qa_passed": False,
                "human_visual_qa_passed": False,
                "release_gate_passed": False,
                "wb_package_allowed": False,
            },
        }
        job_path = args.output_dir / profile_id / artwork_id / "staging_job.json"
        write_json_atomic(job_path, job)
        jobs.append(
            {
                "artwork_id": artwork_id,
                "profile_id": profile_id,
                "seller_article": seller_article,
                "wb_article": wb_article,
                "barcode": barcode,
                "wb_status": wb_status,
                "slide_count": len(slides),
                "job_path": str(job_path),
            }
        )

    index = {
        "schema_version": "1.0",
        "artifact_type": "HOLSTORY_PROFILE_AWARE_HEROGENERATOR_STAGING_INDEX",
        "artifact_status": "COMPLETE_15_X_11_DATA_BOUND_NO_RENDER",
        "source_files": {
            "planned_upload_workbook": {
                "path": str(args.products_xlsx),
                "sha256": sha256_file(args.products_xlsx),
            },
            "wb_store_export": {
                "path": str(args.wb_export_xlsx),
                "sha256": sha256_file(args.wb_export_xlsx),
            },
        },
        "generator": {
            "path": str(args.generator_root),
            "mode": "READ_ONLY",
            "execution_performed": False,
        },
        "summary": {
            "artwork_count": len(jobs),
            "profile_count": len({job["profile_id"] for job in jobs}),
            "slides_per_artwork": 11,
            "total_slide_jobs": sum(job["slide_count"] for job in jobs),
            "exact_product_source_matches": len(jobs),
            "exact_wb_export_matches": sum(
                job["wb_status"] == "ASSIGNED_EXACT_MATCH" for job in jobs
            ),
            "wb_not_assigned_yet": sum(
                job["wb_status"] == "WB_NOT_ASSIGNED_YET" for job in jobs
            ),
            "image_generation_performed": False,
        },
        "jobs": jobs,
        "next_gate": "PROFILE_AWARE_HEROGENERATOR_BRIDGE_IMPLEMENTATION",
    }
    write_json_atomic(args.output_dir / "staging_index.json", index)
    print(json.dumps(index["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
