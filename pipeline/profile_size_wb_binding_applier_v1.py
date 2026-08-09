from __future__ import annotations

import argparse
import copy
import json
import re
from collections import defaultdict
from pathlib import Path

import binding_runtime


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

BINDING_APPLY_LIFECYCLE = binding_runtime.APPLY_LIFECYCLE
ACCEPTED_MATRIX_FILENAME = "selected_15_format_size_wb_matrix_v1.0.json"
ACCEPTED_MATRIX_PATH = Path(__file__).with_name(ACCEPTED_MATRIX_FILENAME)
ACCEPTED_MATRIX_SHA256 = "155e98f57201dd0e1d15c5a577f12d7e4452b8e4a560c750082b55caa87ff3d0"
ACCEPTED_MATRIX_CONTRACT = {
    "document_type": "HOLSTORY_SELECTED_15_FORMAT_SIZE_WB_MATRIX",
    "status": "READ_ONLY_SOURCE_VERIFIED",
    "version": "1.0",
}


def _enforce_apply_lock(*, validate_only: bool) -> None:
    """Allow no-write planning while blocking every real workspace mutation."""

    if not validate_only:
        raise binding_runtime.BindingSafetyError(
            "APPLY_LOCKED",
            "binding apply remains blocked pending explicit acceptance of the "
            "all-profile plan and transaction contract",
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
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_READER_UNAVAILABLE",
            "XLSX validation requires the optional openpyxl dependency",
        ) from None
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_UNREADABLE",
            "one authoritative workbook cannot be read",
        ) from None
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
    except binding_runtime.BindingSafetyError:
        raise
    except Exception:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_SCAN_FAILED",
            "one authoritative workbook cannot be validated",
        ) from None
    finally:
        workbook.close()
    return records


def _matrix_error(code: str, message: str) -> binding_runtime.BindingSafetyError:
    return binding_runtime.BindingSafetyError(code, message)


def _load_matrix(matrix_path: Path) -> dict:
    try:
        matrix = binding_runtime.strict_json_loads(
            matrix_path.read_text(encoding="utf-8-sig")
        )
    except binding_runtime.DuplicateJsonKeyError:
        raise _matrix_error(
            "MATRIX_JSON_DUPLICATE_KEY",
            "accepted matrix contains a duplicate JSON key",
        ) from None
    except json.JSONDecodeError as exc:
        raise _matrix_error(
            "MATRIX_JSON_INVALID",
            f"accepted matrix contains invalid JSON at line {exc.lineno}, column {exc.colno}",
        ) from None
    except OSError:
        raise _matrix_error(
            "MATRIX_UNAVAILABLE",
            "accepted matrix cannot be read",
        ) from None
    if not isinstance(matrix, dict) or not isinstance(matrix.get("artworks"), list):
        raise _matrix_error(
            "MATRIX_SCHEMA_INVALID",
            "accepted matrix does not contain the required artwork records",
        )
    return matrix


def _load_accepted_matrix(matrix_path: Path) -> dict:
    """Load only the reviewed sibling matrix pinned by identity and SHA-256."""

    try:
        candidate = matrix_path.resolve(strict=False)
        expected = ACCEPTED_MATRIX_PATH.resolve(strict=False)
    except OSError:
        raise _matrix_error(
            "MATRIX_PATH_UNRESOLVED",
            "accepted matrix path cannot be resolved",
        ) from None
    if candidate != expected:
        raise _matrix_error(
            "MATRIX_PATH_NOT_CANONICAL",
            "matrix override is forbidden; only the reviewed sibling matrix is accepted",
        )
    if not candidate.is_file():
        raise _matrix_error(
            "MATRIX_UNAVAILABLE",
            "reviewed accepted matrix is unavailable",
        )
    try:
        actual_sha256 = binding_runtime.file_sha256(candidate)
    except OSError:
        raise _matrix_error(
            "MATRIX_UNREADABLE",
            "reviewed accepted matrix cannot be verified",
        ) from None
    if actual_sha256 != ACCEPTED_MATRIX_SHA256:
        raise _matrix_error(
            "MATRIX_HASH_MISMATCH",
            "reviewed accepted matrix does not match its pinned SHA-256",
        )
    matrix = _load_matrix(candidate)
    if any(matrix.get(key) != value for key, value in ACCEPTED_MATRIX_CONTRACT.items()):
        raise _matrix_error(
            "MATRIX_CONTRACT_MISMATCH",
            "reviewed matrix metadata does not match the accepted authority contract",
        )
    return matrix


def _matrix_authoritative_records(
    matrix: dict,
) -> tuple[list[dict], dict[str, dict]]:
    """Materialize binding facts from the accepted matrix without mutating it."""

    upload_records: list[dict] = []
    wb_by_article: dict[str, dict] = {}
    seen_articles: set[str] = set()
    for artwork_index, artwork in enumerate(matrix.get("artworks", [])):
        if not isinstance(artwork, dict):
            raise _matrix_error(
                "MATRIX_ARTWORK_INVALID",
                "accepted matrix contains an invalid artwork record",
            )
        try:
            artwork_id = int(artwork["artwork_id"])
        except (KeyError, TypeError, ValueError):
            raise _matrix_error(
                "MATRIX_ARTWORK_ID_INVALID",
                "accepted matrix contains an invalid artwork identity",
            ) from None
        formats = artwork.get("confirmed_formats")
        if (
            not isinstance(formats, list)
            or len(formats) != 1
            or formats[0] not in FORMAT_ORIENTATION
        ):
            raise _matrix_error(
                "MATRIX_FORMAT_SCOPE_UNSUPPORTED",
                "each current matrix artwork must contain exactly one confirmed format",
            )
        artwork_format = formats[0]
        size_records = artwork.get("size_records")
        if not isinstance(size_records, list) or len(size_records) != 6:
            raise _matrix_error(
                "MATRIX_SIZE_SCOPE_INVALID",
                "each current matrix artwork must contain exactly six size records",
            )
        seller_type = _scalar(artwork.get("seller_type"))
        if seller_type is None:
            raise _matrix_error(
                "MATRIX_SELLER_TYPE_INVALID",
                "accepted matrix contains a missing seller type",
            )
        for record_index, record in enumerate(size_records):
            if not isinstance(record, dict):
                raise _matrix_error(
                    "MATRIX_SIZE_RECORD_INVALID",
                    "accepted matrix contains an invalid size record",
                )
            article = _seller_article_identity(record.get("seller_article"))
            if article is None or article.isspace():
                raise _matrix_error(
                    "MATRIX_SELLER_ARTICLE_INVALID",
                    "accepted matrix contains an invalid exact seller article",
                )
            if article in seen_articles:
                raise _matrix_error(
                    "MATRIX_SELLER_ARTICLE_DUPLICATE",
                    "accepted matrix contains a duplicate exact seller article",
                )
            seen_articles.add(article)
            size_text = record.get("size_cm")
            size_match = re.fullmatch(
                r"\s*(\d+)\s*[\u0445x\u00d7]\s*(\d+)\s*",
                str(size_text) if size_text is not None else "",
                flags=re.IGNORECASE,
            )
            if not size_match:
                raise _matrix_error(
                    "MATRIX_SIZE_INVALID",
                    "accepted matrix contains an invalid physical size",
                )
            width_cm, height_cm = map(int, size_match.groups())
            derived_format = (
                "VERTICAL"
                if height_cm > width_cm
                else "SQUARE"
                if height_cm == width_cm
                else "HORIZONTAL"
            )
            if derived_format != artwork_format:
                raise _matrix_error(
                    "MATRIX_FORMAT_CONFLICT",
                    "accepted matrix format conflicts with one physical size",
                )
            source_file = record.get("source_file")
            if (
                not isinstance(source_file, str)
                or not source_file
                or Path(source_file).name != source_file
                or Path(source_file).suffix.casefold() != ".xlsx"
            ):
                raise _matrix_error(
                    "MATRIX_SOURCE_FILE_INVALID",
                    "accepted matrix contains an unsafe source workbook name",
                )
            wb_status = record.get("wb_status")
            wb_article = _scalar(record.get("wb_article"))
            barcode = _scalar(record.get("barcode"))
            if wb_status == "ASSIGNED_EXACT_MATCH":
                if wb_article is None:
                    raise _matrix_error(
                        "MATRIX_WB_ASSIGNMENT_INVALID",
                        "accepted matrix contains an incomplete assigned WB identity",
                    )
            elif wb_status == "WB_NOT_ASSIGNED_YET":
                if wb_article is not None or barcode is not None:
                    raise _matrix_error(
                        "MATRIX_WB_UNASSIGNED_CONFLICT",
                        "accepted matrix contains WB values for an unassigned record",
                    )
            else:
                raise _matrix_error(
                    "MATRIX_WB_STATUS_INVALID",
                    "accepted matrix contains an unsupported WB assignment state",
                )
            materialized = {
                "artwork_id": artwork_id,
                "seller_type": seller_type,
                "seller_article": article,
                "width_cm": width_cm,
                "height_cm": height_cm,
                "source_size": f"{width_cm}{CYRILLIC_X}{height_cm}",
                "display_size": f"{width_cm}{MULTIPLICATION_SIGN}{height_cm}",
                "format": artwork_format,
                "source_role": "ACCEPTED_MATRIX_UPLOAD_FACT",
                "source_file": source_file,
                "matrix_artwork_index": artwork_index,
                "matrix_record_index": record_index,
            }
            upload_records.append(materialized)
            if wb_status == "ASSIGNED_EXACT_MATCH":
                wb_by_article[article] = {
                    "seller_article": article,
                    "wb_article": wb_article,
                    "barcode": barcode,
                    "source_role": "ACCEPTED_MATRIX_WB_FACT",
                    "matrix_artwork_index": artwork_index,
                    "matrix_record_index": record_index,
                }
    if not upload_records:
        raise _matrix_error(
            "MATRIX_EMPTY",
            "accepted matrix contains no binding records",
        )
    return upload_records, wb_by_article


def _index_scanned_upload_records(records: list[dict]) -> dict[str, dict]:
    indexed: dict[str, dict] = {}
    for record in records:
        article = _seller_article_identity(record.get("seller_article"))
        if article is None:
            continue
        if article in indexed:
            raise _matrix_error(
                "UPLOAD_SOURCE_DUPLICATE",
                "authoritative upload sources contain a duplicate exact seller article",
            )
        indexed[article] = record
    return indexed


def _index_scanned_wb_records(records: list[dict]) -> dict[str, dict]:
    indexed: dict[str, dict] = {}
    seen_articles: set[str] = set()
    for record in records:
        article = _seller_article_identity(record.get("seller_article"))
        if article is None:
            continue
        if article in seen_articles:
            raise _matrix_error(
                "WB_SOURCE_DUPLICATE",
                "WB source contains a duplicate exact seller article",
            )
        seen_articles.add(article)
        if record.get("wb_article") is None and record.get("barcode") is None:
            continue
        indexed[article] = record
    return indexed


def _validate_scanned_sources_against_matrix(
    matrix_upload_records: list[dict],
    matrix_wb_by_article: dict[str, dict],
    scanned_upload_records: list[dict],
    scanned_wb_records: list[dict],
) -> None:
    upload_by_article = _index_scanned_upload_records(scanned_upload_records)
    wb_by_article = _index_scanned_wb_records(scanned_wb_records)
    expected_articles = {item["seller_article"] for item in matrix_upload_records}
    if set(upload_by_article) != expected_articles:
        raise _matrix_error(
            "UPLOAD_SOURCE_MATRIX_SET_MISMATCH",
            "authoritative upload source identity set differs from the accepted matrix",
        )
    if set(wb_by_article) != set(matrix_wb_by_article):
        raise _matrix_error(
            "WB_SOURCE_MATRIX_SET_MISMATCH",
            "WB source identity set differs from the accepted matrix",
        )
    for expected in matrix_upload_records:
        article = expected["seller_article"]
        actual = upload_by_article.get(article)
        if actual is None or any(
            actual.get(field) != expected.get(field)
            for field in (
                "artwork_id",
                "seller_type",
                "source_size",
                "format",
                "source_file",
            )
        ):
            raise _matrix_error(
                "UPLOAD_SOURCE_MATRIX_MISMATCH",
                "authoritative upload sources do not match the accepted matrix",
            )
        expected_wb = matrix_wb_by_article.get(article)
        actual_wb = wb_by_article.get(article)
        if expected_wb is None:
            if actual_wb and (
                actual_wb.get("wb_article") is not None
                or actual_wb.get("barcode") is not None
            ):
                raise _matrix_error(
                    "WB_SOURCE_MATRIX_MISMATCH",
                    "WB source contains a value not accepted by the current matrix",
                )
        elif actual_wb is None or any(
            actual_wb.get(field) != expected_wb.get(field)
            for field in ("wb_article", "barcode")
        ):
            raise _matrix_error(
                "WB_SOURCE_MATRIX_MISMATCH",
                "WB source does not match the accepted matrix",
            )


def _read_authoritative_sources(
    matrix_path: Path,
    locators: binding_runtime.LocalLocators,
    *,
    scanner=None,
    enforce_accepted_matrix: bool = True,
) -> tuple[dict, list[dict], dict[str, dict]]:
    matrix = (
        _load_accepted_matrix(matrix_path)
        if enforce_accepted_matrix
        else _load_matrix(matrix_path)
    )
    matrix_before = json.dumps(matrix, ensure_ascii=False, sort_keys=True)
    matrix_upload_records, matrix_wb_by_article = _matrix_authoritative_records(matrix)
    target_ids = {int(item["artwork_id"]) for item in matrix["artworks"]}
    scan = scanner or _scan_workbook
    scanned_upload_records: list[dict] = []
    source_files = sorted({item["source_file"] for item in matrix_upload_records})
    for source_file in source_files:
        workbook_path = binding_runtime.contained_target(
            locators.upload_catalog_directory,
            source_file,
        )
        if not workbook_path.is_file():
            raise _matrix_error(
                "UPLOAD_SOURCE_UNAVAILABLE",
                "one matrix-declared upload workbook is unavailable",
            )
        scanned_upload_records.extend(
            scan(workbook_path, target_ids, "PRODUCT_UPLOAD_EXCEL")
        )
    scanned_wb_records = scan(
        locators.wb_export_file,
        target_ids,
        "WB_CABINET_EXPORT",
    )
    _validate_scanned_sources_against_matrix(
        matrix_upload_records,
        matrix_wb_by_article,
        scanned_upload_records,
        scanned_wb_records,
    )
    if json.dumps(matrix, ensure_ascii=False, sort_keys=True) != matrix_before:
        raise _matrix_error(
            "MATRIX_MUTATION_DETECTED",
            "filesystem locator processing attempted to mutate accepted matrix facts",
        )
    return matrix, matrix_upload_records, matrix_wb_by_article


def _size_sort_key(record: dict) -> tuple[int, int]:
    return int(record["width_cm"]), int(record["height_cm"])


def _index_existing_variants(product: dict) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for item in product.get("size_variants", []):
        identity = _seller_article_identity(item.get("seller_article"))
        if identity is not None:
            if identity in result:
                raise binding_runtime.BindingSafetyError(
                    "PROFILE_SELLER_ARTICLE_DUPLICATE",
                    "one profile contains a duplicate exact seller-article identity",
                )
            result[identity] = item
    return result


def _select_existing_variant(product: dict, variants: list[dict]) -> dict:
    selected_article = _seller_article_identity(product.get("seller_article"))
    if selected_article is None:
        raise binding_runtime.BindingSafetyError(
            "PROFILE_SELECTED_ARTICLE_MISSING",
            "one profile has no selected exact seller-article identity",
        )
    for item in variants:
        if _seller_article_identity(item.get("seller_article")) == selected_article:
            return item
    raise binding_runtime.BindingSafetyError(
        "PROFILE_SELECTED_ARTICLE_MISMATCH",
        "existing selected seller article has no exact match in current variants",
    )


def _build_bindings(matrix: dict, upload_records: list[dict], wb_by_article: dict[str, dict]) -> dict[int, dict]:
    try:
        profile_by_artwork = {
            int(item["artwork_id"]): item["group_profile_id"]
            for item in matrix["artworks"]
        }
    except (KeyError, TypeError, ValueError):
        raise _matrix_error(
            "MATRIX_PROFILE_BINDING_INVALID",
            "accepted matrix contains an invalid artwork-to-profile binding",
        ) from None
    grouped: dict[int, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for record in upload_records:
        artwork_id = int(record["artwork_id"])
        if artwork_id not in profile_by_artwork:
            raise _matrix_error(
                "MATRIX_PROFILE_BINDING_MISSING",
                "one matrix artwork has no accepted profile binding",
            )
        grouped[artwork_id][record["format"]].append(record)

    bindings: dict[int, dict] = {}
    for artwork_id, formats in grouped.items():
        if len(formats) != 1:
            raise _matrix_error(
                "MATRIX_PROFILE_FORMAT_AMBIGUOUS",
                "one artwork has multiple formats but no separate format workspace",
            )
        artwork_format, rows = next(iter(formats.items()))
        rows = sorted(rows, key=_size_sort_key)
        if len(rows) != 6:
            raise _matrix_error(
                "MATRIX_PROFILE_SIZE_COUNT_INVALID",
                "one artwork-format does not contain exactly six accepted sizes",
            )
        variants = []
        for row in rows:
            wb_record = wb_by_article.get(row["seller_article"])
            wb_article = wb_record.get("wb_article") if wb_record else None
            barcode = wb_record.get("barcode") if wb_record else None
            source_records = [
                {
                    "source_role": "ACCEPTED_MATRIX_UPLOAD_FACT",
                    "source_locator": "upload_catalog_directory",
                    "source_file": row["source_file"],
                    "matrix_artwork_index": row["matrix_artwork_index"],
                    "matrix_record_index": row["matrix_record_index"],
                }
            ]
            if wb_record:
                source_records.append(
                    {
                        "source_role": "ACCEPTED_MATRIX_WB_FACT",
                        "source_locator": "wb_export_file",
                        "matrix_artwork_index": wb_record["matrix_artwork_index"],
                        "matrix_record_index": wb_record["matrix_record_index"],
                    }
                )
            variants.append(
                {
                    "size": row["display_size"],
                    "source_size": row["source_size"],
                    "width_cm": int(row["width_cm"]),
                    "height_cm": int(row["height_cm"]),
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


def _json_bytes(payload: dict) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _renderer_override_source() -> str:
    return '''from __future__ import annotations

OVERRIDE_STATUS = "BLOCKED_RETIRED_DURING_STABILIZATION"


def install(_project_generator_module=None) -> None:
    raise RuntimeError(
        "renderer override is retired and blocked during stabilization"
    )
'''


def _runner_source() -> str:
    return '''from __future__ import annotations

import json


BLOCKED_RESULT = {
    "status": "BLOCKED",
    "code": "GENERATOR_EXECUTION_LOCKED_DURING_STABILIZATION",
    "release_execution_allowed": False,
    "reads_performed": False,
    "writes_performed": False,
}


def blocked_result() -> dict[str, object]:
    return dict(BLOCKED_RESULT)


def main() -> int:
    print(json.dumps(BLOCKED_RESULT, sort_keys=True))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _read_json_object(path: Path, label: str) -> dict:
    try:
        value = binding_runtime.strict_json_loads(
            path.read_text(encoding="utf-8-sig")
        )
    except binding_runtime.DuplicateJsonKeyError:
        raise binding_runtime.BindingSafetyError(
            "PROFILE_JSON_DUPLICATE_KEY",
            f"{label} contains a duplicate JSON key",
        ) from None
    except json.JSONDecodeError as exc:
        raise binding_runtime.BindingSafetyError(
            "PROFILE_JSON_INVALID",
            f"{label} contains invalid JSON at line {exc.lineno}, column {exc.colno}",
        ) from None
    except OSError:
        raise binding_runtime.BindingSafetyError(
            "PROFILE_FILE_UNREADABLE",
            f"{label} cannot be read",
        ) from None
    if not isinstance(value, dict):
        raise binding_runtime.BindingSafetyError(
            "PROFILE_JSON_SHAPE_INVALID",
            f"{label} must contain one JSON object",
        )
    return value


def _safe_profile_id(value: object) -> str:
    profile_id = str(value) if value is not None else ""
    windows_device_stem = profile_id.split(".", 1)[0].casefold()
    reserved_device = windows_device_stem in {"con", "prn", "aux", "nul"} or bool(
        re.fullmatch(r"(?:com|lpt)[1-9]", windows_device_stem)
    )
    windows_trim_alias = profile_id.rstrip(" .") != profile_id
    if (
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", profile_id)
        or profile_id in {".", ".."}
        or reserved_device
        or windows_trim_alias
    ):
        raise binding_runtime.BindingSafetyError(
            "PROFILE_ID_UNSAFE",
            "accepted matrix contains an unsafe profile identity",
        )
    return profile_id


def _build_bound_product_record(
    existing_product: dict,
    binding: dict,
    *,
    catalog_key: str | None = None,
) -> dict:
    """Return one exact bound product without reading or mutating external state."""

    if not isinstance(existing_product, dict) or not isinstance(binding, dict):
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_INPUT_INVALID",
            "bound product transformation requires two JSON objects",
        )
    product = copy.deepcopy(existing_product)
    binding_copy = copy.deepcopy(binding)
    try:
        artwork_id = binding_copy["artwork_id"]
        profile_id = _safe_profile_id(binding_copy["profile_id"])
        artwork_format = binding_copy["format"]
        orientation = binding_copy["orientation"]
        variants = binding_copy["variants"]
    except KeyError:
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_BINDING_INCOMPLETE",
            "one exact binding lacks a required product field",
        ) from None
    if isinstance(artwork_id, bool) or not isinstance(artwork_id, int):
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_ARTWORK_INVALID",
            "one exact binding contains an invalid artwork identity",
        )
    canonical_artwork_id = str(artwork_id)
    if catalog_key is not None:
        if not isinstance(catalog_key, str) or catalog_key == "":
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_CATALOG_KEY_INVALID",
                "one target catalog contains an invalid artwork key",
            )
        if catalog_key != canonical_artwork_id:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_CATALOG_KEY_MISMATCH",
                "one target catalog key differs from the exact binding identity",
            )
    existing_artwork_id = product.get("artwork_id")
    if existing_artwork_id is not None:
        if not isinstance(existing_artwork_id, str) or existing_artwork_id == "":
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_EXISTING_ARTWORK_INVALID",
                "one existing product contains an invalid artwork identity",
            )
        if existing_artwork_id != canonical_artwork_id:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_EXISTING_ARTWORK_MISMATCH",
                "one existing product identity differs from its exact binding",
            )
    if artwork_format not in FORMAT_ORIENTATION:
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_FORMAT_INVALID",
            "one exact binding contains an unsupported physical format",
        )
    if orientation != FORMAT_ORIENTATION[artwork_format]:
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_ORIENTATION_CONFLICT",
            "one exact binding format conflicts with its orientation",
        )
    if not isinstance(variants, list) or len(variants) != 6:
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_VARIANTS_INVALID",
            "one exact binding must contain exactly six size variants",
        )

    existing_variants = _index_existing_variants(product)
    registry_sync = product.get("registry_sync", {})
    if not isinstance(registry_sync, dict):
        raise binding_runtime.BindingSafetyError(
            "BOUND_PRODUCT_REGISTRY_SYNC_INVALID",
            "one existing product contains invalid registry linkage state",
        )
    seen_articles: set[str] = set()
    for variant in variants:
        if not isinstance(variant, dict):
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_VARIANT_INVALID",
                "one exact binding contains an invalid size variant",
            )
        identity = _seller_article_identity(variant.get("seller_article"))
        if identity is None or identity.isspace():
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_VARIANT_IDENTITY_INVALID",
                "one exact binding contains an invalid seller-article identity",
            )
        if identity in seen_articles:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_VARIANT_IDENTITY_DUPLICATE",
                "one exact binding contains a duplicate seller-article identity",
            )
        seen_articles.add(identity)
        for dimension in ("width_cm", "height_cm"):
            value = variant.get(dimension)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise binding_runtime.BindingSafetyError(
                    "BOUND_PRODUCT_DIMENSION_INVALID",
                    "one exact binding contains an invalid integer physical dimension",
                )
        if variant.get("format") != artwork_format:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_VARIANT_FORMAT_CONFLICT",
                "one size variant conflicts with the exact product format",
            )
        if not isinstance(variant.get("source_size"), str) or not variant["source_size"]:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_SOURCE_SIZE_INVALID",
                "one size variant lacks its exact source-size field",
            )
        if not isinstance(variant.get("size"), str) or not variant["size"]:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_DISPLAY_SIZE_INVALID",
                "one size variant lacks its display-size field",
            )
        if variant.get("release_allowed") is not False:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_RELEASE_STATE_INVALID",
                "every exact size variant must remain blocked from Release",
            )
        if "wb_article" not in variant or "barcode" not in variant:
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_WB_FIELDS_MISSING",
                "one size variant lacks its current exact WB fields",
            )
        previous = existing_variants.get(identity, {})
        if (
            previous.get("sku_id")
            and registry_sync.get("sku_verified")
            and variant.get("wb_article")
        ):
            variant["sku_id"] = previous.get("sku_id")
            variant["variant_code"] = previous.get("variant_code")

    selected_variant = _select_existing_variant(product, variants)
    product["artwork_id"] = canonical_artwork_id
    product["group_profile_id"] = profile_id
    product["format"] = artwork_format
    product["artwork_format"] = artwork_format
    product["orientation"] = orientation
    product["available_sizes"] = [item["size"] for item in variants]
    product["size_variants"] = variants
    product["selected_size"] = selected_variant["size"]
    product["seller_article"] = selected_variant["seller_article"]
    product["wb_article"] = selected_variant.get("wb_article")
    product["barcode"] = selected_variant.get("barcode")
    product["wb_status"] = (
        "ASSIGNED_EXACT_MATCH"
        if selected_variant.get("wb_article")
        else "WB_NOT_ASSIGNED_YET"
    )
    product["source_authority"] = (
        "PRODUCT_UPLOAD_EXCEL_PLUS_EXACT_WB_EXPORT_JOIN"
    )
    product["binding_verified"] = True
    product["binding_contract"] = {
        "version": "1.0",
        "status": "ACCEPTED_MATRIX_BOUND",
        "matrix_sha256": ACCEPTED_MATRIX_SHA256,
        "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
        "wb_identity_source": "WB_CABINET_EXPORT",
        "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
        "release_execution_allowed": False,
    }
    product["release_execution_allowed"] = False
    return product


def _plan_all_profile_changes(
    locators: binding_runtime.LocalLocators,
    bindings: dict[int, dict],
    *,
    validate_only: bool,
) -> binding_runtime.TransactionPlan:
    """Validate every target profile and compute every candidate byte in memory."""

    _enforce_apply_lock(validate_only=validate_only)
    bindings_by_profile: dict[str, list[dict]] = defaultdict(list)
    for binding in bindings.values():
        profile_id = _safe_profile_id(binding.get("profile_id"))
        bindings_by_profile[profile_id].append(binding)
    if not bindings_by_profile:
        raise binding_runtime.BindingSafetyError(
            "PROFILE_PLAN_EMPTY",
            "accepted matrix produced no target profiles",
        )

    profile_workspaces: list[tuple[str, list[dict], Path]] = []
    workspace_keys: set[str] = set()
    for profile_id, profile_bindings in sorted(bindings_by_profile.items()):
        workspace = binding_runtime.contained_target(locators.profiles_root, profile_id)
        workspace_key = binding_runtime.physical_path_collision_key(workspace)
        if workspace_key in workspace_keys:
            raise binding_runtime.BindingSafetyError(
                "PROFILE_WORKSPACE_COLLISION",
                "multiple profile identities resolve to one physical workspace",
            )
        workspace_keys.add(workspace_key)
        profile_workspaces.append((profile_id, profile_bindings, workspace))

    planned_writes: list[binding_runtime.PlannedWrite] = []
    profile_results = []
    for profile_id, profile_bindings, workspace in profile_workspaces:
        binding_runtime.require_unaliased_directory(workspace)
        project_path = binding_runtime.contained_target(workspace, "project.json")
        product_path = binding_runtime.contained_target(workspace, "product_data.json")
        runner_path = binding_runtime.contained_target(workspace, "run_profile_preview.py")
        if not project_path.is_file() or not product_path.is_file() or not runner_path.is_file():
            raise binding_runtime.BindingSafetyError(
                "PROFILE_WORKSPACE_INCOMPLETE",
                "one target profile workspace is incomplete",
            )

        project = _read_json_object(project_path, "profile project configuration")
        catalog = _read_json_object(product_path, "profile product data")
        artworks = catalog.get("artworks")
        if not isinstance(artworks, dict):
            raise binding_runtime.BindingSafetyError(
                "PROFILE_ARTWORKS_INVALID",
                "one profile product data file lacks an artwork object",
            )
        for binding in profile_bindings:
            artwork_key = str(binding["artwork_id"])
            if artwork_key not in artworks:
                raise binding_runtime.BindingSafetyError(
                    "PROFILE_ARTWORK_MISSING",
                    "one matrix artwork is missing from its target profile",
                )
            existing_product = artworks[artwork_key]
            if not isinstance(existing_product, dict):
                raise binding_runtime.BindingSafetyError(
                    "PROFILE_PRODUCT_INVALID",
                    "one target profile contains an invalid artwork product",
                )
            artworks[artwork_key] = _build_bound_product_record(
                existing_product,
                binding,
                catalog_key=artwork_key,
            )

        project["size_variant_sources"] = []
        project["artwork_format_overrides"] = {}
        project["repository_root"] = str(locators.repository_root)
        try:
            registry_reference = locators.product_registry_file.relative_to(
                locators.repository_root
            ).as_posix()
        except ValueError:
            raise binding_runtime.BindingSafetyError(
                "PROFILE_RUNTIME_CONTAINMENT_FAILED",
                "registry runtime is outside the configured repository root",
            ) from None
        project["product_registry"] = registry_reference
        project["product_registry_expected_sha256"] = (
            locators.product_registry_expected_sha256
        )
        project["size_binding"] = {
            "version": "1.0",
            "status": "AUTHORITATIVE_LOCAL_BINDING_APPLIED",
            "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
            "wb_identity_source": "WB_CABINET_EXPORT",
            "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
            "legacy_repository_size_sources_disabled": True,
            "release_execution_allowed": False,
        }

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
        manifest_path = binding_runtime.contained_target(
            workspace,
            "size_wb_binding_manifest.json",
        )
        planned_writes.extend(
            (
                binding_runtime.planned_write(project_path, _json_bytes(project)),
                binding_runtime.planned_write(product_path, _json_bytes(catalog)),
                binding_runtime.planned_write(
                    runner_path,
                    _runner_source().encode("utf-8"),
                ),
                binding_runtime.planned_write(manifest_path, _json_bytes(manifest)),
            )
        )
        profile_results.append(manifest)

    preflight_plan = binding_runtime.TransactionPlan(
        writes=tuple(planned_writes),
        summary={"status": "PROFILE_PLAN_PREFLIGHT_PENDING"},
    )
    binding_runtime.validate_profile_plan_read_only(
        preflight_plan,
        locators.profile_staging_root,
    )

    summary = {
        "status": "ALL_PROFILES_VALIDATED_NO_WRITE",
        "apply_lifecycle": BINDING_APPLY_LIFECYCLE,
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
        "planned_write_count": len(planned_writes),
        "writes_performed": False,
        "paths_printed": False,
        "values_printed": False,
    }
    return binding_runtime.TransactionPlan(
        writes=preflight_plan.writes,
        summary=summary,
    )


def _apply_to_profile_workspaces(staging_root: Path, bindings: dict[int, dict]) -> dict:
    """Legacy entry point retained only to fail closed during stabilization."""

    _enforce_apply_lock(validate_only=False)
    raise AssertionError("unreachable while binding apply is locked")


class _RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise binding_runtime.BindingSafetyError(
            "CLI_ARGUMENT_INVALID",
            "binding CLI arguments are invalid",
        )


def main() -> int:
    parser = _RedactedArgumentParser()
    parser.add_argument(
        "--locator",
        type=Path,
        help=(
            "Explicit ignored local source locator; takes precedence over "
            f"{binding_runtime.LOCATOR_ENV}"
        ),
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate authoritative joins and print counts without changing workspaces",
    )
    try:
        args = parser.parse_args()
        _enforce_apply_lock(validate_only=args.validate_only)
        selection = binding_runtime.select_locator_path(args.locator)
        locators = binding_runtime.load_locators(selection)
        matrix, upload_records, wb_by_article = _read_authoritative_sources(
            ACCEPTED_MATRIX_PATH,
            locators,
            enforce_accepted_matrix=True,
        )
        bindings = _build_bindings(matrix, upload_records, wb_by_article)
        plan = _plan_all_profile_changes(
            locators,
            bindings,
            validate_only=True,
        )
        summary = dict(plan.summary)
        summary["locator_source"] = selection.source
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except binding_runtime.BindingSafetyError as exc:
        print(
            json.dumps(
                {
                    "status": "BLOCKED",
                    "error_code": exc.code,
                    "message": str(exc),
                    "apply_lifecycle": BINDING_APPLY_LIFECYCLE,
                    "writes_performed": False,
                    "paths_printed": False,
                    "values_printed": False,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {
                    "status": "BLOCKED",
                    "error_code": "UNEXPECTED_VALIDATION_FAILURE",
                    "message": "binding validation failed without exposing local details",
                    "apply_lifecycle": BINDING_APPLY_LIFECYCLE,
                    "writes_performed": False,
                    "paths_printed": False,
                    "values_printed": False,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
