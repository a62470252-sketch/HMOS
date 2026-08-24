"""Verify the exact no-render working-copy v1 application for 14 Artworks."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "pipeline" / "remaining_14_marketplace_copy_application_v1.json"
EXPECTED_ARTWORK_IDS = (
    "518", "510", "525", "512", "966", "1101", "2008",
    "1136", "396", "598", "1048", "1047", "1050", "1043",
)
EXPECTED_FILES = {
    "candidate": (
        "pipeline/remaining_14_marketplace_copy_owner_review_v1.json",
        "1f9e755befa0e268a48746fab2e90825ea50f801b931e6c799588aa108356d94",
    ),
    "approval": (
        "pipeline/remaining_14_marketplace_copy_approval_v1.json",
        "a2be3d9de433b3c156c6c27585cd904ae4847b684395ca2a7d0506b16ecb6641",
    ),
    "decision": (
        "decisions/2026-08-24-remaining-14-marketplace-copy-working-v1-activation.md",
        "845368b5ea89cb39a5273ad9f9a5f1a90d0b243a74375efe16c80f8c14897afb",
    ),
    "product_data": (
        "generator/runtime/product_data.local.json",
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089",
    ),
    "approved_registry": (
        "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx",
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba",
    ),
    "authority_module": (
        "generator/runtime/remaining_14_marketplace_copy_authority.py",
        "6ed014eb6bdbec8a26734e9270ee64356a5094e54f93626de649c54303de6891",
    ),
    "generator": (
        "generator/runtime/project_generator.py",
        "d3d68cbb5da87a615e3755a33883bcf988da1afbcf1ce1489396b5000111542d",
    ),
    "matrix_claim_boundary": (
        "generator/runtime/matrix_prep_15_no_render_activation_authority.py",
        "08e186eb4eba49bc81675b9bf66f994a7c9f308b840584aa1df23d244099787a",
    ),
}


class Remaining14MarketplaceCopyApplicationError(ValueError):
    def __init__(self, code: str = "R14MCA_APP001_INVALID") -> None:
        self.code = code
        super().__init__(code)


def _error() -> Remaining14MarketplaceCopyApplicationError:
    return Remaining14MarketplaceCopyApplicationError()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
        )
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value


def verify_remaining_14_marketplace_copy_application(
    root: Path = ROOT,
) -> dict[str, object]:
    try:
        record = _read_json(
            root / "pipeline" / "remaining_14_marketplace_copy_application_v1.json"
        )
        if (
            set(record) != {
                "schema",
                "status",
                "date",
                "working_version",
                "authority",
                "active_components",
                "applied_artworks",
                "application_totals",
                "no_render_validation",
                "scope",
            }
            or record.get("schema")
            != "hmos.remaining-14-marketplace-copy-application.v1"
            or record.get("status") != "USER_CONFIRMED_APPLIED_NO_RENDER"
            or record.get("date") != "2026-08-24"
            or record.get("working_version") != "1"
        ):
            raise _error()
        authority = record.get("authority")
        active = record.get("active_components")
        if type(authority) is not dict or type(active) is not dict:
            raise _error()
        for key, (relative, expected_hash) in EXPECTED_FILES.items():
            source = authority.get(key) if key in authority else active.get(key)
            if key == "approved_registry":
                source = authority.get("approved_registry")
            if (
                type(source) is not dict
                or source != {"path": relative, "sha256": expected_hash}
                or _sha256(root / relative) != expected_hash
            ):
                raise _error()
        if authority.get("wb_picture_dictionary_sha256") != (
            "6539c91cdf662c6d3709107dbb2d0b087477d605577b860b4b198b02913bcf79"
        ):
            raise _error()
        candidate = _read_json(root / EXPECTED_FILES["candidate"][0])
        approval = _read_json(root / EXPECTED_FILES["approval"][0])
        if (
            approval.get("status") != "USER_CONFIRMED_WORKING_V1"
            or approval.get("artwork_ids") != list(EXPECTED_ARTWORK_IDS)
            or approval.get("authority", {}).get("approved_candidate", {}).get(
                "sha256"
            )
            != EXPECTED_FILES["candidate"][1]
            or candidate.get("status") != "DRAFT_OWNER_REVIEW_REQUIRED"
        ):
            raise _error()
        applied = record.get("applied_artworks")
        records = candidate.get("records")
        if type(applied) is not list or type(records) is not list or len(applied) != 14:
            raise _error()
        candidate_by_id = {
            item.get("artwork_id"): item
            for item in records
            if type(item) is dict
        }
        if tuple(item.get("artwork_id") for item in applied) != EXPECTED_ARTWORK_IDS:
            raise _error()
        for item in applied:
            candidate_item = candidate_by_id.get(item.get("artwork_id"))
            if (
                type(candidate_item) is not dict
                or item.get("title") != candidate_item.get("candidate_short_title")
                or item.get("category")
                != candidate_item.get("candidate_main_category")
                or item.get("wb_picture_value")
                != candidate_item.get("candidate_wb_picture")
            ):
                raise _error()
        if (
            candidate_by_id["518"].get("candidate_main_category") != "Животные"
            or candidate_by_id["525"].get("candidate_main_category")
            != "Животные"
        ):
            raise _error()
        totals = record.get("application_totals")
        validation = record.get("no_render_validation")
        scope = record.get("scope")
        if (
            type(totals) is not dict
            or totals.get("newly_authorized_artworks") != 14
            or totals.get("individual_marketplace_copy_artworks_total") != 15
            or totals.get("exact_seller_articles_revalidated") != 84
            or totals.get("marketplace_names_created_from_approved_pattern") != 84
            or totals.get("wb_articles_created") != 0
            or totals.get("barcodes_created") != 0
            or type(validation) is not dict
            or validation.get("authority_tests_passed") != 5
            or validation.get("integration_tests_passed") != 4
            or validation.get("application_verifier_tests_passed") != 3
            or validation.get("standard_runtime_validation")
            != "PASS_NO_WRITE_CONFIG_VALIDATION"
            or validation.get("source_stage_status")
            != "PASS_NO_DECODE_NO_RENDER"
            or validation.get("source_stage_artworks") != 15
            or validation.get("source_stage_outputs") != 240
            or validation.get("individual_marketplace_copy_artworks") != 15
            or validation.get("real_sources_used") is not False
            or validation.get("outputs_written") is not False
            or validation.get("execution_unlocked") is not False
            or type(scope) is not dict
            or scope.get("active_configuration_changed") is not True
            or any(
                scope.get(field) is not False
                for field in (
                    "registry_changed",
                    "product_data_changed",
                    "source_pixels_read",
                    "decode_executed",
                    "preview_executed",
                    "render_executed",
                    "fast_workers_executed",
                    "mobile_output_created",
                    "wb_action_executed",
                    "release_executed",
                    "publication_executed",
                    "network_upload_executed",
                    "push_executed",
                )
            )
        ):
            raise _error()
        authority_source = (
            root / "generator" / "runtime" / "remaining_14_marketplace_copy_authority.py"
        ).read_text(encoding="utf-8")
        tree = ast.parse(authority_source)
        forbidden_calls = {
            "open", "read_text", "read_bytes", "write_text", "write_bytes",
            "run", "Popen", "render", "decode", "imread", "load_rgb",
        }
        called = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        } | {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        if called & forbidden_calls:
            raise _error()
        generator_source = (
            root / "generator" / "runtime" / "project_generator.py"
        ).read_text(encoding="utf-8")
        for marker in (
            "def load_remaining_14_marketplace_copy_authority",
            "def apply_remaining_14_marketplace_copy_authority",
            "remaining_14_marketplace_copy_authorized",
            "marketplace_copy_count != 15",
        ):
            if marker not in generator_source:
                raise _error()
        return {
            "status": "PASS_NO_RENDER_APPLICATION_VERIFIED",
            "working_version": "1",
            "newly_authorized_artworks": 14,
            "individual_marketplace_copy_artworks": 15,
            "seller_articles": 84,
            "marketplace_names": 84,
            "category_conflicts_resolved": 2,
            "outputs_written": False,
            "execution_unlocked": False,
        }
    except Remaining14MarketplaceCopyApplicationError:
        raise
    except Exception:
        raise _error() from None


if __name__ == "__main__":
    print(
        json.dumps(
            verify_remaining_14_marketplace_copy_application(),
            ensure_ascii=False,
            sort_keys=True,
        )
    )
