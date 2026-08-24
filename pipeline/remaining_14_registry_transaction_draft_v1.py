"""Build the exact remaining-14 Registry transaction draft without writing.

The draft fixes relationships and append order, but deliberately leaves every
authorization-dependent field empty.  Candidate identifiers stay unreserved.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

import verify_remaining_14_registry_create_request_v1 as request_verifier
import verify_remaining_14_registry_transaction_projection_v1 as projection_verifier


ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "pipeline" / "remaining_14_registry_create_request_v1.json"
MATRIX = ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json"
SIZES = ("28х35", "35х44", "44х55", "55х70", "80х100", "100х120")
READABLE_SIZES = (
    "28 × 35 см",
    "35 × 44 см",
    "44 × 55 см",
    "55 × 70 см",
    "80 × 100 см",
    "100 × 120 см",
)
PRODUCT_HEADERS = (
    "Product ID", "Engineering Alias", "Internal Name", "Lifecycle Status",
    "Creation Date", "Modification Date", "Record Version", "Change Basis",
    "Data Owner", "Verification State",
)
PASSPORT_HEADERS = (
    "Passport ID", "Engineering Alias", "Product ID", "Internal Name",
    "Brand", "Category", "Collection", "Base Description", "Material",
    "Dimensional Characteristics", "Package Contents", "Storage Conditions",
    "Country of Origin", "Manufacturer", "Passport Status", "Creation Date",
    "Modification Date", "Record Version", "Change Basis", "Data Owner",
    "Source Evidence", "Verification Date", "Verification Result",
)
SKU_HEADERS = (
    "SKU ID", "Engineering Alias", "Product ID", "Passport ID",
    "Variant Code", "Size", "Color", "Package Contents", "Execution",
    "SKU Status", "Creation Date", "Modification Date", "Record Version",
    "Change Basis", "Data Owner", "Verification State",
)


class DraftError(ValueError):
    def __init__(self) -> None:
        self.code = "R14D001_TRANSACTION_DRAFT_INVALID"
        super().__init__(self.code)


@dataclass(frozen=True)
class TransactionDraft:
    products: tuple[Mapping[str, object], ...]
    passports: tuple[Mapping[str, object], ...]
    skus: tuple[Mapping[str, object], ...]
    ledger_skeletons: tuple[Mapping[str, object], ...]
    history_skeletons: tuple[Mapping[str, object], ...]
    marketplace_links: tuple[Mapping[str, object], ...]
    approved_registry_write_authority: bool = False
    identifiers_reserved: bool = False


def _require(condition: object) -> None:
    if condition is not True:
        raise DraftError()


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        raise DraftError() from None
    if type(value) is not dict:
        raise DraftError()
    return value


def _frozen(row: dict[str, object]) -> Mapping[str, object]:
    return MappingProxyType(row)


def build_transaction_draft() -> TransactionDraft:
    """Return an immutable, authority-incomplete transaction draft."""

    try:
        request_verifier.verify_request()
        projection_verifier.verify_projection()
    except Exception:
        raise DraftError() from None

    request = _load(REQUEST)
    matrix = _load(MATRIX)
    allocations = request.get("candidate_allocations")
    artworks = matrix.get("artworks")
    fields = request.get("proposed_common_fields_requiring_user_confirmation")
    _require(type(allocations) is list and len(allocations) == 14)
    _require(type(artworks) is list and type(fields) is dict)
    by_artwork = {
        str(item.get("artwork_id")): item
        for item in artworks
        if type(item) is dict
    }

    products: list[Mapping[str, object]] = []
    passports: list[Mapping[str, object]] = []
    skus: list[Mapping[str, object]] = []
    ledger: list[Mapping[str, object]] = []
    history: list[Mapping[str, object]] = []
    marketplace: list[Mapping[str, object]] = []
    ledger_number = 11
    change_number = 13

    all_sizes = "; ".join(READABLE_SIZES)
    for allocation in allocations:
        _require(type(allocation) is dict)
        artwork_id = str(allocation.get("artwork_id"))
        artwork = by_artwork.get(artwork_id)
        _require(type(artwork) is dict)
        size_records = artwork.get("size_records")
        _require(type(size_records) is list and len(size_records) == 6)
        _require(tuple(item.get("size_cm") for item in size_records) == SIZES)

        product_id = str(allocation.get("product_id"))
        passport_id = str(allocation.get("passport_id"))
        sku_ids = allocation.get("sku_ids")
        variants = allocation.get("variant_codes")
        internal_name = str(allocation.get("internal_name"))
        _require(type(sku_ids) is list and len(sku_ids) == 6)
        _require(type(variants) is list and len(variants) == 6)

        product_row = {
            "Product ID": product_id,
            "Engineering Alias": None,
            "Internal Name": internal_name,
            "Lifecycle Status": "Создан",
            "Creation Date": None,
            "Modification Date": None,
            "Record Version": "v1.0",
            "Change Basis": None,
            "Data Owner": "Company",
            "Verification State": "PENDING_AUTHORITY_NO_WRITE",
        }
        _require(tuple(product_row) == PRODUCT_HEADERS)
        products.append(_frozen(product_row))

        base_description = (
            f"Интерьерная картина КИ{artwork_id}. Выпускается в шести размерах: "
            "28 × 35, 35 × 44, 44 × 55, 55 × 70, 80 × 100 и 100 × 120 см."
        )
        passport_row = {
            "Passport ID": passport_id,
            "Engineering Alias": None,
            "Product ID": product_id,
            "Internal Name": internal_name,
            "Brand": fields.get("brand"),
            "Category": fields.get("category"),
            "Collection": None,
            "Base Description": base_description,
            "Material": fields.get("material"),
            "Dimensional Characteristics": all_sizes,
            "Package Contents": fields.get("package_contents"),
            "Storage Conditions": None,
            "Country of Origin": fields.get("country_of_origin"),
            "Manufacturer": None,
            "Passport Status": "Проверен",
            "Creation Date": None,
            "Modification Date": None,
            "Record Version": "v1.1",
            "Change Basis": None,
            "Data Owner": "Company",
            "Source Evidence": None,
            "Verification Date": None,
            "Verification Result": "PENDING_AUTHORITY_NO_WRITE",
        }
        _require(tuple(passport_row) == PASSPORT_HEADERS)
        passports.append(_frozen(passport_row))

        product_objects = (
            ("Product", int(product_id[-6:]), product_id),
            ("Product Passport", int(passport_id[-6:]), passport_id),
        )
        for object_type, sequence, corporate_id in product_objects:
            ledger.append(_frozen({
                "Ledger Entry ID": f"LED-{ledger_number:06d}",
                "Object Type": object_type,
                "Sequence Number": sequence,
                "Corporate ID": corporate_id,
                "Allocation Status": "PENDING_AUTHORITY_NOT_ASSIGNED",
                "Event Date": None,
                "Authorization Reference": None,
                "Data Owner": "Company",
                "Validation State": "PENDING_AUTHORITY_NO_WRITE",
            }))
            ledger_number += 1

        product_events = (
            ("Product", product_id, "Create", "v1.0", None, "Создан", None, None),
            (
                "Product Passport", passport_id, "Create", "v1.0",
                None, "Заполняется", None, None,
            ),
            (
                "Product Passport", passport_id, "Status Transition", "v1.1",
                "Заполняется", "Проверен", None, None,
            ),
        )
        for event in product_events:
            object_type, corporate_id, action, version, old, new, old_var, new_var = event
            history.append(_frozen({
                "Change Event ID": f"CHG-{change_number:06d}",
                "Event Date": None,
                "Object Type": object_type,
                "Corporate ID": corporate_id,
                "Action": action,
                "Record Version": version,
                "Change Basis": None,
                "Data Owner": "Company",
                "Authorization Reference": None,
                "Previous State": old,
                "New State": new,
                "Product ID": None,
                "Previous Variant Code": old_var,
                "New Variant Code": new_var,
                "Draft State": "PENDING_AUTHORITY_NO_WRITE",
            }))
            change_number += 1

        for size_index, size_record in enumerate(size_records):
            sku_id = str(sku_ids[size_index])
            variant = str(variants[size_index])
            seller_article = str(size_record.get("seller_article"))
            _require(seller_article == f"КИ{artwork_id}({SIZES[size_index]})")
            sku_row = {
                "SKU ID": sku_id,
                "Engineering Alias": seller_article,
                "Product ID": product_id,
                "Passport ID": passport_id,
                "Variant Code": variant,
                "Size": READABLE_SIZES[size_index],
                "Color": None,
                "Package Contents": fields.get("package_contents"),
                "Execution": None,
                "SKU Status": "Создан",
                "Creation Date": None,
                "Modification Date": None,
                "Record Version": "v1.0",
                "Change Basis": None,
                "Data Owner": "Company",
                "Verification State": "PENDING_AUTHORITY_NO_WRITE",
            }
            _require(tuple(sku_row) == SKU_HEADERS)
            skus.append(_frozen(sku_row))

            ledger.append(_frozen({
                "Ledger Entry ID": f"LED-{ledger_number:06d}",
                "Object Type": "SKU",
                "Sequence Number": int(sku_id[-6:]),
                "Corporate ID": sku_id,
                "Allocation Status": "PENDING_AUTHORITY_NOT_ASSIGNED",
                "Event Date": None,
                "Authorization Reference": None,
                "Data Owner": "Company",
                "Validation State": "PENDING_AUTHORITY_NO_WRITE",
            }))
            ledger_number += 1
            history.append(_frozen({
                "Change Event ID": f"CHG-{change_number:06d}",
                "Event Date": None,
                "Object Type": "SKU",
                "Corporate ID": sku_id,
                "Action": "Create",
                "Record Version": "v1.0",
                "Change Basis": None,
                "Data Owner": "Company",
                "Authorization Reference": None,
                "Previous State": None,
                "New State": "Создан",
                "Product ID": product_id,
                "Previous Variant Code": None,
                "New Variant Code": variant,
                "Draft State": "PENDING_AUTHORITY_NO_WRITE",
            }))
            change_number += 1
            marketplace.append(_frozen({
                "SKU ID Candidate": sku_id,
                "Seller Article": seller_article,
                "WB Article": size_record.get("wb_article"),
                "Barcode": size_record.get("barcode"),
                "WB Status": size_record.get("wb_status"),
            }))

    draft = TransactionDraft(
        products=tuple(products),
        passports=tuple(passports),
        skus=tuple(skus),
        ledger_skeletons=tuple(ledger),
        history_skeletons=tuple(history),
        marketplace_links=tuple(marketplace),
    )
    verify_transaction_draft(draft)
    return draft


def verify_transaction_draft(draft: TransactionDraft) -> None:
    """Fail closed unless every relationship and authority gap is exact."""

    _require(draft.approved_registry_write_authority is False)
    _require(draft.identifiers_reserved is False)
    _require(len(draft.products) == 14)
    _require(len(draft.passports) == 14)
    _require(len(draft.skus) == 84)
    _require(len(draft.ledger_skeletons) == 112)
    _require(len(draft.history_skeletons) == 126)
    _require(len(draft.marketplace_links) == 84)

    product_ids = {row["Product ID"] for row in draft.products}
    passport_by_product = {row["Product ID"]: row for row in draft.passports}
    sku_ids: set[object] = set()
    variants_by_product: dict[object, list[object]] = {}
    for row in draft.skus:
        _require(row["Product ID"] in product_ids)
        _require(row["Passport ID"] == passport_by_product[row["Product ID"]]["Passport ID"])
        _require(row["SKU ID"] not in sku_ids)
        sku_ids.add(row["SKU ID"])
        variants_by_product.setdefault(row["Product ID"], []).append(row["Variant Code"])
        _require(row["Creation Date"] is None and row["Change Basis"] is None)
        _require(row["Verification State"] == "PENDING_AUTHORITY_NO_WRITE")
    expected_variants = [f"VAR-{index:04d}" for index in range(1, 7)]
    _require(all(values == expected_variants for values in variants_by_product.values()))

    _require(all(row["Creation Date"] is None for row in draft.products))
    _require(all(row["Change Basis"] is None for row in draft.products))
    _require(all(row["Verification Date"] is None for row in draft.passports))
    _require(all(row["Source Evidence"] is None for row in draft.passports))
    _require(all(row["Event Date"] is None for row in draft.ledger_skeletons))
    _require(all(row["Authorization Reference"] is None for row in draft.ledger_skeletons))
    _require(all(row["Event Date"] is None for row in draft.history_skeletons))
    _require(all(row["Authorization Reference"] is None for row in draft.history_skeletons))
    _require(all(row["Draft State"] == "PENDING_AUTHORITY_NO_WRITE" for row in draft.history_skeletons))

    assigned = [
        row for row in draft.marketplace_links
        if row["WB Article"] not in (None, "") or row["Barcode"] not in (None, "")
    ]
    _require(len(assigned) == 13)
    _require(all(row["WB Article"] not in (None, "") for row in assigned))
    _require(all(row["Barcode"] not in (None, "") for row in assigned))
    _require(len(draft.marketplace_links) - len(assigned) == 71)


def main() -> int:
    draft = build_transaction_draft()
    print(json.dumps({
        "status": "PASS_DRAFT_ROWS_LOCKED_NO_WRITE_NO_RESERVATION",
        "products": len(draft.products),
        "passports": len(draft.passports),
        "skus": len(draft.skus),
        "ledger_skeletons": len(draft.ledger_skeletons),
        "history_skeletons": len(draft.history_skeletons),
        "existing_wb_pairs_preserved": 13,
        "missing_wb_pairs_unassigned": 71,
        "authorization_fields_populated": 0,
        "registry_changed": False,
        "identifiers_reserved": False,
    }, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
