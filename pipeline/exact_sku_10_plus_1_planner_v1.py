from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath
from typing import Any, NoReturn


INPUT_SCHEMA_VERSION = "hmos.exact_sku_10_plus_1.input.v1"
PLAN_SCHEMA_VERSION = "hmos.exact_sku_10_plus_1.plan.v1"
LIFECYCLE = "CANDIDATE_VALIDATE_PLAN_ONLY_NO_WRITES"
MUTATION_LIFECYCLE = "LOCKED_PENDING_ACCEPTED_RELEASE_AUTHORITY"

SHARED_SLIDES = ("01", "02", "03", "04", "05", "07", "08", "09", "10", "11")
SIZE_SLIDE = "06"
PACKAGE_SLIDES = tuple(f"{number:02d}" for number in range(1, 12))
FORMATS = frozenset({"VERTICAL", "SQUARE", "HORIZONTAL"})
EXPECTED_SHARED_ASSETS = 10
EXPECTED_SIZE_ASSETS = 6
EXPECTED_MASTER_ASSETS = 16
EXPECTED_PACKAGE_ASSETS = 11
ALLOWED_ASSET_SUFFIXES = frozenset({".jpg", ".jpeg", ".png", ".webp"})

EXPECTED_AUTHORITY = {
    "media_master_decision": "decisions/2026-08-09-media-master-and-sku-package.md",
    "product_data_decision": "decisions/2026-08-09-product-data-authority.md",
    "geometry_decision": "decisions/2026-08-09-product-geometry-and-gallery-wrap.md",
    "product_identity_source": "PRODUCT_UPLOAD_EXCEL",
    "wb_identity_source": "WB_CABINET_EXPORT",
    "wb_join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
}

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}


class PlannerError(RuntimeError):
    """Value-free validation error suitable for redacted CLI output."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _fail(code: str) -> NoReturn:
    raise PlannerError(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    """Fail without echoing command-line values or paths."""

    def error(self, message: str) -> NoReturn:
        _fail("CLI_ARGUMENTS_INVALID")


def _mapping(value: object, code: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        _fail(code)
    return value


def _list(value: object, code: str) -> list[Any]:
    if not isinstance(value, list):
        _fail(code)
    return value


def _exact_keys(value: dict[str, Any], expected: set[str], code: str) -> None:
    if set(value) != expected:
        _fail(code)


def _exact_string(value: object, code: str) -> str:
    """Return a string byte-for-byte/codepoint-for-codepoint; never normalize it."""

    if not isinstance(value, str) or value == "" or value.strip() == "":
        _fail(code)
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        _fail(code)
    return value


def _optional_exact_string(value: object, code: str) -> str | None:
    if value is None:
        return None
    return _exact_string(value, code)


def _sha256(value: object, code: str) -> str:
    if not isinstance(value, str) or not _SHA256_RE.fullmatch(value):
        _fail(code)
    return value


def _safe_relative_path(value: object, code: str) -> str:
    raw = _exact_string(value, code)
    if (
        "\\" in raw
        or any(character in raw for character in '<>:"|?*')
        or raw.startswith("/")
        or raw.endswith("/")
    ):
        _fail(code)
    parts = raw.split("/")
    if not parts or any(part in {"", ".", ".."} for part in parts):
        _fail(code)
    for part in parts:
        if part.endswith((" ", ".")):
            _fail(code)
        if part.split(".", 1)[0].upper() in _WINDOWS_RESERVED_NAMES:
            _fail(code)
    parsed = PurePosixPath(raw)
    if parsed.is_absolute() or parsed.parts != tuple(parts):
        _fail(code)
    return raw


def _path_collision_key(relative_path: str) -> str:
    """Use Windows case-insensitive path behavior without touching data identities."""

    return relative_path.casefold()


def _resolve_existing_asset(asset_root: Path, relative_path: str) -> Path:
    current = asset_root
    for part in PurePosixPath(relative_path).parts:
        current = current / part
        if current.is_symlink():
            _fail("ASSET_SYMLINK_BLOCKED")
    try:
        resolved = current.resolve(strict=True)
        resolved.relative_to(asset_root)
    except (OSError, RuntimeError, ValueError):
        _fail("ASSET_PATH_NOT_CONTAINED_OR_MISSING")
    if not resolved.is_file():
        _fail("ASSET_FILE_MISSING")
    return resolved


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
    except OSError:
        _fail("ASSET_FILE_UNREADABLE")
    return digest.hexdigest()


def _validate_provenance(
    value: object,
    *,
    required_roles: set[str],
    allowed_roles: set[str],
    code: str,
) -> list[dict[str, str]]:
    entries = _list(value, code)
    if not entries:
        _fail(code)
    validated: list[dict[str, str]] = []
    roles: set[str] = set()
    record_ids: set[tuple[str, str]] = set()
    for raw_entry in entries:
        entry = _mapping(raw_entry, code)
        _exact_keys(entry, {"source_role", "record_id", "source_sha256"}, code)
        role = _exact_string(entry["source_role"], code)
        record_id = _exact_string(entry["record_id"], code)
        source_hash = _sha256(entry["source_sha256"], code)
        if role not in allowed_roles or role in roles or (role, record_id) in record_ids:
            _fail(code)
        roles.add(role)
        record_ids.add((role, record_id))
        validated.append(
            {
                "source_role": role,
                "record_id": record_id,
                "source_sha256": source_hash,
            }
        )
    if not required_roles.issubset(roles):
        _fail(code)
    return sorted(validated, key=lambda item: (item["source_role"], item["record_id"]))


def _validate_authority(value: object) -> dict[str, str]:
    authority = _mapping(value, "AUTHORITY_SCHEMA_INVALID")
    _exact_keys(authority, set(EXPECTED_AUTHORITY), "AUTHORITY_SCHEMA_INVALID")
    if authority != EXPECTED_AUTHORITY:
        _fail("AUTHORITY_CONTRACT_MISMATCH")
    return dict(EXPECTED_AUTHORITY)


def _validate_media_assets(
    raw_assets: object,
    asset_root: Path,
) -> list[dict[str, Any]]:
    assets = _list(raw_assets, "MEDIA_ASSET_LIST_INVALID")
    if not assets:
        _fail("MEDIA_ASSET_LIST_EMPTY")

    validated: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_relative_paths: set[str] = set()
    seen_resolved_paths: set[str] = set()
    seen_semantic_keys: set[tuple[str, str, str, str, str | None, str | None]] = set()

    asset_keys = {
        "asset_id",
        "artwork_id",
        "group_profile_id",
        "format",
        "slide",
        "size",
        "seller_article",
        "relative_path",
        "sha256",
        "provenance",
    }
    allowed_slides = set(SHARED_SLIDES) | {SIZE_SLIDE}

    for raw_asset in assets:
        asset = _mapping(raw_asset, "MEDIA_ASSET_SCHEMA_INVALID")
        _exact_keys(asset, asset_keys, "MEDIA_ASSET_SCHEMA_INVALID")

        asset_id = _exact_string(asset["asset_id"], "MEDIA_ASSET_ID_INVALID")
        artwork_id = _exact_string(asset["artwork_id"], "ARTWORK_ID_INVALID")
        profile_id = _exact_string(asset["group_profile_id"], "PROFILE_ID_INVALID")
        artwork_format = _exact_string(asset["format"], "FORMAT_INVALID")
        slide = _exact_string(asset["slide"], "SLIDE_INVALID")
        size = _optional_exact_string(asset["size"], "SIZE_IDENTITY_INVALID")
        seller_article = _optional_exact_string(
            asset["seller_article"], "SELLER_ARTICLE_IDENTITY_INVALID"
        )
        relative_path = _safe_relative_path(asset["relative_path"], "ASSET_PATH_INVALID")
        expected_hash = _sha256(asset["sha256"], "ASSET_SHA256_INVALID")
        provenance = _validate_provenance(
            asset["provenance"],
            required_roles={"MEDIA_MASTER_ASSET"},
            allowed_roles={"MEDIA_MASTER_ASSET"},
            code="ASSET_PROVENANCE_INVALID",
        )

        if artwork_format not in FORMATS:
            _fail("FORMAT_INVALID")
        if slide not in allowed_slides:
            _fail("SLIDE_NOT_IN_10_PLUS_1_CONTRACT")
        if slide == SIZE_SLIDE:
            if size is None or seller_article is None:
                _fail("SIZE_SLIDE_IDENTITY_MISSING")
        elif size is not None or seller_article is not None:
            _fail("SHARED_SLIDE_HAS_SIZE_IDENTITY")

        if asset_id in seen_ids:
            _fail("DUPLICATE_MEDIA_ASSET_ID")
        seen_ids.add(asset_id)

        relative_collision_key = _path_collision_key(relative_path)
        if relative_collision_key in seen_relative_paths:
            _fail("DUPLICATE_OR_COLLIDING_ASSET_PATH")
        seen_relative_paths.add(relative_collision_key)

        semantic_key = (
            artwork_id,
            profile_id,
            artwork_format,
            slide,
            size,
            seller_article,
        )
        if semantic_key in seen_semantic_keys:
            _fail("DUPLICATE_MEDIA_ASSET_IDENTITY")
        seen_semantic_keys.add(semantic_key)

        suffix = PurePosixPath(relative_path).suffix.lower()
        if suffix not in ALLOWED_ASSET_SUFFIXES:
            _fail("ASSET_FILE_TYPE_INVALID")

        resolved_path = _resolve_existing_asset(asset_root, relative_path)
        resolved_key = str(resolved_path).casefold()
        if resolved_key in seen_resolved_paths:
            _fail("DUPLICATE_OR_COLLIDING_ASSET_PATH")
        seen_resolved_paths.add(resolved_key)
        if _file_sha256(resolved_path) != expected_hash:
            _fail("ASSET_SHA256_MISMATCH")

        validated.append(
            {
                "asset_id": asset_id,
                "artwork_id": artwork_id,
                "group_profile_id": profile_id,
                "format": artwork_format,
                "slide": slide,
                "size": size,
                "seller_article": seller_article,
                "relative_path": relative_path,
                "sha256": expected_hash,
                "provenance": provenance,
            }
        )
    return validated


def _validate_sku_records(raw_skus: object) -> list[dict[str, Any]]:
    skus = _list(raw_skus, "SKU_LIST_INVALID")
    if not skus:
        _fail("SKU_LIST_EMPTY")

    validated: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_identities: set[tuple[str, str, str, str, str]] = set()
    seen_output_directories: set[str] = set()
    sku_keys = {
        "sku_id",
        "artwork_id",
        "group_profile_id",
        "format",
        "size",
        "seller_article",
        "wb_article",
        "barcode",
        "wb_assignment_status",
        "output_directory",
        "provenance",
    }

    for raw_sku in skus:
        sku = _mapping(raw_sku, "SKU_SCHEMA_INVALID")
        _exact_keys(sku, sku_keys, "SKU_SCHEMA_INVALID")

        sku_id = _exact_string(sku["sku_id"], "SKU_ID_INVALID")
        artwork_id = _exact_string(sku["artwork_id"], "ARTWORK_ID_INVALID")
        profile_id = _exact_string(sku["group_profile_id"], "PROFILE_ID_INVALID")
        artwork_format = _exact_string(sku["format"], "FORMAT_INVALID")
        size = _exact_string(sku["size"], "SIZE_IDENTITY_INVALID")
        seller_article = _exact_string(
            sku["seller_article"], "SELLER_ARTICLE_IDENTITY_INVALID"
        )
        wb_article = _optional_exact_string(sku["wb_article"], "WB_ARTICLE_INVALID")
        barcode = _optional_exact_string(sku["barcode"], "BARCODE_INVALID")
        assignment_status = _exact_string(
            sku["wb_assignment_status"], "WB_ASSIGNMENT_STATUS_INVALID"
        )
        output_directory = _safe_relative_path(
            sku["output_directory"], "OUTPUT_DIRECTORY_INVALID"
        )
        provenance = _validate_provenance(
            sku["provenance"],
            required_roles={"PRODUCT_UPLOAD_EXCEL"},
            allowed_roles={"PRODUCT_UPLOAD_EXCEL", "WB_CABINET_EXPORT"},
            code="SKU_PROVENANCE_INVALID",
        )

        if artwork_format not in FORMATS:
            _fail("FORMAT_INVALID")
        if assignment_status not in {"ASSIGNED_EXACT_MATCH", "UNASSIGNED"}:
            _fail("WB_ASSIGNMENT_STATUS_INVALID")
        roles = {entry["source_role"] for entry in provenance}
        if assignment_status == "UNASSIGNED" and (
            wb_article is not None or barcode is not None or "WB_CABINET_EXPORT" in roles
        ):
            _fail("UNASSIGNED_WB_RECORD_CONFLICT")

        if sku_id in seen_ids:
            _fail("DUPLICATE_SKU_ID")
        seen_ids.add(sku_id)

        identity = (artwork_id, profile_id, artwork_format, size, seller_article)
        if identity in seen_identities:
            _fail("DUPLICATE_SKU_IDENTITY")
        seen_identities.add(identity)

        output_key = _path_collision_key(output_directory)
        if output_key in seen_output_directories:
            _fail("OUTPUT_DIRECTORY_COLLISION")
        seen_output_directories.add(output_key)

        validated.append(
            {
                "sku_id": sku_id,
                "artwork_id": artwork_id,
                "group_profile_id": profile_id,
                "format": artwork_format,
                "size": size,
                "seller_article": seller_article,
                "wb_article": wb_article,
                "barcode": barcode,
                "wb_assignment_status": assignment_status,
                "output_directory": output_directory,
                "provenance": provenance,
            }
        )
    return validated


def _group_key(record: dict[str, Any]) -> tuple[str, str, str]:
    return record["artwork_id"], record["group_profile_id"], record["format"]


def _validate_master_groups(
    assets: list[dict[str, Any]],
    skus: list[dict[str, Any]],
) -> tuple[
    dict[tuple[str, str, str], list[dict[str, Any]]],
    dict[tuple[str, str, str], list[dict[str, Any]]],
]:
    grouped_assets: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    grouped_skus: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for asset in assets:
        grouped_assets[_group_key(asset)].append(asset)
    for sku in skus:
        grouped_skus[_group_key(sku)].append(sku)

    if set(grouped_assets) != set(grouped_skus):
        _fail("ASSET_SKU_GROUP_AUTHORITY_MISMATCH")

    profile_by_artwork_format: dict[tuple[str, str], str] = {}
    for artwork_id, profile_id, artwork_format in grouped_assets:
        authority_key = (artwork_id, artwork_format)
        previous_profile = profile_by_artwork_format.get(authority_key)
        if previous_profile is not None and previous_profile != profile_id:
            _fail("ARTWORK_FORMAT_PROFILE_AMBIGUOUS")
        profile_by_artwork_format[authority_key] = profile_id

    for group_key in sorted(grouped_assets):
        group_assets = grouped_assets[group_key]
        group_skus = grouped_skus[group_key]
        if len(group_assets) != EXPECTED_MASTER_ASSETS:
            _fail("MEDIA_MASTER_MUST_HAVE_16_ASSETS")
        if len(group_skus) != EXPECTED_SIZE_ASSETS:
            _fail("MEDIA_MASTER_MUST_HAVE_6_EXACT_SKUS")

        shared_by_slide: dict[str, list[dict[str, Any]]] = defaultdict(list)
        size_assets: list[dict[str, Any]] = []
        for asset in group_assets:
            if asset["slide"] == SIZE_SLIDE:
                size_assets.append(asset)
            else:
                shared_by_slide[asset["slide"]].append(asset)
        if set(shared_by_slide) != set(SHARED_SLIDES):
            _fail("SHARED_SLIDE_SET_MISMATCH")
        if any(len(shared_by_slide[slide]) != 1 for slide in SHARED_SLIDES):
            _fail("SHARED_SLIDE_DUPLICATE_OR_MISSING")
        if len(size_assets) != EXPECTED_SIZE_ASSETS:
            _fail("SIZE_SLIDE_MUST_HAVE_6_EXACT_VARIANTS")

        asset_pairs = {(asset["size"], asset["seller_article"]) for asset in size_assets}
        sku_pairs = {(sku["size"], sku["seller_article"]) for sku in group_skus}
        if len({asset["size"] for asset in size_assets}) != EXPECTED_SIZE_ASSETS:
            _fail("SIZE_SLIDE_SIZE_IDENTITY_DUPLICATE")
        if len({asset["seller_article"] for asset in size_assets}) != EXPECTED_SIZE_ASSETS:
            _fail("SIZE_SLIDE_SELLER_IDENTITY_DUPLICATE")
        if len({sku["size"] for sku in group_skus}) != EXPECTED_SIZE_ASSETS:
            _fail("SKU_SIZE_IDENTITY_DUPLICATE")
        if len({sku["seller_article"] for sku in group_skus}) != EXPECTED_SIZE_ASSETS:
            _fail("SKU_SELLER_IDENTITY_DUPLICATE")
        if asset_pairs != sku_pairs:
            _fail("EXACT_SIZE_SELLER_JOIN_FAILED")

    return dict(grouped_assets), dict(grouped_skus)


def _release_blockers(sku: dict[str, Any]) -> list[str]:
    blockers: list[str] = []
    roles = {entry["source_role"] for entry in sku["provenance"]}
    if sku["wb_assignment_status"] != "ASSIGNED_EXACT_MATCH":
        blockers.append("WB_ASSIGNMENT_REQUIRED")
    if sku["wb_article"] is None:
        blockers.append("WB_ARTICLE_REQUIRED")
    if sku["barcode"] is None:
        blockers.append("WB_BARCODE_REQUIRED")
    if "WB_CABINET_EXPORT" not in roles:
        blockers.append("WB_PROVENANCE_REQUIRED")
    return blockers


def _canonical_sha256(value: dict[str, Any]) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_plan(payload: object, asset_root: Path) -> dict[str, Any]:
    """Validate all inputs and return an in-memory plan. This function never writes."""

    document = _mapping(payload, "INPUT_SCHEMA_INVALID")
    _exact_keys(
        document,
        {"schema_version", "authority", "media_assets", "sku_records"},
        "INPUT_SCHEMA_INVALID",
    )
    if document["schema_version"] != INPUT_SCHEMA_VERSION:
        _fail("INPUT_SCHEMA_VERSION_UNSUPPORTED")
    authority = _validate_authority(document["authority"])

    try:
        root = Path(asset_root).resolve(strict=True)
    except (OSError, RuntimeError):
        _fail("ASSET_ROOT_MISSING")
    if not root.is_dir():
        _fail("ASSET_ROOT_NOT_DIRECTORY")

    assets = _validate_media_assets(document["media_assets"], root)
    skus = _validate_sku_records(document["sku_records"])
    grouped_assets, grouped_skus = _validate_master_groups(assets, skus)

    packages: list[dict[str, Any]] = []
    seen_targets: set[str] = set()
    for group_key in sorted(grouped_assets):
        group_assets = grouped_assets[group_key]
        shared_by_slide = {
            asset["slide"]: asset for asset in group_assets if asset["slide"] in SHARED_SLIDES
        }
        size_by_identity = {
            (asset["size"], asset["seller_article"]): asset
            for asset in group_assets
            if asset["slide"] == SIZE_SLIDE
        }
        for sku in sorted(
            grouped_skus[group_key],
            key=lambda item: (item["size"], item["seller_article"], item["sku_id"]),
        ):
            selected_assets = dict(shared_by_slide)
            selected_assets[SIZE_SLIDE] = size_by_identity[
                (sku["size"], sku["seller_article"])
            ]
            package_assets: list[dict[str, Any]] = []
            for slide in PACKAGE_SLIDES:
                asset = selected_assets[slide]
                suffix = PurePosixPath(asset["relative_path"]).suffix.lower()
                target_relative_path = _safe_relative_path(
                    f'{sku["output_directory"]}/{slide}{suffix}',
                    "PLANNED_OUTPUT_PATH_INVALID",
                )
                target_key = _path_collision_key(target_relative_path)
                if target_key in seen_targets:
                    _fail("PLANNED_OUTPUT_COLLISION")
                seen_targets.add(target_key)
                package_assets.append(
                    {
                        "slide": slide,
                        "asset_id": asset["asset_id"],
                        "source_relative_path": asset["relative_path"],
                        "target_relative_path": target_relative_path,
                        "sha256": asset["sha256"],
                        "provenance": asset["provenance"],
                    }
                )
            if len(package_assets) != EXPECTED_PACKAGE_ASSETS:
                _fail("PACKAGE_MUST_HAVE_11_ASSETS")
            blockers = _release_blockers(sku)
            packages.append(
                {
                    "sku_id": sku["sku_id"],
                    "artwork_id": sku["artwork_id"],
                    "group_profile_id": sku["group_profile_id"],
                    "format": sku["format"],
                    "size": sku["size"],
                    "seller_article": sku["seller_article"],
                    "wb_article": sku["wb_article"],
                    "barcode": sku["barcode"],
                    "output_directory": sku["output_directory"],
                    "release_allowed": not blockers,
                    "release_blockers": blockers,
                    "package_asset_count": len(package_assets),
                    "assets": package_assets,
                    "sku_provenance": sku["provenance"],
                }
            )

    ready_count = sum(package["release_allowed"] for package in packages)
    plan_without_hash: dict[str, Any] = {
        "schema_version": PLAN_SCHEMA_VERSION,
        "lifecycle": LIFECYCLE,
        "mutation_lifecycle": MUTATION_LIFECYCLE,
        "authority": authority,
        "contract": {
            "shared_slides": list(SHARED_SLIDES),
            "size_specific_slide": SIZE_SLIDE,
            "size_variants_per_master": EXPECTED_SIZE_ASSETS,
            "assets_per_master": EXPECTED_MASTER_ASSETS,
            "assets_per_package": EXPECTED_PACKAGE_ASSETS,
            "seller_identity_rule": "EXACT_CODEPOINT_SEQUENCE_NO_NORMALIZATION",
            "cross_format_or_profile_reuse": False,
        },
        "counts": {
            "media_master_groups": len(grouped_assets),
            "media_master_assets": len(assets),
            "sku_plans": len(packages),
            "release_ready": ready_count,
            "release_blocked": len(packages) - ready_count,
        },
        "packages": packages,
    }
    plan = dict(plan_without_hash)
    plan["manifest_sha256"] = _canonical_sha256(plan_without_hash)
    return plan


def plan_summary(plan: dict[str, Any]) -> dict[str, Any]:
    """Return the only payload that the CLI is allowed to print."""

    counts = _mapping(plan.get("counts"), "PLAN_COUNTS_INVALID")
    manifest_hash = _sha256(plan.get("manifest_sha256"), "PLAN_HASH_INVALID")
    expected_count_keys = {
        "media_master_groups",
        "media_master_assets",
        "sku_plans",
        "release_ready",
        "release_blocked",
    }
    _exact_keys(counts, expected_count_keys, "PLAN_COUNTS_INVALID")
    if not all(isinstance(counts[key], int) and counts[key] >= 0 for key in counts):
        _fail("PLAN_COUNTS_INVALID")
    return {
        "status": "VALIDATED_PLAN_ONLY_NO_WRITES",
        **{key: counts[key] for key in sorted(counts)},
        "manifest_sha256": manifest_hash,
        "identities_printed": False,
        "paths_printed": False,
        "mutation_lifecycle": MUTATION_LIFECYCLE,
    }


def enforce_package_mutation_lock() -> NoReturn:
    _fail("PACKAGE_MUTATION_LOCKED")


def copy_or_package_assets(
    plan: object,
    output_root: Path,
    *,
    writer: object | None = None,
) -> NoReturn:
    """Deliberately unreachable mutation boundary; the guard is the first action."""

    enforce_package_mutation_lock()


def load_input(path: Path) -> object:
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except UnicodeError:
        _fail("INPUT_JSON_INVALID")
    except (OSError, ValueError):
        _fail("INPUT_FILE_UNREADABLE")

    def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                _fail("INPUT_JSON_DUPLICATE_KEY")
            result[key] = value
        return result

    try:
        return json.loads(raw, object_pairs_hook=reject_duplicate_keys)
    except (json.JSONDecodeError, UnicodeError, RecursionError):
        _fail("INPUT_JSON_INVALID")


def _parser() -> argparse.ArgumentParser:
    parser = RedactedArgumentParser(
        description="Validate and summarize an exact SKU 10+1 plan without writing files.",
        allow_abbrev=False,
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--asset-root", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--validate-plan-only", action="store_true")
    mode.add_argument(
        "--copy-packages",
        action="store_true",
        help="Reserved mutation mode; always blocked by the candidate lifecycle lock.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.copy_packages:
            copy_or_package_assets(None, args.asset_root)
        payload = load_input(args.input)
        plan = build_plan(payload, args.asset_root)
        print(json.dumps(plan_summary(plan), ensure_ascii=True, sort_keys=True))
        return 0
    except PlannerError as error:
        print(
            json.dumps(
                {"status": "BLOCKED", "error_code": error.code},
                ensure_ascii=True,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": "BLOCKED", "error_code": "UNEXPECTED_FAILURE"},
                ensure_ascii=True,
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
