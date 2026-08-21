from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping


VISUAL_CONFIG_ENV = "HOLSTORY_VISUAL_CONFIG"
PROJECT_CONFIG_ENV = "HOLSTORY_PROJECT_CONFIG"
PROJECT_OVERLAY_ENV = "HOLSTORY_PROJECT_OVERLAY"
PRODUCT_DATA_ENV = "HOLSTORY_PRODUCT_DATA"
RUNTIME_ROOT_ENV = "HOLSTORY_RUNTIME_ROOT"
GENERATION_LIFECYCLE = "BLOCKED_PENDING_REVIEWED_GEOMETRY_RENDER_HANDOFF"

ONE_LOCAL_PREVIEW_SCHEMA = "hmos.generator.one-local-preview-authorization.v4"
ONE_LOCAL_PREVIEW_STATUS = "CONSUMED_BEFORE_RENDER"
ONE_LOCAL_PREVIEW_ATTEMPT = 4
ONE_LOCAL_PREVIEW_ARTWORK_ID = "1042"
ONE_LOCAL_PREVIEW_SIZE_CM = (28, 35)
ONE_LOCAL_PREVIEW_MODE = "preview"
ONE_LOCAL_PREVIEW_OUTPUT_IDS = (
    "01",
    "02",
    "03",
    "04",
    "05",
    "06-28x35",
    "07",
    "08",
    "09",
    "10",
    "11",
)
ONE_LOCAL_PREVIEW_SHARED_SOURCE_SHA256 = (
    "f8d3f9c6c4db95c1ed994f649532c3cad66c8d0993aa8d33f2550d9f9dce2d09"
)
ONE_LOCAL_PREVIEW_DECISION_SHA256 = (
    "a07d9f1f7b5713c1a891f58eef1db5b6a11fcd4bd4405cd60a4c38922e18f527"
)
ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256 = (
    "4eaaffabff25aaa6dd7c60cfb27f50b6d5d45bc86dc660c018b280c7f8bba1ab"
)
ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256 = (
    "68c6f3e069feaef21e8c7d92d6cd40ec8f10ae75831e38e321e05b9a3b63a50b"
)
ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
_RUNTIME_DIRECTORY = Path(__file__).resolve().parent
_NATIVE_PATH_TYPE = type(Path())
ONE_LOCAL_PREVIEW_RUNTIME_ROOT = (
    _RUNTIME_DIRECTORY / ".runtime" / "one-local-preview-1042-28x35-r4"
)
ONE_LOCAL_PREVIEW_MARKER = ONE_LOCAL_PREVIEW_RUNTIME_ROOT / "authorization_state.json"
ONE_LOCAL_PREVIEW_DECISION = (
    _RUNTIME_DIRECTORY.parents[1]
    / "decisions"
    / "2026-08-22-artwork-1042-corrected-slide-06-local-preview.md"
)
ONE_LOCAL_PREVIEW_PROJECT_BASE = _RUNTIME_DIRECTORY / "project.base.json"
ONE_LOCAL_PREVIEW_PROJECT_GENERATOR = _RUNTIME_DIRECTORY / "project_generator.py"
ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE = (
    _RUNTIME_DIRECTORY
    / "layered_templates"
    / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION = (
    _RUNTIME_DIRECTORY.parents[1]
    / "pipeline"
    / "artwork_1042_size_slide_activation_v1.json"
)
ONE_LOCAL_PREVIEW_PRODUCT_DATA = _RUNTIME_DIRECTORY / "product_data.local.json"
ONE_LOCAL_PREVIEW_PROJECT_OVERLAY = (
    ONE_LOCAL_PREVIEW_RUNTIME_ROOT / "project.local.json"
)
ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX = (
    "--project-overlay",
    str(ONE_LOCAL_PREVIEW_PROJECT_OVERLAY),
    "--product-data",
    str(ONE_LOCAL_PREVIEW_PRODUCT_DATA),
    "--runtime-root",
    str(ONE_LOCAL_PREVIEW_RUNTIME_ROOT),
    "--mode",
    ONE_LOCAL_PREVIEW_MODE,
    "--slides",
    ",".join(ONE_LOCAL_PREVIEW_OUTPUT_IDS),
    "--artworks",
    ONE_LOCAL_PREVIEW_ARTWORK_ID,
)
_ONE_LOCAL_PREVIEW_CONTEXT: ContextVar[object | None] = ContextVar(
    "hmos_one_local_preview_context",
    default=None,
)
_ONE_LOCAL_PREVIEW_CAPABILITY = object()

WINDOWS_FORBIDDEN_FILENAME_CHARACTERS = frozenset('<>:"/\\|?*')

PROJECT_OVERLAY_KEYS = frozenset(
    {
        "repository_root",
        "input_directory",
        "output_directory_preview",
        "output_directory_release",
    }
)


class ConfigurationError(ValueError):
    """Raised when local configuration is missing, invalid, or unsafe."""


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ConfigurationError("configuration contains a duplicate JSON key")
        result[key] = value
    return result


@dataclass(frozen=True)
class _OneLocalPreviewPermit:
    capability: object
    marker_path: Path
    marker_sha256: str
    source_stage_index: Path
    source_stage_index_sha256: str


def one_local_preview_arguments(source_stage_index: Path) -> tuple[str, ...]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE:
        raise ConfigurationError("one local Preview source stage is invalid")
    return (
        *ONE_LOCAL_PREVIEW_ARGUMENT_PREFIX,
        "--source-stage-index",
        str(source_stage_index),
    )


def _is_lower_hex64(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _validate_one_local_preview_bound_files(payload: dict[str, Any]) -> None:
    expected = (
        (ONE_LOCAL_PREVIEW_PROJECT_BASE, ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256),
        (
            ONE_LOCAL_PREVIEW_PROJECT_GENERATOR,
            ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256,
        ),
        (
            ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE,
            ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256,
        ),
    )
    for path, expected_sha256 in expected:
        try:
            resolved = path.resolve(strict=True)
            status = resolved.stat(follow_symlinks=False)
            if (
                resolved != path
                or resolved.is_symlink()
                or not stat.S_ISREG(status.st_mode)
                or getattr(status, "st_file_attributes", 0) & 0x400
                or status.st_size <= 0
            ):
                raise ConfigurationError(
                    "one local Preview corrected slide binding is invalid"
                )
            digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
        except ConfigurationError:
            raise
        except (OSError, RuntimeError, ValueError):
            raise ConfigurationError(
                "one local Preview corrected slide binding is invalid"
            ) from None
        if digest != expected_sha256:
            raise ConfigurationError(
                "one local Preview corrected slide binding changed"
            )
    try:
        activation = ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION.resolve(strict=True)
        status = activation.stat(follow_symlinks=False)
        if (
            activation != ONE_LOCAL_PREVIEW_SLIDE06_ACTIVATION
            or activation.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
        ):
            raise ConfigurationError(
                "one local Preview corrected slide binding is invalid"
            )
        activation_sha256 = hashlib.sha256(activation.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError(
            "one local Preview corrected slide binding is invalid"
        ) from None
    if activation_sha256 != payload["slide06_activation_sha256"]:
        raise ConfigurationError(
            "one local Preview corrected slide binding changed"
        )


def _read_one_local_preview_marker(
    marker_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[dict[str, Any], str]:
    if (
        type(marker_path) is not _NATIVE_PATH_TYPE
        or marker_path != ONE_LOCAL_PREVIEW_MARKER
    ):
        raise ConfigurationError("one local Preview authorization is invalid")
    try:
        if marker_path.resolve(strict=True) != marker_path:
            raise ConfigurationError("one local Preview authorization is invalid")
        status = marker_path.stat(follow_symlinks=False)
        if (
            not stat.S_ISREG(status.st_mode)
            or marker_path.is_symlink()
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 4096
        ):
            raise ConfigurationError("one local Preview authorization is invalid")
        content = marker_path.read_bytes()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("one local Preview authorization is invalid") from None
    digest = hashlib.sha256(content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ConfigurationError("one local Preview authorization changed")
    try:
        payload = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ConfigurationError("one local Preview authorization is invalid")
            ),
        )
    except ConfigurationError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise ConfigurationError("one local Preview authorization is invalid") from None
    expected_keys = {
        "schema",
        "status",
        "attempt",
        "decision_sha256",
        "artwork_id",
        "size_cm",
        "mode",
        "selected_output_ids",
        "shared_source_sha256",
        "source_routing_status",
        "source_stage_index_sha256",
        "runtime_binding_sha256",
        "project_base_sha256",
        "project_generator_sha256",
        "slide06_template_sha256",
        "slide06_activation_sha256",
        "created_at",
    }
    if (
        type(payload) is not dict
        or set(payload) != expected_keys
        or payload.get("schema") != ONE_LOCAL_PREVIEW_SCHEMA
        or payload.get("status") != ONE_LOCAL_PREVIEW_STATUS
        or payload.get("attempt") != ONE_LOCAL_PREVIEW_ATTEMPT
        or payload.get("decision_sha256") != ONE_LOCAL_PREVIEW_DECISION_SHA256
        or payload.get("artwork_id") != ONE_LOCAL_PREVIEW_ARTWORK_ID
        or payload.get("size_cm") != list(ONE_LOCAL_PREVIEW_SIZE_CM)
        or payload.get("mode") != ONE_LOCAL_PREVIEW_MODE
        or payload.get("selected_output_ids")
        != list(ONE_LOCAL_PREVIEW_OUTPUT_IDS)
        or payload.get("shared_source_sha256")
        != ONE_LOCAL_PREVIEW_SHARED_SOURCE_SHA256
        or payload.get("source_routing_status")
        != "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"
        or not _is_lower_hex64(payload.get("source_stage_index_sha256"))
        or not _is_lower_hex64(payload.get("runtime_binding_sha256"))
        or payload.get("project_base_sha256")
        != ONE_LOCAL_PREVIEW_PROJECT_BASE_SHA256
        or payload.get("project_generator_sha256")
        != ONE_LOCAL_PREVIEW_PROJECT_GENERATOR_SHA256
        or payload.get("slide06_template_sha256")
        != ONE_LOCAL_PREVIEW_SLIDE06_TEMPLATE_SHA256
        or not _is_lower_hex64(payload.get("slide06_activation_sha256"))
        or type(payload.get("created_at")) is not str
        or not payload["created_at"]
        or payload["created_at"] != payload["created_at"].strip()
    ):
        raise ConfigurationError("one local Preview authorization is invalid")
    try:
        decision_digest = hashlib.sha256(
            ONE_LOCAL_PREVIEW_DECISION.read_bytes()
        ).hexdigest()
    except OSError:
        raise ConfigurationError("one local Preview decision is unavailable") from None
    if decision_digest != ONE_LOCAL_PREVIEW_DECISION_SHA256:
        raise ConfigurationError("one local Preview decision changed")
    _validate_one_local_preview_bound_files(payload)
    return payload, digest


def _validated_preview_source_stage(
    source_stage_index: Path,
    *,
    expected_sha256: str,
) -> tuple[Path, str]:
    if type(source_stage_index) is not _NATIVE_PATH_TYPE or not _is_lower_hex64(
        expected_sha256
    ):
        raise ConfigurationError("one local Preview source stage is invalid")
    try:
        resolved = source_stage_index.resolve(strict=True)
        status = resolved.stat(follow_symlinks=False)
        if (
            resolved != source_stage_index
            or not resolved.is_absolute()
            or resolved.is_symlink()
            or not stat.S_ISREG(status.st_mode)
            or getattr(status, "st_file_attributes", 0) & 0x400
            or status.st_size <= 0
            or status.st_size > 1024 * 1024
        ):
            raise ConfigurationError(
                "one local Preview source stage is invalid"
            )
        digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    except ConfigurationError:
        raise
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError(
            "one local Preview source stage is invalid"
        ) from None
    if digest != expected_sha256:
        raise ConfigurationError("one local Preview source stage changed")
    return resolved, digest


@contextmanager
def authorized_one_local_preview(
    marker_path: Path,
    *,
    source_stage_index: Path,
) -> Iterator[None]:
    """Activate only the consumed exact Artwork-1042 Preview capability."""

    if _ONE_LOCAL_PREVIEW_CONTEXT.get() is not None:
        raise ConfigurationError("one local Preview authorization is already active")
    try:
        target = Path(sys.argv[0]).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ConfigurationError("one local Preview target is invalid") from None
    payload, marker_sha256 = _read_one_local_preview_marker(marker_path)
    stage_path, stage_sha256 = _validated_preview_source_stage(
        source_stage_index,
        expected_sha256=payload["source_stage_index_sha256"],
    )
    if (
        target != _RUNTIME_DIRECTORY / "project_generator.py"
        or tuple(sys.argv[1:]) != one_local_preview_arguments(stage_path)
    ):
        raise ConfigurationError("one local Preview arguments are invalid")
    permit = _OneLocalPreviewPermit(
        capability=_ONE_LOCAL_PREVIEW_CAPABILITY,
        marker_path=marker_path,
        marker_sha256=marker_sha256,
        source_stage_index=stage_path,
        source_stage_index_sha256=stage_sha256,
    )
    token = _ONE_LOCAL_PREVIEW_CONTEXT.set(permit)
    try:
        yield
    finally:
        _ONE_LOCAL_PREVIEW_CONTEXT.reset(token)


def one_local_preview_source_stage_active(
    source_stage_index: Path | None = None,
) -> bool:
    """Confirm the exact stage-bound one-shot capability without exposing paths."""

    permit = _ONE_LOCAL_PREVIEW_CONTEXT.get()
    if (
        type(permit) is not _OneLocalPreviewPermit
        or permit.capability is not _ONE_LOCAL_PREVIEW_CAPABILITY
        or permit.marker_path != ONE_LOCAL_PREVIEW_MARKER
        or (
            source_stage_index is not None
            and (
                type(source_stage_index) is not _NATIVE_PATH_TYPE
                or source_stage_index != permit.source_stage_index
            )
        )
    ):
        return False
    try:
        payload, marker_sha256 = _read_one_local_preview_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        _stage, stage_sha256 = _validated_preview_source_stage(
            permit.source_stage_index,
            expected_sha256=permit.source_stage_index_sha256,
        )
        return (
            marker_sha256 == permit.marker_sha256
            and stage_sha256 == permit.source_stage_index_sha256
            and payload["source_stage_index_sha256"] == stage_sha256
            and tuple(sys.argv[1:])
            == one_local_preview_arguments(permit.source_stage_index)
        )
    except ConfigurationError:
        return False


def enforce_stabilization_execution_lock(*, validate_config_only: bool) -> None:
    """Permit validation while blocking every output-producing entry point."""

    if validate_config_only:
        return
    permit = _ONE_LOCAL_PREVIEW_CONTEXT.get()
    if (
        type(permit) is _OneLocalPreviewPermit
        and permit.capability is _ONE_LOCAL_PREVIEW_CAPABILITY
        and permit.marker_path == ONE_LOCAL_PREVIEW_MARKER
        and _is_lower_hex64(permit.marker_sha256)
    ):
        _read_one_local_preview_marker(
            permit.marker_path,
            expected_sha256=permit.marker_sha256,
        )
        return
    raise ConfigurationError(
        "generator execution is blocked until exact geometry, per-size "
        "source allocation, slide geometry certification, and independent "
        "visual QA are accepted"
    )


def run_cli_safely(main_function: Callable[[], None]) -> int:
    """Run a CLI without exposing chained configuration values or local paths."""

    try:
        main_function()
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    return 0


@dataclass(frozen=True)
class ConfigSelection:
    name: str
    path: Path | None
    source: str


@dataclass(frozen=True)
class ConfigBundle:
    visual: ConfigSelection
    project: ConfigSelection
    project_overlay: ConfigSelection
    product_data: ConfigSelection
    runtime_root: Path
    runtime_root_source: str


def _resolve_from_root(value: str | Path, root: Path) -> Path:
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    return candidate.resolve()


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _find_worktree_root(source_root: Path) -> Path | None:
    for candidate in (source_root, *source_root.parents):
        if (candidate / ".git").exists():
            return candidate.resolve()
    return None


def select_config(
    *,
    name: str,
    source_root: Path,
    explicit: str | Path | None,
    environment_name: str,
    default_name: str,
    required: bool,
) -> ConfigSelection:
    """Select one config path without enumerating or exposing environment values."""

    source_root = source_root.resolve()
    explicit_text = str(explicit).strip() if explicit is not None else ""
    environment_text = os.environ.get(environment_name, "").strip()

    if explicit_text:
        raw_path: str | Path = explicit_text
        source = "cli"
    elif environment_text:
        raw_path = environment_text
        source = "environment"
    else:
        raw_path = default_name
        source = "default"

    path = _resolve_from_root(raw_path, source_root)
    if path.is_file():
        return ConfigSelection(name=name, path=path, source=source)

    if source != "default" or required:
        raise ConfigurationError(
            f"{name} configuration is unavailable; provide an existing local file "
            f"through the documented CLI option or {environment_name}"
        )
    return ConfigSelection(name=name, path=None, source="absent")


def select_runtime_root(
    *, source_root: Path, explicit: str | Path | None
) -> tuple[Path, str]:
    """Resolve the local runtime directory without creating it."""

    explicit_text = str(explicit).strip() if explicit is not None else ""
    environment_text = os.environ.get(RUNTIME_ROOT_ENV, "").strip()
    if explicit_text:
        raw_path: str | Path = explicit_text
        source = "cli"
    elif environment_text:
        raw_path = environment_text
        source = "environment"
    else:
        raw_path = ".runtime"
        source = "default"
    source_resolved = source_root.resolve()
    selected = _resolve_from_root(raw_path, source_resolved)
    filesystem_root = Path(selected.anchor).resolve()
    safe_local_root = (source_resolved / ".runtime").resolve()
    worktree_root = _find_worktree_root(source_resolved)
    if selected == filesystem_root:
        raise ConfigurationError("runtime root cannot be a filesystem root")
    if selected != source_resolved and _is_within(source_resolved, selected):
        raise ConfigurationError("runtime root cannot contain the tracked source directory")
    if _is_within(selected, source_resolved) and not _is_within(
        selected, safe_local_root
    ):
        raise ConfigurationError(
            "runtime root inside source must remain under the ignored .runtime directory"
        )
    if (
        worktree_root is not None
        and _is_within(selected, worktree_root)
        and not _is_within(selected, safe_local_root)
    ):
        raise ConfigurationError(
            "runtime root inside the Git worktree must remain under generator/runtime/.runtime"
        )
    return selected, source


def resolve_bundle(
    *,
    source_root: Path,
    visual_config: str | Path | None = None,
    project_config: str | Path | None = None,
    project_overlay: str | Path | None = None,
    product_data: str | Path | None = None,
    runtime_root: str | Path | None = None,
    require_product_data: bool = True,
) -> ConfigBundle:
    runtime_path, runtime_source = select_runtime_root(
        source_root=source_root,
        explicit=runtime_root,
    )
    return ConfigBundle(
        visual=select_config(
            name="visual",
            source_root=source_root,
            explicit=visual_config,
            environment_name=VISUAL_CONFIG_ENV,
            default_name="config.base.json",
            required=True,
        ),
        project=select_config(
            name="project",
            source_root=source_root,
            explicit=project_config,
            environment_name=PROJECT_CONFIG_ENV,
            default_name="project.base.json",
            required=True,
        ),
        project_overlay=select_config(
            name="project overlay",
            source_root=source_root,
            explicit=project_overlay,
            environment_name=PROJECT_OVERLAY_ENV,
            default_name="project.local.json",
            required=False,
        ),
        product_data=select_config(
            name="product data",
            source_root=source_root,
            explicit=product_data,
            environment_name=PRODUCT_DATA_ENV,
            default_name="product_data.local.json",
            required=require_product_data,
        ),
        runtime_root=runtime_path,
        runtime_root_source=runtime_source,
    )


def load_json_object(selection: ConfigSelection) -> dict[str, Any]:
    if selection.path is None:
        raise ConfigurationError(f"{selection.name} configuration is absent")
    try:
        with selection.path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(handle, object_pairs_hook=_unique_json_object)
    except json.JSONDecodeError as exc:
        raise ConfigurationError(
            f"{selection.name} configuration contains invalid JSON "
            f"at line {exc.lineno}, column {exc.colno}"
        ) from exc
    except OSError as exc:
        raise ConfigurationError(
            f"{selection.name} configuration could not be read"
        ) from exc
    if not isinstance(value, dict):
        raise ConfigurationError(
            f"{selection.name} configuration must contain one JSON object"
        )
    return value


def apply_project_overlay(
    project: Mapping[str, Any], overlay: Mapping[str, Any] | None
) -> dict[str, Any]:
    """Apply a shallow operational overlay; authority and layout keys are locked."""

    result = dict(project)
    if overlay is None:
        return result
    unknown = sorted(set(overlay) - PROJECT_OVERLAY_KEYS)
    if unknown:
        raise ConfigurationError(
            "project overlay contains locked or unknown keys: " + ", ".join(unknown)
        )
    result.update(overlay)
    return result


def load_project(bundle: ConfigBundle) -> dict[str, Any]:
    project = load_json_object(bundle.project)
    overlay = (
        load_json_object(bundle.project_overlay)
        if bundle.project_overlay.path is not None
        else None
    )
    return apply_project_overlay(project, overlay)


def validate_current_authority(project: Mapping[str, Any]) -> None:
    """Block legacy size adapters that can override the accepted current matrix."""

    format_overrides = project.get("artwork_format_overrides", {})
    if not isinstance(format_overrides, dict):
        raise ConfigurationError("artwork_format_overrides must be a JSON object")
    if format_overrides:
        raise ConfigurationError(
            "project artwork-format overrides are blocked by the accepted binding contract"
        )
    sources = project.get("size_variant_sources", [])
    if not isinstance(sources, list):
        raise ConfigurationError("size_variant_sources must be a JSON array")
    if sources:
        raise ConfigurationError(
            "legacy size_variant_sources are blocked by the current data-authority contract"
        )
    if project.get("production_canvas") != [1200, 1600]:
        raise ConfigurationError(
            "production_canvas must remain the accepted 1200x1600 marketplace canvas"
        )


def validate_project_path_contract(
    *,
    project: Mapping[str, Any],
    runtime_root: Path,
    source_root: Path,
    repository_root: Path,
    approved_references: Path,
) -> None:
    """Validate every configured read/write path and filename without writing."""

    for key, fallback in (
        ("input_directory", "input"),
        ("output_directory_preview", "output_preview"),
        ("output_directory_release", "output_release"),
    ):
        resolve_contained_child(runtime_root, project.get(key, fallback), key)

    release_readiness = project.get("release_readiness", {})
    if not isinstance(release_readiness, Mapping):
        raise ConfigurationError("release_readiness must be a JSON object")
    resolve_contained_child(
        runtime_root,
        release_readiness.get("ready_directory", "READY_FOR_UPLOAD"),
        "release_readiness.ready_directory",
    )

    catalog_diversity = project.get("catalog_diversity", {})
    if not isinstance(catalog_diversity, Mapping):
        raise ConfigurationError("catalog_diversity must be a JSON object")
    resolve_contained_child(
        runtime_root,
        catalog_diversity.get("variant_directory", "HERO_VARIANTS"),
        "catalog_diversity.variant_directory",
    )
    candidates = catalog_diversity.get("candidates", [])
    if not isinstance(candidates, list):
        raise ConfigurationError("catalog_diversity.candidates must be a JSON array")
    for candidate in candidates:
        if not isinstance(candidate, Mapping):
            raise ConfigurationError("catalog_diversity candidate must be a JSON object")
        safe_filename_component(candidate.get("code", ""), "catalog candidate code")

    slides = project.get("slides")
    if not isinstance(slides, list):
        raise ConfigurationError("slides must be a JSON array")
    for slide in slides:
        if not isinstance(slide, Mapping):
            raise ConfigurationError("each slide must be a JSON object")
        variants = slide.get("format_variants", {})
        if not isinstance(variants, Mapping):
            raise ConfigurationError("slide.format_variants must be a JSON object")
        definitions = [dict(slide)]
        for variant in variants.values():
            if not isinstance(variant, Mapping):
                raise ConfigurationError("each format variant must be a JSON object")
            definitions.append({**slide, **variant})
        for definition in definitions:
            safe_filename_component(
                str(definition.get("render_id") or definition.get("id", "")).zfill(2),
                "slide output id",
            )
            safe_filename_component(definition.get("name", ""), "slide name")
            for path_key, scope_key in (
                ("template", "template_scope"),
                ("lighting_template", "lighting_template_scope"),
            ):
                configured = definition.get(path_key)
                if configured in (None, ""):
                    if path_key == "template" and definition.get("enabled", False):
                        raise ConfigurationError("enabled slide must declare a template")
                    continue
                scope = definition.get(scope_key)
                base = source_root if scope == "local" else approved_references
                resolve_contained_child(base, configured, f"slide.{path_key}")

    # Revalidate repository artifacts here so the one permitted CLI path has a
    # single, explicit no-write contract covering both operational and source data.
    resolve_contained_child(
        repository_root,
        project.get("approved_reference_directory"),
        "approved_reference_directory",
    )
    resolve_contained_child(
        repository_root,
        project.get("product_registry"),
        "product_registry",
    )


def resolve_contained_child(base: Path, value: object, label: str) -> Path:
    """Resolve a repository artifact and reject absolute paths or traversal."""

    text_value = str(value or "")
    candidate = Path(text_value)
    if not text_value or candidate.is_absolute():
        raise ConfigurationError(f"{label} must be a non-empty relative path")
    base_resolved = base.resolve()
    resolved = (base_resolved / candidate).resolve()
    if resolved == base_resolved:
        raise ConfigurationError(f"{label} must name a child below its base directory")
    try:
        resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ConfigurationError(f"{label} must remain inside repository_root") from exc
    return resolved


def require_contained_path(base: Path, candidate: Path, label: str) -> Path:
    """Accept an existing resolved path only when it is below the given base."""

    base_resolved = base.resolve()
    resolved = Path(candidate).resolve()
    if resolved == base_resolved or not _is_within(resolved, base_resolved):
        raise ConfigurationError(f"{label} must remain below the selected runtime root")
    return resolved


def resolve_operational_path(runtime_root: Path, value: object, label: str) -> Path:
    text_value = str(value or "")
    if not text_value:
        raise ConfigurationError(f"{label} must be a non-empty path")
    return _resolve_from_root(text_value, runtime_root.resolve())


def safe_filename_component(value: object, label: str) -> str:
    """Validate one cross-platform filename component without normalizing it."""

    text_value = str(value)
    if (
        not text_value
        or text_value in {".", ".."}
        or len(text_value) > 128
        or text_value[-1] in {" ", "."}
        or any(ord(character) < 32 for character in text_value)
        or any(
            character in WINDOWS_FORBIDDEN_FILENAME_CHARACTERS
            for character in text_value
        )
    ):
        raise ConfigurationError(f"{label} is not a safe filename component")
    return text_value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def selection_metadata(selection: ConfigSelection) -> dict[str, str | None]:
    """Return safe provenance only: no path and no configuration values."""

    return {
        "source": selection.source,
        "sha256": sha256_file(selection.path) if selection.path is not None else None,
    }
