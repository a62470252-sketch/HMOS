"""Validate the exact all-15 local source-stage index without decode/render."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import sys

RUNTIME_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_ROOT.parents[1]
if str(RUNTIME_ROOT) not in sys.path:
    sys.path.insert(0, str(RUNTIME_ROOT))

import batch_preparation_stages
import data_authority
import runtime_config
import shared_artwork_source_locator
import source_routing_handoff
import source_routing_preflight


VERSION = "1.0"
STATUS = "BATCH_SOURCE_STAGE_PASS_NO_DECODE_NO_RENDER"
STAGE_PROJECTION_STATUS = "BATCH_SOURCE_STAGE_PROJECTION_PASS_NO_DECODE_NO_RENDER"
LOCAL_STAGE_FILENAME = "stage15.local.json"
LOCAL_STAGE_STATUS = "PREPARED_LOCAL_NO_RENDER"
LOCAL_STAGE_NAME = "FIFTEEN_ARTWORK_ACCEPTED_MATRIX"
TRACKED_RECEIPT = (
    REPOSITORY_ROOT
    / "pipeline"
    / "all_15_local_source_preparation_receipt_v3.json"
)
TRACKED_RECEIPT_SHA256 = (
    "6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001"
)
SOURCE_AUTHORITY_RECEIPT_SHA256 = (
    "9dcc2b7a5caae04f4d34032b91e40efce323267179ec41eb168e6a6a1a7d5a1f"
)
CONFIGURATION_REPIN_DECISION_SHA256 = (
    "008c117cc03a52af5e0137e608e669b34a058f6cd19ba7db773263a23fac0468"
)
REGISTRY_TO_STAGE_BINDING_RESULT_SHA256 = (
    "283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962"
)
PROJECT_PATH = RUNTIME_ROOT / "project.base.json"
MAX_STAGE_BYTES = 1_048_576

ARGUMENTS_INVALID = "BSP001_ARGUMENTS_INVALID"
STAGE_SELECTION_INVALID = "BSP002_STAGE_SELECTION_INVALID"
TRACKED_RECEIPT_INVALID = "BSP003_TRACKED_RECEIPT_INVALID"
STAGE_MANIFEST_INVALID = "BSP004_STAGE_MANIFEST_INVALID"
PRODUCT_DATA_INVALID = "BSP005_PRODUCT_DATA_INVALID"
SOURCE_ROUTING_INVALID = "BSP006_SOURCE_ROUTING_INVALID"
PLAN_INVALID = "BSP007_PLAN_INVALID"
ARTWORK_NOT_FOUND = "BSP008_ARTWORK_NOT_FOUND"
UNEXPECTED_FAILURE = "BSP009_UNEXPECTED_FAILURE"

_PLAN_CAPABILITY = object()


class BatchSourceStagePreflightError(ValueError):
    """Fixed, value-free all-15 source-stage failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise BatchSourceStagePreflightError(ARGUMENTS_INVALID)


def _error(code: str) -> BatchSourceStagePreflightError:
    return BatchSourceStagePreflightError(code)


def _deny_serialization(*_args: object, **_kwargs: object) -> object:
    raise _error(PLAN_INVALID)


def _sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _valid_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _digest(value: object) -> str:
    try:
        content = json.dumps(
            value,
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError):
        raise _error(PLAN_INVALID) from None
    return _sha256_bytes(content)


def _local_absolute_path(value: object, *, code: str) -> Path:
    if not isinstance(value, (str, os.PathLike)):
        raise _error(code)
    try:
        path = shared_artwork_source_locator._require_local_absolute_path_text(
            str(value),
            code=shared_artwork_source_locator.SOURCE_PATH_INVALID,
        )
        shared_artwork_source_locator._require_local_nonreparse_parent_chain(
            path,
            code=shared_artwork_source_locator.SOURCE_PATH_INVALID,
        )
        return path.resolve(strict=True)
    except Exception:
        raise _error(code) from None


def _read_unique_json(path: Path, *, code: str) -> tuple[dict[str, object], bytes]:
    try:
        if (
            not path.is_file()
            or path.is_symlink()
            or path.stat().st_size <= 0
            or path.stat().st_size > MAX_STAGE_BYTES
        ):
            raise _error(code)
        content = path.read_bytes()
        value = json.loads(
            content.decode("utf-8-sig"),
            object_pairs_hook=data_authority.unique_json_object,
        )
    except BatchSourceStagePreflightError:
        raise
    except Exception:
        raise _error(code) from None
    if type(value) is not dict:
        raise _error(code)
    return value, content


def _tracked_identities() -> tuple[str, str, str]:
    value, content = _read_unique_json(
        TRACKED_RECEIPT,
        code=TRACKED_RECEIPT_INVALID,
    )
    binding = value.get("local_combined_binding")
    if (
        _sha256_bytes(content) != TRACKED_RECEIPT_SHA256
        or value.get("schema")
        != "hmos.all-15-local-source-preparation-receipt.v3"
        or value.get("status") != "PASS_LOCAL_NO_CARD_RENDER"
        or value.get("local_source_preparation_user_authorized") is not True
        or value.get("configuration_repin_user_authorized") is not True
        or value.get("configuration_repin_decision_sha256")
        != CONFIGURATION_REPIN_DECISION_SHA256
        or value.get("previous_source_preparation_receipt_sha256")
        != SOURCE_AUTHORITY_RECEIPT_SHA256
        or value.get("source_authority_receipt_sha256")
        != SOURCE_AUTHORITY_RECEIPT_SHA256
        or value.get("registry_to_stage_binding_result_sha256")
        != REGISTRY_TO_STAGE_BINDING_RESULT_SHA256
        or value.get("source_content_reviewed") is not True
        or value.get("source_provenance_approved") is not False
        or type(binding) is not dict
        or not _valid_sha256(binding.get("product_data_sha256"))
        or not _valid_sha256(binding.get("stage_manifest_sha256"))
    ):
        raise _error(TRACKED_RECEIPT_INVALID)
    return (
        binding["product_data_sha256"],
        binding["stage_manifest_sha256"],
        value["source_authority_receipt_sha256"],
    )


def _expected_profile(artwork_id: str) -> str:
    if artwork_id in {"518", "510", "525", "512", "966"}:
        return "GP-CEREMONIAL-FIGURE-01"
    if artwork_id in {"1101", "2008", "1136", "396", "598"}:
        return "GP-LIGHT-LARGE-FLORAL-01"
    if artwork_id in {"1048", "1042", "1047", "1050", "1043"}:
        return "GP-URBAN-REFLECTIONS-01"
    raise _error(STAGE_MANIFEST_INVALID)


def _stage_entries(
    value: dict[str, object],
) -> tuple[dict[str, object], ...]:
    expected_top = {
        "artwork_ids",
        "composed_visual_qa_passed",
        "entries",
        "preview_execution_allowed",
        "product_data",
        "product_data_sha256",
        "push_allowed",
        "release_allowed",
        "selected_size_cm",
        "source_content_reviewed",
        "source_provenance_approved",
        "stage",
        "status",
        "version",
        "wb_action_allowed",
    }
    expected_ids = batch_preparation_stages.MATRIX_ARTWORK_IDS
    entries = value.get("entries")
    if (
        set(value) != expected_top
        or value.get("version") != "1.0"
        or value.get("status") != LOCAL_STAGE_STATUS
        or value.get("stage") != LOCAL_STAGE_NAME
        or value.get("artwork_ids") != list(expected_ids)
        or value.get("selected_size_cm") != [28, 35]
        or value.get("source_content_reviewed") is not True
        or value.get("source_provenance_approved") is not False
        or value.get("composed_visual_qa_passed") is not False
        or value.get("preview_execution_allowed") is not False
        or value.get("wb_action_allowed") is not False
        or value.get("release_allowed") is not False
        or value.get("push_allowed") is not False
        or not _valid_sha256(value.get("product_data_sha256"))
        or type(entries) is not list
        or len(entries) != 15
    ):
        raise _error(STAGE_MANIFEST_INVALID)
    expected_entry_keys = {
        "artwork_id",
        "format_code",
        "group_profile_id",
        "per_size_locator",
        "preview_execution_allowed",
        "release_allowed",
        "selected_size_cm",
        "shared_locator",
        "wb_action_allowed",
    }
    result: list[dict[str, object]] = []
    for expected_id, entry in zip(expected_ids, entries, strict=True):
        if (
            type(entry) is not dict
            or set(entry) != expected_entry_keys
            or entry.get("artwork_id") != expected_id
            or entry.get("format_code") != "VERTICAL"
            or entry.get("group_profile_id") != _expected_profile(expected_id)
            or entry.get("selected_size_cm") != [28, 35]
            or type(entry.get("shared_locator")) is not str
            or type(entry.get("per_size_locator")) is not str
            or entry.get("preview_execution_allowed") is not False
            or entry.get("wb_action_allowed") is not False
            or entry.get("release_allowed") is not False
        ):
            raise _error(STAGE_MANIFEST_INVALID)
        result.append(entry)
    return tuple(result)


@dataclass(frozen=True, slots=True, repr=False)
class BatchSourceStagePlan:
    version: str
    status: str
    plan_digest: str
    source_preparation_receipt_sha256: str
    artwork_count: int
    output_count: int
    shared_artwork_output_count: int
    exact_size_evidence_output_count: int
    source_independent_output_count: int
    source_mapping_complete: bool
    source_content_reviewed: bool
    source_provenance_approved: bool
    composed_visual_qa_passed: bool
    point_of_use_reverification_required: bool
    process_artwork_boundary_connected: bool
    ordinary_entry_source_selection_connected: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    preview_execution_allowed: bool
    wb_action_allowed: bool
    release_allowed: bool
    push_allowed: bool
    _prepared: tuple[source_routing_preflight.PreparedSourceRouting, ...] = field(
        repr=False,
    )
    _capability: object = field(repr=False, compare=False)

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> BatchSourceStagePlan:
        return self

    def __repr__(self) -> str:
        return (
            "BatchSourceStagePlan("
            "artwork_count=15, output_count=240, "
            "source_mapping_complete=True, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_allowed=False)"
        )


def _plan_material(
    prepared: tuple[source_routing_preflight.PreparedSourceRouting, ...],
) -> list[dict[str, str]]:
    return [
        {
            "artwork_identity_sha256": _sha256_bytes(
                item.artwork_id.encode("utf-8")
            ),
            "source_routing_plan_digest": item.source_handoff.plan_digest,
        }
        for item in prepared
    ]


def prepare_batch_source_stage(stage_index: str | Path) -> BatchSourceStagePlan:
    stage_path = _local_absolute_path(
        stage_index,
        code=STAGE_SELECTION_INVALID,
    )
    if stage_path.name != LOCAL_STAGE_FILENAME:
        raise _error(STAGE_SELECTION_INVALID)
    stage, stage_content = _read_unique_json(
        stage_path,
        code=STAGE_MANIFEST_INVALID,
    )
    tracked_product_sha, tracked_stage_sha, tracked_receipt_sha = (
        _tracked_identities()
    )
    if _sha256_bytes(stage_content) != tracked_stage_sha:
        raise _error(STAGE_MANIFEST_INVALID)
    entries = _stage_entries(stage)
    if stage.get("product_data_sha256") != tracked_product_sha:
        raise _error(STAGE_MANIFEST_INVALID)
    product_path = _local_absolute_path(
        stage.get("product_data"),
        code=PRODUCT_DATA_INVALID,
    )
    if product_path.name != "product_data.local.json":
        raise _error(PRODUCT_DATA_INVALID)
    product_data, product_content = _read_unique_json(
        product_path,
        code=PRODUCT_DATA_INVALID,
    )
    if _sha256_bytes(product_content) != tracked_product_sha:
        raise _error(PRODUCT_DATA_INVALID)
    try:
        catalog = data_authority.validate_product_catalog(product_data)
        artworks = catalog.get("artworks")
        if (
            type(artworks) is not dict
            or len(artworks) != 15
            or set(artworks) != set(batch_preparation_stages.MATRIX_ARTWORK_IDS)
        ):
            raise _error(PRODUCT_DATA_INVALID)
        project = runtime_config.load_json_object(
            runtime_config.ConfigSelection(
                name="project",
                path=PROJECT_PATH,
                source="tracked-base",
            )
        )
    except BatchSourceStagePreflightError:
        raise
    except Exception:
        raise _error(PRODUCT_DATA_INVALID) from None

    prepared: list[source_routing_preflight.PreparedSourceRouting] = []
    for entry in entries:
        artwork_id = entry["artwork_id"]
        product = artworks.get(artwork_id)
        if type(product) is not dict:
            raise _error(PRODUCT_DATA_INVALID)
        try:
            physical = data_authority.plan_physical_format(
                product,
                artwork_id=artwork_id,
            )
        except Exception:
            raise _error(PRODUCT_DATA_INVALID) from None
        if (
            physical.format_code != entry["format_code"]
            or physical.group_profile_id != entry["group_profile_id"]
            or physical.selected_size_cm != tuple(entry["selected_size_cm"])
        ):
            raise _error(PRODUCT_DATA_INVALID)
        try:
            prepared.append(
                source_routing_preflight.prepare_source_routing_for_product(
                    artwork_id=artwork_id,
                    product=product,
                    project=project,
                    shared_source_locator=entry["shared_locator"],
                    size_source_locator=entry["per_size_locator"],
                )
            )
        except Exception:
            raise _error(SOURCE_ROUTING_INVALID) from None
    prepared_tuple = tuple(prepared)
    if (
        len(prepared_tuple) != 15
        or tuple(item.artwork_id for item in prepared_tuple)
        != batch_preparation_stages.MATRIX_ARTWORK_IDS
        or any(
            source_routing_handoff.safe_source_routing_summary(
                item.source_handoff
            ).get("output_count")
            != 16
            for item in prepared_tuple
        )
    ):
        raise _error(SOURCE_ROUTING_INVALID)
    return BatchSourceStagePlan(
        version=VERSION,
        status=STATUS,
        plan_digest=_digest(_plan_material(prepared_tuple)),
        source_preparation_receipt_sha256=tracked_receipt_sha,
        artwork_count=15,
        output_count=240,
        shared_artwork_output_count=105,
        exact_size_evidence_output_count=90,
        source_independent_output_count=45,
        source_mapping_complete=True,
        source_content_reviewed=True,
        source_provenance_approved=False,
        composed_visual_qa_passed=False,
        point_of_use_reverification_required=True,
        process_artwork_boundary_connected=False,
        ordinary_entry_source_selection_connected=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        preview_execution_allowed=False,
        wb_action_allowed=False,
        release_allowed=False,
        push_allowed=False,
        _prepared=prepared_tuple,
        _capability=_PLAN_CAPABILITY,
    )


def _shape_valid(value: object) -> bool:
    try:
        return (
            type(value) is BatchSourceStagePlan
            and value._capability is _PLAN_CAPABILITY
            and value.version == VERSION
            and value.status == STATUS
            and _valid_sha256(value.plan_digest)
            and _valid_sha256(value.source_preparation_receipt_sha256)
            and type(value._prepared) is tuple
            and len(value._prepared) == 15
            and all(
                type(item) is source_routing_preflight.PreparedSourceRouting
                for item in value._prepared
            )
            and value.plan_digest == _digest(_plan_material(value._prepared))
            and type(value.artwork_count) is int
            and value.artwork_count == 15
            and type(value.output_count) is int
            and value.output_count == 240
            and type(value.shared_artwork_output_count) is int
            and value.shared_artwork_output_count == 105
            and type(value.exact_size_evidence_output_count) is int
            and value.exact_size_evidence_output_count == 90
            and type(value.source_independent_output_count) is int
            and value.source_independent_output_count == 45
            and value.source_mapping_complete is True
            and value.source_content_reviewed is True
            and value.source_provenance_approved is False
            and value.composed_visual_qa_passed is False
            and value.point_of_use_reverification_required is True
            and value.process_artwork_boundary_connected is False
            and value.ordinary_entry_source_selection_connected is False
            and value.decode_execution_allowed is False
            and value.render_execution_allowed is False
            and value.preview_execution_allowed is False
            and value.wb_action_allowed is False
            and value.release_allowed is False
            and value.push_allowed is False
        )
    except Exception:
        return False


def prepared_routing_for_artwork(
    value: object,
    *,
    artwork_id: str,
) -> source_routing_preflight.PreparedSourceRouting:
    if not _shape_valid(value) or type(artwork_id) is not str:
        raise _error(PLAN_INVALID)
    matches = [item for item in value._prepared if item.artwork_id == artwork_id]
    if len(matches) != 1:
        raise _error(ARTWORK_NOT_FOUND)
    return matches[0]


def prepared_routings_for_stage(
    value: object,
    *,
    stage: str,
) -> tuple[source_routing_preflight.PreparedSourceRouting, ...]:
    """Project the immutable all-15 plan into the exact 1, 5, or 15 scope."""

    if not _shape_valid(value):
        raise _error(PLAN_INVALID)
    try:
        stage_plan = batch_preparation_stages.plan_batch_preparation_stage(stage)
    except batch_preparation_stages.BatchPreparationStageError:
        raise _error(STAGE_SELECTION_INVALID) from None
    by_artwork = {item.artwork_id: item for item in value._prepared}
    if (
        len(by_artwork) != len(value._prepared)
        or any(artwork_id not in by_artwork for artwork_id in stage_plan.artwork_ids)
    ):
        raise _error(PLAN_INVALID)
    selected = tuple(by_artwork[artwork_id] for artwork_id in stage_plan.artwork_ids)
    if tuple(item.artwork_id for item in selected) != stage_plan.artwork_ids:
        raise _error(PLAN_INVALID)
    return selected


def safe_batch_source_stage_projection_summary(
    value: object,
    *,
    stage: str,
) -> dict[str, object]:
    """Return path-free evidence for the exact closed 1 -> 5 -> 15 scope."""

    selected = prepared_routings_for_stage(value, stage=stage)
    stage_plan = batch_preparation_stages.plan_batch_preparation_stage(stage)
    projection_digest = _digest(
        {
            "parent_plan_digest": value.plan_digest,
            "stage": stage,
            "routes": _plan_material(selected),
        }
    )
    return {
        "version": VERSION,
        "status": STAGE_PROJECTION_STATUS,
        "stage": stage,
        "projection_digest": projection_digest,
        "parent_plan_digest": value.plan_digest,
        "artwork_count": stage_plan.artwork_count,
        "output_count": stage_plan.media_master_asset_count,
        "shared_artwork_output_count": stage_plan.artwork_count * 7,
        "exact_size_evidence_output_count": stage_plan.artwork_count * 6,
        "source_independent_output_count": stage_plan.artwork_count * 3,
        "source_mapping_complete": True,
        "source_content_reviewed": True,
        "source_provenance_approved": False,
        "composed_visual_qa_passed": False,
        "point_of_use_reverification_required": True,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_allowed": False,
        "push_allowed": False,
    }


def validated_product_for_artwork(
    value: object,
    *,
    stage_index: str | Path,
    artwork_id: str,
) -> dict[str, object]:
    """Re-select one exact stage product without retaining or exposing paths."""

    prepared = prepared_routing_for_artwork(value, artwork_id=artwork_id)
    stage_path = _local_absolute_path(
        stage_index,
        code=STAGE_SELECTION_INVALID,
    )
    if stage_path.name != LOCAL_STAGE_FILENAME:
        raise _error(STAGE_SELECTION_INVALID)
    stage, stage_content = _read_unique_json(
        stage_path,
        code=STAGE_MANIFEST_INVALID,
    )
    tracked_product_sha, tracked_stage_sha, _tracked_receipt_sha = (
        _tracked_identities()
    )
    if (
        _sha256_bytes(stage_content) != tracked_stage_sha
        or artwork_id not in {
            entry["artwork_id"] for entry in _stage_entries(stage)
        }
        or stage.get("product_data_sha256") != tracked_product_sha
    ):
        raise _error(STAGE_MANIFEST_INVALID)
    product_path = _local_absolute_path(
        stage.get("product_data"),
        code=PRODUCT_DATA_INVALID,
    )
    if product_path.name != "product_data.local.json":
        raise _error(PRODUCT_DATA_INVALID)
    product_data, product_content = _read_unique_json(
        product_path,
        code=PRODUCT_DATA_INVALID,
    )
    if _sha256_bytes(product_content) != tracked_product_sha:
        raise _error(PRODUCT_DATA_INVALID)
    try:
        catalog = data_authority.validate_product_catalog(product_data)
        artworks = catalog.get("artworks")
        product = artworks.get(artwork_id) if type(artworks) is dict else None
        physical = data_authority.plan_physical_format(
            product,
            artwork_id=artwork_id,
        )
        if type(product) is not dict or physical != prepared.physical_format_plan:
            raise _error(PRODUCT_DATA_INVALID)
        return json.loads(
            json.dumps(
                product,
                ensure_ascii=False,
                allow_nan=False,
                sort_keys=True,
                separators=(",", ":"),
            )
        )
    except BatchSourceStagePreflightError:
        raise
    except Exception:
        raise _error(PRODUCT_DATA_INVALID) from None


def safe_batch_source_stage_summary(value: object) -> dict[str, object]:
    if not _shape_valid(value):
        raise _error(PLAN_INVALID)
    return {
        "version": value.version,
        "status": value.status,
        "plan_digest": value.plan_digest,
        "source_preparation_receipt_sha256": (
            value.source_preparation_receipt_sha256
        ),
        "artwork_count": value.artwork_count,
        "output_count": value.output_count,
        "shared_artwork_output_count": value.shared_artwork_output_count,
        "exact_size_evidence_output_count": (
            value.exact_size_evidence_output_count
        ),
        "source_independent_output_count": value.source_independent_output_count,
        "source_mapping_complete": value.source_mapping_complete,
        "source_content_reviewed": value.source_content_reviewed,
        "source_provenance_approved": value.source_provenance_approved,
        "composed_visual_qa_passed": value.composed_visual_qa_passed,
        "point_of_use_reverification_required": (
            value.point_of_use_reverification_required
        ),
        "process_artwork_boundary_connected": (
            value.process_artwork_boundary_connected
        ),
        "ordinary_entry_source_selection_connected": (
            value.ordinary_entry_source_selection_connected
        ),
        "decode_execution_allowed": value.decode_execution_allowed,
        "render_execution_allowed": value.render_execution_allowed,
        "preview_execution_allowed": value.preview_execution_allowed,
        "wb_action_allowed": value.wb_action_allowed,
        "release_allowed": value.release_allowed,
        "push_allowed": value.push_allowed,
    }


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description="Validate the exact all-15 source stage without decode/render",
        allow_abbrev=False,
    )
    parser.add_argument("--stage-index", required=True, type=Path)
    parser.add_argument(
        "--scope",
        choices=(
            batch_preparation_stages.STAGE_SOURCE_PREP_1,
            batch_preparation_stages.STAGE_PROFILE_PREP_5,
            batch_preparation_stages.STAGE_MATRIX_PREP_15,
        ),
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        plan = prepare_batch_source_stage(args.stage_index)
        result = (
            safe_batch_source_stage_summary(plan)
            if args.scope is None
            else safe_batch_source_stage_projection_summary(
                plan,
                stage=args.scope,
            )
        )
        print(
            json.dumps(
                result,
                ensure_ascii=True,
                sort_keys=True,
                separators=(",", ":"),
            )
        )
        return 0
    except BatchSourceStagePreflightError as error:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": UNEXPECTED_FAILURE},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
