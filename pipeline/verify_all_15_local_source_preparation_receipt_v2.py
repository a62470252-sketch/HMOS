"""Verify the current path-free tier-one source preparation evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "generator" / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

import batch_preparation_stages


RECEIPT = ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v2.json"
PRIORITY = ROOT / "pipeline" / "selected_15_photobank_priority_audit_v1.json"
DECISION = ROOT / "decisions" / "2026-08-22-nine-tier-one-source-repreparation.md"
PROJECTION = ROOT / "pipeline" / "all_15_batch_stage_projection_v3.json"
ERROR = "SPR201_CURRENT_SOURCE_PREPARATION_INVALID"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class CurrentSourcePreparationError(ValueError):
    def __init__(self) -> None:
        self.code = ERROR
        super().__init__(ERROR)


def _error() -> CurrentSourcePreparationError:
    return CurrentSourcePreparationError()


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read(path: Path) -> tuple[dict[str, object], bytes]:
    try:
        content = path.read_bytes()
        value = json.loads(content, object_pairs_hook=_unique)
    except CurrentSourcePreparationError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _digest(value: object) -> bool:
    return type(value) is str and _HEX64.fullmatch(value) is not None


def verify_current_source_preparation(root: Path = ROOT) -> dict[str, object]:
    try:
        receipt, _receipt_content = _read(root / "pipeline" / RECEIPT.name)
        priority, priority_content = _read(root / "pipeline" / PRIORITY.name)
        projection, _projection_content = _read(root / "pipeline" / PROJECTION.name)
        decision_content = (root / "decisions" / DECISION.name).read_bytes()
        records = receipt.get("records")
        checks = receipt.get("checks")
        binding = receipt.get("local_combined_binding")
        scope = receipt.get("scope")
        if (
            receipt.get("schema") != "hmos.all-15-local-source-preparation-receipt.v2"
            or receipt.get("status") != "PASS_LOCAL_NO_CARD_RENDER"
            or receipt.get("date") != "2026-08-22"
            or receipt.get("photobank_priority_audit_sha256") != _sha(priority_content)
            or receipt.get("repreparation_decision_sha256") != _sha(decision_content)
            or not _digest(receipt.get("local_repreparation_receipt_sha256"))
            or receipt.get("local_source_preparation_user_authorized") is not True
            or receipt.get("source_use_authority_rebind_complete") is not True
            or receipt.get("source_content_reviewed") is not True
            or receipt.get("source_provenance_approved") is not False
            or type(records) is not list
            or len(records) != 15
            or type(checks) is not dict
            or type(binding) is not dict
            or type(scope) is not dict
        ):
            raise _error()
        priority_records = priority.get("records")
        if type(priority_records) is not list or len(priority_records) != 15:
            raise _error()
        priority_by_id = {
            item.get("artwork_number"): item
            for item in priority_records
            if type(item) is dict
        }
        expected_ids = batch_preparation_stages.MATRIX_ARTWORK_IDS
        if tuple(item.get("artwork_id") for item in records if type(item) is dict) != expected_ids:
            raise _error()
        rebuilt = 0
        historical = 0
        for record in records:
            if type(record) is not dict or set(record) != {
                "artwork_id", "full_key", "group_profile_id", "generation",
                "source_extent_px", "source_sha256", "shared_sha256",
                "shared_locator_sha256", "size_locator_sha256", "per_size_count",
            }:
                raise _error()
            artwork_id = record["artwork_id"]
            source = priority_by_id.get(artwork_id)
            extent = record.get("source_extent_px")
            if (
                type(source) is not dict
                or record.get("full_key") != source.get("full_key")
                or record.get("source_sha256") != source.get("primary_sha256")
                or type(extent) is not list
                or len(extent) != 2
                or any(type(value) is not int or value <= 0 for value in extent)
                or record.get("per_size_count") != 6
                or any(
                    not _digest(record.get(key))
                    for key in (
                        "source_sha256", "shared_sha256",
                        "shared_locator_sha256", "size_locator_sha256",
                    )
                )
            ):
                raise _error()
            if source.get("historical_source_matches_primary") is True:
                if record.get("generation") != "HISTORICAL_MATCHED_TIER_ONE":
                    raise _error()
                historical += 1
            else:
                if record.get("generation") != "TIER_ONE_R2":
                    raise _error()
                rebuilt += 1
        if (
            rebuilt != 9
            or historical != 6
            or checks != {
                "visual_source_review_count": 15,
                "tier_one_reprepared_count": 9,
                "tier_one_historical_match_count": 6,
                "shared_master_count": 15,
                "size_record_count": 90,
                "shared_source_preflight_pass_count": 15,
                "six_size_preflight_pass_count": 15,
                "source_routing_preflight_pass_count": 15,
                "preflight_pass_count": 45,
                "media_master_mapping_count": 240,
            }
            or projection.get("schema") != "hmos.all-15-batch-stage-projection.v3"
            or projection.get("parent_plan_digest") != binding.get("batch_source_plan_digest")
            or projection.get("stage_manifest_sha256") != binding.get("stage_manifest_sha256")
            or any(
                scope.get(key) is not expected
                for key, expected in {
                    "source_pixels_read_for_repreparation": True,
                    "decode_executed_for_repreparation": True,
                    "transform_executed_for_repreparation": True,
                    "source_files_modified": False,
                    "existing_controlled_roots_modified": False,
                    "card_render_executed": False,
                    "preview_executed": False,
                    "fast_workers_executed": False,
                    "wb_action_executed": False,
                    "release_executed": False,
                    "publication_executed": False,
                    "push_executed": False,
                }.items()
            )
        ):
            raise _error()
        return {
            "status": "PASS_LOCAL_NO_CARD_RENDER",
            "artworks": 15,
            "tier_one_reprepared": rebuilt,
            "historical_tier_one_matches": historical,
            "shared_masters": 15,
            "size_records": 90,
            "preflight_passes": 45,
            "source_use_authority_rebind_complete": True,
            "card_render_executed": False,
            "preview_executed": False,
            "push_executed": False,
        }
    except CurrentSourcePreparationError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    print(json.dumps(verify_current_source_preparation(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
