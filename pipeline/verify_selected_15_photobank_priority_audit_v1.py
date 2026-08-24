"""Verify the path-free selected-15 photobank priority audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


REPOSITORY = Path(__file__).resolve().parents[1]
RUNTIME = REPOSITORY / "generator" / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import data_authority
import photobank_identity_policy as policy


SCHEMA = "hmos.selected-15-photobank-priority-audit.v1"
STATUS = "BLOCKED_SOURCE_REBUILD_REQUIRED_NO_DECODE"
AUDIT = REPOSITORY / "pipeline" / "selected_15_photobank_priority_audit_v1.json"
MATRIX = REPOSITORY / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json"
RECEIPT = REPOSITORY / "pipeline" / "all_15_local_source_preparation_receipt_v1.json"
PROVENANCE = REPOSITORY / "pipeline" / "all_15_source_provenance_observation_v1.json"
DOCUMENT_REGISTER = REPOSITORY / "pipeline" / "recovered_upload_and_photobank_documents_v1.json"
ERROR = "PPA001_AUDIT_INVALID"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class PhotobankPriorityAuditError(ValueError):
    def __init__(self, code: str = ERROR) -> None:
        self.code = code
        super().__init__(code)


def _error() -> PhotobankPriorityAuditError:
    return PhotobankPriorityAuditError()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read(path: Path) -> tuple[dict[str, object], bytes]:
    try:
        content = path.read_bytes()
        value = json.loads(content, object_pairs_hook=_unique_object)
    except PhotobankPriorityAuditError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _valid_digest(value: object) -> bool:
    return type(value) is str and _HEX64.fullmatch(value) is not None


def _matrix_records(value: dict[str, object]) -> tuple[dict[str, object], ...]:
    artworks = value.get("artworks")
    if type(artworks) is not list or len(artworks) != 15:
        raise _error()
    result: list[dict[str, object]] = []
    seen: set[str] = set()
    for artwork in artworks:
        if type(artwork) is not dict:
            raise _error()
        artwork_id_value = artwork.get("artwork_id")
        seller_type = artwork.get("seller_type")
        formats = artwork.get("confirmed_formats")
        size_records = artwork.get("size_records")
        if (
            type(artwork_id_value) is not int
            or artwork_id_value <= 0
            or type(seller_type) is not str
            or not seller_type
            or seller_type != seller_type.strip()
            or any(character.isspace() for character in seller_type)
            or type(formats) is not list
            or len(formats) != 1
            or formats[0] not in policy.FORMAT_FAMILY
            or type(size_records) is not list
            or len(size_records) != 6
        ):
            raise _error()
        artwork_id = str(artwork_id_value)
        family = policy.FORMAT_FAMILY[formats[0]]
        full_key = f"{seller_type}|{family}|{artwork_id}"
        if full_key in seen:
            raise _error()
        seen.add(full_key)
        for record in size_records:
            if type(record) is not dict:
                raise _error()
            article = record.get("seller_article")
            source_size = record.get("size_cm")
            if (
                type(article) is not str
                or type(source_size) is not str
                or article != f"{seller_type}{artwork_id}({source_size})"
            ):
                raise _error()
        result.append(
            {
                "artwork_number": artwork_id,
                "full_key": full_key,
            }
        )
    return tuple(result)


def verify_photobank_priority_audit(
    repository: Path = REPOSITORY,
    audit_path: Path | None = None,
) -> dict[str, object]:
    try:
        path = audit_path or repository / "pipeline" / AUDIT.name
        audit, _audit_content = _read(path)
        matrix, matrix_content = _read(repository / "pipeline" / MATRIX.name)
        receipt, receipt_content = _read(repository / "pipeline" / RECEIPT.name)
        provenance, provenance_content = _read(
            repository / "pipeline" / PROVENANCE.name
        )
        document_register, _register_content = _read(
            repository / "pipeline" / DOCUMENT_REGISTER.name
        )
        authority = audit.get("authority")
        records = audit.get("records")
        summary = audit.get("summary")
        scope = audit.get("scope")
        priority = audit.get("search_priority")
        if (
            audit.get("schema") != SCHEMA
            or audit.get("status") != STATUS
            or audit.get("date") != "2026-08-22"
            or type(authority) is not dict
            or type(records) is not list
            or len(records) != 15
            or type(summary) is not dict
            or type(scope) is not dict
            or type(priority) is not list
            or len(priority) != 3
        ):
            raise _error()
        if (
            authority.get("accepted_matrix_sha256") != _sha(matrix_content)
            or authority.get("historical_source_preparation_receipt_sha256")
            != _sha(receipt_content)
            or authority.get("historical_source_provenance_observation_sha256")
            != _sha(provenance_content)
            or authority.get("photobank_freeze_workbook_sha256")
            != document_register.get("full_photobank_freeze_audit", {}).get("sha256")
            or authority.get("identity_rule")
            != "EXACT_SELLER_TYPE_PLUS_SHAPE_FAMILY_PLUS_ARTWORK_NUMBER"
            or authority.get("source_search_rule")
            != "PRIMARY_ATTACHED_PHOTOBANK_FOLDERS_THEN_EDITED_THEN_UNEDITED"
        ):
            raise _error()
        expected_priority = [
            {
                "tier": 1,
                "name": "PRIMARY_ATTACHED_PHOTOBANK_FOLDERS",
                "folders": list(policy.HISTORICAL_PRIMARY_PHOTOBANK_FOLDERS_V1),
            },
            {"tier": 2, "name": "EDITED_FALLBACK", "folders": [policy.HISTORICAL_EDITED_FALLBACK_FOLDER_V1]},
            {"tier": 3, "name": "UNEDITED_FALLBACK", "folders": [policy.HISTORICAL_UNEDITED_FALLBACK_FOLDER_V1]},
        ]
        if priority != expected_priority:
            raise _error()

        expected_matrix = _matrix_records(matrix)
        receipt_records = receipt.get("records")
        provenance_records = provenance.get("records")
        if type(receipt_records) is not list or type(provenance_records) is not list:
            raise _error()
        receipt_by_id = {
            item.get("artwork_id"): item
            for item in receipt_records
            if type(item) is dict
        }
        provenance_by_id = {
            item.get("artwork_id"): item
            for item in provenance_records
            if type(item) is dict
        }
        if len(receipt_by_id) != 15 or len(provenance_by_id) != 15:
            raise _error()

        matches = 0
        frozen = 0
        for expected, record in zip(expected_matrix, records, strict=True):
            if type(record) is not dict or set(record) != {
                "full_key", "artwork_number", "primary_folder",
                "primary_candidate_count", "primary_filename", "primary_bytes",
                "primary_sha256", "historical_bound_source_sha256",
                "historical_source_matches_primary", "frozen",
            }:
                raise _error()
            artwork_id = expected["artwork_number"]
            receipt_record = receipt_by_id.get(artwork_id)
            provenance_record = provenance_by_id.get(artwork_id)
            if (
                record.get("full_key") != expected["full_key"]
                or record.get("artwork_number") != artwork_id
                or record.get("primary_folder")
                not in policy.HISTORICAL_PRIMARY_PHOTOBANK_FOLDERS_V1
                or record.get("primary_candidate_count") != 1
                or type(record.get("primary_filename")) is not str
                or type(record.get("primary_bytes")) is not int
                or record["primary_bytes"] <= 0
                or not _valid_digest(record.get("primary_sha256"))
                or not _valid_digest(record.get("historical_bound_source_sha256"))
                or type(receipt_record) is not dict
                or type(provenance_record) is not dict
                or record.get("historical_bound_source_sha256")
                != receipt_record.get("source_sha256")
                or record.get("historical_bound_source_sha256")
                != provenance_record.get("source_sha256")
                or record.get("historical_source_matches_primary")
                is not (
                    record.get("primary_sha256")
                    == record.get("historical_bound_source_sha256")
                )
                or record.get("frozen") is not False
            ):
                raise _error()
            matches += int(record["historical_source_matches_primary"])
            frozen += int(record["frozen"])

        if summary != {
            "selected_artwork_count": 15,
            "full_key_count": 15,
            "frozen_selected_count": 0,
            "unique_primary_candidate_count": 15,
            "historical_source_matches_primary_count": matches,
            "source_rebuild_required_count": 15 - matches,
            "current_source_preparation_usable_for_execution": False,
            "next_action": "REBUILD_NINE_SOURCE_RECORDS_FROM_TIER_ONE_AFTER_EXACT_DECODE_PREPARATION_AUTHORITY",
        }:
            raise _error()
        if matches != 6 or frozen != 0 or any(value is not False for value in scope.values()):
            raise _error()
        return {
            "status": STATUS,
            "selected_artworks": 15,
            "frozen_selected": frozen,
            "historical_sources_matching_primary": matches,
            "source_rebuild_required": 15 - matches,
            "decode_executed": False,
            "render_executed": False,
        }
    except PhotobankPriorityAuditError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    try:
        print(
            json.dumps(
                verify_photobank_priority_audit(),
                ensure_ascii=True,
                sort_keys=True,
                separators=(",", ":"),
            )
        )
        return 0
    except PhotobankPriorityAuditError as error:
        print(json.dumps({"status": "BLOCKED", "code": error.code}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
