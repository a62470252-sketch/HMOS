from __future__ import annotations

import argparse
import copy
import json
import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook


SELLER_HEADER = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b \u043f\u0440\u043e\u0434\u0430\u0432\u0446\u0430"
WB_HEADER = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b WB"
BARCODE_HEADER = "\u0411\u0430\u0440\u043a\u043e\u0434"
BARCODES_HEADER = "\u0411\u0430\u0440\u043a\u043e\u0434\u044b"
CYRILLIC_X = "\u0445"
MULTIPLICATION_SIGN = "\u00d7"
WB_NOT_ASSIGNED_RU = "\u043d\u0435 \u043f\u0440\u0438\u0441\u0432\u043e\u0435\u043d"

ARTICLE_RE = re.compile(r"^\s*([^\d(]+?)\s*\(?(\d+)\)?")
SIZE_RE = re.compile(r"(\d+)\s*[\u0445x\u00d7]\s*(\d+)", re.IGNORECASE)

FORMAT_ORIENTATION = {
    "VERTICAL": "Portrait",
    "SQUARE": "Square",
    "HORIZONTAL": "Landscape",
}

CANONICAL_REGISTRY = (
    "C:\\Users\\anna-\\OneDrive\\\u0414\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u044b\\HMOS_RAW HMOS SORTED\\registry\\"
    "HMOS_Product_Master_Registry_v1.1.xlsx"
)
CANONICAL_REGISTRY_SHA256 = "9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9"
BINDING_APPLY_LIFECYCLE = "BLOCKED_PENDING_TRANSACTIONAL_APPLIER"


def _enforce_apply_lock(*, validate_only: bool) -> None:
    """Allow read-only validation while blocking partial workspace writes."""

    if not validate_only:
        raise RuntimeError(
            "binding apply is blocked until local locators, all-profile prevalidation, "
            "and transactional writes are implemented and independently verified"
        )


def _scalar(value: object) -> str | None:
    if value in (None, ""):
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _seller_article_identity(value: object) -> str | None:
    """Preserve the exact seller-article identity without normalization."""

    if value is None:
        return None
    if isinstance(value, str):
        return value if value != "" else None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _parse_article(value: object, target_ids: set[int]) -> dict | None:
    article = _seller_article_identity(value)
    if not article:
        return None
    id_match = ARTICLE_RE.match(article)
    sizes = SIZE_RE.findall(article)
    if not id_match or not sizes:
        return None
    artwork_id = int(id_match.group(2))
    if artwork_id not in target_ids:
        return None
    width_cm, height_cm = map(int, sizes[-1])
    if height_cm > width_cm:
        artwork_format = "VERTICAL"
    elif height_cm == width_cm:
        artwork_format = "SQUARE"
    else:
        artwork_format = "HORIZONTAL"
    return {
        "artwork_id": artwork_id,
        "seller_type": id_match.group(1).strip(" ()"),
        "seller_article": article,
        "width_cm": width_cm,
        "height_cm": height_cm,
        "source_size": f"{width_cm}{CYRILLIC_X}{height_cm}",
        "display_size": f"{width_cm}{MULTIPLICATION_SIGN}{height_cm}",
        "format": artwork_format,
    }


def _header_map(row: tuple[object, ...]) -> dict[str, int]:
    return {text: index for index, value in enumerate(row) if (text := _scalar(value))}


def _scan_workbook(
    path: Path,
    target_ids: set[int],
    source_role: str,
) -> list[dict]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    records: list[dict] = []
    try:
        for worksheet in workbook.worksheets:
            rows = worksheet.iter_rows(values_only=True)
            header: dict[str, int] | None = None
            header_row = 0
            for row_number, row in enumerate(rows, start=1):
                candidate = _header_map(row)
                if SELLER_HEADER in candidate:
                    header = candidate
                    header_row = row_number
                    break
                if row_number >= 40:
                    break
            if header is None:
                continue
            seller_column = header[SELLER_HEADER]
            wb_column = header.get(WB_HEADER)
            barcode_column = header.get(BARCODE_HEADER, header.get(BARCODES_HEADER))
            for row_number, row in enumerate(rows, start=header_row + 1):
                if seller_column >= len(row):
                    continue
                parsed = _parse_article(row[seller_column], target_ids)
                if not parsed:
                    continue
                parsed.update(
                    {
                        "source_role": source_role,
                        "source_path": str(path.resolve()),
                        "source_file": path.name,
                        "source_sheet": worksheet.title,
                        "source_row": row_number,
                        "wb_article": _scalar(row[wb_column])
                        if wb_column is not None and wb_column < len(row)
                        else None,
                        "barcode": _scalar(row[barcode_column])
                        if barcode_column is not None and barcode_column < len(row)
                        else None,
                    }
                )
                records.append(parsed)
    finally:
        workbook.close()
    return records


def _read_authoritative_sources(matrix_path: Path) -> tuple[dict, list[dict], dict[str, dict]]:
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    target_ids = {int(item["artwork_id"]) for item in matrix["artworks"]}
    upload_directory = Path(matrix["sources"]["planned_upload_catalog_directory"])
    wb_export = Path(matrix["sources"]["wb_export"])
    if not upload_directory.is_dir():
        raise FileNotFoundError(f"Upload catalog directory not found: {upload_directory}")
    if not wb_export.is_file():
        raise FileNotFoundError(f"WB export not found: {wb_export}")

    upload_records: list[dict] = []
    for workbook_path in sorted(upload_directory.glob("*.xlsx")):
        upload_records.extend(_scan_workbook(workbook_path, target_ids, "PRODUCT_UPLOAD_EXCEL"))
    wb_records = _scan_workbook(wb_export, target_ids, "WB_CABINET_EXPORT")

    upload_by_article: dict[str, dict] = {}
    for record in upload_records:
        article = record["seller_article"]
        previous = upload_by_article.get(article)
        if previous and (
            previous["artwork_id"] != record["artwork_id"]
            or previous["source_size"] != record["source_size"]
            or previous["format"] != record["format"]
        ):
            raise ValueError(f"Conflicting upload rows for exact seller article: {article}")
        upload_by_article[article] = record

    wb_by_article: dict[str, dict] = {}
    for record in wb_records:
        article = record["seller_article"]
        if article not in upload_by_article:
            continue
        previous = wb_by_article.get(article)
        if previous and (
            previous.get("wb_article") != record.get("wb_article")
            or previous.get("barcode") != record.get("barcode")
        ):
            raise ValueError(f"Conflicting WB rows for exact seller article: {article}")
        wb_by_article[article] = record

    missing_artworks = sorted(target_ids - {item["artwork_id"] for item in upload_by_article.values()})
    if missing_artworks:
        raise ValueError(f"Selected artworks missing from upload Excel files: {missing_artworks}")
    return matrix, list(upload_by_article.values()), wb_by_article


def _size_sort_key(record: dict) -> tuple[int, int]:
    return int(record["width_cm"]), int(record["height_cm"])


def _index_existing_variants(product: dict) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for item in product.get("size_variants", []):
        identity = _seller_article_identity(item.get("seller_article"))
        if identity is not None:
            result[identity] = item
    return result


def _select_existing_variant(product: dict, variants: list[dict]) -> dict:
    selected_article = _seller_article_identity(product.get("seller_article"))
    if selected_article is None:
        return variants[0]
    for item in variants:
        if _seller_article_identity(item.get("seller_article")) == selected_article:
            return item
    raise ValueError(
        "Existing selected seller article has no exact match in current variants"
    )


def _build_bindings(matrix: dict, upload_records: list[dict], wb_by_article: dict[str, dict]) -> dict[int, dict]:
    profile_by_artwork = {int(item["artwork_id"]): item["group_profile_id"] for item in matrix["artworks"]}
    grouped: dict[int, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for record in upload_records:
        grouped[int(record["artwork_id"])][record["format"]].append(record)

    bindings: dict[int, dict] = {}
    for artwork_id, formats in grouped.items():
        if len(formats) != 1:
            names = sorted(formats)
            raise ValueError(
                f"Artwork {artwork_id} has formats {names}; separate format workspaces must be materialized before binding."
            )
        artwork_format, rows = next(iter(formats.items()))
        rows = sorted(rows, key=_size_sort_key)
        if len(rows) != 6:
            raise ValueError(
                f"Artwork {artwork_id} format {artwork_format} has {len(rows)} exact sizes; expected 6 for a 16-card master set."
            )
        variants = []
        for row in rows:
            wb_record = wb_by_article.get(row["seller_article"])
            wb_article = wb_record.get("wb_article") if wb_record else None
            barcode = wb_record.get("barcode") if wb_record else None
            source_records = [
                {
                    "source_role": "PRODUCT_UPLOAD_EXCEL",
                    "path": row["source_path"],
                    "sheet": row["source_sheet"],
                    "row": row["source_row"],
                }
            ]
            if wb_record:
                source_records.append(
                    {
                        "source_role": "WB_CABINET_EXPORT",
                        "path": wb_record["source_path"],
                        "sheet": wb_record["source_sheet"],
                        "row": wb_record["source_row"],
                    }
                )
            variants.append(
                {
                    "size": row["display_size"],
                    "source_size": row["source_size"],
                    "format": artwork_format,
                    "seller_article": row["seller_article"],
                    "wb_article": wb_article,
                    "barcode": barcode,
                    "verified": True,
                    "wb_verified": bool(wb_article),
                    "source": "AUTHORITATIVE_UPLOAD_EXCEL_AND_EXACT_WB_JOIN",
                    "lifecycle": "published" if wb_article else "future",
                    "release_allowed": False,
                    "release_blocker": "PENDING_PRODUCT_SKU_AND_RELEASE_GATES"
                    if wb_article
                    else "WB_ARTICLE_NOT_ASSIGNED_YET",
                    "source_records": source_records,
                }
            )
        bindings[artwork_id] = {
            "artwork_id": artwork_id,
            "profile_id": profile_by_artwork[artwork_id],
            "format": artwork_format,
            "orientation": FORMAT_ORIENTATION[artwork_format],
            "variants": variants,
        }
    return bindings


def _write_json_atomic(path: Path, payload: dict) -> None:
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def _renderer_override_source() -> str:
    return '''from __future__ import annotations

import copy


WB_NOT_ASSIGNED = "\\u043d\\u0435 \\u043f\\u0440\\u0438\\u0441\\u0432\\u043e\\u0435\\u043d"


def install(project_generator_module) -> None:
    original = project_generator_module.render_sizes_hmos
    if getattr(original, "_holstory_wb_binding_v1", False):
        return

    def render_sizes_hmos_with_wb_status(template, product, slide):
        display_product = copy.deepcopy(product)
        for variant in display_product.get("size_variants", []):
            if not variant.get("wb_article"):
                variant["wb_article"] = WB_NOT_ASSIGNED
        return original(template, display_product, slide)

    render_sizes_hmos_with_wb_status._holstory_wb_binding_v1 = True
    project_generator_module.render_sizes_hmos = render_sizes_hmos_with_wb_status
'''


def _runner_source(workspace: Path) -> str:
    generator_root = Path(
        "C:\\Users\\anna-\\Documents\\Codex\\2026-08-04\\herogenerator-v0-6-1\\work\\"
        "HeroGenerator_v0.6.1_candidate"
    )
    return f'''from __future__ import annotations

import sys
from pathlib import Path

STAGING_ROOT = Path({str(workspace)!r})
GENERATOR_ROOT = Path({str(generator_root)!r})
sys.path.insert(0, str(GENERATOR_ROOT))

import hero
import project_generator
from holstory_size_renderer_override import install as install_size_renderer_override

hero.ROOT = STAGING_ROOT
project_generator.ROOT = STAGING_ROOT
install_size_renderer_override(project_generator)
project_generator.main()
'''


def _apply_to_profile_workspaces(staging_root: Path, bindings: dict[int, dict]) -> dict:
    _enforce_apply_lock(validate_only=False)
    bindings_by_profile: dict[str, list[dict]] = defaultdict(list)
    for binding in bindings.values():
        bindings_by_profile[binding["profile_id"]].append(binding)

    profile_results = []
    for profile_id, profile_bindings in sorted(bindings_by_profile.items()):
        workspace = staging_root / "generator_profiles" / profile_id
        project_path = workspace / "project.json"
        product_path = workspace / "product_data.json"
        runner_path = workspace / "run_profile_preview.py"
        if not project_path.is_file() or not product_path.is_file() or not runner_path.is_file():
            raise FileNotFoundError(f"Incomplete profile workspace: {workspace}")

        project = json.loads(project_path.read_text(encoding="utf-8-sig"))
        catalog = json.loads(product_path.read_text(encoding="utf-8-sig"))
        artworks = catalog.setdefault("artworks", {})
        for binding in profile_bindings:
            artwork_key = str(binding["artwork_id"])
            if artwork_key not in artworks:
                raise KeyError(f"Artwork {artwork_key} missing from {product_path}")
            product = copy.deepcopy(artworks[artwork_key])
            existing_variants = _index_existing_variants(product)
            variants = copy.deepcopy(binding["variants"])
            for variant in variants:
                identity = _seller_article_identity(variant.get("seller_article"))
                previous = existing_variants.get(identity, {})
                if (
                    previous.get("sku_id")
                    and product.get("registry_sync", {}).get("sku_verified")
                    and variant.get("wb_article")
                ):
                    variant["sku_id"] = previous.get("sku_id")
                    variant["variant_code"] = previous.get("variant_code")
            product["orientation"] = binding["orientation"]
            product["artwork_format"] = binding["format"]
            product["available_sizes"] = [item["size"] for item in variants]
            product["size_variants"] = variants
            selected_variant = _select_existing_variant(product, variants)
            product["selected_size"] = selected_variant["size"]
            product["seller_article"] = selected_variant["seller_article"]
            product["wb_article"] = selected_variant.get("wb_article")
            product["barcode"] = selected_variant.get("barcode")
            product["wb_status"] = (
                "ASSIGNED_EXACT_MATCH" if selected_variant.get("wb_article") else "WB_NOT_ASSIGNED_YET"
            )
            product["source_authority"] = "PRODUCT_UPLOAD_EXCEL_PLUS_EXACT_WB_EXPORT_JOIN"
            artworks[artwork_key] = product

        project["size_variant_sources"] = []
        project["product_registry"] = CANONICAL_REGISTRY
        project["product_registry_expected_sha256"] = CANONICAL_REGISTRY_SHA256
        project["size_binding"] = {
            "version": "1.0",
            "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
            "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
            "wb_identity_source": "WB_CABINET_EXPORT",
            "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
            "legacy_repository_size_sources_disabled": True,
            "release_execution_allowed": False,
        }

        _write_json_atomic(project_path, project)
        _write_json_atomic(product_path, catalog)
        (workspace / "holstory_size_renderer_override.py").write_text(
            _renderer_override_source(), encoding="utf-8"
        )
        runner_path.write_text(_runner_source(workspace), encoding="utf-8")
        manifest = {
            "version": "1.0",
            "profile_id": profile_id,
            "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
            "artworks": {
                str(item["artwork_id"]): {
                    "format": item["format"],
                    "size_count": len(item["variants"]),
                    "media_master_count": 16,
                    "wb_assigned_count": sum(bool(v.get("wb_article")) for v in item["variants"]),
                    "wb_not_assigned_count": sum(not v.get("wb_article") for v in item["variants"]),
                }
                for item in profile_bindings
            },
            "legacy_repository_size_sources_disabled": True,
            "release_execution_allowed": False,
        }
        _write_json_atomic(workspace / "size_wb_binding_manifest.json", manifest)
        profile_results.append(manifest)
    return {
        "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
        "profile_count": len(profile_results),
        "artwork_count": len(bindings),
        "size_variant_count": sum(len(item["variants"]) for item in bindings.values()),
        "wb_assigned_count": sum(
            bool(variant.get("wb_article"))
            for item in bindings.values()
            for variant in item["variants"]
        ),
        "wb_not_assigned_count": sum(
            not variant.get("wb_article")
            for item in bindings.values()
            for variant in item["variants"]
        ),
        "legacy_repository_size_sources_disabled": True,
        "release_execution_allowed": False,
        "profiles": profile_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--matrix",
        type=Path,
        default=Path(__file__).with_name("selected_15_format_size_wb_matrix_v1.0.json"),
    )
    parser.add_argument("--staging-root", type=Path, required=True)
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate authoritative joins and print counts without changing workspaces",
    )
    args = parser.parse_args()

    _enforce_apply_lock(validate_only=args.validate_only)

    matrix, upload_records, wb_by_article = _read_authoritative_sources(args.matrix.resolve())
    bindings = _build_bindings(matrix, upload_records, wb_by_article)
    summary = {
        "status": "VALIDATED_NO_WRITE",
        "apply_lifecycle": BINDING_APPLY_LIFECYCLE,
        "profile_count": len({item["profile_id"] for item in bindings.values()}),
        "artwork_count": len(bindings),
        "size_variant_count": sum(len(item["variants"]) for item in bindings.values()),
        "wb_assigned_count": sum(
            bool(variant.get("wb_article"))
            for item in bindings.values()
            for variant in item["variants"]
        ),
        "wb_not_assigned_count": sum(
            not variant.get("wb_article")
            for item in bindings.values()
            for variant in item["variants"]
        ),
        "values_printed": False,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
