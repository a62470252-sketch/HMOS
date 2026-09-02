"""Read-only формальная проверка группировки каталога HMOS/HOLSTORY.

Модуль не читает Excel, не создаёт группы и не назначает соседей. Он принимает
hash-bound manifest и объект внешнего source-receipt schema contract, проверяя
только их структуру, хэши и внутреннюю согласованность. Доверенное формирование
receipt выполняется отдельно действующим fail-closed scanner pipeline; этот
валидатор сам не запускает scanner и не доказывает происхождение произвольного
переданного объекта. Реальный catalog PASS по-прежнему требует точного scope,
групп, pairwise evidence и содержательного owner-review.
"""

from __future__ import annotations

import hashlib
import json
import re


VERSION = "1.0"
STATUS = "PASS_FORMAL_CATALOG_GROUPING_CONSISTENCY"
ERROR_CODE = "CGV001_CATALOG_GROUPING_INVALID"
PREFERRED_GROUP_MEMBER_COUNT = 28
MAX_GROUP_MEMBER_COUNT = 30
SUPPORTED_SELLER_TYPES = frozenset({"КИ", "КИД", "КТ", "КИП"})
SUPPORTED_ORIENTATIONS = frozenset({"vertical", "horizontal", "square"})
INTENDED_SOURCE_PIPELINE = "pipeline/profile_size_wb_binding_applier_v1.py"
INTENDED_SOURCE_PIPELINE_SHA256 = (
    "673a9fd2415ab366fffd6241b8ef2b729a0d8931d17d7a959c318686cc2f78b7"
)

RECEIPT_FIELDS = frozenset(
    {
        "schema_version",
        "receipt_id",
        "intended_source_pipeline",
        "intended_source_pipeline_sha256",
        "reader_mode",
        "closed_source_set",
        "immutable_bytes_captured",
        "file_count",
        "files",
        "global_identity_uniqueness_verified",
        "seller_article_identity_preserved_as_text",
        "wb_article_identity_preserved_as_text",
        "barcode_identity_preserved_as_text",
        "eligible_skus",
        "receipt_sha256",
    }
)
FILE_FIELDS = frozenset(
    {
        "filename",
        "byte_size",
        "sha256",
        "product_sheet",
        "header_row",
        "instruction_row",
        "first_data_row",
        "required_headers",
        "expected_row_count",
        "actual_row_count",
    }
)
SKU_FIELDS = frozenset(
    {
        "seller_article",
        "wb_article",
        "barcode",
        "artwork_key",
        "seller_type",
        "exact_size",
        "orientation",
        "orientation_evidence_ref",
        "source_filename",
        "source_row",
    }
)
MANIFEST_FIELDS = frozenset(
    {
        "schema_version",
        "manifest_id",
        "source_receipt_id",
        "source_receipt_sha256",
        "eligible_seller_articles",
        "groups",
        "balance_review",
        "manifest_sha256",
    }
)
GROUP_FIELDS = frozenset(
    {
        "wb_group_id",
        "seller_type",
        "exact_size",
        "orientation",
        "members",
        "pairwise_compatibility",
        "small_group_review",
    }
)
MEMBER_FIELDS = frozenset(
    {
        "seller_article",
        "group_profile_id",
        "category_layout_id",
    }
)
PAIR_FIELDS = frozenset(
    {
        "left_seller_article",
        "right_seller_article",
        "search_intent_compatible",
        "visual_subject_compatible",
        "evidence_ref",
    }
)
SMALL_GROUP_REVIEW_FIELDS = frozenset(
    {
        "reason",
        "candidate_review_complete",
        "irrelevant_fillers_rejected",
        "evidence_ref",
    }
)
BALANCE_REVIEW_FIELDS = frozenset(
    {"catalog_balanced", "evidence_ref", "tail_group_exceptions"}
)
TAIL_EXCEPTION_FIELDS = frozenset(
    {"wb_group_id", "reason", "owner_review_ref"}
)

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SIZE = re.compile(
    r"^(?P<width>[1-9][0-9]*)[хx×](?P<height>[1-9][0-9]*)$"
)
_ARTICLE = re.compile(
    r"^(?P<artwork>[^()]+)\((?P<width>[1-9][0-9]*)[хx×]"
    r"(?P<height>[1-9][0-9]*)\)$"
)
_SELLER_TYPE = re.compile(r"^(КИД|КИП|КТ|КИ)")


class CatalogGroupingError(ValueError):
    """Единая value-free ошибка недопустимого каталогового пакета."""

    __slots__ = ("code",)

    def __init__(self) -> None:
        self.code = ERROR_CODE
        super().__init__(self.code)


def _error() -> CatalogGroupingError:
    return CatalogGroupingError()


def _text(value: object, maximum: int = 500) -> str:
    if type(value) is not str:
        raise _error()
    if not value or value != value.strip() or len(value) > maximum:
        raise _error()
    if any(ord(character) < 32 for character in value):
        raise _error()
    return value


def _optional_text(value: object, maximum: int = 500) -> str | None:
    if value is None:
        return None
    return _text(value, maximum)


def _positive_int(value: object) -> int:
    if type(value) is not int or value <= 0:
        raise _error()
    return value


def _exact_mapping(value: object, fields: frozenset[str]) -> dict[str, object]:
    if type(value) is not dict or set(value) != fields:
        raise _error()
    return value


def _sequence(value: object, *, allow_empty: bool = False) -> tuple[object, ...]:
    if type(value) not in (list, tuple) or (not value and not allow_empty):
        raise _error()
    return tuple(value)


def _sha256(value: object) -> str:
    text = _text(value, 64)
    if _SHA256.fullmatch(text) is None:
        raise _error()
    return text


def _canonical_json(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        raise _error() from None


def _payload_digest(mapping: object, digest_field: str) -> str:
    if type(mapping) is not dict or digest_field not in mapping:
        raise _error()
    payload = {key: value for key, value in mapping.items() if key != digest_field}
    return hashlib.sha256(_canonical_json(payload)).hexdigest()


def compute_receipt_sha256(receipt: object) -> str:
    """Вычислить hash-bound identity receipt без его digest-поля."""

    return _payload_digest(receipt, "receipt_sha256")


def compute_manifest_sha256(manifest: object) -> str:
    """Вычислить hash-bound identity manifest без его digest-поля."""

    return _payload_digest(manifest, "manifest_sha256")


def _size_parts(value: object) -> tuple[int, int]:
    text = _text(value, 24)
    match = _SIZE.fullmatch(text)
    if match is None:
        raise _error()
    return int(match.group("width")), int(match.group("height"))


def _validate_orientation_for_size(
    first_side: int,
    second_side: int,
    value: object,
) -> str:
    orientation = _text(value, 16)
    if orientation not in SUPPORTED_ORIENTATIONS:
        raise _error()
    if first_side == second_side:
        if orientation != "square":
            raise _error()
    elif orientation == "square":
        raise _error()
    return orientation


def _article_parts(value: object) -> tuple[str, str, int, int]:
    text = _text(value, 180)
    match = _ARTICLE.fullmatch(text)
    if match is None:
        raise _error()
    artwork = _text(match.group("artwork"), 120)
    seller_match = _SELLER_TYPE.match(artwork)
    if seller_match is None:
        raise _error()
    return (
        artwork,
        seller_match.group(1),
        int(match.group("width")),
        int(match.group("height")),
    )


def _symbol_equivalence_key(value: str) -> str:
    normalized = value.casefold().replace("х", "x").replace("×", "x")
    result = "".join(character for character in normalized if character.isalnum())
    if not result:
        raise _error()
    return result


def _validate_receipt(receipt: object) -> tuple[str, str, dict[str, dict[str, object]]]:
    mapping = _exact_mapping(receipt, RECEIPT_FIELDS)
    if mapping["schema_version"] != "1.0":
        raise _error()
    receipt_id = _text(mapping["receipt_id"], 160)
    if mapping["intended_source_pipeline"] != INTENDED_SOURCE_PIPELINE:
        raise _error()
    if (
        _sha256(mapping["intended_source_pipeline_sha256"])
        != INTENDED_SOURCE_PIPELINE_SHA256
    ):
        raise _error()
    if mapping["reader_mode"] != "full-workbook":
        raise _error()
    for flag in (
        "closed_source_set",
        "immutable_bytes_captured",
        "global_identity_uniqueness_verified",
        "seller_article_identity_preserved_as_text",
        "wb_article_identity_preserved_as_text",
        "barcode_identity_preserved_as_text",
    ):
        if mapping[flag] is not True:
            raise _error()

    files = _sequence(mapping["files"])
    if _positive_int(mapping["file_count"]) != len(files):
        raise _error()
    file_contracts: dict[str, dict[str, object]] = {}
    filenames_folded: set[str] = set()
    for raw_file in files:
        file_record = _exact_mapping(raw_file, FILE_FIELDS)
        filename = _text(file_record["filename"], 240)
        if any(separator in filename for separator in ("/", "\\")):
            raise _error()
        folded = filename.casefold()
        if folded in filenames_folded:
            raise _error()
        filenames_folded.add(folded)
        _positive_int(file_record["byte_size"])
        _sha256(file_record["sha256"])
        _text(file_record["product_sheet"], 160)
        header_row = _positive_int(file_record["header_row"])
        instruction_row = _positive_int(file_record["instruction_row"])
        first_data_row = _positive_int(file_record["first_data_row"])
        if not header_row < instruction_row < first_data_row:
            raise _error()
        expected_rows = _positive_int(file_record["expected_row_count"])
        actual_rows = _positive_int(file_record["actual_row_count"])
        if expected_rows != actual_rows:
            raise _error()
        headers = tuple(_text(item, 160) for item in _sequence(file_record["required_headers"]))
        if len(headers) != len(set(headers)):
            raise _error()
        if not {"Артикул продавца", "Артикул WB"}.issubset(headers):
            raise _error()
        if not ({"Баркод", "Баркоды"} & set(headers)):
            raise _error()
        file_contracts[filename] = file_record

    eligible_skus = _sequence(mapping["eligible_skus"])
    sku_by_article: dict[str, dict[str, object]] = {}
    seller_equivalence_keys: set[str] = set()
    wb_articles: set[str] = set()
    barcodes: set[str] = set()
    source_rows: set[tuple[str, int]] = set()
    for raw_sku in eligible_skus:
        sku = _exact_mapping(raw_sku, SKU_FIELDS)
        seller_article = _text(sku["seller_article"], 180)
        if seller_article in sku_by_article:
            raise _error()
        equivalence_key = _symbol_equivalence_key(seller_article)
        if equivalence_key in seller_equivalence_keys:
            raise _error()
        seller_equivalence_keys.add(equivalence_key)

        artwork, article_type, article_width, article_height = _article_parts(
            seller_article
        )
        artwork_key = _text(sku["artwork_key"], 120)
        seller_type = _text(sku["seller_type"], 8)
        if (
            artwork_key != artwork
            or seller_type != article_type
            or seller_type not in SUPPORTED_SELLER_TYPES
        ):
            raise _error()
        size_width, size_height = _size_parts(sku["exact_size"])
        if (article_width, article_height) != (size_width, size_height):
            raise _error()
        _validate_orientation_for_size(
            size_width,
            size_height,
            sku["orientation"],
        )
        _text(sku["orientation_evidence_ref"], 500)

        wb_article = _optional_text(sku["wb_article"], 180)
        barcode = _optional_text(sku["barcode"], 180)
        if wb_article is not None:
            if wb_article == seller_article or wb_article in wb_articles:
                raise _error()
            wb_articles.add(wb_article)
        if barcode is not None:
            if barcode in barcodes:
                raise _error()
            barcodes.add(barcode)

        source_filename = _text(sku["source_filename"], 240)
        if source_filename not in file_contracts:
            raise _error()
        source_row = _positive_int(sku["source_row"])
        file_contract = file_contracts[source_filename]
        first_data_row = int(file_contract["first_data_row"])
        actual_rows = int(file_contract["actual_row_count"])
        if not first_data_row <= source_row < first_data_row + actual_rows:
            raise _error()
        source_identity = (source_filename, source_row)
        if source_identity in source_rows:
            raise _error()
        source_rows.add(source_identity)
        sku_by_article[seller_article] = sku

    if not sku_by_article:
        raise _error()
    receipt_sha256 = _sha256(mapping["receipt_sha256"])
    if receipt_sha256 != compute_receipt_sha256(mapping):
        raise _error()
    return receipt_id, receipt_sha256, sku_by_article


def _validate_small_group_review(value: object, group_size: int) -> None:
    if group_size >= PREFERRED_GROUP_MEMBER_COUNT:
        if value is not None:
            raise _error()
        return
    review = _exact_mapping(value, SMALL_GROUP_REVIEW_FIELDS)
    _text(review["reason"], 1000)
    _text(review["evidence_ref"], 500)
    if (
        review["candidate_review_complete"] is not True
        or review["irrelevant_fillers_rejected"] is not True
    ):
        raise _error()


def _validate_pairs(
    value: object,
    member_articles: tuple[str, ...],
) -> None:
    pairs = _sequence(value, allow_empty=True)
    members = set(member_articles)
    expected_count = len(member_articles) * (len(member_articles) - 1) // 2
    if len(pairs) != expected_count:
        raise _error()
    seen: set[tuple[str, str]] = set()
    for raw_pair in pairs:
        pair = _exact_mapping(raw_pair, PAIR_FIELDS)
        left = _text(pair["left_seller_article"], 180)
        right = _text(pair["right_seller_article"], 180)
        if left == right or left not in members or right not in members:
            raise _error()
        key = tuple(sorted((left, right)))
        if key in seen:
            raise _error()
        seen.add(key)
        if (
            pair["search_intent_compatible"] is not True
            or pair["visual_subject_compatible"] is not True
        ):
            raise _error()
        _text(pair["evidence_ref"], 500)


def _validate_balance(
    value: object,
    tail_group_ids: set[str],
    all_group_ids: set[str],
) -> None:
    review = _exact_mapping(value, BALANCE_REVIEW_FIELDS)
    if review["catalog_balanced"] is not True:
        raise _error()
    _text(review["evidence_ref"], 500)
    exceptions = _sequence(review["tail_group_exceptions"], allow_empty=True)
    exception_ids: set[str] = set()
    for raw_exception in exceptions:
        exception = _exact_mapping(raw_exception, TAIL_EXCEPTION_FIELDS)
        group_id = _text(exception["wb_group_id"], 160)
        if group_id not in all_group_ids or group_id in exception_ids:
            raise _error()
        exception_ids.add(group_id)
        _text(exception["reason"], 1000)
        _text(exception["owner_review_ref"], 500)
    if exception_ids != tail_group_ids:
        raise _error()


def validate_catalog_grouping(
    manifest: object,
    source_receipt: object,
) -> dict[str, object]:
    """Проверить полный eligible scope без записи и назначения данных."""

    try:
        receipt_id, receipt_sha256, source_skus = _validate_receipt(source_receipt)
        mapping = _exact_mapping(manifest, MANIFEST_FIELDS)
        if mapping["schema_version"] != "1.0":
            raise _error()
        _text(mapping["manifest_id"], 160)
        if mapping["source_receipt_id"] != receipt_id:
            raise _error()
        if _sha256(mapping["source_receipt_sha256"]) != receipt_sha256:
            raise _error()

        eligible_articles = tuple(
            _text(item, 180)
            for item in _sequence(mapping["eligible_seller_articles"])
        )
        if len(eligible_articles) != len(set(eligible_articles)):
            raise _error()
        if set(eligible_articles) != set(source_skus):
            raise _error()

        groups = _sequence(mapping["groups"])
        group_ids: set[str] = set()
        member_to_group: dict[str, str] = {}
        tail_group_ids: set[str] = set()
        group_sizes: list[int] = []
        artwork_neighbor_profiles: dict[
            str,
            list[tuple[str, frozenset[str]]],
        ] = {}
        for raw_group in groups:
            group = _exact_mapping(raw_group, GROUP_FIELDS)
            group_id = _text(group["wb_group_id"], 160)
            if group_id in group_ids:
                raise _error()
            group_ids.add(group_id)
            seller_type = _text(group["seller_type"], 8)
            if seller_type not in SUPPORTED_SELLER_TYPES:
                raise _error()
            exact_size = _text(group["exact_size"], 24)
            first_side, second_side = _size_parts(exact_size)
            orientation = _validate_orientation_for_size(
                first_side,
                second_side,
                group["orientation"],
            )

            raw_members = _sequence(group["members"])
            member_articles: list[str] = []
            artwork_keys: set[str] = set()
            artwork_keys_folded: set[str] = set()
            for raw_member in raw_members:
                member = _exact_mapping(raw_member, MEMBER_FIELDS)
                article = _text(member["seller_article"], 180)
                group_profile_id = _optional_text(member["group_profile_id"], 160)
                category_layout_id = _optional_text(member["category_layout_id"], 160)
                declared_ids = tuple(
                    value
                    for value in (group_profile_id, category_layout_id)
                    if value is not None
                )
                if group_id in declared_ids or len(declared_ids) != len(set(declared_ids)):
                    raise _error()
                if article in member_to_group or article not in source_skus:
                    raise _error()
                source_sku = source_skus[article]
                if (
                    source_sku["seller_type"] != seller_type
                    or source_sku["exact_size"] != exact_size
                    or source_sku["orientation"] != orientation
                ):
                    raise _error()
                artwork_key = str(source_sku["artwork_key"])
                folded_artwork = artwork_key.casefold()
                if artwork_key in artwork_keys or folded_artwork in artwork_keys_folded:
                    raise _error()
                artwork_keys.add(artwork_key)
                artwork_keys_folded.add(folded_artwork)
                member_to_group[article] = group_id
                member_articles.append(article)

            group_size = len(member_articles)
            if group_size <= 0 or group_size > MAX_GROUP_MEMBER_COUNT:
                raise _error()
            _validate_small_group_review(group["small_group_review"], group_size)
            _validate_pairs(group["pairwise_compatibility"], tuple(member_articles))
            for article in member_articles:
                artwork_key = _symbol_equivalence_key(
                    str(source_skus[article]["artwork_key"])
                )
                neighbor_artworks = frozenset(
                    _symbol_equivalence_key(
                        str(source_skus[neighbor]["artwork_key"])
                    )
                    for neighbor in member_articles
                    if neighbor != article
                )
                artwork_neighbor_profiles.setdefault(artwork_key, []).append(
                    (exact_size, neighbor_artworks)
                )
            if group_size <= 2:
                tail_group_ids.add(group_id)
            group_sizes.append(group_size)

        if set(member_to_group) != set(eligible_articles):
            raise _error()
        for profiles in artwork_neighbor_profiles.values():
            neighbor_sets_by_size: dict[str, frozenset[str]] = {}
            for size, neighbor_set in profiles:
                if size in neighbor_sets_by_size:
                    raise _error()
                neighbor_sets_by_size[size] = neighbor_set
            neighbor_sets = tuple(neighbor_sets_by_size.values())
            if len(neighbor_sets) != len(set(neighbor_sets)):
                raise _error()
        _validate_balance(mapping["balance_review"], tail_group_ids, group_ids)

        manifest_sha256 = _sha256(mapping["manifest_sha256"])
        if manifest_sha256 != compute_manifest_sha256(mapping):
            raise _error()

        return {
            "version": VERSION,
            "status": STATUS,
            "eligible_sku_count": len(eligible_articles),
            "group_count": len(group_ids),
            "group_member_counts": group_sizes,
            "groups_at_preferred_count": sum(
                count == PREFERRED_GROUP_MEMBER_COUNT for count in group_sizes
            ),
            "preferred_group_member_count": PREFERRED_GROUP_MEMBER_COUNT,
            "max_group_member_count": MAX_GROUP_MEMBER_COUNT,
            "catalog_grouping_formal_consistency_verified": True,
            "source_receipt_internal_consistency_verified": True,
            "source_receipt_provenance_verified": False,
            "source_receipt_provenance_generation_still_required": True,
            "real_catalog_pass_achieved": False,
            "orientation_evidence_references_present": True,
            "declared_eligible_scope_fully_covered": True,
            "exactly_one_group_per_declared_sku_verified": True,
            "group_type_size_orientation_homogeneity_verified": True,
            "canonical_artwork_uniqueness_within_group_verified": True,
            "size_specific_neighbor_sets_distinct_verified": True,
            "complete_pairwise_compatibility_records_present": True,
            "small_group_review_records_present": True,
            "catalog_balance_review_record_present": True,
            "manual_business_truth_review_still_required": True,
            "files_written": False,
            "registry_mutation_executed": False,
            "wb_action_executed": False,
            "release_executed": False,
        }
    except CatalogGroupingError:
        raise
    except Exception:
        raise _error() from None
