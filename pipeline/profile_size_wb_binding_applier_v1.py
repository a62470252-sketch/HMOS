from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from typing import NamedTuple

import binding_runtime


SELLER_HEADER = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b \u043f\u0440\u043e\u0434\u0430\u0432\u0446\u0430"
WB_HEADER = "\u0410\u0440\u0442\u0438\u043a\u0443\u043b WB"
BARCODE_HEADER = "\u0411\u0430\u0440\u043a\u043e\u0434"
BARCODES_HEADER = "\u0411\u0430\u0440\u043a\u043e\u0434\u044b"
SELLER_CATEGORY_HEADER = "Категория продавца"
KIZ_HEADER = "КИЗ"
PRICE_HEADER = "Цена"
PACKED_WEIGHT_HEADER = "Вес с упаковкой (кг)"
ITEM_HEIGHT_HEADER = "Высота предмета"
PACKAGE_HEIGHT_HEADER = "Высота упаковки"
PACKAGE_LENGTH_HEADER = "Длина упаковки"
PACKAGE_WIDTH_HEADER = "Ширина упаковки"
PICTURE_COUNT_HEADER = "Количество картин"
PACKAGE_CONTENTS_HEADER = "Комплектация"
PICTURE_SIZE_HEADER = "Размер картины"
COUNTRY_HEADER = "Страна производства"
FRAGILITY_HEADER = "Хрупкость"
CYRILLIC_X = "\u0445"
MULTIPLICATION_SIGN = "\u00d7"
WB_NOT_ASSIGNED_RU = "\u043d\u0435 \u043f\u0440\u0438\u0441\u0432\u043e\u0435\u043d"
PRODUCT_SHEET_NAME = "\u0422\u043e\u0432\u0430\u0440\u044b"
WORKBOOK_HEADER_ROW = 3
WORKBOOK_INSTRUCTION_ROW = 4
WORKBOOK_FIRST_DATA_ROW = 5
SELLER_INSTRUCTION = (
    "\u042d\u0442\u043e \u043d\u043e\u043c\u0435\u0440 \u0438\u043b\u0438 \u043d\u0430\u0437\u0432\u0430\u043d\u0438\u0435, \u043f\u043e \u043a\u043e\u0442\u043e\u0440\u043e\u043c\u0443 \u0432\u044b \u0441\u043c\u043e\u0436\u0435\u0442\u0435 "
    "\u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u0446\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0432\u043e\u0439 \u0442\u043e\u0432\u0430\u0440."
)
WB_INSTRUCTION = (
    "\u0423\u043d\u0438\u043a\u0430\u043b\u044c\u043d\u044b\u0439 \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0442\u043e\u0440 \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0438, \u043a\u043e\u0442\u043e\u0440\u044b\u0439 \u043f\u0440\u0438\u0441\u0432\u0430\u0438\u0432\u0430\u0435\u0442\u0441\u044f "
    "\u043f\u043e\u0441\u043b\u0435 \u0443\u0441\u043f\u0435\u0448\u043d\u043e\u0433\u043e \u0441\u043e\u0437\u0434\u0430\u043d\u0438\u044f \u0442\u043e\u0432\u0430\u0440\u0430."
)
PACKED_WEIGHT_INSTRUCTION = "Единица измерения: кг"
CENTIMETER_INSTRUCTION = "Единица измерения: см"
SELLER_CATEGORY_INSTRUCTION = (
    "Категория выбирается строго из справочника, справочник можно посмотреть "
    "через единичное создание карточек."
)
KIZ_INSTRUCTION = (
    'Поставьте значение в "Не нужен", если уверены, что для этого товара не '
    'нужна маркировка КИЗ - проверьте на сайте "Честный знак"'
)
MAX_VALUES_1_INSTRUCTION = "Максимальное количество значений: 1"
MAX_VALUES_3_INSTRUCTION = "Максимальное количество значений: 3"
MAX_VALUES_12_INSTRUCTION = "Максимальное количество значений: 12"
EXCEL_MAX_EXACT_DECIMAL_INTEGER = 999_999_999_999_999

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
REGISTERED_SOURCE_INDEX_FILENAME = "recovered_upload_and_photobank_documents_v3.json"
REGISTERED_SOURCE_INDEX_PATH = Path(__file__).with_name(REGISTERED_SOURCE_INDEX_FILENAME)
REGISTERED_SOURCE_INDEX_SHA256 = "79cabf8a69e9784be2e1440e1dbbde8b6912a64837c09a68ccce423704e73275"
REGISTERED_SOURCE_BASE_INDEX_FILENAME = "recovered_upload_and_photobank_documents_v2.json"
REGISTERED_SOURCE_BASE_INDEX_PATH = Path(__file__).with_name(
    REGISTERED_SOURCE_BASE_INDEX_FILENAME
)
REGISTERED_SOURCE_BASE_INDEX_SHA256 = "efc69b251baf7c04b8cab66b09573dac74dccd8437748cf96fd216d8aba0bea2"
REGISTERED_SOURCE_ROOT_INDEX_FILENAME = "recovered_upload_and_photobank_documents_v1.json"
REGISTERED_SOURCE_ROOT_INDEX_PATH = Path(__file__).with_name(
    REGISTERED_SOURCE_ROOT_INDEX_FILENAME
)
REGISTERED_SOURCE_ROOT_INDEX_SHA256 = "00353e73792daaf9bff16f80221d1bdc24df330e74dbd1a872b56d31ff34f916"
REGISTERED_SOURCE_INDEX_CONTRACT = {
    "schema": "hmos.recovered-upload-photobank-documents.v3",
    "status": "USER_CONFIRMED_REGISTERED_WB_SOURCE_SET",
    "recorded_on": "2026-08-27",
}
REGISTERED_SOURCE_EXTENSION_CONTRACT = {
    "extends_index": f"pipeline/{REGISTERED_SOURCE_BASE_INDEX_FILENAME}",
    "extended_index_sha256": REGISTERED_SOURCE_BASE_INDEX_SHA256,
    "base_index_preserved_unchanged": True,
    "base_sections_remain_authoritative_in_v1": [
        "planned_upload_catalogs",
        "full_photobank_freeze_audit",
        "working_group_documents",
    ],
}
REGISTERED_SOURCE_BASE_INDEX_CONTRACT = {
    "schema": "hmos.recovered-upload-photobank-documents.v2",
    "status": "USER_CONFIRMED_REGISTERED_WB_SOURCE_SET",
    "recorded_on": "2026-08-25",
}
REGISTERED_SOURCE_BASE_EXTENSION_CONTRACT = {
    "extends_index": f"pipeline/{REGISTERED_SOURCE_ROOT_INDEX_FILENAME}",
    "extended_index_sha256": REGISTERED_SOURCE_ROOT_INDEX_SHA256,
    "base_index_preserved_unchanged": True,
    "base_sections_remain_authoritative_in_v1": [
        "planned_upload_catalogs",
        "full_photobank_freeze_audit",
        "working_group_documents",
    ],
}
REGISTERED_SOURCE_ROOT_INDEX_CONTRACT = {
    "schema": "hmos.recovered-upload-photobank-documents.v1",
    "status": "RECOVERED_LOCAL_DOCUMENT_INDEX",
    "recorded_on": "2026-08-22",
}
REGISTERED_WB_SOURCE_ROLE = "REGISTERED_WB_STORE_EXPORT_FACT"
CATALOG_SOURCE_RECEIPT_SCHEMA_VERSION = "1.0"
CATALOG_SOURCE_RECEIPT_ID = "HMOS-CATALOG-SOURCE-SELECTED-90-V1"
CATALOG_SOURCE_RECEIPT_FILENAME = "catalog_source_receipt_selected_90_v1.json"
CATALOG_SOURCE_RECEIPT_PATH = Path(__file__).with_name(
    CATALOG_SOURCE_RECEIPT_FILENAME
)
HISTORICAL_CATALOG_SOURCE_RECEIPT_PIPELINE_SHA256 = (
    "673a9fd2415ab366fffd6241b8ef2b729a0d8931d17d7a959c318686cc2f78b7"
)
CATALOG_RECEIPT_ORIENTATION_BY_CONFIRMED_FORMAT = {
    "VERTICAL": "vertical",
    "HORIZONTAL": "horizontal",
    "SQUARE": "square",
}
CATALOG_RECEIPT_SUPPORTED_SELLER_TYPES = frozenset({"КИ", "КИД", "КТ", "КИП"})
OWNER_REVIEW_PRODUCT_FIELDS = (
    SELLER_CATEGORY_HEADER,
    KIZ_HEADER,
    PRICE_HEADER,
    PACKED_WEIGHT_HEADER,
    ITEM_HEIGHT_HEADER,
    PACKAGE_HEIGHT_HEADER,
    PACKAGE_LENGTH_HEADER,
    PACKAGE_WIDTH_HEADER,
    PICTURE_COUNT_HEADER,
    PACKAGE_CONTENTS_HEADER,
    PICTURE_SIZE_HEADER,
    COUNTRY_HEADER,
    FRAGILITY_HEADER,
)
UPLOAD_OWNER_REVIEW_HEADERS = frozenset(OWNER_REVIEW_PRODUCT_FIELDS)
WB_OWNER_REVIEW_HEADERS = frozenset(
    field
    for field in OWNER_REVIEW_PRODUCT_FIELDS
    if field not in {KIZ_HEADER, PRICE_HEADER}
)
OWNER_CONFIRMED_SOURCE_VALUES = {
    ITEM_HEIGHT_HEADER: "1",
    PACKAGE_HEIGHT_HEADER: "2",
}
OWNER_REVIEW_FIELD_AUTHORITY = {
    field: "REGISTERED_UPLOAD_CATALOG"
    if field in {KIZ_HEADER, PRICE_HEADER, ITEM_HEIGHT_HEADER, PACKAGE_HEIGHT_HEADER}
    else "REGISTERED_WB_STORE_EXPORT"
    for field in OWNER_REVIEW_PRODUCT_FIELDS
}
OWNER_REVIEW_INSTRUCTION_CONTRACT = {
    SELLER_CATEGORY_HEADER: SELLER_CATEGORY_INSTRUCTION,
    KIZ_HEADER: KIZ_INSTRUCTION,
    PRICE_HEADER: "",
    PACKED_WEIGHT_HEADER: PACKED_WEIGHT_INSTRUCTION,
    ITEM_HEIGHT_HEADER: CENTIMETER_INSTRUCTION,
    PACKAGE_HEIGHT_HEADER: CENTIMETER_INSTRUCTION,
    PACKAGE_LENGTH_HEADER: CENTIMETER_INSTRUCTION,
    PACKAGE_WIDTH_HEADER: CENTIMETER_INSTRUCTION,
    PICTURE_COUNT_HEADER: MAX_VALUES_3_INSTRUCTION,
    PACKAGE_CONTENTS_HEADER: MAX_VALUES_12_INSTRUCTION,
    PICTURE_SIZE_HEADER: MAX_VALUES_3_INSTRUCTION,
    COUNTRY_HEADER: MAX_VALUES_1_INSTRUCTION,
    FRAGILITY_HEADER: MAX_VALUES_1_INSTRUCTION,
}


class ImmutableWorkbookSource(NamedTuple):
    """One path-free immutable workbook payload captured before validation."""

    name: str
    content: bytes

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, content=<redacted>)"


class GlobalWBJoinPreflight(NamedTuple):
    """Globally unique comparison indexes for one closed registered source set."""

    source_by_equivalence: dict[str, tuple[dict, ...]]
    target_by_equivalence: dict[str, tuple[str, ...]]


class CatalogSourceScan(NamedTuple):
    """One complete in-memory scan of both registered immutable source sets."""

    upload_inputs: tuple[ImmutableWorkbookSource, ...]
    wb_inputs: tuple[ImmutableWorkbookSource, ...]
    upload_records: tuple[dict, ...]
    wb_identity_records: tuple[dict, ...]
    file_records: tuple[dict, ...]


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


def _seller_article_equivalence_key(value: object) -> str | None:
    """Build a comparison-only key while preserving the exact source value."""

    identity = _seller_article_identity(value)
    if identity is None:
        return None
    normalized = identity.translate(
        str.maketrans(
            {
                MULTIPLICATION_SIGN: CYRILLIC_X,
                "x": CYRILLIC_X,
                "X": CYRILLIC_X,
                "Х": CYRILLIC_X,
            }
        )
    )
    key = "".join(character for character in normalized if character.isalnum())
    return key or None


def _parse_article(value: object, target_ids: set[int] | None) -> dict | None:
    article = _seller_article_identity(value)
    if not article:
        return None
    id_match = ARTICLE_RE.match(article)
    sizes = SIZE_RE.findall(article)
    if not id_match or not sizes:
        return None
    artwork_id = int(id_match.group(2))
    if target_ids is not None and artwork_id not in target_ids:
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


def _header_map(
    row: tuple[object, ...],
    *,
    unique_headers: frozenset[str] = frozenset(),
    exact_headers: frozenset[str] = frozenset(),
) -> dict[str, int]:
    header: dict[str, int] = {}
    identity_headers = frozenset(
        {
            SELLER_HEADER,
            WB_HEADER,
            BARCODE_HEADER,
            BARCODES_HEADER,
        }
    )
    unique = {
        *identity_headers,
        *unique_headers,
    }
    for index, value in enumerate(row):
        text = _scalar(value)
        if text is None:
            continue
        if text in identity_headers and value != text:
            raise _matrix_error(
                "WORKBOOK_HEADER_NOT_EXACT",
                "one required identity header is not an exact raw string match",
            )
        if text in exact_headers and value != text:
            raise _matrix_error(
                "WORKBOOK_SOURCE_FIELD_HEADER_NOT_EXACT",
                "one approved source-bound header is not an exact raw string match",
            )
        if text in header and text in unique:
            raise _matrix_error(
                "WORKBOOK_HEADER_DUPLICATE",
                "one authoritative workbook contains a duplicate required header",
            )
        header.setdefault(text, index)
    return header


def _required_barcode_header(source_role: str) -> str:
    if source_role == "PRODUCT_UPLOAD_EXCEL":
        return BARCODES_HEADER
    if source_role == "WB_CABINET_EXPORT":
        return BARCODE_HEADER
    raise _matrix_error(
        "WORKBOOK_SOURCE_ROLE_INVALID",
        "one authoritative workbook has an unsupported source role",
    )


def _workbook_identifier_text(cell: object, field: str) -> str | None:
    """Return an exact textual identifier or fail before lossy coercion."""

    value = getattr(cell, "value", None) if cell is not None else None
    if value in (None, ""):
        return None
    if isinstance(value, str):
        return value
    if (
        field == "wb_article"
        and type(value) is int
        and 0 <= value <= EXCEL_MAX_EXACT_DECIMAL_INTEGER
        and getattr(cell, "number_format", "General") == "General"
    ):
        return str(value)
    raise _matrix_error(
        "WORKBOOK_IDENTIFIER_TYPE_UNSAFE",
        "one authoritative workbook identifier cannot be preserved exactly as text",
    )


def _workbook_source_field_value(cell: object) -> dict[str, object]:
    """Preserve one approved scalar cell without lossy text normalization."""

    value = getattr(cell, "value", None) if cell is not None else None
    if value in (None, ""):
        return {"value": None, "value_type": "blank"}
    if isinstance(value, str):
        return {"value": value, "value_type": "text"}
    if type(value) is bool:
        return {"value": value, "value_type": "boolean"}
    if type(value) is int:
        return {"value": value, "value_type": "integer"}
    if type(value) is float and math.isfinite(value):
        return {"value": value, "value_type": "decimal"}
    raise _matrix_error(
        "WORKBOOK_SOURCE_FIELD_TYPE_UNSAFE",
        "one approved source-bound field is not a supported scalar value",
    )


def _owner_review_headers(source_role: str) -> frozenset[str]:
    if source_role == "PRODUCT_UPLOAD_EXCEL":
        return UPLOAD_OWNER_REVIEW_HEADERS
    if source_role == "WB_CABINET_EXPORT":
        return WB_OWNER_REVIEW_HEADERS
    raise _matrix_error(
        "WORKBOOK_SOURCE_ROLE_INVALID",
        "one authoritative workbook has an unsupported source role",
    )


def _cell_at(row: tuple[object, ...], index: int) -> object | None:
    return row[index] if index < len(row) else None


def _one_row(worksheet: object, row_number: int) -> tuple[object, ...] | None:
    return next(
        worksheet.iter_rows(
            min_row=row_number,
            max_row=row_number,
            values_only=False,
        ),
        None,
    )


def _validated_product_sheet(
    workbook: object,
    source_role: str,
    *,
    include_owner_review_fields: bool = False,
):
    barcode_header = _required_barcode_header(source_role)
    if PRODUCT_SHEET_NAME not in workbook.sheetnames:
        raise _matrix_error(
            "WORKBOOK_PRODUCT_SHEET_MISSING",
            "one authoritative workbook has no exact product sheet",
        )
    worksheet = workbook[PRODUCT_SHEET_NAME]
    header_row = _one_row(worksheet, WORKBOOK_HEADER_ROW)
    if header_row is None:
        raise _matrix_error(
            "WORKBOOK_HEADER_INVALID",
            "one authoritative workbook has no exact header row",
        )
    owner_review_headers = (
        _owner_review_headers(source_role)
        if include_owner_review_fields
        else frozenset()
    )
    header_values = tuple(getattr(cell, "value", None) for cell in header_row)
    unique_owner_headers = owner_review_headers
    if source_role == "PRODUCT_UPLOAD_EXCEL":
        unique_owner_headers = frozenset(
            field
            for field in owner_review_headers
            if field != PACKED_WEIGHT_HEADER
        )
    header = _header_map(
        header_values,
        unique_headers=unique_owner_headers,
        exact_headers=owner_review_headers,
    )
    required = {SELLER_HEADER, WB_HEADER, barcode_header}
    alternate_barcode_header = (
        BARCODE_HEADER if barcode_header == BARCODES_HEADER else BARCODES_HEADER
    )
    if not required.issubset(header) or alternate_barcode_header in header:
        raise _matrix_error(
            "WORKBOOK_HEADER_INVALID",
            "one authoritative workbook does not match the exact header contract",
        )
    if include_owner_review_fields and source_role == "PRODUCT_UPLOAD_EXCEL":
        if not owner_review_headers.issubset(header):
            raise _matrix_error(
                "WORKBOOK_SOURCE_FIELD_HEADER_MISSING",
                "one authoritative workbook lacks an approved source-bound header",
            )
    if include_owner_review_fields and source_role == "WB_CABINET_EXPORT":
        if (
            KIZ_HEADER in header or PRICE_HEADER in header
        ):
            raise _matrix_error(
                "WORKBOOK_SOURCE_FIELD_HEADER_UNEXPECTED",
                "one registered WB workbook contains a field reserved to upload catalogs",
            )
    instruction_row = _one_row(worksheet, WORKBOOK_INSTRUCTION_ROW)
    if instruction_row is None:
        raise _matrix_error(
            "WORKBOOK_INSTRUCTION_ROW_INVALID",
            "one authoritative workbook has no exact instruction row",
        )
    seller_instruction = getattr(
        _cell_at(instruction_row, header[SELLER_HEADER]),
        "value",
        None,
    )
    wb_instruction = getattr(
        _cell_at(instruction_row, header[WB_HEADER]),
        "value",
        None,
    )
    barcode_instruction = getattr(
        _cell_at(instruction_row, header[barcode_header]),
        "value",
        None,
    )
    if (
        seller_instruction != SELLER_INSTRUCTION
        or wb_instruction != WB_INSTRUCTION
        or barcode_instruction not in (None, "")
    ):
        raise _matrix_error(
            "WORKBOOK_INSTRUCTION_ROW_INVALID",
            "one authoritative workbook instruction row differs from its contract",
        )
    if include_owner_review_fields and source_role == "PRODUCT_UPLOAD_EXCEL":
        packed_weight_columns = [
            index
            for index, value in enumerate(header_values)
            if value == PACKED_WEIGHT_HEADER
        ]
        instructed_weight_columns = [
            index
            for index in packed_weight_columns
            if getattr(_cell_at(instruction_row, index), "value", None)
            == PACKED_WEIGHT_INSTRUCTION
        ]
        if (
            len(packed_weight_columns) != 2
            or len(instructed_weight_columns) != 1
            or {
                getattr(_cell_at(instruction_row, index), "value", None)
                for index in packed_weight_columns
            }
            != {None, PACKED_WEIGHT_INSTRUCTION}
        ):
            raise _matrix_error(
                "WORKBOOK_SOURCE_FIELD_HEADER_AMBIGUOUS",
                "the upload workbook packed-weight header cannot be resolved safely",
            )
        header[PACKED_WEIGHT_HEADER] = instructed_weight_columns[0]
    if include_owner_review_fields and source_role == "WB_CABINET_EXPORT":
        owner_review_headers = frozenset(
            field for field in owner_review_headers if field in header
        )
    if include_owner_review_fields:
        for field in owner_review_headers:
            observed_instruction = getattr(
                _cell_at(instruction_row, header[field]),
                "value",
                None,
            )
            if observed_instruction != OWNER_REVIEW_INSTRUCTION_CONTRACT[field]:
                raise _matrix_error(
                    "WORKBOOK_SOURCE_FIELD_INSTRUCTION_INVALID",
                    "one approved source-bound field differs from its exact instruction contract",
                )
    first_data_row = _one_row(worksheet, WORKBOOK_FIRST_DATA_ROW)
    if first_data_row is None or _workbook_identifier_text(
        _cell_at(first_data_row, header[SELLER_HEADER]),
        "seller_article",
    ) is None:
        raise _matrix_error(
            "WORKBOOK_FIRST_DATA_ROW_INVALID",
            "one authoritative workbook does not begin product data at the exact row",
        )
    return worksheet, header, barcode_header, owner_review_headers


def _scan_workbook_identity_records(
    source: Path | ImmutableWorkbookSource,
    source_role: str,
    *,
    full_workbook_mode: bool = True,
    expected_data_rows: int | None = None,
    include_owner_review_fields: bool = False,
) -> list[dict]:
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_READER_UNAVAILABLE",
            "XLSX validation requires the optional openpyxl dependency",
        ) from None
    if isinstance(source, ImmutableWorkbookSource):
        workbook_source = source
    elif isinstance(source, Path):
        try:
            workbook_source = ImmutableWorkbookSource(
                name=source.name,
                content=source.read_bytes(),
            )
        except OSError:
            raise binding_runtime.BindingSafetyError(
                "WORKBOOK_UNREADABLE",
                "one authoritative workbook cannot be read",
            ) from None
    else:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_INPUT_INVALID",
            "one authoritative workbook input is invalid",
        )
    if (
        not isinstance(workbook_source.name, str)
        or not workbook_source.name
        or type(workbook_source.content) is not bytes
    ):
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_INPUT_INVALID",
            "one authoritative workbook input is invalid",
        )
    if not full_workbook_mode and (
        type(expected_data_rows) is not int or expected_data_rows <= 0
    ):
        raise _matrix_error(
            "WORKBOOK_STREAMING_ROW_COUNT_REQUIRED",
            "streaming workbook validation requires a positive registered row count",
        )
    stream = BytesIO(workbook_source.content)
    try:
        # Late WB exports may contain a stale worksheet dimension that truncates
        # read-only iteration at 1,000 rows. Callers keep full mode for those
        # exports. Hash-pinned upload catalogs have separately verified row
        # counts and may use streaming mode without mutating their bytes.
        workbook = load_workbook(
            stream,
            read_only=not full_workbook_mode,
            data_only=True,
        )
    except Exception:
        stream.close()
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_UNREADABLE",
            "one authoritative workbook cannot be read",
        ) from None
    records: list[dict] = []
    try:
        worksheet, header, barcode_header, owner_review_headers = _validated_product_sheet(
            workbook,
            source_role,
            include_owner_review_fields=include_owner_review_fields,
        )
        seller_column = header[SELLER_HEADER]
        wb_column = header[WB_HEADER]
        barcode_column = header[barcode_header]
        for row_number, row in enumerate(
            worksheet.iter_rows(
                min_row=WORKBOOK_FIRST_DATA_ROW,
                values_only=False,
            ),
            start=WORKBOOK_FIRST_DATA_ROW,
        ):
            seller_article = _workbook_identifier_text(
                _cell_at(row, seller_column),
                "seller_article",
            )
            wb_article = _workbook_identifier_text(
                _cell_at(row, wb_column),
                "wb_article",
            )
            barcode = _workbook_identifier_text(
                _cell_at(row, barcode_column),
                "barcode",
            )
            if seller_article is None:
                if wb_article is not None or barcode is not None:
                    raise _matrix_error(
                        "WORKBOOK_IDENTITY_ROW_INVALID",
                        "one authoritative workbook row has identities without a seller article",
                    )
                continue
            record = {
                "seller_article": seller_article,
                "source_role": source_role,
                "source_file": workbook_source.name,
                "source_sheet": worksheet.title,
                "source_row": row_number,
                "wb_article": wb_article,
                "barcode": barcode,
            }
            if include_owner_review_fields:
                record["source_bound_fields"] = {
                    field: _workbook_source_field_value(
                        _cell_at(row, header[field])
                    )
                    for field in OWNER_REVIEW_PRODUCT_FIELDS
                    if field in owner_review_headers
                }
            records.append(record)
        if expected_data_rows is not None and len(records) != expected_data_rows:
            raise _matrix_error(
                "WORKBOOK_SOURCE_ROW_COUNT_MISMATCH",
                "one authoritative workbook row count differs from its registered contract",
            )
    except binding_runtime.BindingSafetyError:
        raise
    except Exception:
        raise binding_runtime.BindingSafetyError(
            "WORKBOOK_SCAN_FAILED",
            "one authoritative workbook cannot be validated",
        ) from None
    finally:
        workbook.close()
        stream.close()
    return records


def _scan_workbook(
    source: Path | ImmutableWorkbookSource,
    target_ids: set[int] | None,
    source_role: str,
) -> list[dict]:
    records: list[dict] = []
    for identity_record in _scan_workbook_identity_records(source, source_role):
        parsed = _parse_article(identity_record.get("seller_article"), target_ids)
        if parsed is None:
            continue
        parsed.update(identity_record)
        records.append(parsed)
    return records


def _matrix_error(code: str, message: str) -> binding_runtime.BindingSafetyError:
    return binding_runtime.BindingSafetyError(code, message)


def _parse_matrix_bytes(content: bytes) -> dict:
    try:
        matrix = binding_runtime.strict_json_loads(
            content.decode("utf-8-sig")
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
    except UnicodeError:
        raise _matrix_error(
            "MATRIX_ENCODING_INVALID",
            "accepted matrix is not valid UTF-8 text",
        ) from None
    if not isinstance(matrix, dict) or not isinstance(matrix.get("artworks"), list):
        raise _matrix_error(
            "MATRIX_SCHEMA_INVALID",
            "accepted matrix does not contain the required artwork records",
        )
    return matrix


def _load_matrix(matrix_path: Path) -> dict:
    try:
        content = matrix_path.read_bytes()
    except OSError:
        raise _matrix_error(
            "MATRIX_UNAVAILABLE",
            "accepted matrix cannot be read",
        ) from None
    return _parse_matrix_bytes(content)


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
        content = candidate.read_bytes()
    except OSError:
        raise _matrix_error(
            "MATRIX_UNREADABLE",
            "reviewed accepted matrix cannot be verified",
        ) from None
    actual_sha256 = hashlib.sha256(content).hexdigest()
    if actual_sha256 != ACCEPTED_MATRIX_SHA256:
        raise _matrix_error(
            "MATRIX_HASH_MISMATCH",
            "reviewed accepted matrix does not match its pinned SHA-256",
        )
    matrix = _parse_matrix_bytes(content)
    if any(matrix.get(key) != value for key, value in ACCEPTED_MATRIX_CONTRACT.items()):
        raise _matrix_error(
            "MATRIX_CONTRACT_MISMATCH",
            "reviewed matrix metadata does not match the accepted authority contract",
        )
    return matrix


def _load_registered_source_chain(index_path: Path) -> tuple[dict, dict, dict]:
    """Load and verify the complete reviewed v3 -> v2 -> v1 index chain."""

    try:
        candidate = index_path.resolve(strict=False)
        expected = REGISTERED_SOURCE_INDEX_PATH.resolve(strict=False)
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_INDEX_PATH_UNRESOLVED",
            "registered WB source index path cannot be resolved",
        ) from None
    if candidate != expected:
        raise _matrix_error(
            "WB_SOURCE_INDEX_PATH_NOT_CANONICAL",
            "only the reviewed sibling WB source index is accepted",
        )
    if not candidate.is_file():
        raise _matrix_error(
            "WB_SOURCE_INDEX_UNAVAILABLE",
            "reviewed WB source index is unavailable",
        )
    try:
        content = candidate.read_bytes()
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_INDEX_UNREADABLE",
            "reviewed WB source index cannot be verified",
        ) from None
    if hashlib.sha256(content).hexdigest() != REGISTERED_SOURCE_INDEX_SHA256:
        raise _matrix_error(
            "WB_SOURCE_INDEX_HASH_MISMATCH",
            "reviewed WB source index does not match its pinned SHA-256",
        )
    try:
        payload = binding_runtime.strict_json_loads(content.decode("utf-8-sig"))
    except binding_runtime.DuplicateJsonKeyError:
        raise _matrix_error(
            "WB_SOURCE_INDEX_DUPLICATE_KEY",
            "reviewed WB source index contains a duplicate JSON key",
        ) from None
    except json.JSONDecodeError:
        raise _matrix_error(
            "WB_SOURCE_INDEX_JSON_INVALID",
            "reviewed WB source index contains invalid JSON",
        ) from None
    except UnicodeError:
        raise _matrix_error(
            "WB_SOURCE_INDEX_UNREADABLE",
            "reviewed WB source index cannot be verified",
        ) from None
    if not isinstance(payload, dict) or any(
        payload.get(key) != value
        for key, value in REGISTERED_SOURCE_INDEX_CONTRACT.items()
    ):
        raise _matrix_error(
            "WB_SOURCE_INDEX_CONTRACT_MISMATCH",
            "reviewed WB source index metadata does not match its contract",
        )
    if payload.get("extension") != REGISTERED_SOURCE_EXTENSION_CONTRACT:
        raise _matrix_error(
            "WB_SOURCE_INDEX_EXTENSION_MISMATCH",
            "reviewed WB source index does not preserve its pinned base-index contract",
        )
    try:
        base_content = REGISTERED_SOURCE_BASE_INDEX_PATH.read_bytes()
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_BASE_INDEX_UNAVAILABLE",
            "reviewed WB base source index cannot be verified",
        ) from None
    if hashlib.sha256(base_content).hexdigest() != REGISTERED_SOURCE_BASE_INDEX_SHA256:
        raise _matrix_error(
            "WB_SOURCE_BASE_INDEX_HASH_MISMATCH",
            "reviewed WB base source index differs from its pinned identity",
        )
    try:
        base_payload = binding_runtime.strict_json_loads(
            base_content.decode("utf-8-sig")
        )
    except (
        binding_runtime.DuplicateJsonKeyError,
        json.JSONDecodeError,
        UnicodeError,
    ):
        raise _matrix_error(
            "WB_SOURCE_BASE_INDEX_INVALID",
            "reviewed WB base source index cannot be validated",
        ) from None
    if not isinstance(base_payload, dict) or any(
        base_payload.get(key) != value
        for key, value in REGISTERED_SOURCE_BASE_INDEX_CONTRACT.items()
    ):
        raise _matrix_error(
            "WB_SOURCE_BASE_INDEX_CONTRACT_MISMATCH",
            "reviewed WB base source index metadata does not match its contract",
        )
    if (
        base_payload.get("extension")
        != REGISTERED_SOURCE_BASE_EXTENSION_CONTRACT
    ):
        raise _matrix_error(
            "WB_SOURCE_BASE_EXTENSION_MISMATCH",
            "reviewed WB base source index does not preserve its root-index contract",
        )
    try:
        root_content = REGISTERED_SOURCE_ROOT_INDEX_PATH.read_bytes()
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_ROOT_INDEX_UNAVAILABLE",
            "reviewed WB root source index cannot be verified",
        ) from None
    if hashlib.sha256(root_content).hexdigest() != REGISTERED_SOURCE_ROOT_INDEX_SHA256:
        raise _matrix_error(
            "WB_SOURCE_ROOT_INDEX_HASH_MISMATCH",
            "reviewed WB root source index differs from its pinned identity",
        )
    try:
        root_payload = binding_runtime.strict_json_loads(
            root_content.decode("utf-8-sig")
        )
    except (
        binding_runtime.DuplicateJsonKeyError,
        json.JSONDecodeError,
        UnicodeError,
    ):
        raise _matrix_error(
            "WB_SOURCE_ROOT_INDEX_INVALID",
            "reviewed WB root source index cannot be validated",
        ) from None
    if not isinstance(root_payload, dict) or any(
        root_payload.get(key) != value
        for key, value in REGISTERED_SOURCE_ROOT_INDEX_CONTRACT.items()
    ):
        raise _matrix_error(
            "WB_SOURCE_ROOT_INDEX_CONTRACT_MISMATCH",
            "reviewed WB root source index metadata does not match its contract",
        )
    return payload, base_payload, root_payload


def _load_registered_source_index(index_path: Path) -> dict:
    """Load the current v3 index after verifying its complete ancestry."""

    payload, _, _ = _load_registered_source_chain(index_path)
    return payload


def _registered_wb_export_inputs(
    source_directory: Path,
    *,
    index_path: Path | None = None,
) -> tuple[ImmutableWorkbookSource, ...]:
    """Capture and verify the exact closed registered WB source set."""

    index = _load_registered_source_index(index_path or REGISTERED_SOURCE_INDEX_PATH)
    source_set = index.get("wb_store_exports")
    if not isinstance(source_set, dict):
        raise _matrix_error(
            "WB_SOURCE_SET_SCHEMA_INVALID",
            "reviewed WB source index has no valid WB source set",
        )
    files = source_set.get("files")
    expected_count = source_set.get("file_count")
    expected_record_count = source_set.get("record_count")
    if (
        not isinstance(files, list)
        or type(expected_count) is not int
        or expected_count <= 0
        or len(files) != expected_count
        or type(expected_record_count) is not int
        or expected_record_count <= 0
        or source_set.get("file_set_closed") is not True
        or source_set.get("sheet") != PRODUCT_SHEET_NAME
        or source_set.get("header_row") != WORKBOOK_HEADER_ROW
        or source_set.get("instruction_row") != WORKBOOK_INSTRUCTION_ROW
        or source_set.get("first_data_row") != WORKBOOK_FIRST_DATA_ROW
        or source_set.get("openpyxl_read_contract")
        != "FULL_WORKBOOK_MODE_REQUIRED_STALE_DIMENSIONS_MUST_NOT_TRUNCATE_ROWS"
    ):
        raise _matrix_error(
            "WB_SOURCE_SET_SCHEMA_INVALID",
            "reviewed WB source set has an invalid closed file list",
        )
    expected_names: list[str] = []
    expected_files: list[tuple[Path, str, int, str]] = []
    for item in files:
        if not isinstance(item, dict):
            raise _matrix_error(
                "WB_SOURCE_SET_SCHEMA_INVALID",
                "reviewed WB source set contains an invalid file entry",
            )
        name = item.get("name")
        byte_count = item.get("bytes")
        expected_sha256 = item.get("sha256")
        record_count = item.get("record_count")
        if (
            not isinstance(name, str)
            or not name
            or Path(name).name != name
            or Path(name).suffix.casefold() != ".xlsx"
            or type(byte_count) is not int
            or byte_count <= 0
            or type(record_count) is not int
            or record_count <= 0
            or not isinstance(expected_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None
        ):
            raise _matrix_error(
                "WB_SOURCE_SET_SCHEMA_INVALID",
                "reviewed WB source set contains invalid file identity metadata",
            )
        if name in expected_names:
            raise _matrix_error(
                "WB_SOURCE_SET_DUPLICATE_FILE",
                "reviewed WB source set repeats one workbook name",
            )
        expected_names.append(name)
        expected_files.append(
            (
                binding_runtime.contained_target(source_directory, name),
                name,
                byte_count,
                expected_sha256,
            )
        )
    try:
        observed_names = {
            path.name
            for path in source_directory.iterdir()
            if path.is_file() and path.suffix.casefold() == ".xlsx"
        }
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_DIRECTORY_UNREADABLE",
            "registered WB source directory cannot be inspected",
        ) from None
    if observed_names != set(expected_names):
        raise _matrix_error(
            "WB_SOURCE_FILE_SET_MISMATCH",
            "registered WB source directory differs from the reviewed closed file set",
        )
    verified_inputs: list[ImmutableWorkbookSource] = []
    for path, name, byte_count, expected_sha256 in expected_files:
        try:
            content = path.read_bytes()
        except OSError:
            raise _matrix_error(
                "WB_SOURCE_FILE_UNAVAILABLE",
                "one registered WB source workbook cannot be verified",
            ) from None
        if len(content) != byte_count:
            raise _matrix_error(
                "WB_SOURCE_FILE_SIZE_MISMATCH",
                "one registered WB source workbook differs from its reviewed size",
            )
        if hashlib.sha256(content).hexdigest() != expected_sha256:
            raise _matrix_error(
                "WB_SOURCE_FILE_HASH_MISMATCH",
                "one registered WB source workbook differs from its reviewed identity",
            )
        verified_inputs.append(ImmutableWorkbookSource(name=name, content=content))
    try:
        final_names = {
            path.name
            for path in source_directory.iterdir()
            if path.is_file() and path.suffix.casefold() == ".xlsx"
        }
    except OSError:
        raise _matrix_error(
            "WB_SOURCE_DIRECTORY_UNREADABLE",
            "registered WB source directory cannot be inspected",
        ) from None
    if final_names != set(expected_names):
        raise _matrix_error(
            "WB_SOURCE_FILE_SET_MISMATCH",
            "registered WB source directory differs from the reviewed closed file set",
        )
    return tuple(verified_inputs)


def _registered_upload_catalog_inputs(
    source_directory: Path,
    root_index: dict,
) -> tuple[ImmutableWorkbookSource, ...]:
    """Capture the exact 16-workbook upload plan pinned by the v1 root index."""

    source_set = root_index.get("planned_upload_catalogs")
    if not isinstance(source_set, dict):
        raise _matrix_error(
            "UPLOAD_PLAN_SOURCE_SET_SCHEMA_INVALID",
            "reviewed root source index has no valid upload-plan source set",
        )
    files = source_set.get("files")
    expected_count = source_set.get("file_count")
    if (
        not isinstance(files, list)
        or type(expected_count) is not int
        or expected_count <= 0
        or len(files) != expected_count
    ):
        raise _matrix_error(
            "UPLOAD_PLAN_SOURCE_SET_SCHEMA_INVALID",
            "reviewed upload-plan source set has an invalid closed file list",
        )
    expected_names: set[str] = set()
    expected_files: list[tuple[Path, str, int, str]] = []
    for item in files:
        if not isinstance(item, dict):
            raise _matrix_error(
                "UPLOAD_PLAN_SOURCE_SET_SCHEMA_INVALID",
                "reviewed upload-plan source set contains an invalid file entry",
            )
        name = item.get("name")
        byte_count = item.get("bytes")
        expected_sha256 = item.get("sha256")
        if (
            not isinstance(name, str)
            or not name
            or Path(name).name != name
            or Path(name).suffix.casefold() != ".xlsx"
            or type(byte_count) is not int
            or byte_count <= 0
            or not isinstance(expected_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None
            or name in expected_names
        ):
            raise _matrix_error(
                "UPLOAD_PLAN_SOURCE_SET_SCHEMA_INVALID",
                "reviewed upload-plan source set contains invalid file identity metadata",
            )
        expected_names.add(name)
        expected_files.append(
            (
                binding_runtime.contained_target(source_directory, name),
                name,
                byte_count,
                expected_sha256,
            )
        )
    try:
        observed_names = {
            path.name
            for path in source_directory.iterdir()
            if path.is_file() and path.suffix.casefold() == ".xlsx"
        }
    except OSError:
        raise _matrix_error(
            "UPLOAD_PLAN_SOURCE_DIRECTORY_UNREADABLE",
            "registered upload-plan directory cannot be inspected",
        ) from None
    if observed_names != expected_names:
        raise _matrix_error(
            "UPLOAD_PLAN_SOURCE_FILE_SET_MISMATCH",
            "registered upload-plan directory differs from the reviewed closed file set",
        )
    verified_inputs: list[ImmutableWorkbookSource] = []
    for path, name, byte_count, expected_sha256 in expected_files:
        try:
            content = path.read_bytes()
        except OSError:
            raise _matrix_error(
                "UPLOAD_PLAN_SOURCE_FILE_UNAVAILABLE",
                "one registered upload-plan workbook cannot be verified",
            ) from None
        if len(content) != byte_count:
            raise _matrix_error(
                "UPLOAD_PLAN_SOURCE_FILE_SIZE_MISMATCH",
                "one registered upload-plan workbook differs from its reviewed size",
            )
        if hashlib.sha256(content).hexdigest() != expected_sha256:
            raise _matrix_error(
                "UPLOAD_PLAN_SOURCE_FILE_HASH_MISMATCH",
                "one registered upload-plan workbook differs from its reviewed identity",
            )
        verified_inputs.append(ImmutableWorkbookSource(name=name, content=content))
    return tuple(verified_inputs)


def _scan_registered_upload_catalogs(
    source_directory: Path,
    root_index: dict,
    *,
    scanner=None,
) -> list[dict]:
    source_set = root_index["planned_upload_catalogs"]
    expected_by_file = {
        item["name"]: item["seller_article_rows"]
        for item in source_set["files"]
    }
    records: list[dict] = []
    observed_by_file: dict[str, int] = {}
    for workbook_input in _registered_upload_catalog_inputs(
        source_directory,
        root_index,
    ):
        if scanner is None:
            identity_records = _scan_workbook_identity_records(
                workbook_input,
                "PRODUCT_UPLOAD_EXCEL",
                full_workbook_mode=False,
                expected_data_rows=expected_by_file[workbook_input.name],
            )
        else:
            identity_records = scanner(
                workbook_input,
                None,
                "PRODUCT_UPLOAD_EXCEL",
            )
        observed_by_file[workbook_input.name] = len(identity_records)
        workbook_records = []
        for identity_record in identity_records:
            parsed = _parse_article(
                identity_record.get("seller_article"),
                None,
            )
            if parsed is None:
                raise _matrix_error(
                    "UPLOAD_PLAN_SOURCE_ARTICLE_INVALID",
                    "one registered upload-plan row has an invalid seller article",
                )
            parsed.update(identity_record)
            workbook_records.append(parsed)
        records.extend(workbook_records)
    if observed_by_file != expected_by_file or len(records) != source_set.get(
        "seller_article_rows"
    ):
        raise _matrix_error(
            "UPLOAD_PLAN_SOURCE_ROW_COUNT_MISMATCH",
            "registered upload-plan rows differ from the reviewed source index",
        )
    return records


def _scan_registered_wb_exports_with_global(
    source_directory: Path,
    target_ids: set[int],
    *,
    scanner=None,
) -> tuple[list[dict], list[dict]]:
    workbook_inputs = _registered_wb_export_inputs(source_directory)
    index = _load_registered_source_index(REGISTERED_SOURCE_INDEX_PATH)
    source_set = index["wb_store_exports"]
    expected_by_file = {
        item["name"]: item["record_count"]
        for item in source_set["files"]
    }
    selected_records: list[dict] = []
    global_records: list[dict] = []
    all_identity_records: list[dict] = []
    observed_by_file: dict[str, int] = {}
    for workbook_input in workbook_inputs:
        if scanner is None:
            identity_records = _scan_workbook_identity_records(
                workbook_input,
                "WB_CABINET_EXPORT",
            )
        else:
            identity_records = scanner(
                workbook_input,
                None,
                "WB_CABINET_EXPORT",
            )
        observed_by_file[workbook_input.name] = len(identity_records)
        all_identity_records.extend(identity_records)
    if observed_by_file != expected_by_file or len(all_identity_records) != source_set.get(
        "record_count"
    ):
        raise _matrix_error(
            "WB_SOURCE_ROW_COUNT_MISMATCH",
            "registered WB source rows differ from the reviewed source index",
        )
    _index_scanned_wb_records(all_identity_records)
    for identity_record in all_identity_records:
        global_parsed = _parse_article(
            identity_record.get("seller_article"),
            None,
        )
        if global_parsed is None:
            continue
        if (
            _scalar(identity_record.get("wb_article")) is None
            and _scalar(identity_record.get("barcode")) is None
        ):
            continue
        global_parsed.update(identity_record)
        global_records.append(global_parsed)
        parsed = _parse_article(
            identity_record.get("seller_article"),
            target_ids,
        )
        if parsed is None:
            continue
        parsed.update(identity_record)
        selected_records.append(parsed)
    return selected_records, global_records


def _scan_registered_wb_exports(
    source_directory: Path,
    target_ids: set[int],
    *,
    scanner=None,
) -> list[dict]:
    selected_records, _ = _scan_registered_wb_exports_with_global(
        source_directory,
        target_ids,
        scanner=scanner,
    )
    return selected_records


def _verify_captured_source_set_unchanged(
    source_directory: Path,
    inputs: tuple[ImmutableWorkbookSource, ...],
    *,
    error_prefix: str,
) -> None:
    """Recheck one closed source set after scanning without exposing its paths."""

    expected_names = {item.name for item in inputs}
    try:
        observed_names = {
            path.name
            for path in source_directory.iterdir()
            if path.is_file() and path.suffix.casefold() == ".xlsx"
        }
    except OSError:
        raise _matrix_error(
            f"{error_prefix}_DIRECTORY_UNREADABLE",
            "one registered source directory cannot be reverified",
        ) from None
    if observed_names != expected_names:
        raise _matrix_error(
            f"{error_prefix}_FILE_SET_CHANGED",
            "one registered closed source set changed during validation",
        )
    for source in inputs:
        path = binding_runtime.contained_target(source_directory, source.name)
        try:
            observed = path.read_bytes()
        except OSError:
            raise _matrix_error(
                f"{error_prefix}_FILE_UNAVAILABLE",
                "one registered source workbook cannot be reverified",
            ) from None
        if observed != source.content:
            raise _matrix_error(
                f"{error_prefix}_FILE_CHANGED",
                "one registered source workbook changed during validation",
            )


def _catalog_receipt_file_record(
    workbook_input: ImmutableWorkbookSource,
    expected_row_count: int,
    actual_row_count: int,
    source_role: str,
) -> dict:
    return {
        "filename": workbook_input.name,
        "byte_size": len(workbook_input.content),
        "sha256": hashlib.sha256(workbook_input.content).hexdigest(),
        "product_sheet": PRODUCT_SHEET_NAME,
        "header_row": WORKBOOK_HEADER_ROW,
        "instruction_row": WORKBOOK_INSTRUCTION_ROW,
        "first_data_row": WORKBOOK_FIRST_DATA_ROW,
        "required_headers": [
            SELLER_HEADER,
            WB_HEADER,
            _required_barcode_header(source_role),
        ],
        "expected_row_count": expected_row_count,
        "actual_row_count": actual_row_count,
    }


def _scan_catalog_source_sets(
    upload_catalog_directory: Path,
    wb_export_directory: Path,
    *,
    identity_scanner=None,
    include_owner_review_fields: bool = False,
) -> CatalogSourceScan:
    """Run the existing scanner over both complete registered source sets."""

    current_index, _, root_index = _load_registered_source_chain(
        REGISTERED_SOURCE_INDEX_PATH
    )
    upload_source_set = root_index.get("planned_upload_catalogs")
    wb_source_set = current_index.get("wb_store_exports")
    if not isinstance(upload_source_set, dict) or not isinstance(wb_source_set, dict):
        raise _matrix_error(
            "CATALOG_RECEIPT_SOURCE_INDEX_INVALID",
            "registered source indexes do not contain both required source sets",
        )
    upload_files = upload_source_set.get("files")
    wb_files = wb_source_set.get("files")
    if not isinstance(upload_files, list) or not isinstance(wb_files, list):
        raise _matrix_error(
            "CATALOG_RECEIPT_SOURCE_INDEX_INVALID",
            "registered source indexes contain an invalid file list",
        )
    upload_expected = {
        item.get("name"): item.get("seller_article_rows")
        for item in upload_files
        if isinstance(item, dict)
    }
    wb_expected = {
        item.get("name"): item.get("record_count")
        for item in wb_files
        if isinstance(item, dict)
    }
    if (
        len(upload_expected) != len(upload_files)
        or len(wb_expected) != len(wb_files)
        or any(
            not isinstance(name, str)
            or type(count) is not int
            or count <= 0
            for expected in (upload_expected, wb_expected)
            for name, count in expected.items()
        )
    ):
        raise _matrix_error(
            "CATALOG_RECEIPT_SOURCE_INDEX_INVALID",
            "registered source indexes contain invalid row-count metadata",
        )

    upload_inputs = _registered_upload_catalog_inputs(
        upload_catalog_directory,
        root_index,
    )
    wb_inputs = _registered_wb_export_inputs(
        wb_export_directory,
        index_path=REGISTERED_SOURCE_INDEX_PATH,
    )
    folded_names = [
        item.name.casefold() for item in (*upload_inputs, *wb_inputs)
    ]
    if len(folded_names) != len(set(folded_names)):
        raise _matrix_error(
            "CATALOG_RECEIPT_SOURCE_FILENAME_COLLISION",
            "registered source sets contain a cross-set filename collision",
        )

    scan = identity_scanner or _scan_workbook_identity_records
    upload_records: list[dict] = []
    wb_identity_records: list[dict] = []
    file_records: list[dict] = []
    for workbook_input in upload_inputs:
        expected_rows = upload_expected[workbook_input.name]
        scan_options = {
            "full_workbook_mode": True,
            "expected_data_rows": expected_rows,
        }
        if include_owner_review_fields:
            scan_options["include_owner_review_fields"] = True
        identity_records = scan(
            workbook_input,
            "PRODUCT_UPLOAD_EXCEL",
            **scan_options,
        )
        parsed_records: list[dict] = []
        for identity_record in identity_records:
            parsed = _parse_article(identity_record.get("seller_article"), None)
            if parsed is None:
                raise _matrix_error(
                    "CATALOG_RECEIPT_UPLOAD_ARTICLE_INVALID",
                    "one registered upload row has an invalid seller article",
                )
            parsed.update(identity_record)
            parsed_records.append(parsed)
        upload_records.extend(parsed_records)
        file_records.append(
            _catalog_receipt_file_record(
                workbook_input,
                expected_rows,
                len(identity_records),
                "PRODUCT_UPLOAD_EXCEL",
            )
        )
    if len(upload_records) != upload_source_set.get("seller_article_rows"):
        raise _matrix_error(
            "CATALOG_RECEIPT_UPLOAD_ROW_COUNT_MISMATCH",
            "registered upload rows differ from their closed source contract",
        )
    _index_scanned_upload_records(upload_records)

    for workbook_input in wb_inputs:
        expected_rows = wb_expected[workbook_input.name]
        scan_options = {
            "full_workbook_mode": True,
            "expected_data_rows": expected_rows,
        }
        if include_owner_review_fields:
            scan_options["include_owner_review_fields"] = True
        identity_records = scan(
            workbook_input,
            "WB_CABINET_EXPORT",
            **scan_options,
        )
        wb_identity_records.extend(identity_records)
        file_records.append(
            _catalog_receipt_file_record(
                workbook_input,
                expected_rows,
                len(identity_records),
                "WB_CABINET_EXPORT",
            )
        )
    if len(wb_identity_records) != wb_source_set.get("record_count"):
        raise _matrix_error(
            "CATALOG_RECEIPT_WB_ROW_COUNT_MISMATCH",
            "registered WB rows differ from their closed source contract",
        )
    _index_scanned_wb_records(wb_identity_records)

    _verify_captured_source_set_unchanged(
        upload_catalog_directory,
        upload_inputs,
        error_prefix="CATALOG_RECEIPT_UPLOAD_SOURCE",
    )
    _verify_captured_source_set_unchanged(
        wb_export_directory,
        wb_inputs,
        error_prefix="CATALOG_RECEIPT_WB_SOURCE",
    )
    return CatalogSourceScan(
        upload_inputs=upload_inputs,
        wb_inputs=wb_inputs,
        upload_records=tuple(upload_records),
        wb_identity_records=tuple(wb_identity_records),
        file_records=tuple(file_records),
    )


def _matrix_authoritative_records(
    matrix: dict,
    *,
    accepted_matrix_provenance: bool = True,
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
                if wb_article is None or barcode is None:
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
                wb_fact = {
                    "seller_article": article,
                    "wb_article": wb_article,
                    "barcode": barcode,
                    "source_role": (
                        "ACCEPTED_MATRIX_WB_FACT"
                        if accepted_matrix_provenance
                        else "UNVERIFIED_MATRIX_WB_FACT"
                    ),
                    "matrix_artwork_index": artwork_index,
                    "matrix_record_index": record_index,
                }
                if accepted_matrix_provenance:
                    wb_fact.update(
                        {
                            "source_locator": "accepted_matrix",
                            "source_file": ACCEPTED_MATRIX_FILENAME,
                            "source_sha256": ACCEPTED_MATRIX_SHA256,
                        }
                    )
                wb_by_article[article] = wb_fact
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
    seen_wb_articles: set[str] = set()
    seen_barcodes: set[str] = set()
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
        wb_article = _scalar(record.get("wb_article"))
        barcode = _scalar(record.get("barcode"))
        if (wb_article is None) != (barcode is None):
            raise _matrix_error(
                "WB_SOURCE_PARTIAL_IDENTITY",
                "one registered WB source row contains an incomplete identity pair",
            )
        if wb_article is None:
            continue
        if wb_article in seen_wb_articles:
            raise _matrix_error(
                "WB_SOURCE_WB_ARTICLE_DUPLICATE",
                "registered WB source contains a duplicate WB article",
            )
        if barcode in seen_barcodes:
            raise _matrix_error(
                "WB_SOURCE_BARCODE_DUPLICATE",
                "registered WB source contains a duplicate barcode",
            )
        seen_wb_articles.add(wb_article)
        seen_barcodes.add(barcode)
        indexed[article] = record
    return indexed


def _build_global_wb_join_preflight(
    global_upload_records: list[dict],
    global_wb_records: list[dict],
) -> GlobalWBJoinPreflight:
    """Validate global identities before any current-scope fallback is possible."""

    upload_by_article = _index_scanned_upload_records(global_upload_records)
    wb_by_article = _index_scanned_wb_records(global_wb_records)
    source_by_equivalence: dict[str, list[dict]] = defaultdict(list)
    for source_article, record in wb_by_article.items():
        key = _seller_article_equivalence_key(source_article)
        if key is not None:
            source_by_equivalence[key].append(record)
    target_by_equivalence: dict[str, list[str]] = defaultdict(list)
    for target_article in upload_by_article:
        key = _seller_article_equivalence_key(target_article)
        if key is not None:
            target_by_equivalence[key].append(target_article)
    return GlobalWBJoinPreflight(
        source_by_equivalence={
            key: tuple(records)
            for key, records in source_by_equivalence.items()
        },
        target_by_equivalence={
            key: tuple(articles)
            for key, articles in target_by_equivalence.items()
        },
    )


def _catalog_receipt_scope_from_matrix(matrix: dict) -> tuple[dict, ...]:
    """Read the exact selected-90 scope and explicit orientation evidence."""

    artworks = matrix.get("artworks")
    summary = matrix.get("summary")
    if not isinstance(artworks, list) or not isinstance(summary, dict):
        raise _matrix_error(
            "CATALOG_RECEIPT_SCOPE_INVALID",
            "accepted matrix has no exact catalog receipt scope",
        )
    if (
        summary.get("selected_artworks") != 15
        or summary.get("planned_artwork_size_records") != 90
        or len(artworks) != 15
    ):
        raise _matrix_error(
            "CATALOG_RECEIPT_SCOPE_INVALID",
            "accepted matrix does not define the exact selected 15/90 scope",
        )
    result: list[dict] = []
    seen_articles: set[str] = set()
    for artwork_index, artwork in enumerate(artworks):
        if not isinstance(artwork, dict):
            raise _matrix_error(
                "CATALOG_RECEIPT_SCOPE_INVALID",
                "accepted matrix contains an invalid artwork scope record",
            )
        artwork_id = artwork.get("artwork_id")
        seller_type = artwork.get("seller_type")
        confirmed_formats = artwork.get("confirmed_formats")
        size_records = artwork.get("size_records")
        if (
            isinstance(artwork_id, bool)
            or not isinstance(artwork_id, int)
            or artwork_id <= 0
            or seller_type not in CATALOG_RECEIPT_SUPPORTED_SELLER_TYPES
            or not isinstance(confirmed_formats, list)
            or len(confirmed_formats) != 1
            or confirmed_formats[0]
            not in CATALOG_RECEIPT_ORIENTATION_BY_CONFIRMED_FORMAT
            or not isinstance(size_records, list)
            or len(size_records) != 6
        ):
            raise _matrix_error(
                "CATALOG_RECEIPT_SCOPE_INVALID",
                "accepted matrix contains an invalid exact selected scope",
            )
        confirmed_format = confirmed_formats[0]
        orientation = CATALOG_RECEIPT_ORIENTATION_BY_CONFIRMED_FORMAT[
            confirmed_format
        ]
        artwork_key = f"{seller_type}{artwork_id}"
        orientation_evidence_ref = (
            f"pipeline/{ACCEPTED_MATRIX_FILENAME}#sha256:"
            f"{ACCEPTED_MATRIX_SHA256}/artworks/{artwork_index}/confirmed_formats/0"
        )
        for record_index, record in enumerate(size_records):
            if not isinstance(record, dict):
                raise _matrix_error(
                    "CATALOG_RECEIPT_SCOPE_INVALID",
                    "accepted matrix contains an invalid size scope record",
                )
            exact_size = record.get("size_cm")
            article = _seller_article_identity(record.get("seller_article"))
            source_filename = record.get("source_file")
            size_match = re.fullmatch(
                r"([1-9][0-9]*)[\u0445x\u00d7]([1-9][0-9]*)",
                exact_size if isinstance(exact_size, str) else "",
            )
            if (
                size_match is None
                or article != f"{artwork_key}({exact_size})"
                or article in seen_articles
                or not isinstance(source_filename, str)
                or not source_filename
                or Path(source_filename).name != source_filename
                or Path(source_filename).suffix.casefold() != ".xlsx"
            ):
                raise _matrix_error(
                    "CATALOG_RECEIPT_SCOPE_INVALID",
                    "accepted matrix contains an invalid exact SKU scope record",
                )
            first_side, second_side = map(int, size_match.groups())
            if (first_side == second_side) != (orientation == "square"):
                raise _matrix_error(
                    "CATALOG_RECEIPT_ORIENTATION_CONFLICT",
                    "accepted matrix square evidence conflicts with the exact size",
                )
            seen_articles.add(article)
            result.append(
                {
                    "seller_article": article,
                    "artwork_id": artwork_id,
                    "artwork_key": artwork_key,
                    "seller_type": seller_type,
                    "exact_size": exact_size,
                    "width_cm": first_side,
                    "height_cm": second_side,
                    "orientation": orientation,
                    "orientation_evidence_ref": orientation_evidence_ref,
                    "source_filename": source_filename,
                    "matrix_artwork_index": artwork_index,
                    "matrix_record_index": record_index,
                }
            )
    if len(result) != 90 or len(seen_articles) != 90:
        raise _matrix_error(
            "CATALOG_RECEIPT_SCOPE_INVALID",
            "accepted matrix does not contain exactly 90 unique selected SKU",
        )
    return tuple(result)


def _catalog_receipt_digest(receipt: dict) -> str:
    payload = {
        key: value for key, value in receipt.items() if key != "receipt_sha256"
    }
    try:
        canonical = json.dumps(
            payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        raise _matrix_error(
            "CATALOG_RECEIPT_SERIALIZATION_INVALID",
            "catalog source receipt cannot be serialized canonically",
        ) from None
    return hashlib.sha256(canonical).hexdigest()


def build_catalog_source_receipt_selected_90(
    upload_catalog_directory: Path,
    wb_export_directory: Path,
    *,
    identity_scanner=None,
) -> dict:
    """Build one trusted, path-free receipt for the pinned selected-90 scope."""

    try:
        pipeline_bytes_before = Path(__file__).read_bytes()
    except OSError:
        raise _matrix_error(
            "CATALOG_RECEIPT_PIPELINE_UNREADABLE",
            "the intended source pipeline cannot be captured",
        ) from None
    pipeline_sha256 = hashlib.sha256(pipeline_bytes_before).hexdigest()
    if pipeline_sha256 != HISTORICAL_CATALOG_SOURCE_RECEIPT_PIPELINE_SHA256:
        raise _matrix_error(
            "CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED",
            "catalog receipt creation is blocked until its pinned scanner is migrated",
        )
    matrix = _load_accepted_matrix(ACCEPTED_MATRIX_PATH)
    scope_records = _catalog_receipt_scope_from_matrix(matrix)
    source_scan = _scan_catalog_source_sets(
        upload_catalog_directory,
        wb_export_directory,
        identity_scanner=identity_scanner,
    )
    upload_by_article = _index_scanned_upload_records(
        list(source_scan.upload_records)
    )
    eligible_articles = {item["seller_article"] for item in scope_records}
    selected_upload: dict[str, dict] = {}
    for expected in scope_records:
        article = expected["seller_article"]
        actual = upload_by_article.get(article)
        if actual is None or any(
            actual.get(field) != expected.get(field)
            for field in (
                "artwork_id",
                "seller_type",
                "width_cm",
                "height_cm",
            )
        ) or actual.get("source_file") != expected["source_filename"]:
            raise _matrix_error(
                "CATALOG_RECEIPT_UPLOAD_SCOPE_MISMATCH",
                "registered upload sources differ from the selected exact SKU scope",
            )
        selected_upload[article] = actual
    if set(selected_upload) != eligible_articles:
        raise _matrix_error(
            "CATALOG_RECEIPT_UPLOAD_SCOPE_MISMATCH",
            "registered upload sources do not cover the selected exact SKU scope",
        )

    parsed_wb_records: list[dict] = []
    for identity_record in source_scan.wb_identity_records:
        parsed = _parse_article(identity_record.get("seller_article"), None)
        if parsed is None:
            continue
        if (
            _scalar(identity_record.get("wb_article")) is None
            and _scalar(identity_record.get("barcode")) is None
        ):
            continue
        parsed.update(identity_record)
        parsed_wb_records.append(parsed)
    global_preflight = _build_global_wb_join_preflight(
        list(source_scan.upload_records),
        parsed_wb_records,
    )
    wb_by_article = _merge_registered_wb_records(
        {},
        parsed_wb_records,
        eligible_articles,
        global_preflight=global_preflight,
    )
    if set(wb_by_article) != eligible_articles:
        raise _matrix_error(
            "CATALOG_RECEIPT_WB_SCOPE_INCOMPLETE",
            "registered WB sources do not contain complete identities for all selected SKU",
        )
    for article in sorted(eligible_articles):
        wb_record = wb_by_article[article]
        _validate_registered_wb_provenance(wb_record)
        if (
            _seller_article_identity(wb_record.get("seller_article")) != article
            or wb_record.get("seller_article_match_method") != "EXACT"
            or _seller_article_identity(
                wb_record.get("source_seller_article")
            )
            != article
        ):
            raise _matrix_error(
                "CATALOG_RECEIPT_WB_SCOPE_SYMBOL_EQUIVALENT_FORBIDDEN",
                "the selected-90 catalog receipt requires exact WB seller identities",
            )

    eligible_skus: list[dict] = []
    for expected in scope_records:
        article = expected["seller_article"]
        upload_record = selected_upload[article]
        wb_record = wb_by_article[article]
        wb_article = _scalar(wb_record.get("wb_article"))
        barcode = _scalar(wb_record.get("barcode"))
        if wb_article is None or barcode is None:
            raise _matrix_error(
                "CATALOG_RECEIPT_WB_SCOPE_INCOMPLETE",
                "one selected SKU has no complete registered WB identity",
            )
        source_row = upload_record.get("source_row")
        if isinstance(source_row, bool) or not isinstance(source_row, int):
            raise _matrix_error(
                "CATALOG_RECEIPT_SOURCE_ROW_INVALID",
                "one selected SKU has no exact upload source row",
            )
        eligible_skus.append(
            {
                "seller_article": article,
                "wb_article": wb_article,
                "barcode": barcode,
                "artwork_key": expected["artwork_key"],
                "seller_type": expected["seller_type"],
                "exact_size": expected["exact_size"],
                "orientation": expected["orientation"],
                "orientation_evidence_ref": expected[
                    "orientation_evidence_ref"
                ],
                "source_filename": expected["source_filename"],
                "source_row": source_row,
            }
        )

    try:
        pipeline_bytes_after = Path(__file__).read_bytes()
    except OSError:
        raise _matrix_error(
            "CATALOG_RECEIPT_PIPELINE_UNREADABLE",
            "the intended source pipeline cannot be reverified",
        ) from None
    if pipeline_bytes_after != pipeline_bytes_before:
        raise _matrix_error(
            "CATALOG_RECEIPT_PIPELINE_CHANGED",
            "the intended source pipeline changed during receipt generation",
        )
    receipt = {
        "schema_version": CATALOG_SOURCE_RECEIPT_SCHEMA_VERSION,
        "receipt_id": CATALOG_SOURCE_RECEIPT_ID,
        "intended_source_pipeline": "pipeline/profile_size_wb_binding_applier_v1.py",
        "intended_source_pipeline_sha256": pipeline_sha256,
        "reader_mode": "full-workbook",
        "closed_source_set": True,
        "immutable_bytes_captured": True,
        "file_count": len(source_scan.file_records),
        "files": [copy.deepcopy(item) for item in source_scan.file_records],
        "global_identity_uniqueness_verified": True,
        "seller_article_identity_preserved_as_text": True,
        "wb_article_identity_preserved_as_text": True,
        "barcode_identity_preserved_as_text": True,
        "eligible_skus": eligible_skus,
        "receipt_sha256": "0" * 64,
    }
    receipt["receipt_sha256"] = _catalog_receipt_digest(receipt)
    return receipt


def _write_catalog_source_receipt(receipt: dict) -> bool:
    """Create the one canonical receipt without overwriting different bytes."""

    content = _json_bytes(receipt)
    try:
        with CATALOG_SOURCE_RECEIPT_PATH.open("xb") as stream:
            stream.write(content)
        return True
    except FileExistsError:
        try:
            existing = CATALOG_SOURCE_RECEIPT_PATH.read_bytes()
        except OSError:
            raise _matrix_error(
                "CATALOG_RECEIPT_OUTPUT_UNREADABLE",
                "the existing catalog source receipt cannot be verified",
            ) from None
        if existing != content:
            raise _matrix_error(
                "CATALOG_RECEIPT_OUTPUT_CONFLICT",
                "a different catalog source receipt already exists",
            )
        return False
    except OSError:
        raise _matrix_error(
            "CATALOG_RECEIPT_OUTPUT_UNWRITABLE",
            "the catalog source receipt cannot be created",
        ) from None


def _validate_baseline_wb_provenance(article: str, record: object) -> None:
    if not isinstance(record, dict):
        raise _matrix_error(
            "WB_BASELINE_PROVENANCE_INVALID",
            "one accepted WB baseline fact has invalid provenance",
        )
    artwork_index = record.get("matrix_artwork_index")
    record_index = record.get("matrix_record_index")
    if (
        _seller_article_identity(record.get("seller_article")) != article
        or record.get("source_role") != "ACCEPTED_MATRIX_WB_FACT"
        or record.get("source_locator") != "accepted_matrix"
        or record.get("source_file") != ACCEPTED_MATRIX_FILENAME
        or record.get("source_sha256") != ACCEPTED_MATRIX_SHA256
        or _scalar(record.get("wb_article")) is None
        or _scalar(record.get("barcode")) is None
        or isinstance(artwork_index, bool)
        or not isinstance(artwork_index, int)
        or artwork_index < 0
        or isinstance(record_index, bool)
        or not isinstance(record_index, int)
        or record_index < 0
    ):
        raise _matrix_error(
            "WB_BASELINE_PROVENANCE_INVALID",
            "one accepted WB baseline fact has invalid provenance",
        )


def _validate_registered_wb_provenance(record: object) -> None:
    if not isinstance(record, dict):
        raise _matrix_error(
            "WB_REGISTERED_PROVENANCE_INVALID",
            "one registered WB fact has invalid provenance",
        )
    source_file = record.get("source_file")
    source_sheet = record.get("source_sheet")
    source_row = record.get("source_row")
    target_article = _seller_article_identity(record.get("seller_article"))
    source_article = _seller_article_identity(record.get("source_seller_article"))
    match_method = record.get("seller_article_match_method")
    if (
        target_article is None
        or source_article is None
        or match_method not in {"EXACT", "UNIQUE_SYMBOL_EQUIVALENT"}
        or (
            match_method == "EXACT"
            and source_article != target_article
        )
        or (
            match_method == "UNIQUE_SYMBOL_EQUIVALENT"
            and (
                source_article == target_article
                or _seller_article_equivalence_key(source_article)
                != _seller_article_equivalence_key(target_article)
            )
        )
        or record.get("source_role") != REGISTERED_WB_SOURCE_ROLE
        or record.get("source_locator") != "wb_export_directory"
        or record.get("source_index_file") != REGISTERED_SOURCE_INDEX_FILENAME
        or record.get("source_index_sha256") != REGISTERED_SOURCE_INDEX_SHA256
        or not isinstance(source_file, str)
        or not source_file
        or Path(source_file).name != source_file
        or Path(source_file).suffix.casefold() != ".xlsx"
        or not isinstance(source_sheet, str)
        or not source_sheet
        or isinstance(source_row, bool)
        or not isinstance(source_row, int)
        or source_row <= 0
    ):
        raise _matrix_error(
            "WB_REGISTERED_PROVENANCE_INVALID",
            "one registered WB fact has invalid provenance",
        )


def _merge_registered_wb_records(
    matrix_wb_by_article: dict[str, dict],
    scanned_wb_records: list[dict],
    expected_articles: set[str],
    *,
    global_preflight: GlobalWBJoinPreflight | None = None,
) -> dict[str, dict]:
    """Add later registered WB facts without replacing accepted baseline facts."""

    combined = copy.deepcopy(matrix_wb_by_article)
    for article, record in combined.items():
        _validate_baseline_wb_provenance(article, record)
    for record in scanned_wb_records:
        wb_article = _scalar(record.get("wb_article"))
        barcode = _scalar(record.get("barcode"))
        if (wb_article is None) != (barcode is None):
            raise _matrix_error(
                "WB_SOURCE_PARTIAL_IDENTITY",
                "one registered WB source row contains an incomplete identity pair",
            )

    scanned_by_article = _index_scanned_wb_records(scanned_wb_records)

    for article in sorted(expected_articles):
        record = scanned_by_article.get(article)
        match_method = "EXACT"
        if record is None:
            if global_preflight is None:
                raise _matrix_error(
                    "WB_SOURCE_SYMBOL_EQUIVALENCE_PREFLIGHT_REQUIRED",
                    "symbol-equivalent WB matching requires one verified global preflight",
                )
            key = _seller_article_equivalence_key(article)
            candidates = global_preflight.source_by_equivalence.get(key or "", ())
            expected_candidates = global_preflight.target_by_equivalence.get(
                key or "",
                (),
            )
            if len(candidates) > 1 or len(expected_candidates) > 1:
                raise _matrix_error(
                    "WB_SOURCE_SYMBOL_EQUIVALENCE_AMBIGUOUS",
                    "one seller article symbol-equivalence key is ambiguous",
                )
            if not candidates:
                continue
            record = candidates[0]
            match_method = "UNIQUE_SYMBOL_EQUIVALENT"
        wb_article = _scalar(record.get("wb_article"))
        barcode = _scalar(record.get("barcode"))
        if wb_article is None:
            continue
        existing = combined.get(article)
        if existing is not None:
            if any(
                _scalar(existing.get(field)) != value
                for field, value in (
                    ("wb_article", wb_article),
                    ("barcode", barcode),
                )
            ):
                raise _matrix_error(
                    "WB_SOURCE_ACCEPTED_IDENTITY_CONFLICT",
                    "one registered WB identity conflicts with the accepted baseline",
                )
            continue
        combined[article] = {
            "seller_article": article,
            "source_seller_article": _seller_article_identity(
                record.get("seller_article")
            ),
            "seller_article_match_method": match_method,
            "wb_article": wb_article,
            "barcode": barcode,
            "source_role": REGISTERED_WB_SOURCE_ROLE,
            "source_locator": "wb_export_directory",
            "source_index_file": REGISTERED_SOURCE_INDEX_FILENAME,
            "source_index_sha256": REGISTERED_SOURCE_INDEX_SHA256,
            "source_file": record.get("source_file"),
            "source_sheet": record.get("source_sheet"),
            "source_row": record.get("source_row"),
        }
        if "source_bound_fields" in record:
            combined[article]["source_bound_fields"] = copy.deepcopy(
                record["source_bound_fields"]
            )
        _validate_registered_wb_provenance(combined[article])
    return combined


def _validated_source_bound_fields(
    record: dict,
    expected_fields: frozenset[str],
) -> dict[str, dict[str, object]]:
    fields = record.get("source_bound_fields")
    if not isinstance(fields, dict) or set(fields) != set(expected_fields):
        raise _matrix_error(
            "OWNER_REVIEW_SOURCE_FIELDS_INVALID",
            "one authoritative row does not contain the exact approved field set",
        )
    validated: dict[str, dict[str, object]] = {}
    for field, item in fields.items():
        if (
            not isinstance(item, dict)
            or set(item) != {"value", "value_type"}
            or item.get("value_type")
            not in {"blank", "text", "boolean", "integer", "decimal"}
        ):
            raise _matrix_error(
                "OWNER_REVIEW_SOURCE_FIELDS_INVALID",
                "one authoritative source-bound value has invalid metadata",
            )
        value = item.get("value")
        value_type = item["value_type"]
        valid = (
            (value_type == "blank" and value is None)
            or (value_type == "text" and isinstance(value, str) and value != "")
            or (value_type == "boolean" and type(value) is bool)
            or (value_type == "integer" and type(value) is int)
            or (
                value_type == "decimal"
                and type(value) is float
                and math.isfinite(value)
            )
        )
        if not valid:
            raise _matrix_error(
                "OWNER_REVIEW_SOURCE_FIELDS_INVALID",
                "one authoritative source-bound value cannot be preserved exactly",
            )
        validated[field] = copy.deepcopy(item)
    return validated


def _source_value_comparison_key(item: dict[str, object]) -> str | None:
    value = item["value"]
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip()
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is int:
        return str(value)
    if type(value) is float:
        return str(int(value)) if value.is_integer() else repr(value)
    raise AssertionError("validated source value has an unsupported type")


def _source_field_evidence(record: dict, field: str) -> dict[str, object]:
    fields = record["source_bound_fields"]
    value = copy.deepcopy(fields[field])
    return {
        **value,
        "source_role": record.get("source_role"),
        "source_file": record.get("source_file"),
        "source_sheet": record.get("source_sheet"),
        "source_row": record.get("source_row"),
    }


def build_owner_review_product_fields(
    upload_catalog_directory: Path,
    wb_export_directory: Path,
    seller_article: str,
    *,
    identity_scanner=None,
) -> dict:
    """Extract the approved source-bound fields after one complete safe scan."""

    if (
        not isinstance(seller_article, str)
        or not seller_article
        or seller_article.isspace()
        or _parse_article(seller_article, None) is None
    ):
        raise _matrix_error(
            "OWNER_REVIEW_SELLER_ARTICLE_INVALID",
            "owner-review mode requires one exact valid seller article",
        )
    try:
        pipeline_bytes_before = Path(__file__).read_bytes()
    except OSError:
        raise _matrix_error(
            "OWNER_REVIEW_PIPELINE_UNREADABLE",
            "the source scanner cannot be captured before owner review",
        ) from None

    source_scan = _scan_catalog_source_sets(
        upload_catalog_directory,
        wb_export_directory,
        identity_scanner=identity_scanner,
        include_owner_review_fields=True,
    )
    upload_by_article = _index_scanned_upload_records(
        list(source_scan.upload_records)
    )
    upload_record = upload_by_article.get(seller_article)
    if upload_record is None:
        raise _matrix_error(
            "OWNER_REVIEW_UPLOAD_ARTICLE_MISSING",
            "the exact seller article is absent from the registered upload plan",
        )
    upload_fields = _validated_source_bound_fields(
        upload_record,
        UPLOAD_OWNER_REVIEW_HEADERS,
    )

    parsed_wb_records: list[dict] = []
    for identity_record in source_scan.wb_identity_records:
        parsed = _parse_article(identity_record.get("seller_article"), None)
        if parsed is None:
            continue
        if (
            _scalar(identity_record.get("wb_article")) is None
            and _scalar(identity_record.get("barcode")) is None
        ):
            continue
        parsed.update(identity_record)
        parsed_wb_records.append(parsed)
    global_preflight = _build_global_wb_join_preflight(
        list(source_scan.upload_records),
        parsed_wb_records,
    )
    wb_by_article = _merge_registered_wb_records(
        {},
        parsed_wb_records,
        {seller_article},
        global_preflight=global_preflight,
    )
    wb_record = wb_by_article.get(seller_article)
    if wb_record is None:
        raise _matrix_error(
            "OWNER_REVIEW_WB_ARTICLE_MISSING",
            "the seller article has no complete identity in the registered WB export",
        )
    _validate_registered_wb_provenance(wb_record)
    if wb_record.get("seller_article_match_method") != "EXACT":
        raise _matrix_error(
            "OWNER_REVIEW_EXACT_WB_MATCH_REQUIRED",
            "owner-review extraction requires an exact WB seller-article match",
        )
    wb_fields = _validated_source_bound_fields(
        wb_record,
        WB_OWNER_REVIEW_HEADERS,
    )

    warnings: list[dict[str, object]] = []
    fields: list[dict[str, object]] = []
    for field in OWNER_REVIEW_PRODUCT_FIELDS:
        authority = OWNER_REVIEW_FIELD_AUTHORITY[field]
        selected_record = (
            upload_record
            if authority == "REGISTERED_UPLOAD_CATALOG"
            else wb_record
        )
        selected = (
            upload_fields[field]
            if authority == "REGISTERED_UPLOAD_CATALOG"
            else wb_fields[field]
        )
        comparison = wb_fields.get(field) if selected_record is upload_record else upload_fields.get(field)
        selected_key = _source_value_comparison_key(selected)
        comparison_key = (
            _source_value_comparison_key(comparison)
            if comparison is not None
            else None
        )

        owner_confirmed = OWNER_CONFIRMED_SOURCE_VALUES.get(field)
        if owner_confirmed is not None:
            upload_key = _source_value_comparison_key(upload_fields[field])
            if upload_key != owner_confirmed:
                raise _matrix_error(
                    "OWNER_REVIEW_CONFIRMED_UPLOAD_VALUE_CONFLICT",
                    "one owner-confirmed value differs from its registered upload row",
                )
            selected_record = upload_record
            selected = upload_fields[field]
            selected_key = upload_key
            comparison = wb_fields.get(field)
            comparison_key = (
                _source_value_comparison_key(comparison)
                if comparison is not None
                else None
            )

        if selected_key is None:
            warnings.append(
                {
                    "code": "AUTHORITATIVE_SOURCE_VALUE_BLANK",
                    "field": field,
                    "message": "Утверждённый источник содержит пустое значение.",
                }
            )
        if comparison is not None and comparison_key != selected_key:
            warning_code = "REGISTERED_SOURCE_VALUE_CONFLICT"
            if (
                field == ITEM_HEIGHT_HEADER
                and selected_key == "1"
                and comparison_key in {"40", "44"}
            ):
                warning_code = "KNOWN_LATE_WB_ITEM_HEIGHT_CONFLICT"
            warnings.append(
                {
                    "code": warning_code,
                    "field": field,
                    "selected_value": copy.deepcopy(selected["value"]),
                    "comparison_value": copy.deepcopy(comparison["value"]),
                    "message": (
                        "Значения зарегистрированных источников различаются; "
                        "применение не выполнялось."
                    ),
                }
            )
        field_record = {
            "field": field,
            "value": copy.deepcopy(selected["value"]),
            "value_type": selected["value_type"],
            "authority": authority,
            "owner_confirmed_value": owner_confirmed,
            "selected_source": _source_field_evidence(selected_record, field),
        }
        if comparison is not None:
            comparison_record = wb_record if selected_record is upload_record else upload_record
            field_record["comparison_source"] = _source_field_evidence(
                comparison_record,
                field,
            )
        fields.append(field_record)

    try:
        pipeline_bytes_after = Path(__file__).read_bytes()
    except OSError:
        raise _matrix_error(
            "OWNER_REVIEW_PIPELINE_UNREADABLE",
            "the source scanner cannot be reverified after owner review",
        ) from None
    if pipeline_bytes_after != pipeline_bytes_before:
        raise _matrix_error(
            "OWNER_REVIEW_PIPELINE_CHANGED",
            "the source scanner changed during owner review",
        )

    upload_file_count = len(source_scan.upload_inputs)
    wb_file_count = len(source_scan.wb_inputs)
    return {
        "status": "READ_ONLY_OWNER_REVIEW",
        "seller_article": seller_article,
        "wb_article": _scalar(wb_record.get("wb_article")),
        "barcode": _scalar(wb_record.get("barcode")),
        "seller_article_match_method": wb_record["seller_article_match_method"],
        "registered_wb_source_set": "WB_STORE_EXPORT_2026-08-26_07-50",
        "registered_wb_source_recorded_on": "2026-08-27",
        "registered_upload_source_recorded_on": "2026-08-22",
        "price_semantics": "APPROVED_AS_OF_THE_DATE_OF_ITS_SOURCE_WORKBOOK",
        "field_count": len(fields),
        "fields": fields,
        "warnings": warnings,
        "registered_newly_available_fields_vs_earlier_wb_source": [
            ITEM_HEIGHT_HEADER,
            PICTURE_COUNT_HEADER,
            PACKAGE_CONTENTS_HEADER,
            PICTURE_SIZE_HEADER,
            COUNTRY_HEADER,
            FRAGILITY_HEADER,
        ],
        "controls": {
            "scanner_sha256": hashlib.sha256(pipeline_bytes_before).hexdigest(),
            "source_index_file": REGISTERED_SOURCE_INDEX_FILENAME,
            "source_index_sha256": REGISTERED_SOURCE_INDEX_SHA256,
            "upload_file_count": upload_file_count,
            "upload_row_count": len(source_scan.upload_records),
            "wb_file_count": wb_file_count,
            "wb_row_count": len(source_scan.wb_identity_records),
            "global_identity_uniqueness_verified": True,
            "full_workbook_mode": True,
            "source_bytes_revalidated_after_read": True,
            "source_files_modified": False,
            "writes_performed": False,
            "application_authorized": False,
        },
    }


def _validate_scanned_sources_against_matrix(
    matrix_upload_records: list[dict],
    matrix_wb_by_article: dict[str, dict],
    scanned_upload_records: list[dict],
    scanned_wb_records: list[dict],
    *,
    allow_registered_wb_extensions: bool = False,
) -> None:
    upload_by_article = _index_scanned_upload_records(scanned_upload_records)
    wb_by_article = _index_scanned_wb_records(scanned_wb_records)
    expected_articles = {item["seller_article"] for item in matrix_upload_records}
    if set(upload_by_article) != expected_articles:
        raise _matrix_error(
            "UPLOAD_SOURCE_MATRIX_SET_MISMATCH",
            "authoritative upload source identity set differs from the accepted matrix",
        )
    if (
        not allow_registered_wb_extensions
        and set(wb_by_article) != set(matrix_wb_by_article)
    ):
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
        if not allow_registered_wb_extensions:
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
    registered_extension_mode = locators.wb_export_directory is not None
    if registered_extension_mode and not enforce_accepted_matrix:
        raise _matrix_error(
            "WB_EXTENSION_REQUIRES_ACCEPTED_MATRIX",
            "registered WB extensions require the pinned accepted matrix",
        )
    matrix = (
        _load_accepted_matrix(matrix_path)
        if enforce_accepted_matrix
        else _load_matrix(matrix_path)
    )
    matrix_before = json.dumps(matrix, ensure_ascii=False, sort_keys=True)
    matrix_upload_records, matrix_wb_by_article = _matrix_authoritative_records(
        matrix,
        accepted_matrix_provenance=enforce_accepted_matrix,
    )
    target_ids = {int(item["artwork_id"]) for item in matrix["artworks"]}
    scan = scanner or _scan_workbook
    if registered_extension_mode:
        _, _, root_index = _load_registered_source_chain(
            REGISTERED_SOURCE_INDEX_PATH
        )
        global_upload_records = _scan_registered_upload_catalogs(
            locators.upload_catalog_directory,
            root_index,
            scanner=scanner,
        )
        scanned_upload_records = [
            record
            for record in global_upload_records
            if record.get("artwork_id") in target_ids
        ]
        scanned_wb_records, global_wb_records = (
            _scan_registered_wb_exports_with_global(
                locators.wb_export_directory,
                target_ids,
                scanner=scanner,
            )
        )
        global_preflight = _build_global_wb_join_preflight(
            global_upload_records,
            global_wb_records,
        )
    else:
        scanned_upload_records = []
        source_files = sorted(
            {item["source_file"] for item in matrix_upload_records}
        )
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
        global_preflight = None
    if not registered_extension_mode and locators.wb_export_file is not None:
        scanned_wb_records = scan(
            locators.wb_export_file,
            target_ids,
            "WB_CABINET_EXPORT",
        )
    elif not registered_extension_mode:
        raise _matrix_error(
            "WB_SOURCE_LOCATOR_INVALID",
            "binding locator does not select one supported WB source mode",
        )
    _validate_scanned_sources_against_matrix(
        matrix_upload_records,
        matrix_wb_by_article,
        scanned_upload_records,
        scanned_wb_records,
        allow_registered_wb_extensions=registered_extension_mode,
    )
    if registered_extension_mode:
        matrix_wb_by_article = _merge_registered_wb_records(
            matrix_wb_by_article,
            scanned_wb_records,
            {item["seller_article"] for item in matrix_upload_records},
            global_preflight=global_preflight,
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
            wb_match_method = (
                wb_record.get("seller_article_match_method")
                if wb_record
                and wb_record.get("source_role") == REGISTERED_WB_SOURCE_ROLE
                else "EXACT"
            )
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
                wb_source_role = wb_record.get("source_role")
                if wb_source_role == REGISTERED_WB_SOURCE_ROLE:
                    _validate_registered_wb_provenance(wb_record)
                    source_records.append(
                        {
                            "source_role": REGISTERED_WB_SOURCE_ROLE,
                            "source_locator": "wb_export_directory",
                            "source_index_file": wb_record["source_index_file"],
                            "source_index_sha256": wb_record["source_index_sha256"],
                            "source_file": wb_record.get("source_file"),
                            "source_sheet": wb_record.get("source_sheet"),
                            "source_row": wb_record.get("source_row"),
                            "source_seller_article": wb_record.get(
                                "source_seller_article"
                            ),
                            "seller_article_match_method": wb_record.get(
                                "seller_article_match_method"
                            ),
                        }
                    )
                elif wb_source_role == "ACCEPTED_MATRIX_WB_FACT":
                    _validate_baseline_wb_provenance(
                        row["seller_article"],
                        wb_record,
                    )
                    source_records.append(
                        {
                            "source_role": "ACCEPTED_MATRIX_WB_FACT",
                            "source_locator": "accepted_matrix",
                            "source_file": wb_record["source_file"],
                            "source_sha256": wb_record["source_sha256"],
                            "matrix_artwork_index": wb_record["matrix_artwork_index"],
                            "matrix_record_index": wb_record["matrix_record_index"],
                        }
                    )
                else:
                    raise _matrix_error(
                        "WB_SOURCE_PROVENANCE_INVALID",
                        "one WB identity has unsupported provenance",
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
                    "source": (
                        "AUTHORITATIVE_UPLOAD_EXCEL_AND_UNIQUE_SYMBOL_EQUIVALENT_WB_JOIN"
                        if wb_match_method == "UNIQUE_SYMBOL_EQUIVALENT"
                        else "AUTHORITATIVE_UPLOAD_EXCEL_AND_EXACT_WB_JOIN"
                    ),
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
        previous_sku = previous.get("sku_id")
        previous_variant_code = previous.get("variant_code")
        if (previous_sku is None) != (previous_variant_code is None):
            raise binding_runtime.BindingSafetyError(
                "BOUND_PRODUCT_REGISTRY_IDENTITY_INCOMPLETE",
                "one existing size variant contains an incomplete Registry identity pair",
            )
        if previous_sku is not None:
            if (
                not isinstance(previous_sku, str)
                or not previous_sku
                or previous_sku.isspace()
                or not isinstance(previous_variant_code, str)
                or not previous_variant_code
                or previous_variant_code.isspace()
            ):
                raise binding_runtime.BindingSafetyError(
                    "BOUND_PRODUCT_REGISTRY_IDENTITY_INVALID",
                    "one existing size variant contains an invalid Registry identity pair",
                )
            variant["sku_id"] = previous_sku
            variant["variant_code"] = previous_variant_code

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
    planned_registry_skus: dict[str, tuple[str, str]] = {}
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
            bound_product = _build_bound_product_record(
                existing_product,
                binding,
                catalog_key=artwork_key,
            )
            for variant in bound_product["size_variants"]:
                sku_id = variant.get("sku_id")
                if sku_id is None:
                    continue
                registry_identity = (
                    variant["seller_article"],
                    variant["variant_code"],
                )
                if sku_id in planned_registry_skus:
                    raise binding_runtime.BindingSafetyError(
                        "PROFILE_REGISTRY_SKU_DUPLICATE",
                        "one Registry SKU identity is reused by multiple planned variants",
                    )
                planned_registry_skus[sku_id] = registry_identity
            artworks[artwork_key] = bound_product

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
    parser.add_argument(
        "--catalog-source-receipt-selected-90",
        action="store_true",
        help="Create the trusted selected-90 catalog source receipt",
    )
    parser.add_argument(
        "--owner-review-product-fields",
        action="store_true",
        help="Read approved source-bound fields for one exact seller article",
    )
    parser.add_argument(
        "--seller-article",
        help="Exact seller article for read-only owner-review field extraction",
    )
    parser.add_argument(
        "--upload-catalog-directory",
        type=Path,
        help="Exact registered closed upload-catalog directory for receipt mode",
    )
    parser.add_argument(
        "--wb-export-directory",
        type=Path,
        help="Exact registered closed WB-export directory for receipt mode",
    )
    try:
        args = parser.parse_args()
        if args.catalog_source_receipt_selected_90 and args.owner_review_product_fields:
            raise binding_runtime.BindingSafetyError(
                "CLI_ARGUMENT_INVALID",
                "catalog receipt and owner-review modes are mutually exclusive",
            )
        if args.catalog_source_receipt_selected_90:
            if (
                args.locator is not None
                or args.validate_only
                or args.seller_article is not None
                or args.upload_catalog_directory is None
                or args.wb_export_directory is None
            ):
                raise binding_runtime.BindingSafetyError(
                    "CLI_ARGUMENT_INVALID",
                    "catalog receipt mode arguments are invalid",
                )
            receipt = build_catalog_source_receipt_selected_90(
                args.upload_catalog_directory,
                args.wb_export_directory,
            )
            receipt_written = _write_catalog_source_receipt(receipt)
            upload_files = [
                item
                for item in receipt["files"]
                if BARCODES_HEADER in item["required_headers"]
            ]
            wb_files = [
                item
                for item in receipt["files"]
                if BARCODE_HEADER in item["required_headers"]
            ]
            print(
                json.dumps(
                    {
                        "status": "TRUSTED_CATALOG_SOURCE_RECEIPT_CREATED"
                        if receipt_written
                        else "TRUSTED_CATALOG_SOURCE_RECEIPT_ALREADY_IDENTICAL",
                        "receipt_schema_version": receipt["schema_version"],
                        "receipt_sha256": receipt["receipt_sha256"],
                        "source_file_count": receipt["file_count"],
                        "upload_file_count": len(upload_files),
                        "upload_row_count": sum(
                            item["actual_row_count"] for item in upload_files
                        ),
                        "wb_file_count": len(wb_files),
                        "wb_row_count": sum(
                            item["actual_row_count"] for item in wb_files
                        ),
                        "eligible_sku_count": len(receipt["eligible_skus"]),
                        "orientation_source": "PINNED_ACCEPTED_MATRIX_CONFIRMED_FORMATS",
                        "real_catalog_pass_achieved": False,
                        "source_files_modified": False,
                        "writes_performed": receipt_written,
                        "paths_printed": False,
                        "values_printed": False,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0
        if args.owner_review_product_fields:
            if (
                args.locator is not None
                or args.validate_only
                or args.seller_article is None
                or args.upload_catalog_directory is None
                or args.wb_export_directory is None
            ):
                raise binding_runtime.BindingSafetyError(
                    "CLI_ARGUMENT_INVALID",
                    "owner-review mode arguments are invalid",
                )
            review = build_owner_review_product_fields(
                args.upload_catalog_directory,
                args.wb_export_directory,
                args.seller_article,
            )
            print(json.dumps(review, ensure_ascii=False, indent=2))
            return 0
        if (
            args.upload_catalog_directory is not None
            or args.wb_export_directory is not None
            or args.seller_article is not None
        ):
            raise binding_runtime.BindingSafetyError(
                "CLI_ARGUMENT_INVALID",
                "catalog source arguments require an exact read-only mode",
            )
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
