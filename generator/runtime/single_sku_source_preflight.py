from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

import data_authority
import geometry_authority
import raster_geometry
import source_locator_runtime


RUNTIME_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_ROOT.parents[1]
PIPELINE_ROOT = REPOSITORY_ROOT / "pipeline"
if os.fspath(PIPELINE_ROOT) not in sys.path:
    sys.path.insert(0, os.fspath(PIPELINE_ROOT))

import single_sku_pilot_binding_selector_v1 as binding_selector


class SingleSkuSourcePreflightError(ValueError):
    """A fixed, value-free single-SKU source preflight failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SingleSkuSourcePreflightError(ARGUMENTS_INVALID)


_deny_opaque_serialization = source_locator_runtime._deny_opaque_serialization


class SingleSkuLocatorSelection:
    """An immutable selection whose representation never contains its path."""

    __slots__ = ("path", "source", "_capability")

    def __init__(self) -> None:
        raise TypeError("single-SKU locator selections are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("single-SKU locator selection is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return "SingleSkuLocatorSelection(selected_locator_count=1)"

    def __deepcopy__(self, _memo: object) -> SingleSkuLocatorSelection:
        return self


class SingleSkuVerifiedSourceRequest:
    """Opaque exact-pilot source request with no public path or digest."""

    __slots__ = (
        "version",
        "status",
        "source_count",
        "point_of_use_required",
        "source_usage_rights_status",
        "source_content_reviewed",
        "visual_qa_passed",
        "real_decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_artwork_id",
        "_size_cm",
        "_physical",
        "_binding_counts",
        "_source_handle",
        "_source_handle_identity_commitment_sha256",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("single-SKU verified source requests are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("single-SKU verified source request is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "SingleSkuVerifiedSourceRequest("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"source_count={self.source_count!r}, "
            f"point_of_use_required={self.point_of_use_required!r}, "
            f"source_usage_rights_status={self.source_usage_rights_status!r}, "
            f"source_content_reviewed={self.source_content_reviewed!r}, "
            f"visual_qa_passed={self.visual_qa_passed!r}, "
            f"real_decode_execution_allowed={self.real_decode_execution_allowed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> SingleSkuVerifiedSourceRequest:
        return self


class SingleSkuVerifiedSourcePayload:
    """Opaque reverified bytes for the locked content-inspection coordinator."""

    __slots__ = (
        "version",
        "status",
        "source_count",
        "point_of_use_bytes_verified",
        "source_content_reviewed",
        "visual_qa_passed",
        "real_decode_execution_allowed",
        "render_execution_allowed",
        "release_execution_allowed",
        "_content",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("single-SKU verified source payloads are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("single-SKU verified source payload is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "SingleSkuVerifiedSourcePayload("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"source_count={self.source_count!r}, "
            f"point_of_use_bytes_verified={self.point_of_use_bytes_verified!r}, "
            f"source_content_reviewed={self.source_content_reviewed!r}, "
            f"visual_qa_passed={self.visual_qa_passed!r}, "
            f"real_decode_execution_allowed={self.real_decode_execution_allowed!r}, "
            f"render_execution_allowed={self.render_execution_allowed!r}, "
            f"release_execution_allowed={self.release_execution_allowed!r})"
        )

    def __deepcopy__(self, _memo: object) -> SingleSkuVerifiedSourcePayload:
        return self


PREFLIGHT_VERSION = "1.0"
PREFLIGHT_STATUS = "ONE_EXACT_SKU_SOURCE_PREFLIGHT_PASS_NO_RENDER"
VERIFIED_REQUEST_STATUS = "ONE_EXACT_SKU_SOURCE_REQUEST_PINNED_NO_DECODE"
VERIFIED_PAYLOAD_STATUS = "ONE_EXACT_SKU_SOURCE_BYTES_REVERIFIED_NO_DECODE"
SOURCE_USAGE_RIGHTS_STATUS = "SOURCE_USAGE_RIGHTS_USER_CONFIRMED"
LOCATOR_VERSION = "1.0"
LOCAL_LOCATOR_FILENAME = "single_sku_source_geometry_locator.local.json"
LOCATOR_ENV = "HOLSTORY_SINGLE_SKU_SOURCE_LOCATOR"
# Direct USER_CONFIRMED authority:
# decisions/2026-08-11-one-exact-sku-pilot.md
PILOT_SOURCE_EXTENT_PX = (900, 1125)

ARGUMENTS_INVALID = "SSP001_ARGUMENTS_INVALID"
LOCATOR_SELECTION_INVALID = "SSP002_LOCATOR_SELECTION_INVALID"
LOCATOR_JSON_INVALID = "SSP003_LOCATOR_JSON_INVALID"
LOCATOR_SCHEMA_INVALID = "SSP004_LOCATOR_SCHEMA_INVALID"
MATRIX_BINDING_INVALID = "SSP005_MATRIX_BINDING_INVALID"
SOURCE_ROOT_INVALID = "SSP006_SOURCE_ROOT_INVALID"
SOURCE_FILE_INVALID = "SSP007_SOURCE_FILE_INVALID"
SOURCE_HASH_MISMATCH = "SSP008_SOURCE_HASH_MISMATCH"
SOURCE_DIMENSIONS_MISMATCH = "SSP009_SOURCE_DIMENSIONS_MISMATCH"
SOURCE_GEOMETRY_INCOMPATIBLE = "SSP010_SOURCE_GEOMETRY_INCOMPATIBLE"
UNEXPECTED_FAILURE = "SSP011_UNEXPECTED_FAILURE"

_SELECTION_CAPABILITY = object()
_REQUEST_CAPABILITY = object()
_PAYLOAD_CAPABILITY = object()


def _error(code: str) -> SingleSkuSourcePreflightError:
    return SingleSkuSourcePreflightError(code)


def _new_selection(path: Path, source: str) -> SingleSkuLocatorSelection:
    result = object.__new__(SingleSkuLocatorSelection)
    object.__setattr__(result, "path", path)
    object.__setattr__(result, "source", source)
    object.__setattr__(result, "_capability", _SELECTION_CAPABILITY)
    return result


def select_single_sku_locator_path(
    explicit: str | os.PathLike[str] | None,
) -> SingleSkuLocatorSelection:
    """Select the exact ignored locator without an implicit default."""

    raw: str | os.PathLike[str] | None
    source: str
    if explicit is not None:
        if not isinstance(explicit, (str, os.PathLike)):
            raise _error(LOCATOR_SELECTION_INVALID)
        raw = explicit
        source = "cli"
    else:
        raw = os.getenv(LOCATOR_ENV)
        source = "environment"
    try:
        raw_text = os.fspath(raw) if raw is not None else None
    except TypeError:
        raise _error(LOCATOR_SELECTION_INVALID) from None
    if type(raw_text) is not str or raw_text == "" or "\x00" in raw_text:
        raise _error(LOCATOR_SELECTION_INVALID)
    try:
        candidate = Path(raw_text).expanduser()
        if not candidate.is_absolute() or candidate.name != LOCAL_LOCATOR_FILENAME:
            raise _error(LOCATOR_SELECTION_INVALID)
        resolved = candidate.resolve(strict=True)
        source_locator_runtime._require_regular_unlinked_file(
            resolved,
            source_locator_runtime.LOCATOR_UNAVAILABLE,
        )
    except SingleSkuSourcePreflightError:
        raise
    except source_locator_runtime.SourceLocatorError:
        raise _error(LOCATOR_SELECTION_INVALID) from None
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(LOCATOR_SELECTION_INVALID) from None
    return _new_selection(resolved, source)


def _strict_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error(LOCATOR_JSON_INVALID)
        result[key] = value
    return result


def _reject_json_constant(_value: str) -> object:
    raise _error(LOCATOR_JSON_INVALID)


def _read_locator(selection: SingleSkuLocatorSelection) -> dict[str, object]:
    if type(selection) is not SingleSkuLocatorSelection:
        raise _error(LOCATOR_SELECTION_INVALID)
    try:
        capability = object.__getattribute__(selection, "_capability")
        selected_path = object.__getattribute__(selection, "path")
    except (AttributeError, TypeError):
        raise _error(LOCATOR_SELECTION_INVALID) from None
    if capability is not _SELECTION_CAPABILITY or not isinstance(selected_path, Path):
        raise _error(LOCATOR_SELECTION_INVALID)
    try:
        status = source_locator_runtime._require_regular_unlinked_file(
            selected_path,
            source_locator_runtime.LOCATOR_UNAVAILABLE,
        )
        if status.st_size <= 0 or status.st_size > source_locator_runtime.MAX_LOCATOR_BYTES:
            raise _error(LOCATOR_JSON_INVALID)
        text = selected_path.read_bytes().decode("utf-8")
        payload = json.loads(
            text,
            object_pairs_hook=_strict_json_object,
            parse_constant=_reject_json_constant,
        )
    except SingleSkuSourcePreflightError:
        raise
    except source_locator_runtime.SourceLocatorError:
        raise _error(LOCATOR_SELECTION_INVALID) from None
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        raise _error(LOCATOR_JSON_INVALID) from None
    if type(payload) is not dict:
        raise _error(LOCATOR_SCHEMA_INVALID)
    return payload


def _record_shape(
    value: object,
) -> tuple[tuple[int, int], str, str, tuple[int, int], str]:
    try:
        return source_locator_runtime._validated_record_shape(value)
    except source_locator_runtime.SourceLocatorError:
        raise _error(LOCATOR_SCHEMA_INVALID) from None


def _binding_from_locator(
    *,
    artwork_id: object,
    size_cm: tuple[int, int],
) -> tuple[data_authority.PhysicalFormatPlan, dict[str, object]]:
    try:
        selection = binding_selector.select_single_sku_pilot_binding(
            artwork_id=artwork_id,
            size_cm=size_cm,
        )
        physical = binding_selector.selected_physical_format_plan(selection)
        summary = binding_selector.safe_single_sku_binding_summary(selection)
    except binding_selector.SingleSkuPilotBindingError:
        raise _error(MATRIX_BINDING_INVALID) from None
    if (
        type(physical) is not data_authority.PhysicalFormatPlan
        or type(summary) is not dict
        or physical.selected_size_cm != size_cm
        or physical.artwork_id != artwork_id
        or summary.get("bound_product_count") != 1
        or summary.get("bound_size_count") != 6
        or summary.get("selected_size_count") != 1
        or summary.get("blocked_size_count") != 5
        or summary.get("wb_assigned_count") != 0
        or summary.get("wb_unassigned_count") != 1
        or summary.get("render_execution_allowed_count") != 0
        or summary.get("package_execution_allowed_count") != 0
        or summary.get("wb_action_allowed_count") != 0
        or summary.get("release_execution_allowed_count") != 0
    ):
        raise _error(MATRIX_BINDING_INVALID)
    return physical, summary


def _validate_source(
    *,
    payload: dict[str, object],
    physical: data_authority.PhysicalFormatPlan,
    size_cm: tuple[int, int],
    record_values: tuple[tuple[int, int], str, str, tuple[int, int], str],
    repository_root: str | os.PathLike[str],
) -> source_locator_runtime.VerifiedSourceHandle:
    record_size, relative_path, expected_digest, expected_extent, role = record_values
    if record_size != size_cm or record_size != physical.selected_size_cm:
        raise _error(MATRIX_BINDING_INVALID)
    if expected_extent != PILOT_SOURCE_EXTENT_PX:
        raise _error(SOURCE_DIMENSIONS_MISMATCH)
    try:
        repository = source_locator_runtime._resolve_repository_root(repository_root)
        source_root = source_locator_runtime._resolve_source_root(
            payload["source_root"],
            repository_root=repository,
        )
    except source_locator_runtime.SourceLocatorError:
        raise _error(SOURCE_ROOT_INVALID) from None
    try:
        source_path = source_locator_runtime._resolve_source_path(
            source_root,
            relative_path,
        )
        actual_digest, actual_extent, _content = source_locator_runtime._inspect_source(
            source_path,
            source_root=source_root,
        )
    except source_locator_runtime.SourceLocatorError:
        raise _error(SOURCE_FILE_INVALID) from None
    if actual_digest != expected_digest:
        raise _error(SOURCE_HASH_MISMATCH)
    if actual_extent != expected_extent:
        raise _error(SOURCE_DIMENSIONS_MISMATCH)
    try:
        exact_geometry = geometry_authority.plan_exact_geometry(
            physical,
            provenance=geometry_authority.EXPECTED_GEOMETRY_PROVENANCE,
        )
        raster_geometry.plan_raster_partition(
            exact_geometry_plan=exact_geometry,
            physical_format_plan=physical,
            source_extent_px=actual_extent,
        )
    except (
        data_authority.DataAuthorityError,
        geometry_authority.GeometryAuthorityError,
        raster_geometry.RasterGeometryError,
    ):
        raise _error(SOURCE_GEOMETRY_INCOMPATIBLE) from None
    try:
        artwork_identity_sha256 = (
            source_locator_runtime._artwork_identity_commitment(
                physical.artwork_id,
                code=source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
        )
    except source_locator_runtime.SourceLocatorError:
        raise _error(UNEXPECTED_FAILURE) from None
    return source_locator_runtime._new_handle(
        artwork_identity_sha256=artwork_identity_sha256,
        size_cm=record_size,
        source_sha256=actual_digest,
        source_extent_px=actual_extent,
        source_role=role,
        path=source_path,
        source_root=source_root,
        repository_root=repository,
    )


def _binding_counts_tuple(value: dict[str, object]) -> tuple[tuple[str, object], ...]:
    return tuple(sorted(value.items()))


def _new_verified_request(
    *,
    artwork_id: str,
    size_cm: tuple[int, int],
    physical: data_authority.PhysicalFormatPlan,
    binding_summary: dict[str, object],
    source_handle: source_locator_runtime.VerifiedSourceHandle,
) -> SingleSkuVerifiedSourceRequest:
    try:
        expected_artwork_identity_sha256 = (
            source_locator_runtime._artwork_identity_commitment(
                artwork_id,
                code=source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
        )
        if (
            not source_locator_runtime._handle_shape_valid(source_handle)
            or source_handle._artwork_identity_sha256
            != expected_artwork_identity_sha256
        ):
            raise ValueError
    except Exception:
        raise _error(UNEXPECTED_FAILURE) from None
    result = object.__new__(SingleSkuVerifiedSourceRequest)
    values = {
        "version": PREFLIGHT_VERSION,
        "status": VERIFIED_REQUEST_STATUS,
        "source_count": 1,
        "point_of_use_required": True,
        "source_usage_rights_status": SOURCE_USAGE_RIGHTS_STATUS,
        "source_content_reviewed": False,
        "visual_qa_passed": False,
        "real_decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_artwork_id": artwork_id,
        "_size_cm": size_cm,
        "_physical": physical,
        "_binding_counts": _binding_counts_tuple(binding_summary),
        "_source_handle": source_handle,
        "_source_handle_identity_commitment_sha256": (
            source_handle._identity_commitment_sha256
        ),
        "_capability": _REQUEST_CAPABILITY,
    }
    for key, value in values.items():
        object.__setattr__(result, key, value)
    return validate_single_sku_verified_source_request(result)


def validate_single_sku_verified_source_request(
    value: object,
) -> SingleSkuVerifiedSourceRequest:
    if (
        type(value) is not SingleSkuVerifiedSourceRequest
        or getattr(value, "_capability", None) is not _REQUEST_CAPABILITY
    ):
        raise _error(UNEXPECTED_FAILURE)
    request = value
    try:
        physical = data_authority.validate_physical_format_plan(request._physical)
        binding_counts = dict(request._binding_counts)
        expected_artwork_identity_sha256 = (
            source_locator_runtime._artwork_identity_commitment(
                physical.artwork_id,
                code=source_locator_runtime.INTERNAL_INVARIANT_FAILED,
            )
        )
    except Exception:
        raise _error(UNEXPECTED_FAILURE) from None
    try:
        invalid = (
            request.version != PREFLIGHT_VERSION
            or request.status != VERIFIED_REQUEST_STATUS
            or request.source_count != 1
            or request.point_of_use_required is not True
            or request.source_usage_rights_status != SOURCE_USAGE_RIGHTS_STATUS
            or request.source_content_reviewed is not False
            or request.visual_qa_passed is not False
            or request.real_decode_execution_allowed is not False
            or request.render_execution_allowed is not False
            or request.release_execution_allowed is not False
            or request._artwork_id != binding_selector.PILOT_ARTWORK_ID
            or request._size_cm != binding_selector.PILOT_SIZE_CM
            or physical.artwork_id != binding_selector.PILOT_ARTWORK_ID
            or physical.selected_size_cm != binding_selector.PILOT_SIZE_CM
            or binding_counts.get("bound_product_count") != 1
            or binding_counts.get("selected_size_count") != 1
            or binding_counts.get("blocked_size_count") != 5
            or binding_counts.get("wb_assigned_count") != 0
            or binding_counts.get("wb_unassigned_count") != 1
            or type(request._source_handle)
            is not source_locator_runtime.VerifiedSourceHandle
            or getattr(request._source_handle, "_capability", None)
            is not source_locator_runtime._HANDLE_CAPABILITY
            or request._source_handle.size_cm != binding_selector.PILOT_SIZE_CM
            or request._source_handle.source_extent_px != PILOT_SOURCE_EXTENT_PX
            or not source_locator_runtime._handle_shape_valid(
                request._source_handle
            )
            or request._source_handle._artwork_identity_sha256
            != expected_artwork_identity_sha256
            or not source_locator_runtime._valid_sha256(
                request._source_handle_identity_commitment_sha256
            )
            or request._source_handle_identity_commitment_sha256
            != request._source_handle._identity_commitment_sha256
        )
    except Exception:
        raise _error(UNEXPECTED_FAILURE) from None
    if invalid:
        raise _error(UNEXPECTED_FAILURE)
    return request


def prepare_single_sku_verified_source_request(
    *,
    source_locator: str | Path | None,
) -> SingleSkuVerifiedSourceRequest:
    """Pin the exact pilot source behind an opaque no-decode request."""

    locator_selection = select_single_sku_locator_path(source_locator)
    payload = _read_locator(locator_selection)
    if set(payload) != {"version", "artwork_id", "source_root", "record"}:
        raise _error(LOCATOR_SCHEMA_INVALID)
    if payload["version"] != LOCATOR_VERSION:
        raise _error(LOCATOR_SCHEMA_INVALID)
    artwork_id = payload["artwork_id"]
    if type(artwork_id) is not str or artwork_id == "" or artwork_id.isspace():
        raise _error(LOCATOR_SCHEMA_INVALID)
    record_values = _record_shape(payload["record"])
    size_cm = record_values[0]
    physical, binding_summary = _binding_from_locator(
        artwork_id=artwork_id,
        size_cm=size_cm,
    )
    source_handle = _validate_source(
        payload=payload,
        physical=physical,
        size_cm=size_cm,
        record_values=record_values,
        repository_root=REPOSITORY_ROOT,
    )
    return _new_verified_request(
        artwork_id=artwork_id,
        size_cm=size_cm,
        physical=physical,
        binding_summary=binding_summary,
        source_handle=source_handle,
    )


def reverify_single_sku_source_bytes(
    value: object,
) -> SingleSkuVerifiedSourcePayload:
    """Recheck binding and exact bytes while retaining every execution lock."""

    request = validate_single_sku_verified_source_request(value)
    physical, binding_summary = _binding_from_locator(
        artwork_id=binding_selector.PILOT_ARTWORK_ID,
        size_cm=binding_selector.PILOT_SIZE_CM,
    )
    if (
        physical != request._physical
        or _binding_counts_tuple(binding_summary) != request._binding_counts
    ):
        raise _error(MATRIX_BINDING_INVALID)
    try:
        payload = source_locator_runtime.read_verified_source_bytes(
            request._source_handle
        )
        payload = source_locator_runtime.validate_verified_source_payload(payload)
    except source_locator_runtime.SourceLocatorError:
        raise _error(SOURCE_FILE_INVALID) from None
    if (
        payload.size_cm != binding_selector.PILOT_SIZE_CM
        or payload.source_extent_px != PILOT_SOURCE_EXTENT_PX
        or payload.point_of_use_bytes_verified is not True
        or payload.source_content_reviewed is not False
        or payload.render_execution_allowed is not False
        or payload.release_execution_allowed is not False
    ):
        raise _error(UNEXPECTED_FAILURE)
    result = object.__new__(SingleSkuVerifiedSourcePayload)
    values = {
        "version": PREFLIGHT_VERSION,
        "status": VERIFIED_PAYLOAD_STATUS,
        "source_count": 1,
        "point_of_use_bytes_verified": True,
        "source_content_reviewed": False,
        "visual_qa_passed": False,
        "real_decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
        "_content": payload.content,
        "_capability": _PAYLOAD_CAPABILITY,
    }
    for key, item in values.items():
        object.__setattr__(result, key, item)
    return validate_single_sku_verified_source_payload(result)


def validate_single_sku_verified_source_payload(
    value: object,
) -> SingleSkuVerifiedSourcePayload:
    if (
        type(value) is not SingleSkuVerifiedSourcePayload
        or getattr(value, "_capability", None) is not _PAYLOAD_CAPABILITY
    ):
        raise _error(UNEXPECTED_FAILURE)
    try:
        invalid = (
            value.version != PREFLIGHT_VERSION
            or value.status != VERIFIED_PAYLOAD_STATUS
            or value.source_count != 1
            or value.point_of_use_bytes_verified is not True
            or value.source_content_reviewed is not False
            or value.visual_qa_passed is not False
            or value.real_decode_execution_allowed is not False
            or value.render_execution_allowed is not False
            or value.release_execution_allowed is not False
            or type(value._content) is not bytes
            or not value._content
        )
    except (AttributeError, TypeError):
        raise _error(UNEXPECTED_FAILURE) from None
    if invalid:
        raise _error(UNEXPECTED_FAILURE)
    return value


def _verified_single_sku_payload_bytes(value: object) -> bytes:
    return validate_single_sku_verified_source_payload(value)._content


def _safe_counts(binding_summary: dict[str, object]) -> dict[str, object]:
    try:
        result = {
            "version": PREFLIGHT_VERSION,
            "status": PREFLIGHT_STATUS,
            "bound_product_count": binding_summary["bound_product_count"],
            "bound_size_count": binding_summary["bound_size_count"],
            "selected_size_count": binding_summary["selected_size_count"],
            "blocked_size_count": binding_summary["blocked_size_count"],
            "source_count": 1,
            "distinct_source_digest_count": 1,
            "verified_source_count": 1,
            "source_integrity_pass_count": 1,
            "source_geometry_pass_count": 1,
            "wb_assigned_count": binding_summary["wb_assigned_count"],
            "wb_unassigned_count": binding_summary["wb_unassigned_count"],
            "source_content_reviewed_count": 0,
            "source_provenance_approved_count": 0,
            "visual_qa_pass_count": 0,
            "render_execution_allowed_count": 0,
            "package_execution_allowed_count": 0,
            "wb_action_allowed_count": 0,
            "publication_allowed_count": 0,
            "push_allowed_count": 0,
            "release_execution_allowed_count": 0,
        }
    except KeyError:
        raise _error(MATRIX_BINDING_INVALID) from None
    if any(
        type(value) is not int
        for key, value in result.items()
        if key not in {"version", "status"}
    ):
        raise _error(MATRIX_BINDING_INVALID)
    return result


def run_single_sku_source_preflight(
    *,
    source_locator: str | Path | None,
) -> dict[str, object]:
    """Validate one exact matrix-bound source without writing or execution."""

    request = prepare_single_sku_verified_source_request(
        source_locator=source_locator,
    )
    return _safe_counts(dict(request._binding_counts))


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description="Validate one exact matrix-bound source without rendering or writing",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--source-locator",
        type=Path,
        help=(
            "Exact ignored single_sku_source_geometry_locator.local.json; "
            "overrides HOLSTORY_SINGLE_SKU_SOURCE_LOCATOR"
        ),
    )
    return parser


def _main(argv: list[str] | None) -> int:
    args = _parser().parse_args(argv)
    result = run_single_sku_source_preflight(
        source_locator=args.source_locator,
    )
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except SingleSkuSourcePreflightError as error:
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
